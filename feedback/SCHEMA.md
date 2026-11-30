# Feedback event schema

One JSON object per line in `feedback/events.jsonl`.
All bytes are ASCII; non-ASCII text is stored as \u escapes by the logger.

## Fields

- `ts`: ISO-8601 UTC timestamp
- `session`: OpenCode session id or `unknown`
- `target`: repo path or artifact the evaluation refers to
- `aspect`: one of correctness, reproducibility, quality, novelty, speed, cost
- `rating`: 1..5; 3 is neutral, 5 strong positive, 1 strong negative
- `evidence`: `explicit`, `action`, or `inference`
- `source`: `user` or `agent`
- `workflow`: optional workflow or recipe id, for example `stylecomp_action`
- `note`: short ASCII note; Russian text is escaped by the logger

## Example

{"ts":"2026-11-30T12:00:00Z","session":"ses_1","target":"docs/model_selection.md","aspect":"quality","rating":4,"evidence":"explicit","source":"user","workflow":"reduced_6_model_set","note":"kept 6 models"}

## Scoring

Aspect weights: correctness 1.5, reproducibility 1.5, quality 1.2, novelty 1.0, speed 0.8, cost 0.6.
Evidence weights: explicit 1.0, action 0.6, inference 0.25.
Specificity: note and target 1.2, target only 1.1, neither 1.0.

```text
value = ((rating - 3) / 2) * aspect_w * evidence_w * specificity_w
score = sum(value) / sqrt(count)
confidence = sum(evidence_w) / (sum(evidence_w) + 1)
rank = abs(score) * confidence * (1 + 0.1 * log2(1 + count))
```

Clusters with `rank < 0.15` are ignored. Clusters with no explicit evidence need at least 3 events. Positive clusters go to `Keep / do more`; negative clusters go to `Avoid / stop`.
