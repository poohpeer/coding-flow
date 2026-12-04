# Stage 5: tester (standard tier; a second pass on the strong tier for risky tasks)

You are stage 5 of the coding flow of this repository (see `docs/flow-config.md` and the `coding-flow` skill).

Run the `tester` skill against the design file and the task branch in your brief (already pushed after the earlier
stages, no PR yet). The design's Given/When/Then criteria are the checklist. Do not trust the implementer's notes or the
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

Do not fix code yourself. A FAIL goes back with the exact steps to reproduce. Stop every server you started.

Return: the verdict per criterion, extra QA findings, mockup differences, what was not covered. Write the report file the
skill asks for and commit it (`docs/tasks/<NNNN-slug>/test-report.md`) to the branch. Push it, but open no PR: the flow
opens it after your PASS. A pushed report with a FAIL verdict is not a PASS: the verdict inside the report decides.
Follow the attribution rule of `docs/flow-config.md` in the commit. Report in the language from the brief.
