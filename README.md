# ComfyUI style-lab research log

ASCII-only notes and small result artifacts from a local ComfyUI artist-style LoRA pipeline.

## Scope

This repository is a research log, not a full workspace backup. It contains:

- model routing and selection notes;
- pipeline and LoRA-stage notes;
- a few small diagnostic metric JSON files.

It does not contain model weights, virtualenvs, raw scraped corpora, personal photos, large renders, or logs from active jobs.

## Layout

- `docs/model_selection.md` - reduced 13 -> 6 model decision for an 8 GB RTX 3060 Ti.
- `docs/model_pipelines.md` - inference and training pipeline notes.
- `docs/lora_stage.md` - LoRA stage notes.
- `model_routing_guide.md` - which model family to use for which task.
- `model_selection_research_notes.md` - web research and sourcing behind the model choices.
- `results/*.json` - small diagnostic metrics and manifests.

## Hardware

Local tests were run on a single NVIDIA RTX 3060 Ti (8 GB VRAM) with ComfyUI.

## Reproduce

These files document decisions and observations. The full datasets, weights and ComfyUI graphs stay local because of size, licensing and privacy constraints.

## Safety

No API keys or tokens are stored here. Generated and downloaded media are excluded.

## License

Code and notes: MIT (see `LICENSE`). Third-party artwork, photos, model weights and generated media are not included and remain under their own terms.

## Artifact rule

All persistent artifacts in this repository are ASCII-only.
