#!/usr/bin/env python3
"""Build ranked lessons from feedback/events.jsonl."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EVENTS = ROOT / "feedback" / "events.jsonl"
LESSONS_JSON = ROOT / "feedback" / "lessons.json"
LESSONS_MD = ROOT / "docs" / "lessons_learned.md"
LOCK = ROOT / "feedback" / ".lock"

ASPECT_W = {
    "correctness": 1.5,
    "reproducibility": 1.5,
    "quality": 1.2,
    "novelty": 1.0,
    "speed": 0.8,
    "cost": 0.6,
}
EVIDENCE_W = {"explicit": 1.0, "action": 0.6, "inference": 0.25}
MIN_RANK = 0.15


def ascii_text(value: Any) -> str:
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


def tokens(text: Any) -> List[str]:
    raw = ascii_text(text).lower()
    return [word for word in re.findall(r"[a-z0-9]+", raw) if len(word) > 2]


def specificity(event: Dict[str, Any]) -> float:
    target = bool(ascii_text(event.get("target", "")).strip())
    note = bool(ascii_text(event.get("note", "")).strip())
    if target and note:
        return 1.2
    if target:
        return 1.1
    return 1.0


def load_events(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    events: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="ascii", errors="backslashreplace").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def cluster_key(event: Dict[str, Any]) -> str:
    aspect = ascii_text(event.get("aspect", "unknown")).lower()
    workflow = ascii_text(event.get("workflow", "")).lower()
    target = ascii_text(event.get("target", "")).lower()
    note_tokens = sorted(set(tokens(event.get("note", ""))))[:4]
    return aspect + "|" + workflow + "|" + target + "|" + "|".join(note_tokens)


def build_lessons(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    groups: Dict[str, List[Tuple[Dict[str, Any], float, float, str]]] = defaultdict(list)
    for event in events:
        try:
            rating = float(event.get("rating", 3))
        except (TypeError, ValueError):
            rating = 3.0
        rating = max(1.0, min(5.0, rating))

        aspect = ascii_text(event.get("aspect", "quality")).lower()
        aspect_w = ASPECT_W.get(aspect, 1.0)
        evidence = ascii_text(event.get("evidence", "inference")).lower()
        evidence_w = EVIDENCE_W.get(evidence, 0.25)
        value = ((rating - 3.0) / 2.0) * aspect_w * evidence_w * specificity(event)
        groups[cluster_key(event)].append((event, value, evidence_w, evidence))

    lessons: List[Dict[str, Any]] = []
    for key, items in groups.items():
        count = len(items)
        total_value = sum(item[1] for item in items)
        evidence_sum = sum(item[2] for item in items)
        score = total_value / math.sqrt(count)
        confidence = evidence_sum / (evidence_sum + 1.0)
        rank = abs(score) * confidence * (1.0 + 0.1 * math.log2(1.0 + count))
        explicit_count = sum(1 for item in items if item[3] == "explicit")

        if rank < MIN_RANK:
            continue
        if explicit_count == 0 and count < 3:
            continue

        aspects = sorted({ascii_text(item[0].get("aspect", "")) for item in items})
        targets = sorted({ascii_text(item[0].get("target", "")) for item in items})
        workflows = sorted(
            {
                ascii_text(item[0].get("workflow", ""))
                for item in items
                if ascii_text(item[0].get("workflow", "")).strip()
            }
        )
        notes = [
            ascii_text(item[0].get("note", ""))
            for item in items
            if ascii_text(item[0].get("note", "")).strip()
        ]
        lessons.append(
            {
                "key": ascii_text(key),
                "sign": "keep" if score > 0 else "avoid",
                "score": round(score, 4),
                "confidence": round(confidence, 4),
                "rank": round(rank, 4),
                "count": count,
                "explicit": explicit_count,
                "aspects": aspects,
                "targets": targets,
                "workflows": workflows,
                "notes": notes[:5],
            }
        )

    lessons.sort(key=lambda lesson: (lesson["rank"], lesson["count"]), reverse=True)
    return lessons


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(ascii_text(text), encoding="ascii")
    os.replace(tmp, path)


def render_markdown(lessons: List[Dict[str, Any]]) -> str:
    lines = [
        "# Lessons learned",
        "",
        "Generated by `scripts/distill_feedback.py`. Do not edit by hand.",
        "",
    ]
    for sign, title in (("keep", "Keep / do more"), ("avoid", "Avoid / stop")):
        lines.append("## " + title)
        lines.append("")
        picked = [lesson for lesson in lessons if lesson["sign"] == sign][:20]
        if not picked:
            lines.append("- No ranked lessons yet.")
        for lesson in picked:
            aspect = lesson["aspects"][0] if lesson["aspects"] else "general"
            target = lesson["targets"][0] if lesson["targets"] else "general"
            note = lesson["notes"][0] if lesson["notes"] else "no note"
            lines.append(
                "- [rank={rank:.2f} conf={conf:.2f} n={n}] {aspect}: {target} -- {note}".format(
                    rank=lesson["rank"],
                    conf=lesson["confidence"],
                    n=lesson["count"],
                    aspect=aspect,
                    target=target,
                    note=note,
                )
            )
        lines.append("")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", default=str(DEFAULT_EVENTS))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    events_path = Path(args.events)
    if not events_path.is_absolute():
        events_path = ROOT / events_path
    events = load_events(events_path)
    lessons = build_lessons(events)

    if args.dry_run:
        print(json.dumps(lessons[:5], ensure_ascii=True, indent=2))
        return 0

    acquire_lock()
    try:
        atomic_write(
            LESSONS_JSON,
            json.dumps(lessons, ensure_ascii=True, indent=2) + "\n",
        )
        atomic_write(LESSONS_MD, render_markdown(lessons))
    finally:
        release_lock()

    print("distilled {0} events into {1} lessons".format(len(events), len(lessons)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
