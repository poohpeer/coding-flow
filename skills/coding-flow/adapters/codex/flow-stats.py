#!/usr/bin/env python3
"""Record measured per-stage statistics from Codex rollout JSONL files."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from uuid import UUID


CODEX_HOME = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
METRICS = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens")
STAGES = ("main", "architect", "implementer", "reviewer", "code-review", "ci-checks", "ci-tests",
          "tester", "tester-strong", "tester-opus")


def timestamp(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("Timestamps need a UTC offset or a Z suffix.")
    return instant.astimezone(timezone.utc)


def rollouts():
    return (CODEX_HOME / "sessions").rglob("rollout-*.jsonl")


def thread_id(value):
    if not value:
        raise ValueError("Set --thread or use a session that exports CODEX_THREAD_ID.")
    return str(UUID(value))


def transcript(thread):
    paths = list((CODEX_HOME / "sessions").rglob(f"rollout-*-{thread}.jsonl"))
    if len(paths) != 1:
        raise ValueError(f"Expected one Codex rollout for {thread}, found {len(paths)}.")
    return paths[0]


def show_agents(args):
    parent = thread_id(args.thread)
    for path in sorted(rollouts()):
        if path.stat().st_mtime < args.since.timestamp():
            continue
        with path.open(encoding="utf-8") as stream:
            first_line = stream.readline()
        if not first_line:
            continue
        try:
            event = json.loads(first_line)
        except json.JSONDecodeError:
            continue
        if event.get("type") != "session_meta":
            continue
        meta = event["payload"]
        source = meta.get("source")
        if not isinstance(source, dict):
            continue
        spawn = source.get("subagent", {}).get("thread_spawn", {})
        if spawn.get("parent_thread_id") == parent and timestamp(meta["timestamp"]) >= args.since:
            print(f"{meta['id']}\t{spawn['agent_path']}\t{meta['timestamp']}")


def summarize(path, since, until):
    counters = Counter()
    previous = {}
    settings = (None, None)
    models = set()
    peak_input = updates = tools = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue  # Codex can be writing the last line while the recorder reads.
        if "timestamp" not in row:
            continue
        time = timestamp(row["timestamp"])
        payload = row["payload"]
        kind = payload.get("type")
        inside = since < time <= until
        if row["type"] == "turn_context":
            settings = (payload.get("model"), payload.get("effort"))
        elif inside and row["type"] == "response_item" and kind in {
            "function_call", "custom_tool_call", "web_search_call",
        }:
            tools += 1
        elif kind == "token_count" and payload.get("info"):
            info = payload["info"]
            current = info["total_token_usage"]
            if inside and current != previous:
                updates += 1
                models.add(settings)
                peak_input = max(peak_input, info.get("last_token_usage", {}).get("input_tokens", 0))
                for key in METRICS:
                    value = current.get(key, 0)
                    baseline = previous.get(key, 0)
                    # A restarted counter reports usage since the reset.
                    counters[key] += value - baseline if value >= baseline else value
            previous = current
    return {**counters, "updates": updates, "tools": tools, "peak_input": peak_input,
            "models": sorted("/".join(filter(None, model)) for model in models if model[0])}


def ledger(args):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.key):
        raise ValueError("Invalid task key.")
    return args.ledger_dir / f"{args.key}.jsonl"


def record(args):
    thread = thread_id(args.thread)
    if args.pass_no < 1:
        raise ValueError("--pass must be a positive number.")
    if args.since >= args.until:
        raise ValueError("--until must be after --since.")
    path = ledger(args)
    rows = read_ledger(path) if path.exists() else []
    if any(row["stage"] == args.stage and row["pass"] == args.pass_no for row in rows):
        raise ValueError(f"{args.stage} pass {args.pass_no} is already recorded.")
    stats = summarize(transcript(thread), args.since, args.until)
    if not stats["updates"]:
        raise ValueError("No Codex usage was recorded in this interval.")
    row = {
        "stage": args.stage, "pass": args.pass_no, "reason": args.reason, "thread": thread,
        "start": args.since.isoformat(), "end": args.until.isoformat(), **stats,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Recorded {args.stage} pass {args.pass_no}.")


def read_ledger(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def wall_seconds(rows):
    spans = sorted((timestamp(row["start"]), timestamp(row["end"])) for row in rows)
    total = 0.0
    start, end = spans[0]
    for next_start, next_end in spans[1:]:
        if next_start > end:
            total += (end - start).total_seconds()
            start = next_start
        end = max(end, next_end)
    return round(total + (end - start).total_seconds())


def duration(seconds):
    hours, remaining = divmod(seconds, 3600)
    minutes, seconds = divmod(remaining, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes}:{seconds:02d}"


def compact(number):
    if number >= 1_000_000:
        return f"{number / 1_000_000:.2f}m"
    if number >= 1_000:
        return f"{number / 1_000:.1f}k"
    return str(number)


def report(args):
    rows = read_ledger(ledger(args))
    if not rows:
        raise ValueError("No Codex statistics have been recorded for this task.")
    print("| Stage | Passes | Wall time | Usage updates | Input | Cache read | Cache write | Output | Peak request input | Tool calls | Model / effort |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    stages = {row["stage"] for row in rows}
    for stage in [*(stage for stage in STAGES if stage in stages), None]:
        selected = [row for row in rows if row["stage"] == stage] if stage else rows
        def total(key):
            return compact(sum(row.get(key, 0) for row in selected))

        model = ", ".join(sorted({model for row in selected for model in row["models"]}))
        peak = compact(max(row["peak_input"] for row in selected))
        print(f"| {stage or '**Total**'} | {len(selected)} | {duration(wall_seconds(selected))} "
              f"| {total('updates')} | {total('input_tokens')} | {total('cached_input_tokens')} "
              f"| {total('cache_write_input_tokens')} | {total('output_tokens')} | {peak} "
              f"| {total('tools')} | {model or '—'} |")
    print("\nInput includes cache reads. Wall time counts overlapping intervals once in the total.")
    for row in rows:
        if row["pass"] > 1:
            print(f"- {row['stage']}, pass {row['pass']}: {row['reason']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger-dir", type=Path, default=CODEX_HOME / "flow-stats")
    commands = parser.add_subparsers(dest="command", required=True)
    agents = commands.add_parser("agents", help="list direct child thread IDs")
    agents.add_argument("--thread", default=os.environ.get("CODEX_THREAD_ID"))
    agents.add_argument("--since", type=timestamp, required=True)
    add = commands.add_parser("record", help="record one completed pass")
    add.add_argument("--key", required=True)
    add.add_argument("--stage", required=True, choices=STAGES)
    add.add_argument("--thread", default=os.environ.get("CODEX_THREAD_ID"))
    add.add_argument("--pass", dest="pass_no", type=int, default=1, metavar="NUMBER")
    add.add_argument("--reason", default="first pass")
    add.add_argument("--since", type=timestamp, required=True)
    add.add_argument("--until", type=timestamp, required=True)
    show = commands.add_parser("report", help="read the task's recorded passes")
    show.add_argument("--key", required=True)
    args = parser.parse_args()
    try:
        {"agents": show_agents, "record": record, "report": report}[args.command](args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Codex stats: {error}\n")


if __name__ == "__main__":
    main()
