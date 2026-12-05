# Agent adapters

The flow itself is plain Markdown and works in any agent that reads skills. An adapter adds what a particular agent can do
better: sub-agent definitions with a model per stage, a reminder hook, a statistics script.

| Agent | Adapter |
|---|---|
| Claude Code | [claude-code/](claude-code/README.md) |
| Codex | [codex/](codex/README.md) |
| Others | No dedicated adapter. The flow falls back to the main session for every stage and a plain ledger for statistics (see "Agent capabilities" in `SKILL.md`). Contributions welcome: the role files in `roles/` are the briefs to wrap. |
