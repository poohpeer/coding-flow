# Codex statistics

The adapter reads local Codex rollout JSONL files under `${CODEX_HOME:-$HOME/.codex}/sessions/`. The installer already copies
it with the skill. It uses Python 3 and does not send transcripts anywhere.

1. Capture `FLOW_START=$(date -u +%FT%T.%NZ)` before the flow (including tracker setup). Save it in the local task
   scratchpad, together with the main `CODEX_THREAD_ID` if set, so the bounds survive a context reset.
2. Before starting each stage capture `STAGE_START=$(date -u +%FT%T.%NZ)`. When it returns, capture `STAGE_END`.
   Use the subagent's Codex thread UUID. When the tool only returns an agent path, look it up with
   `python3 "$S" agents --since "$STAGE_START"`. Match the path and launch time. For a resumed agent, reuse its UUID
   and pass the new start and end bounds. Use the next `--pass` and a short `--reason`.
3. Record completed stages and finish with the report:

```sh
S=/path/to/coding-flow/adapters/codex/flow-stats.py
python3 "$S" record --key PROJ-123 --stage implementer --thread "$CHILD_THREAD" \
  --since "$STAGE_START" --until "$STAGE_END"
python3 "$S" record --key PROJ-123 --stage main --since "$FLOW_START" --until "$(date -u +%FT%T.%NZ)"
python3 "$S" report --key PROJ-123
```

For other stages run the same `record` command with their stage name, thread and bounds. The main record includes its
own calls and its elapsed time including coordination. CPU-only scripts or checks with no model usage go in the progress
file with measured time and status. Pass `--thread` to specify the main UUID when `CODEX_THREAD_ID` is unavailable.

The report includes usage updates, tokens, cache, peak input per model request, tool calls, model and wall time.
Input already includes reads from the cache. Large numbers use lowercase `k` and `m`. The ledger stays under
`${CODEX_HOME:-$HOME/.codex}/flow-stats/`. When a rollout or metric is unavailable, record the time and status in the
plain ledger and say which metrics are missing. A usage update is a change in Codex's cumulative counters.
