---
name: architect
description: "Discuss a problem or feature and turn it into a complete, execution-ready design under the project's docs/tasks/ directory. Use whenever the user wants to plan, design, scope, or spec a piece of development work before writing code — phrases like 'design this', 'plan this feature', 'architect this', 'spec out', 'break this into tasks', 'turn this into an epic', or when they describe something to build and want a worker-ready blueprint rather than immediate implementation. Produces a counter-prefixed task or epic/story/task tree with user-story requirements and Given/When/Then acceptance criteria (the definition of done), dependencies, and parallelization marked — written on a dedicated design branch and opened as a PR, ready for the implementer skill (or standard-tier subagents) to execute with no open questions."
---

# Architect

Turn an idea into an execution-ready design, persisted under the current project's `docs/tasks/`.

This skill is a **wrapper** around two superpowers skills. It does not reinvent the dialogue or the plan format — it invokes them and **redirects their output** into a counter-prefixed task/epic structure, and adds the dependency + parallelization metadata the `implementer` skill needs.

- `brainstorming` — collaborative dialogue that produces an approved design/spec.
- `writing-plans` — turns the spec into bite-sized, TDD-shaped, no-placeholder tasks.

Your job here is the operational layer on top: where docs live, how they are named, the epic/story/task hierarchy, and the cross-task dependency/parallel annotations.

**Announce at start:** "I'm using the architect skill to design this and write it to docs/tasks/."

## Why this exists

A plan is only useful if a fresh subagent — with zero session context — can pick up one task and implement it without asking questions. The superpowers engines already enforce that for a single linear plan. This skill extends it to **multi-story epics** and makes the **execution order explicit**, so the implementer can run independent work in parallel and dependent work in sequence without re-deriving the graph.

## Process

Create a todo per step and work them in order.

**Model selection:** run this skill on the **strong** model tier (the most capable model your agent offers; see the project's flow config). This is the role where a mistake costs the most — a wrong interface, a missing requirement, or a buggy snippet in a task body gets copied faithfully into every task that consumes it, and into every later design that follows the same pattern. Downstream workers execute the design; they are not a safety net for it. Name the model explicitly when dispatching, if your agent lets you choose one.

The bar this sets is the point: a design is finished when a **standard**-tier subagent could execute any task in it without asking a question. If a task only makes sense to a stronger model, the task is under-specified — fix the design rather than assuming a better executor.

### 1. Start from a clean design branch

The design is a reviewable artifact, not a commit on `main`. Before writing anything, isolate it:

```bash
git rev-parse --abbrev-ref HEAD          # confirm you're on main (or the project default)
git status --porcelain                   # must be empty — stop if the tree is dirty
git pull --ff-only                       # update to latest
```

- If the working tree is **dirty**, stop and tell the user — do not design on top of uncommitted work.
- If you're **not on `main`** (or the project's default/`staging`), switch to it first, then pull. Don't branch a design off another feature branch.

Stay on the updated default branch for now. As soon as step 2 fixes the `NNNN` prefix and slug, create the design branch and do all remaining work on it:

```bash
git switch -c design/NNNN-slug
```

All design files land on this branch, and the skill ends by opening a PR (see Handoff). Never commit the design directly to `main`.

### 2. Determine the task directory and counter prefix

Look at `docs/tasks/` in the current project. Find the highest existing `NNNN-` prefix and use the next integer, zero-padded to 4 digits (`0001`, `0002`, …). If `docs/tasks/` does not exist, start at `0001`.

```bash
ls -d docs/tasks/[0-9][0-9][0-9][0-9]-* 2>/dev/null | sed 's#.*/##' | sort | tail -1
```

The slug comes from the topic, kebab-cased: `0007-billing-webhooks`.

### 3. Brainstorm the design

Invoke `brainstorming` to run the design dialogue and get user approval.

**Override its output location.** Brainstorming defaults to `docs/superpowers/specs/…`. Instead, write the approved spec into the task directory you chose in step 2 (see structure below). Tell brainstorming this is the location preference so it does not write to its default.

During the dialogue, also surface the **scope decision** early (step 4) — it changes how the spec is organized.

**Capture requirements as user stories with acceptance criteria.** Before moving to the plan, distill the approved design into a short list of requirements, each phrased from the operator/user's perspective with verifiable outcomes (see "Requirements & acceptance criteria" below). These become the definition of done — the plan that follows must satisfy them, and they are what the reviewer checks the build against. Don't skip this: a plan with exact code but no stated acceptance criteria leaves "is it actually done?" unanswerable.

### 4. Decide scope: single task vs. epic

Use the brainstorming exploration to classify the work:

- **Single task / small feature** → one task directory with a single `TASK.md`. Choose this when the work is one coherent deliverable a single subagent (or a short sequence) can complete.
- **Epic** → multiple stories, each with its own tasks. Choose this when the work has several independent or loosely coupled subsystems, would span multiple PRs, or is too large for one reviewer to gate in one sitting.

When in doubt, prefer the epic structure only if you can name 2+ genuinely separable stories. Don't manufacture hierarchy for work that's really one task.

### 5. Write the plan into the structure

Invoke `writing-plans` to generate the task content (file maps, interfaces, TDD steps, no placeholders). Redirect its output into the documents below instead of `docs/superpowers/plans/…`.

Then add the architect-specific layer: the **requirements/acceptance-criteria block**, the **dependency graph**, and **parallel groups** (see the corresponding sections below). This is the value writing-plans does not provide on its own. Tie every task back to a requirement (`Satisfies: R1`) so coverage is checkable.

## Requirements & acceptance criteria (the definition of done)

A plan made only of file paths and code answers "what do I type?" but not "is it actually done?". The requirements block answers the second question. It states what the system must do from the user's point of view, in language a non-implementer can verify against the running product.

Write each requirement as a **user story** plus **Given/When/Then acceptance criteria**:

```markdown
**R1 — Bulk delete from the queue**
> As an operator, I want to select multiple jobs in the queue and delete them in one action, so that I can clear out finished work without deleting one row at a time.

Acceptance criteria:
- **Given** a queue with finished and running jobs, **when** I select several finished jobs and confirm Delete, **then** those rows disappear from the queue **and** their DB records and all related artifacts (stage runs, checkpoints, files) are removed.
- **Given** my selection includes a running job, **when** I confirm Delete, **then** the running job is skipped and reported as skipped, and the others are still deleted.
```

Rules that make these worth writing:
- **User-observable, not implementation.** "rows disappear and DB records are gone" — not "calls `batch_delete`". The criterion must be checkable by exercising the product, not by reading the diff.
- **Cover the unhappy paths.** One story usually needs several criteria: the success case, the skip/partial case, the empty/invalid case, the permission/error case. These are where bugs hide.
- **Every requirement traces to tasks, every task traces to a requirement.** Tasks carry a `Satisfies: R1, R2` line; the self-review checks both directions. A requirement with no task is unbuilt scope; a task with no requirement is unexplained work.

Put the requirements block near the top of `TASK.md` (single task) or `EPIC.md` (epic) so it binds everything below it. Stories reference the epic's requirements rather than restating them.

## Document structure

### Single task

```
docs/tasks/0001-<slug>/
  TASK.md
  progress.md      # empty ledger, the implementer fills it in
```

### Epic

```
docs/tasks/0002-<epic-slug>/
  EPIC.md          # overview, story index, dependency graph, parallel groups, PR strategy
  stories/
    S1-<slug>.md   # design + ordered tasks for this story
    S2-<slug>.md
  progress.md      # epic-level ledger
```

Create `progress.md` as an empty ledger with the header only — the implementer owns its contents.

## TASK.md template

```markdown
# [Task name]

> **For workers:** implemented via the `implementer` skill (subagent-driven-development under the hood). Steps use checkbox (`- [ ]`) syntax.

**Goal:** [one sentence]
**Architecture:** [2-3 sentences]
**Tech stack:** [key tech]

## Requirements & acceptance criteria
[One or more user stories with Given/When/Then criteria — see "Requirements & acceptance criteria" above. This is the definition of done.]

**R1 — [short name]**
> As a [role], I want [capability], so that [value].

Acceptance criteria:
- **Given** [precondition], **when** [action], **then** [observable outcome].

## Global constraints
[Project-wide requirements — version floors, naming/copy rules, platform requirements — one line each, exact values verbatim. Every task implicitly includes these.]

---

### Task 1: [component]
**Satisfies:** [requirement IDs this task contributes to, e.g. R1, R2]
**Files:**
- Create: `exact/path.ext`
- Modify: `exact/path.ext:LINES`
- Test: `tests/exact/path`

**Interfaces:**
- Consumes: [exact signatures used from earlier tasks]
- Produces: [exact function/type names later tasks rely on]

- [ ] **Step 1: Write the failing test** — (actual test code)
- [ ] **Step 2: Run it, confirm it fails** — (exact command + expected output)
- [ ] **Step 3: Minimal implementation** — (actual code)
- [ ] **Step 4: Run tests, confirm pass** — (exact command + expected output)
- [ ] **Step 5: Commit** — (exact git commands)
```

Follow `writing-plans` rules exactly for task bodies: exact paths, complete code in every step, exact commands with expected output, no placeholders (no "TBD", "add error handling", "similar to Task N").

## Story file template (`stories/SN-<slug>.md`)

Same as TASK.md, plus a story header. The story does **not** repeat the epic's global constraints — it references them.

```markdown
# Story S1: [story name]

**Part of:** [epic name] (`../EPIC.md`)
**Goal:** [one sentence]
**Satisfies:** [epic requirement IDs this story delivers, e.g. R1, R3]
**Depends on:** [story IDs that must complete first, or "none"]
**Parallel-safe with:** [story IDs whose tasks touch disjoint files and may run concurrently, or "none"]
**Requirements & global constraints:** see `../EPIC.md`

---

### Task 1: ...
(same task structure as TASK.md, including the per-task `Satisfies:` line)
```

## EPIC.md template

```markdown
# Epic: [name]

**Goal:** [one sentence]
**Architecture:** [2-4 sentences on the overall approach]
**Tech stack:** [key tech]

## Requirements & acceptance criteria
[The epic's definition of done — user stories with Given/When/Then criteria. Every story's `Satisfies:` references these IDs; the story index's coverage must account for all of them.]

**R1 — [short name]**
> As a [role], I want [capability], so that [value].

Acceptance criteria:
- **Given** [precondition], **when** [action], **then** [observable outcome].

**R2 — [short name]**
> As a [role], I want [capability], so that [value].

Acceptance criteria:
- **Given** [precondition], **when** [action], **then** [observable outcome].

## Global constraints
[Project-wide requirements, exact values verbatim. Bind every story and task.]

## Story index
| ID | Title | File | Satisfies | Depends on | Parallel group |
|----|-------|------|-----------|-----------|----------------|
| S1 | Schema | stories/S1-schema.md | R1 | — | A |
| S2 | API | stories/S2-api.md | R1, R2 | S1 | — |
| S3 | Worker | stories/S3-worker.md | R3 | S1 | B |
| S4 | Docs | stories/S4-docs.md | R4 | — | A |

Every requirement (R1…Rn) must appear in at least one story's `Satisfies` cell — that's the coverage check.

## Dependency graph
```
S1 ──▶ S2
S1 ──▶ S3
S4 (independent)
```

## Parallel groups
- **Group A (no deps, disjoint files):** S1, S4 — may run concurrently.
- **After S1:** S2 and S3 are independent of each other (disjoint files) — may run concurrently.
- Everything not listed in a group runs sequentially in dependency order.

## Execution notes
[A full epic is implemented on a single feature branch with a commit per story; a single story/task is implemented on its own branch. The implementer runs units sequentially in dependency order and leaves the branch for the user to review and merge — it does not merge, push, or open PRs.]
```

## Dependency & parallelization (the architect's core addition)

For every story and task, make the execution graph explicit and verifiable:

- **Depends on** — what must be complete before this can start. Derive it from the `Interfaces: Consumes` blocks: if task B consumes a signature task A produces, B depends on A. This drives the implementer's execution order.
- **Parallel-safe** *(informational)* — two units are parallel-safe only when they have no dependency between them **and** their file sets are disjoint. Two tasks that both modify the same file are NOT parallel-safe even if logically independent. The current implementer runs everything sequentially and ignores this annotation, but record it honestly: it documents true independence and leaves the door open for future parallel execution.

Be honest about file overlap. When unsure whether two units touch the same file, mark them sequential.

## Context hygiene: a context compaction (`/compact` or your agent's equivalent)

Designing a large epic burns context fast — brainstorming transcripts, spec drafts, and the source material you read to write them all accumulate. Long designs are where context runs out, and running out mid-design loses unwritten work. Manage it deliberately.

**Keep context small by default:**
- Write each document to disk **as soon as it's complete** — never hold a finished story file in conversation waiting to write several at once. Disk is durable; context is not.
- When reading source material (specs, existing code, reference docs), read the ranges you need, not whole files by reflex.
- Delegate bulk reading to a subagent when the material is large and you only need conclusions from it. Ask for the findings, not the contents.

**Checkpoint after each document lands.** A checkpoint is: the file is written to `docs/tasks/<NNNN-slug>/` **and** committed. At that point the work is recoverable from disk alone, so context can be safely discarded. Tell the user:

> Checkpoint: `<file>` written and committed. Run a context compaction (`/compact` or your agent's equivalent) to reclaim context before I continue.

Compaction is something the **user** triggers — you cannot invoke it yourself. Your job is to reach safe checkpoints, say so plainly, and make resuming cheap.

**After a compaction, resume from disk** — re-read the task directory and `git log` to see what already exists. Never re-derive a written document from recollection, and never rewrite a file that's already committed.

## Self-review before handing off

After writing everything, re-read with fresh eyes:

1. **No open questions** — could a subagent with zero context implement each task without asking anything? Every type, path, and command present?
2. **Requirement coverage (both directions)** — every requirement (R1…Rn) is named in at least one task/story `Satisfies:`; every task `Satisfies:` references a real requirement. No orphan requirements (unbuilt scope), no orphan tasks (unexplained work).
3. **Acceptance criteria are verifiable** — each criterion describes a user-observable outcome that someone could check against the running product, not an internal call. Unhappy paths (skip/partial, empty/invalid, error) are covered, not just the happy path.
4. **Type consistency** — names/signatures in `Consumes` match the `Produces` of the task they depend on.
5. **Graph integrity** — no cycles; every `Depends on` references a real story/task; every parallel-safe claim survives the disjoint-files test.
6. **Placeholder scan** — none of the writing-plans red-flag phrases.

Fix issues inline.

For a large epic, self-review is itself a checkpoint: commit what's written first, so a compaction during review costs nothing.

**Assume this document will be executed literally.** Downstream workers transcribe what you wrote — a wrong column in a snippet, a signature that disagrees with the task that produces it, or SQL that was never run all ship as written. Nothing here has been executed yet, so treat every code block as unverified: re-read it as the subagent will, with no context beyond the task. When implementer or tester later reports a defect in this design, the fix belongs in `docs/tasks/`, not only in the code that worked around it — otherwise the next unit copies the same bug.

## Handoff

The design lives on the `design/NNNN-slug` branch from step 1. Commit it there and open a PR — never leave it on `main`.

```bash
git add docs/tasks/NNNN-slug
git commit -m "docs(NNNN): <epic|task> design — <slug>"
git push -u origin design/NNNN-slug
gh pr create --base main  # or your git host's equivalent --title "design(NNNN): <slug>" --body "<one-line summary + link to docs/tasks/NNNN-slug>"
```

If `gh` is unavailable or there's no remote, push the branch (or leave it local) and tell the user to open the PR manually — but still do not commit the design to `main`.

Then tell the user:

> "Design written to `docs/tasks/<NNNN-slug>/` on branch `design/NNNN-slug` and opened as PR #<n>. It's execution-ready: [N tasks across M stories / single task], covering requirements R1…Rn. To build it, use the **implementer** skill. Want me to start now, or review the PR first?"

Do not start implementing here. The terminal state of architect is an execution-ready design on its own branch, committed and proposed as a PR.
