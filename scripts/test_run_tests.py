import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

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

    def test_a_process_that_dies_fails_the_run_and_names_its_tests(self):
        code, out = self.run_tests(self.suite(test_a=self.PASSING, test_dies="""
            import os, unittest
            class D(unittest.TestCase):
                def test_exit(self): os._exit(3)
                def test_after(self): pass
        """))
        self.assertEqual(code, 1, out)
        self.assertIn("ERROR: test_dies.D.test_after", out)
        self.assertIn("ended with 3 and no result", out)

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
        self.assertIn("Ran 1 tests in ", out)


if __name__ == "__main__":
    unittest.main()
