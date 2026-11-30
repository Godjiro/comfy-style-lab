# Per-model pipelines for the retained roster

Date: 2026-11-26
Scope: T2I only, 6 models, RU -> EN -> CN, one date-derived seed.

Common rules:

- Same seed for all 18 renders in a corrected pass.
- No parallel renders; batch size 1.
- Launcher: `run_nvidia_gpu_optimized.bat` for all six models.
- Clear VRAM between model-family switches.
- Prompt source: `_pipeline/prompts_pimenov.json`; only the six retained models
  are used. Exact localized text stays in workflow JSON, not in these docs.

## 1. Flux3KleinInt8

- Graph: existing `UNETLoader` -> `CLIPLoader` -> `CLIPTextEncode` -> `KSampler`
  -> `VAEDecode` -> `SaveImage`.
- Text style: natural sentence with concrete subject and named colours.
- LoRA: optional `LoraLoaderModelOnly` between `UNETLoader` and `KSampler`,
  strength 0.8. No CLIP LoRA.
- Keep the verified 1024x1024 / 25-step / cfg 1 / `er_sde` + `simple` profile
  used in the stopped run unless VRAM forces a reduction.

## 2. QwenImageFp8

- Graph: `UNETLoader` -> `CLIPLoader` -> `ModelSamplingAuraFlow` -> `KSampler`
  -> `VAEDecode`.
- Text style: natural sentence; this model handles the longest description.
- LoRA: conditional. Only add `LoraLoaderModelOnly` after key compatibility is
  confirmed. Otherwise use the prompt-only brief.
- Verified profile: 1024x1024, 20 steps, cfg 1, `euler` + `simple`, shift 3.1.

## 3. ZImageTurboBf16

- Graph: `UNETLoader` -> `CLIPLoader` -> `KSampler` -> `VAEDecode`.
- Text style: short high-signal sentence; 8 steps leave little room for long
  tails.
- LoRA: `LoraLoaderModelOnly` after training with
  `VRGDG_ZImageLoraTrainChunk`; strength 0.8.
- Verified profile: 1024x1024, 8 steps, cfg 1, `res_multistep` + `simple`.

## 4. JuggernautXLLightning

- Graph: `CheckpointLoaderSimple` -> `LoraLoader` -> text encode -> `KSampler`
  -> `VAEDecode`.
- Text style: comma-separated tags, concrete subject plus named colours first.
- LoRA: SDXL 1.0 artist LoRA, model and CLIP strength 0.8.
- Verified profile: 1024x1024, 4 steps, cfg 2, `euler` + `simple`.

## 5. DreamShaper8Pruned

- Graph: `CheckpointLoaderSimple` -> `LoraLoader` -> text encode -> `KSampler`
  -> `VAEDecode`.
- Text style: comma-separated tags, concrete subject plus named colours first.
- LoRA: SD 1.5 artist LoRA, model and CLIP strength 0.8.
- Verified profile: 768x768, 25 steps, cfg 7, `euler` + `normal`.

## 6. MageFlowTurboInt8

- Graph: two stages.
  - Stage 1: `mage_flow_turbo_int8_convrot`, 4 steps, strong localized prompt.
  - Stage 2: `mage_flow_edit_turbo_int8_convrot`, 4 steps, stage-1 image plus
    `ref_pimenov_1.jpg` ... `ref_pimenov_4.jpg`.
- Text style: natural sentence in stage 1; stage 2 uses an English
  reference-transfer instruction.
- LoRA: none. Use reference images for style control.
- Keep the `Draft_Pimenov_<LANG>_<SEED>` helper output outside the final
  manifest; only the final `MageFlowTurboInt8_<LANG>_<SEED>` files are counted.
