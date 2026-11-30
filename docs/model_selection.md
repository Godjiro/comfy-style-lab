# Model selection for the reduced daily pipeline

Date: 2026-11-26
Artist: Yuri Pimenov
Status: proposal after the stopped 13-model run.

## Decision

Reduce the T2I roster from 13 models to 6 models. The removed models are
duplicates or weaker variants of the same architecture. They do not add a
radically different result for the daily artist-style task.

New corrected pass: 6 models x RU/EN/CN = 18 renders.
Output folder: `2026-11-26_yuri_pimenov_1`.

## Keep

| # | Model | Why |
|---|---|---|
| 1 | `Flux3KleinInt8` | Best single Flux-family candidate for this 8 GB RTX 3060 Ti. BFL reports about +91 Elo in T2I over Flux.2 Klein 9B with fewer parameters; the INT8 file is 5.41 GB and fits the current launcher. |
| 2 | `QwenImageFp8` | Unique architecture and the strongest text encoder in the roster. Useful for readable, text-rich, narrative scenes. Not redundant with Flux or Z-Image. |
| 3 | `ZImageTurboBf16` | Best quality inside the Z-Image family. 8-step sampler, strong prompt adherence, no need for a second Z-Image weights file. |
| 4 | `JuggernautXLLightning` | Best SDXL-family checkpoint for this task, as proposed by the user. Keep it as the only SDXL model. |
| 5 | `DreamShaper8Pruned` | Best SD 1.5 base for an artist LoRA: standard UNet and CLIP, compatible with the classic `LoraLoader`. Keep one SD 1.5 model only. |
| 6 | `MageFlowTurboInt8` | Unique reference-driven style-transfer path. It is not a T2I duplicate: the second stage conditions on four artist references. |

## Drop

| Model | Reason |
|---|---|
| `Flux2Klein4BInt8` | Weaker Flux branch; superseded by Flux3 Klein. |
| `Flux2Klein9BInt8` | 8.79 GB file, slow sequential offload on 8 GB VRAM; superseded by Flux3 Klein. |
| `SdxlBase` | Plain SDXL base is weaker for this task than Juggernaut XL Lightning. |
| `DevildoniasZIT` | Z-Image Turbo finetune; same family and same visual role as `ZImageTurboBf16`. |
| `ZImageTurboQ4KM` | Quantized duplicate of Z-Image Turbo. Removing it also removes the need for a second launcher block. |
| `DreamShaper8Lcm` | Speed variant of the same DreamShaper 8 family; lower quality ceiling. |
| `SdTurbo` | Another speed variant of SD-family T2I; no distinct style role. |

## Consequence for launchers

All six retained models are safetensors/FP8/INT8 graphs. Run only
`run_nvidia_gpu_optimized.bat`. The `run_comfyui_nofast.bat` stage is not needed
unless a GGUF model is deliberately reintroduced.

## Relation to the stopped run

The stopped 13-model pass produced 27 completed files in
`2026-11-26_yuri_pimenov`: RU 12, EN 12, CN 3. They are kept as a record. The
reduced pipeline starts a fresh corrected pass in a `_1` folder after the LoRA
stage is prepared.
