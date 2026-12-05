#!/usr/bin/env python3
"""Report measured Codex usage from local, explicitly selected session logs."""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID


FIELDS = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens")


def timestamp(value):
    time = datetime.fromisoformat(value)
    if time.tzinfo is None:
        raise ValueError(f"timestamp requires a UTC offset: {value}")
    return time.astimezone(timezone.utc)


def resolve_trace(home, value):
    path = Path(value).expanduser()
    if path.is_file():
        return path.resolve()
    try:
        session_id = str(UUID(value))
    except ValueError:
        raise ValueError(f"trace not found: {value}") from None

    candidates = list((home / "sessions").glob(f"*/*/*/rollout-*-{session_id}.jsonl"))
    candidates += list((home / "archived_sessions").glob(f"rollout-*-{session_id}.jsonl"))
    if len(candidates) != 1:
        raise ValueError(f"found {len(candidates)} traces for {session_id}; pass an explicit path")
    return candidates[0].resolve()


def usage_for(path, since, until):
    before = {field: 0 for field in FIELDS}
    last = None
    session_id = None
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                if not line.endswith("\n"):
                    break  # A still-running Codex session can be writing the last line.
                raise
            if event.get("type") == "session_meta":
                session_id = (event.get("payload") or {}).get("id")
            if event.get("type") != "event_msg":
                continue
            payload = event.get("payload", {})
            if payload.get("type") != "token_count":
                continue
            info = payload.get("info") or {}
            usage = info.get("total_token_usage") or {}
            if "input_tokens" not in usage or "output_tokens" not in usage:
                continue
            when = timestamp(event["timestamp"])
            if since is not None and when <= since:
                before = usage
            elif until is None or when <= until:
                last = usage

    if last is None:
        raise ValueError(f"no measured token usage in the requested range: {path.name}")

    for sample in (before, last):
        if (sample.get("total_tokens") or 0) > 0 and not any(sample.get(field) for field in FIELDS):
            raise ValueError(f"token breakdown unavailable in {path.name}")

    result = {}
    for field in FIELDS:
        a, b = before.get(field), last.get(field)
        result[field] = b - a if isinstance(a, int) and isinstance(b, int) else None
        if result[field] is not None and result[field] < 0:
            raise ValueError(f"token counter reset in {path.name}; narrow the time window")
    return result, session_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stages", nargs="+", metavar="STAGE=SESSION_OR_PATH")
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")))
    parser.add_argument("--since", help="Exclusive beginning of the measurement, ISO timestamp with UTC offset")
    parser.add_argument("--until", help="Inclusive end of the measurement, ISO timestamp with UTC offset")
    parser.add_argument("--json", action="store_true", help="Return measured counters as JSON")
    args = parser.parse_args()
    try:
        since = timestamp(args.since) if args.since else None
        until = timestamp(args.until) if args.until else None
        if since and until and since >= until:
            raise ValueError("--since must be earlier than --until")

        stages, seen, session_ids = {}, set(), set()
        for spec in args.stages:
            name, _, identifier = spec.partition("=")
            if not name or not identifier or name in stages:
                raise ValueError(f"expected a unique STAGE=SESSION_OR_PATH: {spec}")
            trace = resolve_trace(args.codex_home, identifier)
            if trace in seen:
                raise ValueError(f"trace already counted: {trace.name}")
            seen.add(trace)
            measured, session_id = usage_for(trace, since, until)
            if session_id and session_id in session_ids:
                raise ValueError(f"session already counted: {session_id}")
            if session_id:
                session_ids.add(session_id)
            stages[name] = measured
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, f"{error}\n")

    total = {}
    for field in FIELDS:
        values = [usage[field] for usage in stages.values()]
        total[field] = sum(values) if all(value is not None for value in values) else None
    if args.json:
        print(json.dumps({"stages": stages, "total": total}, ensure_ascii=False))
        return
    print("| Stage | Input incl. cached | Cache read | Cache write | Output |")
    print("|---|---:|---:|---:|---:|")
    for name, usage in [*stages.items(), ("Total", total)]:
        cells = ["—" if v is None else str(v) for v in usage.values()]
        label = name.replace("|", r"\|").replace("\n", " ")
        print(f"| {label} | {' | '.join(cells)} |")


if __name__ == "__main__":
    main()
