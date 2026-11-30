---
description: Distill user feedback into ranked lessons in the repo
model: opencode/big-pickle
---

Run `python scripts/distill_feedback.py` and `python scripts/build_playbook.py` from the project root.

Read `feedback/lessons.json`, `docs/lessons_learned.md` and `docs/workflow_playbook.md`. Report the top 3 positive and top 3 negative lessons to the user.

If the user gave a fresh evaluation in this session, log it first with `python scripts/feedback_log.py` using the schema in `feedback/SCHEMA.md`.

For automatic sync, run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/sync_feedback.ps1`. It skips while ComfyUI is busy.

Stage and commit only these paths:

- `feedback/events.jsonl`
- `feedback/lessons.json`
- `docs/lessons_learned.md`
- `docs/workflow_playbook.md`
- `docs/style_weight_policy.md`

Never run `git add -A`. Do not touch ComfyUI, models, logs or active pipeline files.
