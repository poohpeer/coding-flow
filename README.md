# coding-flow

A development flow for AI coding agents, packaged as [Agent Skills](https://agentskills.io): every implementation goes
through the same steps, at the depth the task needs.

- **A tracked task first**, assigned to whoever asked for the work.
- **Three levels**, picked from the task and confirmed by you:
  - **light**: a small, safe change done in the main session with targeted tests, the local checks, one code review.
  - **standard**: implementer, then code review, local CI checks, tester.
  - **full**: architect first (a design with Given/When/Then acceptance criteria), a mockup first for UI, then the
    standard chain, and a second tester on a stronger model for risky work (permissions, migrations, money, deletes).
- **One task branch, pushed after every stage**; the PR opens only after the checks and the tester pass.
- **A knowledge base** (`docs/INDEX.md` plus one doc per feature with `last_verified_commit`) so agents read docs before
  code, and keep them current on the same branch.
- **Statistics** per stage at the end of every run.

It is agent-agnostic: plain Markdown skills plus small optional adapters. Where an agent lacks something (sub-agents, a
question card, model choice), the skill says what to do instead.

## What is inside

| Path | What |
|---|---|
| `skills/coding-flow/` | The flow: `SKILL.md`, the stage briefs in `roles/`, project templates in `templates/`, agent adapters in `adapters/`. |
| `skills/architect/`, `skills/implementer/`, `skills/tester/` | Spec-driven design, implementation and verification, used by the stages. |
| `skills/brainstorming/` and nine more | Engines the stages call (from [superpowers](https://github.com/obra/superpowers), MIT, see `THIRD-PARTY-NOTICES.md`). |
| `install.sh` | Copies the skills into a project for a given agent. |

## Install

```bash
git clone https://github.com/poohpeer/coding-flow
```

Then, for your agent:

```bash
coding-flow/install.sh /path/to/project claude
```

```bash
coding-flow/install.sh /path/to/project codex
```

```bash
coding-flow/install.sh /path/to/project dir:.your-agent/skills
```

- **Claude Code**: skills go to `.claude/skills/`; the sub-agent definitions and the reminder hook are copied too.
  Register the hook as [the adapter README](skills/coding-flow/adapters/claude-code/README.md) shows.
- **Codex**: skills go to `.agents/skills/` and named roles to `.codex/agents/`. See the
  [Codex adapter](skills/coding-flow/adapters/codex/README.md) for the approved model routing and local statistics.
- **Any other agent** that reads Agent Skills: pass its skills directory with `dir:`. An agent without skill support can
  still follow the flow: point its instructions file at `skills/coding-flow/SKILL.md`.

To install for yourself instead of one project, copy `skills/*` into your agent's user-level skills directory (for Claude
Code, `~/.claude/skills/`).

## Start a project

1. Install as above.
2. Ask your agent: **"set up coding-flow"**. It asks a few questions (language, tracker, design tool, models, main branch)
   and creates:
   - `docs/flow-config.md`: the project's settings of the flow;
   - the rules block in your instructions file (`AGENTS.md`, `CLAUDE.md`, ...);
   - `docs/INDEX.md` and `docs/testing.md` (the local pre-push checks of stage 4, filled from your build and CI files).
3. Ask for any change: **"add password reset"**. The agent picks a level, asks you to confirm it, and runs the flow.

A tracker is optional (`none` keeps tasks in `docs/tasks/BACKLOG.md`), and so is a design tool (`none` describes screens in
the design file). Jira, Linear, GitHub Issues, Penpot or Figma work through whatever connection your agent has to them.

## Settings

All in the project's `docs/flow-config.md` ([template](skills/coding-flow/templates/flow-config.md)): reply language,
main branch, tracker and key pattern, design tool, the **strong** and **standard** model tiers, branch and PR naming,
whether CI tests pull requests, and the attribution rule for commits and PRs.

## License

MIT, see `LICENSE`. The bundled superpowers skills keep their own MIT notice in `THIRD-PARTY-NOTICES.md`.
