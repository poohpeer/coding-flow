<!-- Add this block to the project's agent instructions file (AGENTS.md, CLAUDE.md, GEMINI.md or a Cursor rule). -->

## Any implementation goes through `coding-flow`

When the request is to implement, build, add, fix or change behavior, your first action is to run the `coding-flow`
skill, before reading code and before any edit. A question or an investigation is exempt. The skill first picks one of
three levels (light, standard, full), says why, and lets the user confirm it. Its settings are in `docs/flow-config.md`.

1. A tracked task exists first at every level; create it if there is none.
2. Levels: **light** (one area, no user-facing change, not risky, up to about 30 lines: the main session does it, runs the
   targeted tests and the local pre-push checks, one code review, PR); **standard** (new or changed behavior in several
   files: implementer, code review, CI checks, tester); **full** (UI, permissions, migrations or the data model, money,
   deletes, more than one service, unclear requirements: architect first, mockup first for UI, second tester for risky
   tasks).
3. The task branch is named after the task key and pushed after every stage; the PR opens only after the checks and the
   tester pass, from that branch, with the key at the start of its title.
4. The mockup link and the PR link go into the task.

## Knowledge base: read the docs before the code

Before exploring the code for a task or a question, read `docs/INDEX.md` and the doc of the feature. Each doc has `code`
(where the feature lives) and `last_verified_commit`: look at what changed since that commit
(`git log --oneline <commit>..HEAD -- <code paths>`) and read the code only for those changes or for what the doc does
not answer. `docs/tasks/` is history, not the current behavior. A change of described behavior updates its doc on the
same branch.

## Tests

Run targeted tests for what changed; the full end-to-end suite runs in CI or on demand. Passing tests are not the end:
the tester stage checks the real behavior.
