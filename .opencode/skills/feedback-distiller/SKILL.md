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

`python scripts/feedback_log.py --target PATH --aspect ASPECT --rating 1..5 --evidence explicit|action|inference --workflow RECIPE_ID --note "short note"`

`--workflow` is optional but recommended when the judgement is about a reusable recipe. Example ids: `stylecomp_action`, `reduced_6_model_set`, `openpose_controlnet`.

Allowed aspects: `correctness`, `reproducibility`, `quality`, `novelty`, `speed`, `cost`.

Use `explicit` only when the user stated the judgement in words. Use `action` for accepted, reverted or rerun signals. Use `inference` for weak agent observations.

## Distill

1. Run `python scripts/distill_feedback.py`.
2. Run `python scripts/build_playbook.py` to refresh `docs/workflow_playbook.md`.
3. Read `feedback/lessons.json`, `docs/lessons_learned.md` and `docs/workflow_playbook.md`.
4. Report the top 3 positive and top 3 negative lessons.
5. If the user asks for a model phrasing pass, use `opencode/big-pickle` only for wording. Never let the model change the scores.
6. For automatic sync, run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/sync_feedback.ps1`. It skips while ComfyUI is busy.
7. Commit only `feedback/events.jsonl`, `feedback/lessons.json`, `docs/lessons_learned.md`, `docs/workflow_playbook.md` and `docs/style_weight_policy.md`. Never run `git add -A`.

## Rules

- Generated files are regenerated from events; do not hand-edit them.
- Keep all repo artifacts ASCII-only.
- Do not touch ComfyUI, models, logs or active pipeline files.
