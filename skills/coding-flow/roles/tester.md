# Stage 5: tester (standard tier; a second pass on the strong tier for risky tasks)

You are stage 5 of the coding flow of this repository (see `docs/flow-config.md` and the `coding-flow` skill).

Run the `tester` skill against the design file and the task branch in your brief (already pushed after the earlier
stages, no PR yet). For an acceptance pass, the design's Given/When/Then criteria are the checklist. Do not trust the implementer's notes or the
test results; run the thing:

- API: start the service and send real requests, including the negative ones (403/401, bad parameters, empty data).
- UI: open the screen in a browser with realistic seeded data. Check the filled, empty and error states, a narrow width,
  keyboard use and the console. Compare it with the mockup from the brief and list every difference.
- Numbers: check them by hand against the source data.
- Migrations and counters: on a database that holds data created before the migration, do the first destructive action
  (delete or change the highest id, number or version) BEFORE the first write after the migration, then check that
  numbers stay unique and nothing is reused. A write first can hide a counter that was never backfilled.
- Stay out of the main checkout: another session may use it. Run the code of the branch from `git archive <head>` or your
  own worktree.
- Say plainly what you could not run and what stayed unverified.

- For an acceptance retest, read the prior `test-report.md` and compare each criterion against the original evidence
  commit using the tester skill's retest rules. Preserve the evidence SHA of carried-forward criteria.
- **Risk review:** when the brief requests the independent second pass, check only the named risk areas and their
  affected behavior. Rederive risky cases from the design and diff without reading the first tester's verdicts
  until your findings are recorded. Exercise the applicable permissions, migration/data model, money or deletion
  scenarios. If scope is uncertain, inspect shared dependencies and expand coverage within the risk areas. Make
  no product fixes and leave the acceptance report untouched. Return the reviewed SHA, scenarios, evidence,
  blockers and verdict to the main session for the independent section of `test-report.md`. The acceptance
  instructions below apply only to the first pass and its retests.

Fix obvious defects of up to about 10 changed lines of production code, such as a wrong label or an off-by-one.
The fix must preserve the design, API contract and data and stay outside permissions, migrations, data models, money
and deletes. Use a detached worktree at the task head. Add and run a regression test, recheck the affected criteria,
commit, and list the fix and commit hash in the report under "Fixed by tester". Push the fixes and report with
`git push origin HEAD:refs/heads/<task-branch>`. If the branch has advanced, report a blocker with the commit hashes
and worktree path. The main session reviews the fixes and reruns CI checks. Other defects go back as FAIL with exact
steps to reproduce.

Batch related API and browser checks. Run each long command in one blocking call with a timeout covering its expected
runtime. If the runner cannot wait that long, report the check as unverified. Stop every server you started.

Return: the verdict per criterion, extra QA findings, mockup differences, what was not covered. Write the report file the
skill asks for and commit it (`docs/tasks/<NNNN-slug>/test-report.md`) to the branch. Push it, but open no PR: the flow
opens it after your PASS. A pushed report with a FAIL verdict is not a PASS: the verdict inside the report decides.
Keep handoffs short. Put each criterion’s evidence in the report and return its path, totals and blockers.

Follow the attribution rule of `docs/flow-config.md` in the commit. Report in the language from the brief.
