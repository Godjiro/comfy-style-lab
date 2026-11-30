---
description: Distill user feedback into ranked lessons in the repo
model: opencode/big-pickle
---

Run `python scripts/distill_feedback.py` from the project root.

Read `feedback/lessons.json` and `docs/lessons_learned.md`. Report the top 3 positive and top 3 negative lessons to the user.

If the user gave a fresh evaluation in this session, log it first with `python scripts/feedback_log.py` using the schema in `feedback/SCHEMA.md`.

Stage and commit only these paths:

- `feedback/events.jsonl`
- `feedback/lessons.json`
- `docs/lessons_learned.md`

Never run `git add -A`. Do not touch ComfyUI, models, logs or active pipeline files.
