---
name: Feedback Distiller
description: Turn user evaluations into ranked lessons stored in the repository
---

## Use this skill when

- the user says that an approach, model, prompt, workflow or result was better or worse;
- the user accepts, reverts or reruns an output with a clear judgement;
- the user asks for session conclusions or a mid-session checkpoint.

## Log one evaluation

Run from the project root:

`python scripts/feedback_log.py --target PATH --aspect ASPECT --rating 1..5 --evidence explicit|action|inference --note "short note"`

Allowed aspects: `correctness`, `reproducibility`, `quality`, `novelty`, `speed`, `cost`.

Use `explicit` only when the user stated the judgement in words. Use `action` for accepted, reverted or rerun signals. Use `inference` for weak agent observations.

## Distill

1. Run `python scripts/distill_feedback.py`.
2. Read `feedback/lessons.json` and `docs/lessons_learned.md`.
3. Report the top 3 positive and top 3 negative lessons.
4. If the user asks for a model phrasing pass, use `opencode/big-pickle` only for wording. Never let the model change the scores.
5. Commit only `feedback/events.jsonl`, `feedback/lessons.json` and `docs/lessons_learned.md`. Never run `git add -A`.

## Rules

- Generated files are regenerated from events; do not hand-edit them.
- Keep all repo artifacts ASCII-only.
- Do not touch ComfyUI, models, logs or active pipeline files.
