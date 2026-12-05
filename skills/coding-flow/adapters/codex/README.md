# Codex adapter

Use `install.sh <project-dir> codex` to install the shared skills under `.agents/skills/` and the named roles under
`.codex/agents/`. Use `$coding-flow` from that project in Codex. The installer preserves existing role files and
project settings. Open a trusted project session to read the repository's `.codex` configuration. Start a fresh
project session after changing model defaults.

Recommended project defaults in `.codex/config.toml`:

```toml
model = "gpt-6.2-sol"
model_reasoning_effort = "low"
```

For inline light work, start Codex with `codex -c 'model_reasoning_effort="medium"'` or select medium in the model
picker where supported. The named role files set their own model and effort. Edit those files when the project's
configured tiers differ, using models available in the workspace.

| Stage | Codex role | Model and effort |
|---|---|---|
| Standard architect | `flow_architect` | GPT-6.2 Sol, high |
| Full architect | `flow_full_architect` | GPT-6.2 Astra, high |
| Implementer | `flow_implementer` | GPT-6.2 Sol, medium |
| Reviewer | `flow_reviewer` | GPT-6.2 Sol, high |
| Routine CI and e2e | Repository script | Shell |
| Special CI | `flow_ci` | GPT-6.2 Sol, medium |
| Acceptance | `flow_tester` | GPT-6.2 Sol, medium |
| Independent risk review | `flow_risk_tester` | GPT-6.2 Astra, medium |

## Handoffs

Use the named role if supported. Spawn with a clean transcript (`fork_turns: "none"` when offered) and send the
task key, checkout, head SHA, design or criterion paths, and only the relevant evidence. If the surface supports
model overrides instead, use the approved settings above. If delegation is unavailable, run applicable stages inline
and record that limitation. Use inherited project permissions. Keep Jira and PR operations in the main session.

For a configured project runner, the main session uses it directly and reads the completion status and short
summary. Keep the complete logs on disk. Delegate only checks which need the CI role. Start acceptance after CI
passes. Checkpoint in session scratch outside the tested checkout before user-triggered `/compact`; use the shared
skill's evidence and resume rules. For an earlier Codex threshold experiment compare matched tasks using
`codex -c model_auto_compact_token_limit=150000` with the normal launch. Report cache writes when logged. Claude Code's
TTL controls and agent fields belong to the Claude adapter.

## Statistics

When local session transcripts exist, pass each flow thread ID or an explicit JSONL path to the script installed
with the skill. Use `--since` to exclude turns before this task and `--until` when the same thread continued later:

```bash
python3 .agents/skills/coding-flow/adapters/codex/flow-stats.py \
  --since 2026-01-01T12:00:00Z main=<session-id> reviewer=<agent-session-id>
```

Input includes cached input. Cache write appears only when the transcript supplies it. The script reads counters,
does not print prompts, and refuses to sum the same trace twice. If a surface does not expose local counters or child
session IDs, use the evidence ledger and state the missing token breakdown. Count direct CI wall time separately.
