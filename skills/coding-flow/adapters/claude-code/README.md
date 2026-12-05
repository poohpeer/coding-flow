# Claude Code adapter

Optional. The flow works without it (stages then run in the main session); with it, every stage runs as its own
sub-agent on the right model, a hook reminds the model of the flow, and the final report has real numbers per stage.

## Install

From the project root, with the skills already in `.claude/skills/` (see the repository README):

```bash
A=.claude/skills/coding-flow/adapters/claude-code
mkdir -p .claude/agents .claude/hooks
cp $A/agents/*.md .claude/agents/
cp $A/hooks/flow-reminder.sh .claude/hooks/
```

Merge these settings into `.claude/settings.json` to set the session model, let foreground Bash calls cover long
checks, and register the reminder hook:

```json
{
  "model": "sonnet",
  "skillListingMaxDescChars": 300,
  "env": {
    "BASH_MAX_TIMEOUT_MS": "7200000"
  },
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/flow-reminder.sh" } ] }
    ]
  }
}
```

The examples use Sonnet for the standard tier and Opus for the strong tier. Update the setting and the agent models
to match `docs/flow-config.md`. If a session is already running on another model, switch via `/model` before starting.
Pass the chosen model explicitly to the Agent tool when starting each architect or reviewer, and the second tester
on risky tasks. Set their effort from the tier and keep the remaining agents on their configured models.

When a project configures an automated CI runner, launch long runs as background Bash tasks in the main session
and use the completion event, or one blocking call where events are unavailable. Keep the full logs outside the
model context. Use the CI subagent for the documented fallback. The bundled role files omit unrelated MCP
families while keeping project design/browser integrations. Adjust the role's tools for your project's connectors
and keep non-flow plugins out of the project session when they are unnecessary.

The model-assisted CI fallback requests `experimental: {cacheTtl: 1h}` on Claude Code 2.1.248+ within included
subscription usage. Compare its recorded writes with the 5m baseline on comparable jobs.
For long sessions, checkpoint the task state and compact at stage boundaries. Try `claude --autocompact 150k` in a
separate session to measure whether earlier compaction helps.

## Statistics

`flow-stats.py` reads Claude Code's transcripts (`~/.claude/projects/...`) and keeps a ledger per task in
`~/.claude/flow-stats/<key>.jsonl`, outside the repository. `S=.claude/skills/coding-flow/adapters/claude-code/flow-stats.py`:

- a sub-agent stage, with the `agentId` its result prints:
  `python3 $S record --key PROJ-1 --stage implementer --pass 2 --reason "tester: bug X" --agent <agentId>`
- a forked skill that prints no `agentId` (the light-level code review): `--since <ISO time taken just before the call>`
- the main session: run `python3 $S start --key PROJ-1` as soon as the task key is known. Before the final report, run
  `python3 $S record --key PROJ-1 --stage main --main`. The timer survives compaction and subtracts overlapping stage
  time from the main session's elapsed time. Use `--since` or `--until` to supply explicit bounds.
- the final table: `python3 $S report --key PROJ-1` (`--lang ru` for Russian headers)

Recording the same stage and pass twice is refused. A replaced container loses its transcripts and ledger; the report
warns when passes come from more than one session.

## Auto-fix on the PR

In the Claude desktop app (Code tab), right after section 3 opens the PR:

1. `mcp__ccd_pr__get_status`; if it does not report the PR, `mcp__ccd_pr__bind_pr` with the PR url.
2. `mcp__ccd_pr__set_monitor` with the PR url, `auto_fix: true`, `address_comments: true`. The app then wakes the
   session on CI failures, merge conflicts and review comments; the session fixes, verifies, commits and pushes.
3. If it is refused because the PR's repository is not one of the session's folders (the PR was opened from a worktree
   outside them), add that worktree with `mcp__ccd_directory__request_directory` and retry.

Never turn on auto-merge. Do not poll CI yourself while Auto-fix is on. The app has no global default for Auto-fix, so
this is done for every PR. Outside the desktop app (CLI, cloud) there are no `ccd_pr` tools: skip it.
