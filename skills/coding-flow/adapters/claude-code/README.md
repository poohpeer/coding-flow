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
