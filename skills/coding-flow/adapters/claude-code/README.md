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

Register the hook in `.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/flow-reminder.sh" } ] }
    ]
  }
}
```

The agents use `opus` for the strong tier and `sonnet` for the standard tier. Change `model` and `effort` in their front
matter to match `docs/flow-config.md`.

## Statistics

`flow-stats.py` reads Claude Code's transcripts (`~/.claude/projects/...`) and keeps a ledger per task in
`~/.claude/flow-stats/<key>.jsonl`, outside the repository. `S=.claude/skills/coding-flow/adapters/claude-code/flow-stats.py`:

- a sub-agent stage, with the `agentId` its result prints:
  `python3 $S record --key PROJ-1 --stage implementer --pass 2 --reason "tester: bug X" --agent <agentId>`
- a forked skill that prints no `agentId` (the light-level code review): `--since <ISO time taken just before the call>`
- the main session's own work: `--stage main --main --since <start> --until <end>` (`date -u +%FT%TZ`)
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
