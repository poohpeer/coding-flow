---
name: coding-flow
description: "The flow for every implementation in a project, in three levels (light, standard, full) chosen by the task: a tracked task first, a mockup first for UI, then as needed architect, implementer, code review, local CI checks and tester, each as its own sub-agent when the agent supports them. The task branch is pushed after every stage; the PR is opened only after the checks and the tester pass. Use whenever the user asks to implement, build, add, fix or change behavior, or types /coding-flow; also to set the flow up in a new project ('set up coding-flow', 'init the flow'). Not for questions or research."
---

# coding-flow

Run this flow for every implementation, always in the same order, at the level the task needs. It works in any coding
agent that can read skills (Claude Code, Codex, Cursor, Gemini CLI, and others): where the text needs something an agent
may not have, section "Agent capabilities" says what to use instead. Run the main session on the configured standard
tier. Read the matching adapter for runtime-specific model routing, handoffs, and statistics:
[Claude Code](adapters/claude-code/README.md) or [Codex](adapters/codex/README.md).

`$ARGUMENTS` (or the user's request) is what to implement, or a task key such as `PROJ-123`. It may begin with a level
word and a colon (`light: ...`, `standard: ...`, `full: ...`); that level is the user's choice (see "Level").

## Project config

The flow reads its project settings from `docs/flow-config.md` in the repository (template:
[templates/flow-config.md](templates/flow-config.md)): the reply language, the task tracker, the design tool, the model
tiers, the main branch, the branch and PR naming, whether CI tests pull requests, and the attribution rule.

- **No config yet** (a new project, or the user asked to set the flow up): run "Setup" below first, then continue with the
  request.
- Wherever this file says "the language", "the tracker", "the design tool", "the strong tier" or "the standard tier", use
  the value from the config.
- Reply to the user in the configured language from the first message to the last, and tell every sub-agent to report in
  it.

## Setup (once per project)

1. Ask the user, in one question round (see "Agent capabilities": asking the user), the values the template asks for.
   Offer the defaults the template names; a project without a tracker uses the local task list `docs/tasks/BACKLOG.md`.
2. Write `docs/flow-config.md` from the template.
3. Add the rules block from [templates/AGENTS-snippet.md](templates/AGENTS-snippet.md) to the project's instructions file
   (`AGENTS.md`; also `CLAUDE.md`, `GEMINI.md` or `.cursor/rules/` when the project uses those agents). Create the file if
   there is none.
4. Create the knowledge base: `docs/INDEX.md` from [templates/INDEX.md](templates/INDEX.md), and `docs/testing.md` from
   [templates/testing.md](templates/testing.md) with the project's real check commands (read the build files, the CI
   config and the test setup to fill it; ask the user for what you cannot find). In an existing codebase, add one feature
   doc per main feature from [templates/feature-doc.md](templates/feature-doc.md), or list them as a follow-up task if
   that is too much for now.
5. Install the agent adapter if the project's agent has one ([adapters/](adapters/)`<agent>/README.md` next to this file): sub-agent
   definitions with the model tiers, the reminder hook, the statistics script.
6. Commit it all on a branch and open a PR (or commit on the main branch when the repository is new and empty). Tell the
   user what was created.

## Agent capabilities

The flow needs a few abilities. Use the agent's own tool when it has one, otherwise the fallback:

| Ability | Use | Fallback |
|---|---|---|
| Ask the user a question with options | The agent's structured question tool (a card with options) | A plain message with numbered options; wait for the answer |
| Run a stage as a sub-agent | The agent's sub-agent tool, with the role file from `roles/` as the brief and the model tier of the stage | Run the stage yourself in the same session: read the role file, do exactly what it says, and keep its report separate |
| Choose a model per stage | The tier from the stage table, mapped to a model in the config | Use the session's model; say so in the final report |
| Continue a sub-agent with more input | The agent's message or resume tool | Start the stage again with the earlier report and the new input in the brief |
| Invoke another skill | The agent's skill tool, or read that skill's `SKILL.md` and follow it | Same |
| Code review | The agent's built-in code-review command or skill | The bundled `requesting-code-review` skill |
| Statistics per stage | The adapter's statistics script | The plain ledger in "Statistics" |

The skills this flow runs ship next to it in this repository: `architect`, `implementer`, `tester`, and `brainstorming`,
`writing-plans`, `subagent-driven-development`, `executing-plans`, `using-git-worktrees`, `finishing-a-development-branch`,
`requesting-code-review`, `test-driven-development`, `verification-before-completion`, `systematic-debugging`. If one of
them is missing, the installation is incomplete: tell the user and stop. Do not start the tracker or any stage without them.

## Level

The agent decides the level from the task itself (what it changes, how risky it is, how big it is). No list of paths or
files picks it. Before any work, show the user a level question and wait for the answer:

1. Read only as much as is needed to judge the task (the request, the tracked task, a quick look at the area). Do not edit
   anything and do not start the tracker or any stage yet.
2. Ask one question ("Which flow level?") with three options: light, standard, full. Put the recommended one first, mark
   it "(Recommended)", and start its description with the concrete reason it fits this task (what the task touches, how
   big and how risky it is, what the lower level would miss, what the higher one would waste). Each other option gets one
   sentence on what it runs and when it would be the better choice. Use the configured language.
3. Use the answer. Free text from the user is their instruction: follow it. When unsure between two levels, recommend the
   higher one.
4. Skip the question only when the user named the level up front (`light: ...`, or "do it at full"). Then say the level
   in one line and go on.

| Level | When | What runs |
|---|---|---|
| light | One area, no user-facing behavior change, not risky, up to about 30 changed lines: tests, CI, configs, dependency bumps, docs, a small fix | The task (section 0), then the main session does the change itself on the task branch (commits and pushes it right after the change as a backup: a pushed head is untested until the checks and the review below pass), merges the fresh main branch into the task branch, runs targeted tests and the local pre-push checks (`docs/testing.md`, what stage 4 runs), runs one code-review pass on the local diff, pushes the fixes and opens the PR (section 3). No sub-agent stages. |
| standard | New or changed behavior in several files, no risk factor below | The task, then stage 2 (implementer), 3 (reviewer), 4 (CI checks), 5 (tester, one pass). Stage 1 (architect) only when the design is not obvious. |
| full | Any UI, permissions or roles, a migration or the data model, money, deleting data, more than one service, or unclear requirements | Everything below, including the mockup for UI. Risky tasks (permissions, migrations or the data model, money, deletes) also get a second tester pass on the strong tier. |

A light task that turns out bigger (the diff grows past the limit, a risk factor appears) moves up a level: tell the user
and continue from the next stage.

## 0. The task

1. Find the task for this work in the tracker (key in the request, or a search).
2. If there is none, create it (summary, description with the goal and "done when"), then move it to In Progress. Do not
   start anything else before the task exists. Without a tracker, add it to `docs/tasks/BACKLOG.md` with the next number
   as its key (`T-<n>`).
3. **Every task created during the work is assigned to the person who asked for the work**: the task of the flow itself
   and any follow-up, bug or question task created along the way. Their account is the signed-in user of the tracker
   connection; if they named someone else, use that person; if the account cannot be found, create the task unassigned
   and say so in the report. Sub-agents do not create tasks themselves: they return what should be filed, and the main
   session creates it.
4. Keep the status in step: In Progress when work starts, In Review when the PR opens (section 3), Done after the merge.
   A half-done story (API without UI, or the other way round) stays In Progress with a comment saying what is missing.

## 1. UI work: mockup first

Skip this section when the task has no UI (UI always means the full level).

1. Build or update the mockup in the design tool (a page named after the route, a frame named after the screen and the
   task key). Without a design tool, describe each screen and its states (filled, empty, error, narrow) in the design
   file instead, and get the user's approval of that description.
2. Put the mockup link in the task.
3. During implementation compare the code with the mockup. On a difference between the mockup and the code or API, ask
   the user which to follow. If the API cannot do what the mockup shows, update the mockup without asking. When in doubt,
   ask.

## 2. Stages

Light level: skip this section. Standard level: skip the stages the table does not list. Otherwise run the stages one
after another, each as its own sub-agent briefed with its role file (see "Agent capabilities" when the agent has no
sub-agents), except for stage 4 when the project config provides a deterministic runner. A sub-agent usually cannot start other sub-agents, so this skill, in the main session, starts each next
stage when the previous one returns. Do not skip a stage the level lists and do not run two at once.

**The task branch is pushed after every stage, and no PR exists until the end.** Stages 1 to 5 work on one task branch,
named after the task key (`<KEY>-<slug>`, or the pattern in the config). The main session creates it before the first
stage (`git fetch origin && git switch -c <KEY>-<slug> origin/<main>`), pushes it at once (`git push -u origin <branch>`)
and names it in every brief. A cloud or ephemeral session can lose its container, so every commit is pushed. When a stage
returns, check that nothing is left unpushed (`git status -sb` shows no `ahead`) and push if it is. If the session handed
out its own branch name, create the task branch from that head and use it for every later push and for the PR.

| # | Role file | Tier | Does |
|---|---|---|---|
| 1 | [roles/architect.md](roles/architect.md) | standard on standard, strong on full | Runs `architect`; writes the design under `docs/tasks/`. |
| 2 | [roles/implementer.md](roles/implementer.md) | standard | Runs `implementer` from the design; commits on the task branch. |
| 3 | [roles/reviewer.md](roles/reviewer.md) | standard on standard, strong on full | Code review of the local diff; fixes confirmed findings. |
| 4 | [roles/ci-checks.md](roles/ci-checks.md) | standard | Merges the fresh main branch into the task branch, runs the checks of `docs/testing.md` locally, waits for them. |
| 5 | [roles/tester.md](roles/tester.md) | standard (+ strong for risky tasks) | Runs `tester`; checks the real behavior, not only unit tests. |

Rules for the hand-offs:

- **The architect asks questions.** Its dialogue needs the user, and a sub-agent cannot talk to the user. It returns its
  open questions together. Ask them in one round and continue the same agent with the answers. Repeat until approval.
- **Give every stage a complete brief:** the role file, the task key, the design file path, the task branch, the mockup
  link when there is UI, the feature docs that apply (from `docs/INDEX.md`, see "Feature docs") and the reply language.
  Tell every stage to push the task branch after each commit and never to open a PR.
- **Implementer:** implements, runs targeted development checks, commits and pushes on the task branch. When
  the project configures a CI runner, stage 4 owns the final e2e gate. Without a runner the implementer runs the
  targeted e2e specified in `docs/testing.md`. If the exact check has already passed, send its e2e evidence to
  stage 4 to validate after merging main. Stages 3 to 5 replace the standalone implementation review and QA steps.
- **Implementer and feature docs:** it updates the feature docs from the brief per "Feature docs" or says why no change
  is needed.
- **Reviewer:** reviews the local diff against the main branch, fixes confirmed findings, commits and pushes the fixes,
  and returns the list with what was fixed and what was skipped. It also checks that the feature docs match the changed
  code and fixes them like any other finding.
- **CI checks:** stage 4 is the gate. When `docs/flow-config.md` names an automated CI runner, the main session
  verifies a clean checkout, fetches and merges main, pushes the merge, and runs the configured command directly.
  A completion event or one blocking call returns the final summary for the tested HEAD. Record the result and duration.
  Exit 0 covers the checks on that tree. Exit 1 sends the failed command and excerpt to stage 2, 2 blocks on the inputs,
  and 3 falls back to the CI agent with the full checklist and e2e evidence. Only reuse e2e if the configured runner
  supports it and the CI role's matches are confirmed. If the project has no runner, use the CI role for stage 4.
  The CI role merges the fresh main branch into the task branch, picks the checks by the
  changed paths from `docs/testing.md`, runs them and waits until they finish. Merge conflicts or a red check go back to
  stage 2 (the implementer fixes, then stage 4 runs again; reviewer first when the fix is big). Start the tester only after every selected check has a PASS for the resulting tree. Any code change after this stage sends the branch through stage 4 again; a docs-only change such as the
  tester's `test-report.md` does not. When the config says CI tests pull requests, stage 4 may also wait for the remote
  CI after the PR is opened, but the local run still gates the PR.
- **Tester:** the design's Given/When/Then are the checklist. Besides tests it runs the real thing: API calls with
  negative cases (403/401, bad parameters, empty data), the screen in the browser (data, empty and error states, narrow
  width, console errors) with realistic data, and numbers checked by hand against the source. A FAIL goes back to stage 2
  or 3 for a fix, then stage 4 and the tester run again.
- **Small tester fixes:** the tester can fix an obvious defect within the bounds in [its role](roles/tester.md), run
  the regression test, recheck the affected criteria and push. The main session runs one review of those commits.
  A confirmed finding goes back to stage 2. Otherwise, run stage 4 on the pushed head. Apply the retest rules
  below to carry forward evidence only where it still applies to the resulting head, including merges.
- **Acceptance retest after a returned defect:** after the fix and stage 4 PASS, brief the tester with the previous
  `test-report.md`, its revision, the current head and fix commits. Use the tester skill to rerun failed, partial and
  impacted criteria. If a shared change, new base, or insufficient evidence prevents a reliable impact assessment,
  rerun the full acceptance pass.
- **Risk review for risky tasks:** after the acceptance tester, start an independent second tester on the strong tier.
  Brief it with the design, head SHA, applicable risk areas (permissions or roles, migration or data model, money,
  deletes), and changed paths. The second tester uses the risk-review mode of its role. Record its verdict and evidence
  separately in `test-report.md`. A missing, failed or incomplete risk review is blocking before the PR.
  For the final head, derive the applicable risks from the current diff. Carry forward a risk-review PASS with its original
  evidence SHA only when the reviewed scope still covers all applicable risks and its inputs are unchanged. Rerun the
  independent risk review after a failed or incomplete pass, a new risk, an affected input, or uncertain impact.
- **History:** everything under `docs/tasks/` (design, `progress.md`, `test-report.md`) is committed on the branch and
  goes into the PR, so later runs can see what was done before.
- **Statistics:** after each stage returns, record the pass (see "Statistics").
- **Doubt:** if any stage meets an unclear requirement or a choice that is the user's, ask the user instead of guessing.

## Context checkpoints

**After design approval** and **after review**, on a long run, write a short checkpoint in the session scratchpad's `progress.md`,
outside the tested checkout. Record the task key, branch, current head SHA, decisions and open questions, completed stages and evidence paths, and the
next action. If CI is already running, include its task ID, tested SHA and known log path. Update the checkpoint at
most once per boundary unless the task state changes. Copy durable results into the task report at its usual commit.

Use those boundaries for user-triggered compaction when the conversation contains bulky output and substantial work
remains. Suggest it once at a suitable boundary. Continue unless the user asks to pause. On resume, read the checkpoint,
revalidate the branch and HEAD, and restore the next action. For a pending CI task, wait for its completion event
without relaunching. For a finished task, read its exit status and verify the tested SHA. If its state is unknown,
check the saved logs for a final result before deciding to rerun. Reuse completed evidence under the stage rules.

For Claude Code, compare the usual launch with `claude --autocompact 150k` on comparable completed tasks at the same
flow level. Count cache reads, cache writes, output tokens, compaction requests and repeated checks per completed task.
For Codex use the launch command in its adapter. Keep the normal project threshold while evaluating the experiment.

## Feature docs (all levels)

`docs/INDEX.md` and the docs it lists are the knowledge base: what each feature does, where its code is, and its task
keys. They exist so that a stage does not explore the code from scratch. `docs/tasks/` is history, not a description of
the current behavior.

- **Before the work.** The main session reads `docs/INDEX.md` and names the docs that apply in every brief. The one doing
  the work (the main session at the light level, else the first stage) reads those docs and what changed since each
  doc's `last_verified_commit` (`git log --oneline <commit>..HEAD -- <paths from its code>`), and reads the code only for
  what the doc does not answer or for those changes.
- **Before the PR.** When the branch changes behavior a doc describes, or adds a feature, the doc is updated on the same
  branch: the text, its `code` and `tasks`, and `last_verified_commit` = the main-branch commit last merged into the task
  branch (`git rev-parse --short origin/<main>` after merging the fresh main branch), never a branch commit: squash merges
  drop branch commits from the main history. A new feature gets a new doc and a row in `docs/INDEX.md`. At the light
  level the main session does it; otherwise the implementer, and the reviewer checks it. A change that touches no
  described behavior (a refactor, a test, CI) leaves the docs alone, and the final report says "docs: no change needed"
  with the reason.
- **A doc that disagrees with the code** is a finding, not a reason to trust either blindly: check the code and the
  task, then fix whichever is wrong (usually the doc), or ask the user when the intended behavior is unclear.

## Statistics (all levels)

Every run of a stage is one "pass". Record each model-assisted pass right after it returns. For a direct CI script,
record HEAD, result and runtime in the task progress. The main session's CLI calls count in its own row:

- **With an adapter** ([adapters/](adapters/)`<agent>/`): its statistics script reads the agent's own transcripts and reports real
  numbers (time, requests, tokens, tool calls, model). Follow its README for recording stages and the main session.
- **Without one:** append a row to the ledger table in `docs/tasks/<id>/progress.md` (or the task's comment when there is
  no design directory): stage, pass number, reason, start and end time (`date -u +%FT%TZ`), the model that ran. Do not
  estimate tokens or cost; leave out what the agent does not report.

Stage names: `main`, `architect`, `implementer`, `reviewer`, `code-review`, `ci-checks`, `tester`, `tester-strong`.
A new pass starts when: the tester found a bug and the implementer fixes it (implementer pass 2, then reviewer, CI checks
and tester run again, each as its next pass); the reviewer hands a finding to the architect or implementer; red checks or
a merge conflict send the branch back to stage 2; a sub-agent is continued with new input (for example the architect's
answers). A reviewer or tester fixing a finding during a pass keeps the same pass number. The reason of the first pass
is "first pass".

## 3. Finish

1. Check that the feature docs are updated or that no update is needed. Check that stage 4, acceptance and
   any required independent risk review have a PASS covering the final code. Carry forward earlier evidence only
   under the hand-off rules. Report commits do not change the code reviewed. Light
   level: the local pre-push checks and the code-review pass take their place, and the checks are green on the current
   head (rerun them if the review changed code). Make sure the branch is pushed and open the PR from the task branch; its
   title starts with the task key (`<KEY>: <what changed>`). Follow the config's attribution rule in commits and the PR.
2. If the agent host can watch the PR and fix what breaks (CI failures, merge conflicts, review comments), turn that on
   right after the PR opens, without asking; never turn on auto-merge. Claude Code: see the adapter's README, "Auto-fix
   on the PR".
3. Add the PR link to the task and move it to In Review.
4. Report to the user, briefly: what was done, the feature docs (updated, or no change needed and why), review findings
   (fixed and skipped), what the checks and the tester covered and what they did not, what was not verified.
5. **The last thing in the report is the statistics table** (the adapter's report, or the ledger rows): per stage the
   passes, wall time, and whatever the agent reports (requests, tokens, tool calls, model); one line per repeated pass
   with its reason. A stage that did not run is not listed.
