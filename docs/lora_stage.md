# Artist LoRA stage - separate step

Date: 2026-11-26
Artist: Yuri Pimenov
Trigger token: `pimenovstyle` (single token, used only when a LoRA is applied)

This stage runs before the next corrected generation pass. It is not mixed with
prompts, queue submissions or image collection.

## Model support matrix

| Model | LoRA in inference | LoRA training in this environment | Notes |
|---|---|---|---|
| `Flux3KleinInt8` | Yes, `LoraLoaderModelOnly` after `UNETLoader` | External musubi-tuner or AI Toolkit setup required | Model-only LoRA; do not attach to CLIP. Verify key prefixes for Flux3. |
| `QwenImageFp8` | Likely yes, `LoraLoaderModelOnly` | External musubi-tuner or AI Toolkit setup required | Verify Qwen-Image LoRA key compatibility before training. Conditional until checked. |
| `ZImageTurboBf16` | Yes, `LoraLoaderModelOnly` | `VRGDG_ZImageLoraTrainChunk` is installed | Best-supported non-SD training path here; converts output to ComfyUI format. |
| `JuggernautXLLightning` | Yes, `LoraLoader` (model and CLIP) | kohya sd-scripts in a project venv | Train an SDXL 1.0 LoRA; load at 0.8 for model and CLIP. |
| `DreamShaper8Pruned` | Yes, `LoraLoader` (model and CLIP) | kohya sd-scripts in a project venv | Train an SD 1.5 LoRA; load at 0.8 for model and CLIP. |
| `MageFlowTurboInt8` | No native LoRA loader found | No training node found | Use the two-stage reference style transfer instead of LoRA. |

CivitAI search result: `Artist Style Lora - Yuri Pimenov` exists but is based on
Pony and is incompatible with the SDXL 1.0 and SD 1.5 checkpoints in this
roster. It was not installed.

## Reference images

- Available: 12 PNG files in `Pix/Pimenov` plus 30 JPG files downloaded from
  Wikiart into `Pix/Pimenov/refs_wikiart`: 42 references total.
- Source manifest: `Pix/Pimenov/refs_wikiart/wikiart_sources.json` stores the
  original URL, title, year, dimensions and painting page for every download.
  Titles are stored as Unicode escapes so the file stays ASCII-only.
- Contact sheet: `Pix/Pimenov/refs_wikiart/contact_sheet.jpg`.
- Use rank 8-16, gentle augmentation and a low learning rate. Hold out at least
  2 images for validation.
- Wikimedia Commons has only 5 files in `Category:Yury Pimenov`, mostly stamps
  and a portrait, so they were not used. The user confirmed non-commercial use,
  so 30 Wikiart paintings were downloaded for this local style study.

## Captioning rules

- Every caption describes the visible content, then ends with the same trigger
  token `pimenovstyle`.
- Do not put palette adjectives in every caption if they are not visible; let
  the images carry the style.
- Keep the subject vocabulary broad: urban scenes, people, roads, interiors,
  transport, everyday life.
- Hold out 2 images for validation and do not train on them.

## Acceptance test

For each trained architecture, render the same prompt with LoRA strength 0 and
0.8. Keep the LoRA only if it improves the researched anchors: translucent
light brushwork, piercing blue, golden ochre, brick terracotta, lyrical urban
composition and film/stage framing. Discard overfitted checkpoints that repeat
one exact reference composition.

## Trainer setup

- Chosen trainer: AI Toolkit (Ostris), pinned commit
  `a0224793cef5d5073c8ed0b8cdb838a84fd1cba0`.
- Install root: `C:\Users\user\.comfyui-mcp\training\ai-toolkit` with its own
  venv. It covers Flux3, Qwen-Image and Z-Image in one CLI tool, so a second
  trainer stack is not needed.
- The MCP `train_start` wrapper is not usable here: the local target needs
  Docker (unavailable) and only exposes a 24GB Flux1-dev character flow.
  Drive AI Toolkit directly through the CLI from OpenCode instead.
- CLI form (run from the install root: `run.py` inserts `os.getcwd()` into
  `sys.path`):
  `.\venv\Scripts\python.exe run.py <absolute-config-path> [-n <name>] [-l <log-file>]`
- Config templates: `config/examples/train_lora_flux_24gb.yaml`,
  `config/examples/train_lora_qwen_image_24gb.yaml`. Z-Image is provided by
  `extensions_built_in/diffusion_models/z_image`.
- HF token is present; `run.py` enables `hf_transfer` by default.
- SD 1.5 native ComfyUI LoRA training has completed successfully as
  `Art-Lora/pimenov_style_sd15_600_steps_00001_.safetensors`.
- Setup verified: `train_doctor` reports `native.ready = true`,
  `pip check` reports no broken requirements, `run.py --help` works, and
  `QwenImageModel`, `Flux2Klein4BModel` and `ZImageModel` import cleanly.
- Note: Flux3 here means `Flux2Klein4BModel` / `Flux2Klein9BModel` in AI
  Toolkit; use those classes when writing the config for the Int8 checkpoints.

## Training status

- Z-Image: complete. `arch: "zimage"` is mandatory in the config; without it
  the trainer falls back to legacy StableDiffusion and fails on missing
  Qwen3 weights. Smoke 10 steps and full 400 steps both succeeded. The final
  checkpoint is installed as `Art-Lora/pimenov_style_zimage.safetensors`.
- Z-Image acceptance: strength 0 vs 0.8 on the same EN prompt and seed gives
  RGB mean absolute difference 45.28 / 33.24 / 27.42 and saturation 0.415 ->
  0.499. The LoRA is active and is kept at inference strength 0.8.
- Qwen-Image: `arch: "qwen_image"` required. Configs are ready; smoke run is
  starting now, full run follows only after the smoke passes.
- SDXL: native ComfyUI graph is validated and queued only after the AI Toolkit
  runs finish. Checkpoint `SDXL/juggernautXL_v9Rdphoto2Lightning.safetensors`,
  1024x1024, 600 steps, trigger `pimenovstyle`.
- Flux3: blocked. The local int8 convrot checkpoint uses `comfy_quant` and
  `content_mode_blocks.*` keys, which AI Toolkit does not accept. Prompt-only
  fallback is used for this model.
- MageFlow: no LoRA loader node; use two-stage reference style transfer.
- All finished LoRA files are stored under `models/loras/Art-Lora/`, never in
  the root `models/loras/` folder.
