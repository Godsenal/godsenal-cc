import importlib.machinery
import importlib.util
import os
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock

RUNNER = Path(__file__).resolve().parent / "run-tests"


class RunTests(unittest.TestCase):
    def suite(self, **files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name, body in files.items():
            Path(tmp.name, f"{name}.py").write_text(textwrap.dedent(body), encoding="utf-8")
        return tmp.name

    def run_tests(self, start, *args):
        p = subprocess.run([sys.executable, str(RUNNER), "-j", "2", "-s", start, *args], capture_output=True, text=True)
        return p.returncode, p.stdout

    PASSING = """
        import os, time, unittest
        class A(unittest.TestCase):
            def test_one(self): pass
            def test_slow(self): time.sleep(0.3)
            @unittest.skip("not here")
            def test_skipped(self): pass
        class B(unittest.TestCase):
""" + "".join(f"            def test_{n}(self): os.environ['LEAK'] = '1'\n" for n in range(8))

    def test_every_discovered_test_runs_and_the_slowest_are_listed(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING))
        self.assertEqual(code, 0, out)
        self.assertIn("Ran 11 tests in ", out)
        self.assertIn("OK (skipped=1)", out)
        slowest = out.split("Slowest ")[1].splitlines()[1]
        self.assertTrue(slowest.endswith("test_a.A.test_slow"), out)

    def test_a_failure_or_an_error_fails_the_run_with_its_traceback(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_b="""
            import unittest
            class C(unittest.TestCase):
                def test_wrong(self): self.assertEqual(1, 2)
                def test_raises(self): raise KeyError("gone")
                def test_sub(self):
                    for n in (1, 2):
                        with self.subTest(n=n):
                            self.assertEqual(n, 1)
        """))
        self.assertEqual(code, 1, out)
        self.assertIn("FAILURE: test_b.C.test_wrong", out)
        self.assertIn("ERROR: test_b.C.test_raises", out)
        self.assertIn("KeyError: 'gone'", out)
        self.assertIn("FAILURE: test_b.C.test_sub", out)
        self.assertIn("FAILED (failures=2, errors=1, skipped=1)", out)

    def test_a_process_that_dies_names_the_test_it_died_in(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_dies="""
            import os, unittest
            class D(unittest.TestCase):
                def test_a_before(self): pass
                def test_b_exit(self): os._exit(3)
                def test_c_after(self): pass
        """))
        self.assertEqual(code, 1, out)
        self.assertIn("ERROR: test_dies.D.test_b_exit\n" + "-" * 70 + "\nthe process ended with 3 in this test", out)
        self.assertIn("ERROR: test_dies.D.test_c_after\n" + "-" * 70 +
                      "\nnot run: the chunk's process stopped in test_dies.D.test_b_exit (the process ended with 3)", out)
        self.assertNotIn("test_dies.D.test_a_before\n" + "-" * 70, out)
        self.assertIn("FAILED (errors=2, skipped=1)", out)

    def test_a_chunk_past_its_timeout_is_killed_and_named_even_with_a_grandchild_holding_its_output(self):
        start = self.suite(test_a=self.PASSING, test_hangs="""
            import os, subprocess, time, unittest
            class H(unittest.TestCase):
                def test_a_before(self): pass
                def test_b_hang(self):
                    child = subprocess.Popen(["sleep", "30"], start_new_session=True)
                    open(os.path.join(os.path.dirname(__file__), "grandchild.pid"), "w").write(str(child.pid))
                    time.sleep(30)
                def test_c_after(self): pass
        """)
        pid = Path(start, "grandchild.pid")
        self.addCleanup(lambda: pid.exists() and subprocess.run(["kill", pid.read_text()], capture_output=True))
        began = time.monotonic()
        code, out = self.run_tests(start, "--timeout", "2")
        self.assertLess(time.monotonic() - began, 20, out)
        self.assertEqual(code, 1, out)
        self.assertIn("ERROR: test_hangs.H.test_b_hang\n" + "-" * 70 + "\nstill running after 2.0s, killed in this test", out)
        self.assertIn("not run: the chunk's process stopped in test_hangs.H.test_b_hang (still running after 2.0s, killed)", out)
        self.assertIn("FAILED (errors=2, skipped=1)", out)

    def test_a_chunk_that_dies_or_hangs_after_its_last_test_fails_the_run(self):
        for case, body, args in (("exit", """
            import os, unittest
            class T(unittest.TestCase):
                def test_one(self): pass
                @classmethod
                def tearDownClass(cls):
                    os.write(2, b"teardown-marker\\n")
                    os._exit(5)
        """, ()), ("hang", """
            import time, unittest
            class T(unittest.TestCase):
                def test_one(self): pass
                @classmethod
                def tearDownClass(cls): time.sleep(30)
        """, ("--timeout", "2"))):
            with self.subTest(case=case):
                code, out = self.run_tests(self.suite(test_a=self.PASSING, test_after=body), *args)
                self.assertEqual(code, 1, out)
                self.assertIn("ERROR: test_after.T.test_one\n" + "-" * 70, out)
                self.assertIn("after this test, the last in its chunk", out)
                self.assertIn("FAILED (errors=1, skipped=1)", out)
                if case == "exit":
                    self.assertIn("teardown-marker", out)

    def test_a_chunk_that_dies_before_its_first_test_shows_its_output(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_early="""
            import os, unittest
            class E(unittest.TestCase):
                @classmethod
                def setUpClass(cls):
                    os.write(2, b"setup-marker\\n")
                    os._exit(6)
                def test_one(self): pass
                def test_two(self): pass
        """))
        self.assertEqual(code, 1, out)
        self.assertIn("not run: the chunk's process stopped before its first test (the process ended with 6)\n"
                      "the chunk's output:\nsetup-marker", out)
        self.assertEqual(out.count("setup-marker"), 1, out)

    def test_a_cut_off_progress_line_is_not_a_crash(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_cut="""
            import os, sys, unittest
            class C(unittest.TestCase):
                def test_a_cut(self):
                    progress = sys.argv[sys.argv.index("--chunk") + 1] + ".progress"
                    with open(progress, "a") as f:
                        f.write('{"done": "test_cut.C.test_a_c')
                    os._exit(3)
                def test_b_after(self): pass
        """))
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out.split("=" * 70)[0])
        self.assertIn("ERROR: test_cut.C.test_a_cut\n" + "-" * 70 + "\nthe process ended with 3 in this test", out)
        self.assertIn("FAILED (errors=2, skipped=1)", out)

    def test_a_chunk_whose_group_is_gone_when_its_timeout_fires_is_not_a_crash(self):
        loader = importlib.machinery.SourceFileLoader("run_tests_module", str(RUNNER))
        runner = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        loader.exec_module(runner)
        start = self.suite(test_slow="""
            import time, unittest
            class S(unittest.TestCase):
                def test_x(self): time.sleep(30)
        """)
        killpg = os.killpg

        def gone(pid, sig):  # the chunk ended between the timeout and the kill: macOS refuses a zombie-only group
            killpg(pid, sig)
            raise PermissionError(1, "Operation not permitted")

        with mock.patch.object(runner.os, "killpg", gone):
            got = runner.launch(Path(start), ["test_slow.S.test_x"], 1)
        self.assertEqual(got["test_slow.S.test_x"]["outcome"], "error")
        self.assertIn("still running after 1s, killed in this test", got["test_slow.S.test_x"]["detail"])

    def test_interrupting_the_runner_kills_its_chunks(self):
        start = self.suite(test_wait="""
            import os, time, unittest
            class W(unittest.TestCase):
                def test_wait(self):
                    open(os.path.join(os.path.dirname(__file__), "chunk.pid"), "w").write(str(os.getpid()))
                    time.sleep(30)
        """)
        pid = Path(start, "chunk.pid")
        self.addCleanup(lambda: pid.exists() and subprocess.run(["kill", "-9", pid.read_text()], capture_output=True))
        for sig in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=sig.name):
                pid.unlink(missing_ok=True)
                runner = subprocess.Popen([sys.executable, str(RUNNER), "-s", start], stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL)
                deadline = time.monotonic() + 15
                while not (pid.exists() and pid.read_text()) and time.monotonic() < deadline:
                    time.sleep(0.05)
                chunk = int(pid.read_text())
                runner.send_signal(sig)
                try:
                    runner.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    runner.kill()
                    runner.wait()
                    self.fail(f"the runner still ran 5 s after {sig.name}")
                self.assertNotEqual(runner.returncode, 0)
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    try:
                        os.kill(chunk, 0)
                    except ProcessLookupError:
                        break
                    time.sleep(0.05)
                else:
                    self.fail(f"the chunk {chunk} outlived the runner after {sig.name}")

    def test_a_module_that_does_not_import_fails_the_run(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_broken="import not_a_module_anywhere\n"))
        self.assertEqual(code, 1, out)
        self.assertIn("not_a_module_anywhere", out)
        self.assertNotIn("_FailedTest", out.split("LOAD ERROR")[0])

    def test_a_class_whose_setup_fails_fails_the_run(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_setup="""
            import unittest
            class E(unittest.TestCase):
                @classmethod
                def setUpClass(cls): raise RuntimeError("no fixture")
                def test_never(self): pass
        """))
        self.assertEqual(code, 1, out)
        self.assertIn("RuntimeError: no fixture", out)
        self.assertIn("reported no result: test_setup.E.test_never", out)

    def test_a_skip_after_a_failing_subtest_still_fails_and_names_the_subtest(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_sub="""
            import unittest
            class F(unittest.TestCase):
                def test_then_skip(self):
                    with self.subTest(n=41):
                        self.fail("boom")
                    self.skipTest("later")
        """))
        self.assertEqual(code, 1, out)
        self.assertIn("FAILURE: test_sub.F.test_then_skip", out)
        self.assertIn("test_sub.F.test_then_skip (n=41)", out)
        self.assertIn("AssertionError: boom", out)

    def test_a_skipped_class_module_or_subtest_is_a_skip_not_a_lost_test(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_cls="""
            import unittest
            class G(unittest.TestCase):
                @classmethod
                def setUpClass(cls): raise unittest.SkipTest("no db")
                def test_one(self): pass
                def test_two(self): pass
        """, test_mod="""
            import unittest
            def setUpModule(): raise unittest.SkipTest("no network")
            class H(unittest.TestCase):
                def test_one(self): pass
        """, test_subskip="""
            import unittest
            class I(unittest.TestCase):
                def test_x(self):
                    with self.subTest(n=1):
                        self.skipTest("not this one")
        """))
        self.assertEqual(code, 0, out)
        self.assertIn("Ran 15 tests in ", out)
        self.assertIn("OK (skipped=5)", out)

    def test_named_tests_run_alone(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING), "test_a.A.test_one")
        self.assertEqual(code, 0, out)
        self.assertIn("Ran 1 test in ", out)


if __name__ == "__main__":
    unittest.main()
