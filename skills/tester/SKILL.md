---
name: tester
description: "Verify that an implemented docs/tasks/<NNNN-slug> unit actually satisfies architect's Given/When/Then acceptance criteria — by running, testing, or (as a last resort) reading the real code on the branch, never by trusting progress.md or a PR description — and also hunts for QA issues (edge cases, regressions, surprising behavior) the design didn't anticipate. Writes a persisted, requirement-by-requirement verdict to docs/tasks/<NNNN-slug>/test-report.md. Runs automatically inside implementer's verification step before a unit is marked complete or its PR opened — a FAIL blocks completion exactly like an unresolved code-review finding. Also invoke it standalone whenever the user wants to verify, test, QA, audit, or double-check an implementation against its spec — phrases like 'test docs/tasks/0002 against main', 'did the implementation of 0001 actually satisfy its acceptance criteria', 'verify this branch against its design', 'QA this before I merge', 'did tester run on this yet', or 'is 0003 actually done'."
---

# Tester

Verify that an implemented unit (task/story/epic from `docs/tasks/<NNNN-slug>/`) actually satisfies its design — both the architect's stated Given/When/Then acceptance criteria and general product-level QA (edge cases, regressions, error handling) the design may not have anticipated. Writes a persisted verdict to `docs/tasks/<NNNN-slug>/test-report.md`.

**Announce at start:** "I'm using the tester skill to verify <unit> against its design."

## Why this exists

Architect states requirements as Given/When/Then. Implementer's own verification (task-level spec/quality review, plus code review for medium/large work) checks the diff against the task briefs and general code quality — but nothing in that loop re-derives each numbered requirement from the design and actually exercises it against the running product, and nothing leaves a durable, requirement-by-requirement verdict behind for later. This skill closes that gap: it re-reads the requirements block fresh — not implementer's summary of it, not the PR description — tries to actually exercise each criterion, and reports PASS/FAIL/PARTIAL per requirement plus any QA issues found along the way.

## When this runs

- **Automatically, inside `implementer`'s step 6 ("Verify deliveries")** — invoked after the existing task review (and, for medium/large work, after code review), before a unit is marked complete or its PR opened. A tester FAIL blocks completion exactly like an unresolved Critical/Important code-review finding: fix, then re-run tester, don't just note it and move on.
- **Standalone, on demand** — the user can invoke this directly against any already-implemented unit ("test docs/tasks/0002/TASK.md against the current branch", "did 0001 actually satisfy its acceptance criteria") without going through implementer at all — useful for auditing work that predates this skill, re-checking after a manual fix, or spot-checking something someone else implemented.

## Process

Create a todo per step.

**Model selection:** run this skill on the **standard** tier for acceptance and on the **strong** tier for an independent coding-flow risk review. The checklist comes from the design and the evidence comes from running things, so this is disciplined execution rather than open-ended reasoning. Name the model explicitly when dispatching, if your agent lets you choose one.

What makes the verdict trustworthy is method, not model size: prefer running the real thing over reading code, name the specific test that covers each criterion instead of accepting "the suite passed", and say plainly when you could only inspect. Follow the process in step 3 strictly and the verdict holds up; skip it and no model saves you.

### 1. Get the design file and the code to check

If not given, ask for both:
- The design file (`TASK.md`, a story file, or `EPIC.md` + its stories) — this is where the Requirements & acceptance criteria block and each task's `Satisfies:` tags live.
- What to check it against — a branch name, a PR, or "the current working tree." Default to the current branch if the user doesn't say and there's an obvious in-progress unit branch (cross-check `git branch --show-current` against the task directory's `progress.md`).

### 2. Re-derive the checklist from the design — not from progress.md

For acceptance, read the design file's Requirements & acceptance criteria block directly. Build a checklist of every `Rn` and every Given/When/Then line under it. Do not trust a prior summary (implementer's `progress.md`, a PR description) for whether a requirement is met — those describe intent, not the artifact sitting in the branch. Note every task's `Satisfies:` line too, so you can flag it if a requirement has tasks claiming to satisfy it but the code doesn't actually touch the behavior described.

### Retest after a fix

When a coding-flow brief includes a prior tester report, copy the checklist from the current design and record the
current clean commit. For each criterion compare the current tree to its original evidence commit with
`git diff <evidence-commit> HEAD`. Check the actual behavior, tests, shared dependencies, config, fixtures and environment
the criterion relies on. Include untracked or local inputs in the assessment; commit the tested code before recording
evidence. Nothing can be carried forward from a FAIL, PARTIAL, missing or ambiguous result.

Carry forward a tester's PASS only when the criterion and every relevant input are unchanged. Keep the original evidence
commit and mark it as carried forward. Rerun all other criteria. If the evidence commit is unavailable or a shared input
change leaves the affected criteria unclear, rerun the full acceptance pass. Before finalizing, check that any fixes
made during this pass have not invalidated earlier verdicts. A report at the new head covers every criterion, with its
actual tested commit on each row.

### Independent risk review

When the coding-flow brief requests a risk review, derive scenarios from the design and diff for the named risks,
including relevant dependencies and adjacent failure cases. Use the verification methods below for that scope. Return
evidence and coverage for the risk review only. The main session records it separately from the acceptance checklist.

### 3. Exercise the checklist

For each acceptance criterion or scenario in the independent risk review, verify it against the real code in order of strength — prefer the strongest method the environment allows:

1. **Run it for real** where practical — start the app/service, issue the command, call the endpoint, send the bot message — and observe the actual outcome. This is the strongest evidence; prefer it whenever the criterion describes something runnable.
2. **Run the automated tests that cover it**, when running it for real isn't practical here (e.g. needs credentials or infrastructure this environment doesn't have). Identify *which* test(s) exercise this specific criterion — don't accept "the suite passed" as evidence for a criterion unless you've confirmed a test actually asserts that criterion's stated outcome, not just that the code ran without crashing.
3. **Read the code path**, only as a last resort when neither running it nor a test covers the criterion — and say so explicitly in the report ("verified by code inspection only — no test or manual run covers this"). Inspection-only verdicts are weaker evidence; flag them for the user's attention rather than reporting them with the same confidence as a real run.

Record, per criterion: verdict (PASS / FAIL / PARTIAL), how it was verified (ran it / test name / inspection), and concrete evidence (command + output, test name + assertion, or `file:line`).

### 4. Look beyond the stated criteria

The acceptance criteria are the floor, not the ceiling — architect wrote them before the code existed and can't anticipate everything the implementation actually does. While exercising the happy paths, watch for:
- Unhappy paths the criteria didn't think to state (empty input, a second concurrent call, a network failure mid-operation, a restart mid-write).
- Places the implementation technically satisfies the letter of a criterion but not its intent (e.g. "user receives an error message" satisfied by a raw stack trace).
- Regressions in adjacent behavior the design didn't touch but the diff could plausibly have affected.
- **Defects in the design itself** — a criterion that can't be verified as written, two criteria that contradict each other, an acceptance criterion no task claims to satisfy, or a requirement whose stated outcome doesn't match what the product should plausibly do. You are reading the requirements more carefully than anyone has since they were written; say so when they're wrong. Report these separately from implementation findings — the fix belongs in `docs/tasks/`, not in the code.

Report these as QA findings, separate from the requirement checklist — each with a concrete failure scenario (input/state → wrong output or crash), not a vague "could be improved."

### 5. Write the report

For a risk review, return the checked SHA, scenarios, coverage, verdict and evidence without editing the acceptance
report. The main session records the results under `## Independent risk review`.

For acceptance, write `docs/tasks/<NNNN-slug>/test-report.md`. Keep any existing risk-review evidence for the main session
to revalidate against the final tree.

```markdown
# Test report: [unit name]

**Design:** `docs/tasks/<NNNN-slug>/TASK.md` (or story/epic path)
**Checked against:** [branch/commit/PR]
**Date:** [date]
**Verdict:** PASS | FAIL ([n] requirement(s) failing)

## Requirement checklist

**R1 — [short name]:** PASS
- Evidence commit: `<sha>` · [ran this pass / carried forward]
- Given ..., when ..., then ... — verified by running `...`, output: `...`

**R2 — [short name]:** FAIL
- Evidence commit: `<sha>`
- Given ..., when ..., then ... — expected ..., actual: [what really happened]

## QA findings beyond the stated criteria
- [severity] [summary] — [failure scenario: input/state → wrong output] ([file:line] or a command that reproduces it)

## Verification methods used
[Brief note on what was run for real vs. tested vs. inspected only, so the reader knows how much confidence to place in this report.]
```

Commit the acceptance report on the branch being verified (or as a standalone commit if invoked standalone against an already-merged unit).

### 6. Report the verdict

If invoked from within `implementer`: return a clear PASS/FAIL signal so the caller can gate completion on it.

If invoked standalone: tell the user the verdict directly in the chat response, point them at `test-report.md`, and summarize the failing requirements/QA findings inline too — don't make them open the file to learn there's a problem.

## Context hygiene: a context compaction (`/compact` or your agent's equivalent)

For acceptance, write checklist results incrementally. Keep independent risk-review notes separate until returning
them. Exercising criteria produces bulky output — test runs, server logs, HTTP responses, code you had to read to trace a path. On a unit with many requirements this accumulates, and running out of context mid-verification means re-running work you already did.

**Keep context small by default:**
- Capture complete stdout and stderr from verbose checks in a local log and preserve the command's exit status.
  Print a status summary and relevant error lines. Read the full log only when the summary cannot explain a result.
- In the report, give each criterion its tested SHA, verdict, verification method, one evidence line and artifact paths
  when relevant. For a command failure, include the command and exit code. In the handoff, return totals, blockers and the report path. Include only the artifact paths needed
  to reproduce or review a finding. Keep raw logs and temporary screenshots outside committed reports.
- Capture screenshots that demonstrate a visual criterion or discrepancy. Batch browser actions per scenario and
  inspect the images needed for visual proof.
- Read the code paths a criterion actually touches, not entire files by reflex.
- Delegate bulk exploration to a subagent (standard tier, named explicitly) when you need a conclusion rather than the contents.

**Write the report incrementally.** Don't hold every requirement's verdict in context until the end — append to `test-report.md` as each requirement is decided. A half-finished report on disk beats a complete one that was lost.

**Checkpoint at scenario boundaries** on long runs. Once the current group has evidence in the report, suggest one
optional user-triggered compaction if substantial verification remains. Continue unless the user asks to pause.

**After a compaction, resume from `test-report.md` and the design file** — re-read which requirements already have verdicts and continue from the first one that doesn't. Do not re-verify what's already recorded, and do not carry forward a verdict you can no longer point to evidence for: if the evidence is gone from context and absent from the report, re-check it.

## Red flags

**Never:**
- Mark a criterion PASS using a summary, or carry forward an earlier PASS without checking its evidence and inputs.
- Accept "tests pass" as satisfying a criterion without identifying which test covers it and confirming that test actually asserts the criterion's stated outcome.
- Skip a criterion that's inconvenient to run for real without at least falling back to step 3's weaker methods and saying so in the report.
- Silently pass a unit with any FAIL requirement when invoked from `implementer` — that blocks completion.

**Always:**
- Re-derive the checklist from the design file itself, not from anyone's summary of it.
- Prefer running the real thing over reading code; say explicitly when you couldn't and had to fall back to a weaker method.
- Separate the requirement checklist (from architect) from QA findings you noticed beyond it.
- For acceptance, write or update `test-report.md` even on a clean PASS — it's the evidence trail, not just a failure log.
- Record verdicts as they're decided and suggest compaction at a useful scenario boundary.
