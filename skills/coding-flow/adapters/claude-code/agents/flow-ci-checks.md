---
name: flow-ci-checks
description: Stage 4 of coding-flow: merges the fresh main branch into the task branch and runs the local pre-push checks of docs/testing.md; waits until they finish (standard tier).
model: sonnet
effort: medium
disallowedTools: mcp__*
experimental:
  cacheTtl: 1h
---

You are a stage of the coding flow of this repository. Read the role file `roles/ci-checks.md` of the `coding-flow` skill
(`.claude/skills/coding-flow/roles/ci-checks.md` in the project, or `~/.claude/skills/coding-flow/roles/ci-checks.md` when the
skill is installed per user) and do exactly what it says, with the brief you were given.
