# --maintain: keep the verify skill honest

Read for `/gbase:create-verify --maintain`, in place of the create steps.

A feature map rots as the app changes. Locate `.claude/skills/verify-*/` or `.claude/skills/verify/` (several → ask, *headless:* each in turn; none → stop and offer create mode).

1. **Index hygiene** — README index vs. feature files: missing, extra, dead entries.
2. **Source wave** — one read-only sub-agent per feature file, in parallel, with `model: "sonnet"` (the live pass re-checks whatever they claim): each returns a feature summary, source entry points, likely drift with `file:line` (or none), and one live recipe. They never drive the app or edit.
3. **Reconcile** — every feature file has a returned summary. Merge overlapping recipes into as few app states as practical; spot-check cited drift, don't re-prove clean claims. Sweep recent commits for user-facing surfaces the map lacks, and call one missing only with a concrete source path.
4. **Live pass** — required even when source looks clean. The main agent drives every feature at least once, following the skill's own Launch model. These hold whatever fails:
   - Never drive an instance that hasn't passed doctor since it last surprised you: doctor before the first drive, on each fresh session, and after any failed drive. Where doctor can't see the failure (a wedged UI on a healthy process), reset to a known state or relaunch.
   - Evidence captured so far survives every cleanup — checked at its named location, not assumed.
   - Nothing a drive started outlives its use: failed-iteration residue is cleaned whether the session is stuck, exited, or shared (on a shared instance, clean the residue, not the instance). Final teardown comes after the last drive, re-proofs included.
   - A doctor failure caused by skill drift is a drift finding: fix it, restart only what the fix invalidated, and retry once. Call the pass `blocked` only if it still fails.
   - A feature is `verified-unreachable` only with the concrete prerequisite (auth, entitlement, OS, external state) and the route tried. A prerequisite the map omits is itself drift.
5. **Triage** — wrong or missing user-POV description → fix the map; working behavior the harness can't drive → fix the harness (same Helpers rule as generation) and re-drive it live before it counts; app actually broken → product regression, report it to the user and **don't paper over it in the map**.

Edit only the verify skill's own directory, never product code. Outcome is one of `clean` (every feature got source and live coverage, no edits), `changed` (re-read every changed file, list the proven corrections, and leave them uncommitted for `/gbase:go`), `blocked` (what stopped it). Report the coverage with the outcome. Run notes (features covered, unreachable prerequisites, confirmed drift) stay in a scratch dir, uncommitted.
