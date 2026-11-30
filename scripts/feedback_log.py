#!/usr/bin/env python3
"""Append one feedback event to feedback/events.jsonl."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "feedback" / "events.jsonl"
LOCK = ROOT / "feedback" / ".lock"
ASPECTS = {
    "correctness",
    "reproducibility",
    "quality",
    "novelty",
    "speed",
    "cost",
}
EVIDENCE = {"explicit", "action", "inference"}


def ascii_text(value: str) -> str:
    return str(value).encode("ascii", "backslashreplace").decode("ascii")


def acquire_lock(timeout: float = 5.0) -> None:
    deadline = time.time() + timeout
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode("ascii"))
            os.close(fd)
            return
        except FileExistsError:
            if time.time() >= deadline:
                raise RuntimeError("feedback lock is busy") from None
            time.sleep(0.05)


def release_lock() -> None:
    try:
        LOCK.unlink()
    except FileNotFoundError:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, help="artifact or path")
    parser.add_argument("--aspect", required=True, choices=sorted(ASPECTS))
    parser.add_argument("--rating", required=True, type=float, help="1..5")
    parser.add_argument("--evidence", required=True, choices=sorted(EVIDENCE))
    parser.add_argument("--note", default="", help="short evaluation note")
    parser.add_argument("--workflow", default="", help="workflow or recipe id")
    parser.add_argument("--source", default="user", choices=("user", "agent"))
    parser.add_argument("--session", default=os.environ.get("OPENCODE_SESSION_ID", "unknown"))
    args = parser.parse_args()

    if not 1.0 <= args.rating <= 5.0:
        parser.error("--rating must be between 1 and 5")

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    now = now.replace("+00:00", "Z")
    event = {
        "ts": ascii_text(now),
        "session": ascii_text(args.session),
        "target": ascii_text(args.target),
        "aspect": ascii_text(args.aspect),
        "rating": args.rating,
        "evidence": ascii_text(args.evidence),
        "source": ascii_text(args.source),
        "workflow": ascii_text(args.workflow),
        "note": ascii_text(args.note),
    }

    acquire_lock()
    try:
        EVENTS.parent.mkdir(parents=True, exist_ok=True)
        with EVENTS.open("a", encoding="ascii") as handle:
            handle.write(json.dumps(event, ensure_ascii=True, sort_keys=True) + "\n")
    finally:
        release_lock()

    print("logged " + event["ts"] + " " + event["target"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
