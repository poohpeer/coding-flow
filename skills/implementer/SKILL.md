---
name: implementer
description: "Execute an execution-ready design from docs/tasks/ — drive subagents to implement the task, story, or epic a given file defines, in dependency order, verifying every delivery and committing progress on per-unit feature branches. Use whenever the user wants to build, implement, execute, or 'do' a design that the architect skill (or a docs/tasks/NNNN-... file) produced — phrases like 'implement this epic', 'build this story', 'execute docs/tasks/0003/EPIC.md', 'start the implementation', 'run the tasks'. Defaults implementer subagents to the standard model tier, works on plain per-unit feature branches (no worktrees), opens one PR per story (or per standalone story/task) targeting main. For multi-story epics it asks up front whether to auto-merge each story after review (then progress) or stop after each PR for manual merge; either way it never starts the next story until the previous one is merged. Tracks progress in the task directory's progress.md."
---

# Implementer

Execute an execution-ready design that lives under `docs/tasks/<NNNN-slug>/`.

This skill is a **wrapper** around `subagent-driven-development`. It does not reimplement the per-task implementer/review/TDD loop — it invokes that engine and adds the operational layer: reading the design file, running units in dependency order, verifying each delivery, keeping a committed `progress.md` ledger, and opening one PR per unit into `main` for the user to review and merge.

**Announce at start:** "I'm using the implementer skill to execute <file>."

## Operating rules (this wrapper's constraints)

These override anything the underlying skills default to:

- **Sequential only.** Run one task at a time. Ignore any `parallel-safe` annotations the architect added — start simple. No parallel subagent dispatch.
- **Plain per-unit feature branches, no worktrees.** Each unit (story, or standalone story/task) gets its own normal git branch cut from `main` so the user can see it directly in their IDE. Do **not** create git worktrees.
- **One PR per unit, into `main`.** After a unit is verified clean, push its branch and open a PR targeting `main` with `gh`. Each unit ships its own branch and its own PR — there is no shared epic branch. Stories run sequentially and PR independently into `main`.
- **Merge gates progression.** Never start the next story until the previous one is merged into `main`. The next branch is always cut from a `main` that already contains its predecessor — no chaining off unmerged branches.
- **Merge policy is the user's call, decided up front.** For a multi-story epic, ask at the start (and reconfirm on every resume) which mode applies:
  - **auto-merge** — after a story is verified clean (review run, all Critical/Important findings fixed, tests pass), merge its PR yourself, then progress to the next story.
  - **manual-merge** (default if unsure) — open the PR and stop. Do not merge, and do not progress. The user merges on GitHub; work continues only when re-invoked and the previous PR is confirmed merged.
- **Single story/task scope → never merge.** With only one unit there is no progression to gate: open the PR and hand off regardless of mode.
- **No finishing-a-development-branch skill.** Verification replaces it (see below).

## Why this exists

The architect produced a design with execution order made explicit. This skill is the controller that honors the dependency graph, hands each subagent exactly its task brief (preserving your session context for coordination), verifies every delivery, and never loses its place because progress is committed to disk after each unit.

## Process

Create a todo per step.

### 1. Get the design file and derive scope

If the user did not provide a file path, **ask for one** — do not scan or list `docs/tasks/`:

> "Which design file should I implement? Give me the path — an epic (`docs/tasks/NNNN-…/EPIC.md`) to build the whole thing, or a single story/task file to build just that."

The file determines scope:
- **Epic file (`EPIC.md`)** → implement all its stories/tasks, sequentially, in dependency order.
- **Single story or task file** → implement only that file's tasks.

Read the file. If it's an epic, also read the `stories/*.md` it references. If it's a single story, read only it (plus the epic's `EPIC.md` for the global constraints it references).

### 2. Check progress

Read `progress.md` in the task directory in every case. It is the durable ledger — conversation memory does not survive compaction, and re-dispatching completed work is the most expensive failure mode. Anything marked complete there (cross-check against `git log`) is DONE; resume at the first incomplete unit in scope. If empty, initialize it (format below).

### 2a. Set the merge policy (multi-story epics only)

Skip this for a single story/task — there is no progression to gate, so that unit always ends as an open PR for the user.

For an epic with more than one unit, the user owns whether you may merge. Ask at the start of epic work, and **reconfirm on every resume** (the user may want to change it, and the recorded value could predate a decision they since made):

> "This epic has multiple stories. After I implement a story, review it, and fix all findings, should I **auto-merge** its PR and move on to the next story — or **stop after each PR** so you merge it manually (I won't start the next story until the previous PR is merged)?"

Record the answer in `progress.md` (`**Merge policy:** auto-merge | manual-merge`) so a post-compaction resume knows it, but still re-ask rather than trusting the recorded value silently. If the user gives no clear answer, default to **manual-merge** — it is the safe, non-destructive choice. Either way, progression is gated on merge: the next story only begins once its predecessor is in `main`.

### 3. Branch per unit, off main

Never implement on `main`/`master`. Each unit gets its own plain branch — no worktree — cut fresh from an up-to-date `main`, because every unit ships as its own PR into `main`:
- **Full epic** → one branch per story, e.g. `0003-S1-ideation`, `0003-S2-api`. There is **no** shared epic branch.
- **Single story/task** → one branch for that unit, e.g. `0003-S2-api`.

Cut each story's branch from `main` when you reach it (step 5), not all upfront. Because progression is gated on merge, by the time you cut a story's branch its predecessor is already in `main`, so branching off `main` gives the next story the code it depends on — no chaining off another story's branch.

This step requires a GitHub remote and the `gh` CLI. If neither is configured, ask the user how to proceed before starting.

### 4. Order the work

From the dependency graph, build an ordered list of the in-scope units. A unit is ready when all its dependencies are complete. Execute one at a time in that order. No waves, no parallelism. (For a single story/task, this is just its tasks in order.)

### 5. Execute each unit

Invoke `subagent-driven-development` for the sequential task loop. For each task it dispatches a fresh implementer subagent (given only that task's brief), then a task reviewer (spec compliance + code quality), a fix loop, then marks complete.

**Model selection:** default implementer subagents to the **standard** model tier — the architect's design is detailed enough, and the spend belongs in the design, not in re-deriving it eleven times. Use a more capable model only for tasks the architect explicitly flagged as design/judgment-heavy. Scale reviewers to diff risk. Always specify the model explicitly (when your agent supports choosing one) rather than letting it inherit this session's model.

**Every brief must ask the subagent to push back.** A brief that only says "transcribe this" gets you a worker that faithfully transcribes a bug. The design is the most-trusted and least-tested artifact in the run — it was written before any of it was executed, and nothing has yet proven its code compiles, its SQL runs, or its signatures agree with each other. The subagent executing a task is the first thing to actually try it, which makes it your only detector for design defects.

Include this in the brief for every task, near the end, verbatim or close to it:

> Report anything in the design that is ambiguous, self-contradictory, or wrong. Do not silently work around it — if you had to deviate from what the design says, say exactly what you changed and why.

Then keep the loop closed:
- **Once any design bug is found, say so in every later brief** — e.g. "this document has already been caught with one real bug in its test code, so do not assume it is correct." Subagents default to trusting the design; that single sentence measurably changes what they check.
- **Point the subagent at the specific hazards you already know about** — a constraint with non-obvious semantics, a foreign key an earlier task tripped over, an invariant that must hold. Ask it to quote back the code it wrote for that hazard so you can check the reasoning, not just the test result.
- **Record every finding in `progress.md` under "Findings to address"**, marking whether it was fixed in the code only or also in the design document. A bug fixed in code but left in `docs/tasks/` will be copied verbatim by the next unit that follows the same pattern.
- **Escalate design bugs to the user rather than redesigning.** Fixing a wrong line in the design's test code is in scope; changing an interface, a schema, or a requirement is the architect's call. Say what you found and let the user decide.

### 6. Verify deliveries

The parent (this session) is the verification gate. Size the verification to the work:

- **Small work** (a single task, or a couple of trivial tasks): verify in the parent. Confirm the task review reported both verdicts (spec ✅ and quality approved), resolve any "⚠️ cannot verify from diff" items yourself (you hold the cross-task context the reviewer lacks), and run the project's test suite.
- **Medium and large work** (a multi-task story, or an epic): after a unit's tasks are done and tests pass, run the **code review** (the agent's code-review tool (or the bundled `requesting-code-review` skill)) on the branch diff at **medium** effort. Address its findings (Critical/Important before advancing) before marking the unit complete.

Then, regardless of size, run the **`tester`** skill against this unit's design file and branch. It re-derives the requirement checklist from the design itself (not from this ledger or the task review) and actually exercises each Given/When/Then criterion, writing `docs/tasks/<NNNN-slug>/test-report.md`. Treat a tester FAIL exactly like an unresolved Critical/Important code-review finding: fix it, then re-run tester — do not advance with an open FAIL. Task review and code review check the diff against its brief and general quality; tester checks the delivered behavior against the requirements a human will actually judge it by, which is a different failure mode neither of the others catches.

Do not advance to a dependent unit until its prerequisites are verified complete.

### 7. Track progress, then open the PR

The implementer subagents commit per task on the unit's branch — keep those. After a unit's verification is clean (step 6):

1. Update `progress.md` and commit it on the unit's branch.
2. Push the branch and open a PR into `main` with `gh`. Title from the unit, e.g. `feat(S2): API endpoints`. Body: what the unit delivers, tasks done, test result, code-review status, and the tester verdict (link/reference `docs/tasks/<NNNN-slug>/test-report.md`).
3. Record the PR URL in `progress.md` and commit it.

Then act on the merge policy:

- **Single story/task scope, or manual-merge mode:** stop here. Do not merge. If more units remain (manual-merge epic), tell the user the story is done and its PR is open, and that you will continue once they merge it — then end this session's work. Do **not** cut the next branch.
- **auto-merge mode:** since verification is already clean (step 6 — review run, Critical/Important findings fixed, tests pass), merge the PR into `main` with `gh` (squash; delete the remote branch). Record the merge in `progress.md`. Then update local `main` (`git checkout main && git pull`) and proceed to the next unit, cutting its branch fresh from the now-updated `main` (step 3).

Progression is always gated on merge. On resume in manual-merge mode, before starting the next unit confirm the previous PR is actually merged (`gh pr view <url>` / `git log main`); if it is still open, stop and wait — do not start the next unit.

The ledger is your recovery map after compaction — trust it, `git log`, and `gh pr list` over recollection. Before opening a PR for a unit, check the ledger/`gh pr list` so you don't open a duplicate after a resume.

### 8. Hand off

Report according to mode:

- **manual-merge epic, stopped mid-way:** you have finished one story and opened its PR but more remain. Report and wait — do not continue:

  > "Story <X> complete, PR opened: <url>. Tests passing, code review clean. I'll implement the next story once you've merged this PR — re-invoke me to continue. Progress in `docs/tasks/<dir>/progress.md`."

- **All in-scope units done — auto-merge mode:** each story was merged as it completed. Report:

  > "Implementation complete. All stories merged into `main`: <list of PR URLs>. Tests passing, code review clean on each. Progress tracked in `docs/tasks/<dir>/progress.md`."

- **All in-scope units done — manual-merge mode or single unit:** stop and report; do **not** merge:

  > "Implementation complete. PRs opened (one per unit): <list of PR URLs>. Tests passing, code review clean on each. Progress tracked in `docs/tasks/<dir>/progress.md`. Review and merge the PRs on GitHub."

## Context hygiene: a context compaction (`/compact` or your agent's equivalent)

You are the controller for a long, sequential run — often a dozen dispatches, each returning a detailed report. Context exhaustion mid-epic is a real failure mode, and it strikes hardest late, when the most work is at risk. Manage it deliberately from the first dispatch.

**Keep context small by default:**
- **Never read a subagent's transcript/output file.** You get its final report; that is the interface. Reading the raw transcript can blow the whole budget in one call.
- **Dispatch by reference, not by value.** Give each subagent the design file path plus the line range for its task and let it read its own brief. Do not paste task bodies, file contents, or code into the prompt — the design is already on disk in the branch.
- **Pass forward only the contract.** When a later task consumes an earlier one's output, carry the signatures/endpoints the report quoted, not the implementation.
- Verify deliveries with targeted commands (`git log --oneline`, a test run, a focused `grep`) rather than re-reading the files a subagent just wrote.

**Checkpoint after each task and each unit.** A checkpoint is: the subagent's commit is on the branch **and** `progress.md` records it. At that point the run is fully recoverable from disk, so context can be safely discarded. At unit boundaries — and at any task boundary in a long run — tell the user:

> Checkpoint: <unit/task> complete and committed, ledger updated. Run a context compaction (`/compact` or your agent's equivalent) to reclaim context before I continue.

Compaction is something the **user** triggers — you cannot invoke it yourself. Your job is to reach safe checkpoints, keep the ledger accurate enough that compaction costs nothing, and say plainly when it's a good moment.

**The ledger is what makes compaction free.** Anything you'd need after a compaction must be in `progress.md`, not in conversation: task status, commit SHAs, test counts, open findings, the merge policy, PR URLs, and any contract a later task depends on. If it only exists in the chat, it does not survive.

**After a compaction, resume from disk** — `progress.md`, `git log`, `gh pr list`. Trust those over recollection, and never re-dispatch a task the ledger marks complete.

## progress.md ledger format

```markdown
# Progress: [task/epic name]

**Status:** in_progress | complete
**Merge policy:** auto-merge | manual-merge | n/a (single unit)

## Units
| Unit | Branch | Status | Commits | Verification | PR | Notes |
|------|--------|--------|---------|--------------|----|-------|
| S1 | 0003-S1-ideation | complete | a1b2c3d..e4f5g6h | review clean | <pr-url> | |
| S2 | 0003-S2-api | in_progress | — | — | — | |
| S3 | — | blocked | — | — | — | waits on S2 |

## Findings to address
- [open Critical/Important items from code review, if any]

## Log
- 2026-06-17: S1 complete, starting S2
```

One row per task (or per story for coarse epics). Update it in the same commit cadence as the code so a fresh session can resume from disk alone.

## Red flags

**Never:**
- Scan/list `docs/tasks/` when no file is given — ask the user for the path.
- Implement on main/master — cut a unit branch from it instead.
- Merge in manual-merge mode, or for a single-unit scope — open the PR and leave it for the user.
- Auto-merge without the user having chosen auto-merge mode for this epic — when unsure, default to manual-merge and ask.
- Start the next story before the previous one is merged into `main` — progression is gated on merge in both modes.
- Open a second PR for a unit that already has one — check the ledger / `gh pr list` after any resume.
- Use a git worktree — work on a plain branch the user can open in their IDE.
- Run implementation subagents in parallel — sequential only.
- Re-dispatch a unit the ledger marks complete (check ledger + `git log` after any compaction/resume).
- Advance to a dependent unit before its prerequisite is verified.
- Accept a task with open Critical/Important findings, or missing a spec/quality verdict.
- Mark a unit complete or open its PR with an open tester FAIL — fix and re-run tester first.
- Omit the model when dispatching — always name it explicitly.
- Write a brief that only says "transcribe this" — always ask the subagent to flag design bugs it finds.
- Read a subagent's raw transcript/output file — take its final report instead.
- Paste task bodies or file contents into a dispatch prompt when a path plus line range would do.
- Leave state a resume would need (SHAs, findings, PR URLs, contracts) only in conversation instead of `progress.md`.

**Always:**
- Resume from `progress.md`.
- For a multi-story epic, ask the merge policy at the start and reconfirm on every resume; record it in the ledger.
- Gate the next story on the previous one being merged (confirm via `gh pr view` / `git log main` on resume).
- Verify each delivery: parent for small work, code review (the agent's code-review tool (or the bundled `requesting-code-review` skill), medium effort) for medium/large, then `tester` for every unit regardless of size.
- Open one PR per unit into `main` once its verification is clean, and record the URL in the ledger.
- Commit progress alongside code on the unit's branch.
- Default subagents to the standard model tier, specified explicitly.
- Run the test suite before marking a unit complete.
- Checkpoint at unit boundaries — and at task boundaries in a long run — and tell the user when a context compaction (`/compact` or your agent's equivalent) is safe.
