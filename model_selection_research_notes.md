# Pollinations Model Selection Notes for DaylyArt

Date: 2026-11-30

## Scope

Read-only audit. No OpenCode config was changed. The default model remains
`opencode/big-pickle`.

The OpenCode provider `pollinations` contains 121 models. A cross-check against
the live catalog at `https://gen.pollinations.ai/v1/models` shows:

- 38 models are usable with the current Quest balance.
- 83 models are `paid_only` and require a real paid balance.
- All 38 Quest-balance models are text category models. Image, audio, and
  video generation are not exposed as OpenCode models in this provider.
- The video quest cannot be completed without a paid top-up: every video
  model is `paid_only`. Quest balance is not accepted there.

Prices below are pollen per 1M tokens (about USD). `in` means prompt tokens,
`out` means completion tokens.

## Task-to-model map

| Task | Recommended | in/out per 1M | Reason |
| --- | --- | ---: | --- |
| ComfyUI control + MCP dispatch | `tencent/hy4-flash` | 0.07 / 0.281 | tools, reasoning, vision, very low cost |
| MCP fallback, structured bulk calls | `nvidia/nemotron-3.5-lightning` | 0.045 / 0.165 | high-volume tool calls, no vision |
| MCP reliability fallback | `openai/gpt-5.4-nano` | 0.15 / 0.9375 | proven tool calling with vision |
| Direct image generation | plugin tool `generate_image` | 0.002 per image | no image model exists among the 38 |
| Code, everyday | `tencent/hy4-flash` | 0.07 / 0.281 | large coding tasks at low cost |
| Code, medium tier | `deepseek/deepseek-v4.1-flash` | 0.15 / 0.6 | code, screenshots, tools |
| Code, hard multi-file bugs | `openai/gpt-5.3-codex` | 1.3125 / 10.5 | traces bugs across files |
| Research and analysis | `z-ai/glm-5.3-flash` | 0.15 / 0.5 | 1M context, long documents, vision |
| Deep iterative research | `nvidia/nemotron-3-ultra` | 0.495 / 1.98 | several rounds of tool use |

## Prompt-craft helpers for image work

These are text models, useful for refining prompts and reading screenshots.
They do not generate images themselves.

| Model | in/out per 1M | Note |
| --- | ---: | --- |
| `openai/gpt-6-luna` | 0.075 / 0.375 | cheap, understands images |
| `openai/gpt-5.6-luna` | 0.15 / 0.9 | screenshot classification and detail extraction |

Image generation is done through the plugin tool with these backend models:

| Backend image model | Cost |
| --- | ---: |
| `black-forest-labs/flux.1-schnell` | 0.002 pollen per image |
| `tongyi-mai/z-image-turbo` | 0.004 pollen per image |

## Deep research recommendation

Goal: deep, meticulous research on modern ComfyUI generation pipelines with
artist-style application; LoRA training schemes; IPAdapter or native reference
image inputs; other methods that produce undeniable visual similarity.

### Primary driver

`nvidia/nemotron-3-ultra` (0.495 / 1.98 per 1M)

Catalog description:

> Investigate research questions and programming problems across several
> rounds of tool use.

This is the only model in the 38-model set that explicitly states multi-round
tool use. It is the best match for continuing a search until the goal is met
instead of stopping at the first result page.

### Alternatives

| Model | in/out per 1M | Catalog signal |
| --- | ---: | --- |
| `moonshotai/kimi-k2.6` | 0.95 / 4.0 | Investigate multi-step questions with tools |
| `x-ai/grok-4.6` | 1.5 / 4.5 | Analyze source material for research |
| `openai/gpt-5.4` | 1.875 / 11.25 | Weigh evidence from long documents |
| `openai/gpt-5.6-sol` | 3.0 / 15.0 | Frontier reasoning, connect evidence |

### Final synthesis

After the search collects sources, switch to `z-ai/glm-5.3-flash`
(0.15 / 0.5 per 1M, up to 1M tokens). It is very cheap and can hold all docs,
GitHub issues, Civitai articles, and forum threads at once, then produce the
structured comparison table.

### Rough search cost estimate

Assume 20 search iterations with about 8k prompt tokens and 1k output tokens
per iteration:

| Model | Estimated cost |
| --- | ---: |
| `z-ai/glm-5.3-flash` | about 0.034 pollen |
| `nvidia/nemotron-3-ultra` | about 0.12 pollen |
| `moonshotai/kimi-k2.6` | about 0.23 pollen |
| `openai/gpt-5.6-sol` | about 0.78 pollen |

Current Quest balance after the tests: about 2.243 pollen. This is enough for
many such research passes.

## Search-persistence instruction

The model does not search by itself. It must call the websearch or MCP search
tool. Make sure the search tool is enabled in the OpenCode config where the
MCP server lives. Use an explicit instruction like:

> Use websearch at least 10-15 times. Follow links. Read primary sources:
> GitHub repositories and issues, ComfyUI docs, Civitai articles, and forums.
> Cross-check every claim against at least three independent sources.
> Do not stop at the first result page.

Topics to cover in the final report:

- LoRA training schemes for SDXL, Z-Image, Flux, and Qwen, including Kohya_ss,
  FluxGym, and musubi-tuner where relevant.
- IPAdapter node variants such as IPAdapterAdvanced, plus style and face
  presets, with exact node names and version caveats.
- Native reference-image inputs in Flux, Kontext, and SD3 style workflows.
- Other style-transfer routes: style LoRA, textual inversion, low-denoise
  img2img, ControlNet plus color fixing, and reference-only attention tricks.
- Known failure modes, version mismatches, and practical recommendations.

## Vision and audio

Vision is not required for pure text search. It becomes useful only when
sending screenshots of ComfyUI graphs or generated results. In that case use
`z-ai/glm-5.3-flash` or `openai/gpt-6.1-terra`. Audio models are not needed
for this task.

## Files and paths

- Generated images: `C:\Users\user\Pictures\OpenCodePix`
- Generated videos: `C:\Users\user\Videos\OpenCodeGens`
- Active OpenCode config: `C:\Users\user\.config\opencode\opencode.json`
- Local pollinations CLI: `C:\Users\user\.local\share\pollinations-cli`

## Tavily MCP status and ComfyUI follow-up

- Tavily is now connected to OpenCode globally as a remote MCP server:
  `https://mcp.tavily.com/mcp/` with OAuth. No API key is stored in config.
- `opencode mcp list` reports `tavily connected`, and a live MCP search call
  succeeded. The `tavily_research` tool timed out, so the findings below come
  from focused advanced searches and cross-checking multiple sources.
- Tavily Agent Skills are installed globally for OpenCode:
  `tavily-search`, `tavily-research`, `tavily-list`, `tavily-entity`,
  `tavily-monitor`, `tavily-sdk`.
- Tavily CLI is installed locally under `C:\Users\user\.local\share\tavily-cli`
  and authenticated via browser OAuth.

### IPAdapter findings

- The `IPAdapter Unified Loader V2` detects SD 1.5 vs SDXL from the checkpoint
  and matches the adapter and CLIP Vision files by exact filename. FaceID has
  a separate unified loader because it also needs InsightFace and a companion
  LoRA. Sources: `https://comfy.icu/node/IPAdapterUnifiedLoaderV2`,
  `https://raw.githubusercontent.com/cubiq/ComfyUI_IPAdapter_plus/main/README.md`.
- Exact filename conventions matter for the unified loader. SD1.5 and SDXL
  FaceID variants have distinct names, for example
  `ip-adapter-faceid-plusv2_sd15.bin` and `ip-adapter-faceid-plusv2_sdxl.bin`.
  Source: `https://raw.githubusercontent.com/cubiq/ComfyUI_IPAdapter_plus/main/README.md`.
- FaceID `lora_strength` typically sits around 0.5-1.0, with 0.6 as a common
  default. For stronger identity, a second Plus FaceID adapter can be chained
  with a low weight near 0.5. Sources:
  `https://comfy.icu/node/IPAdapterUnifiedLoaderFaceIDV2`,
  `https://www.runflow.io/blog/comfyui-ipadapter-guide`.
- InsightFace can be a VRAM trap. Keep the provider on CPU unless a working
  `onnxruntime-gpu` stack is confirmed; CUDA failures are often cryptic.
  Sources: `https://www.runflow.io/blog/comfyui-ipadapter-guide`,
  `https://www.sozee.ai/resources/ipadapter-faceid-stable-diffusion-tutorial`.

### LoRA stacking findings

- LoraLoader nodes are chained: each receives MODEL and CLIP from the previous
  node. Influence accumulates, so lower each strength when stacking. Two LoRAs
  at about 0.5-0.7 each are a practical clean ceiling; three at full strength
  degrade output. Sources: `https://comfylab.dev/blog/guides-pro/how-to-use-loras-comfyui`,
  `https://oneplaceforai.com/learn/lesson/lora-style-and-character`.
- Base-model mismatch is a common silent failure: SDXL LoRA on Flux, missing
  trigger words, or a loader placed outside the MODEL path. Check the console
  for keys that were not loaded. Source:
  `https://loradataset.com/blog/how-to-use-lora-strength-trigger-words-comfyui-forge`.

### Full Tavily research run (2026-11-30)

- Async CLI research finished in 155.18 s and returned 19 sources.
- The MCP `tavily_research` tool still timed out even after raising
  `mcp.servers.tavily.timeout.execution` to 600000. Use the local CLI with
  `tvly research "..." --model mini --no-wait --json` for long reports.
- Regular MCP search is fast (about 1-2 s); only deep research is slow.

- Unified Loader FaceID auto-loads the companion LoRA only when filenames match
  exactly. Manual path: `IPAdapter Model Loader` + `Load CLIP Vision` +
  `IPAdapter Advanced`; forgetting CLIP vision leaves the reference unencoded.
- Common rule: SD1.5 -> ViT-H, SDXL -> ViT-bigG. Contested by
  `https://github.com/tencent-ailab/IP-Adapter/issues/265`, which argues almost
  every FaceID model was trained with ViT-H encodings. Test ViT-H if SDXL
  FaceID output looks wrong with bigG.
- VRAM: 1024x1024 about 8 GB, 768x768 about 4.5 GB, 512x512 about 2 GB.
  `--lowvram` saves 40-50% but is a no-op with NVIDIA Dynamic VRAM; VAE tiling
  saves 40-60% on decode only; `--fp16-vae` saves 1-1.5 GB; GGUF saves 50-73%.
  InsightFace + SDXL can spike VRAM on the first attempt.
- Windows/Python 3.12: `insightface` often fails as a source distribution.
  Install into the Python that actually launches ComfyUI; the portable build
  needs `.\python_embeded\python.exe -s -m pip install insightface onnxruntime-gpu`.
- LoRA weights: two LoRAs at 0.5-0.6 each; three or more use primary 0.7-0.9 and
  secondary 0.3-0.5; character 0.8-1.0 plus style 0.4-0.7. Practical ceiling is
  2-5 LoRAs, with 3-4 the sweet spot. Order: face, structural, style/aesthetic.
- `ComfyUI_IPAdapter_plus` has been maintenance-only since 2025-04-14: stable,
  but do not expect new features or fast fixes.
- Evidence gaps: native IPAdapter nodes in ComfyUI core during 2026 are
  unverified; exact 2026 successor forks are unverified; ViT-H vs ViT-bigG for
  SDXL FaceID remains contested.


## Nemotron synthesis: ComfyUI style transfer decision report

Generated with `nvidia/nemotron-3-ultra` from a 20-source Tavily deep-research run.
Tavily run time: 47.08 s. Source basis is the report only.

# ComfyUI Style Transfer Methods: Advanced User Comparison

**Source basis:** Tavily deep-research report (20 sources). All facts below are drawn exclusively from that report; brackets reference its source numbers.

---

## 1. Method Profiles (with exact node names)

| # | Method | Core Mechanism | Key ComfyUI Nodes (as named in sources) | Models / Versions |
|---|--------|----------------|------------------------------------------|-------------------|
| 1 | **IPAdapter** | Reference image injected as cross-attention conditioning alongside text prompt [17,18] | `IPAdapter Unified Loader` -> `Apply IPAdapter` (between `Load Checkpoint` and KSampler model input) [1]; `IPAdapter Advanced` for `weight_type` selection [2]; `IPAdapter Style and Composition` for dual-image with independent weights [4] | SD1.5, SDXL, Flux (hit-and-miss) [17,18] |
| 2 | **Style LoRA** | Trained low-rank adapters merged into base weights | Standard LoRA loader nodes (no special nodes cited) | SD1.5, SDXL, Flux (implied) |
| 3 | **Textual Inversion** | Learned embeddings for concepts already in base model | Embedding loader (no special nodes cited) | SD1.5 era; "hardly used anymore" [7] |
| 4 | **Low-denoise img2img / Underpainting** | Denoise strength bands control style vs. layout preservation | Standard `KSampler` with `denoise` parameter; no dedicated "underpainting" nodes documented [8] | Any base model |
| 5 | **ControlNet + Colour (T2I-Adapter)** | Coarse colour grid -> adapter; CLIP-vision style adapter variant | `t2ia_color_grid` (preprocessor, `resolution` default 512) -> `t2iadapter_color` [9,14]; `t2ia_style_clipvision` -> `t2iadapter_style` [14]; ControlNet Shuffle (preprocessor None) [14] | **SD1.5 / SDXL only** - not rebuilt for Flux/Qwen/Z-Image [9] |
| 6 | **Reference-only Attention ControlNet** | Reference image guides attention + AdaIN | `ACN_ReferenceControlNet` (dials: `ref_weight`, `style_fidelity` + apply `strength`) [10]; `Reference ControlNet (Finetune)` splits attention/AdaIN further [10] | **SD1.5 / SDXL only** [10] |
| 7 | **Native Reference Input: Flux Kontext** | Reference encoded to latent, merged into positive conditioning via `ReferenceLatent`; denoise=1.0 | `FluxKontextImageScale` -> `VAEEncode` -> `ReferenceLatent` (five-node sampling chain) [12,11] | Flux (Kontext); SD3.5 native equivalent **unconfirmed** [20] |

---

## 2. Quality / VRAM / Setup Trade-offs

| Method | Typical VRAM Overhead | Setup Effort | Repeatability | Best For |
|--------|----------------------|--------------|---------------|----------|
| IPAdapter | **+1-2.5 GB** (SD1.5 ~1 GB, IP-Adapter Plus SDXL ~2.5 GB) **+ 1-2 GB CLIP Vision** (not in model size) [15]; broader estimate +2-4 GB total [16] | Moderate - critical: correct CLIP Vision pairing [2] | Per-run; no training | Style **or** composition from single image, no training |
| Style LoRA | **+0.1-0.5 GB per LoRA** (weights merge into model) [16] | **High** - 5-20+ images, minutes-hours training [6] | **Highest** - fixed style/character across runs | Production reuse, long-term identity |
| Textual Inversion | Not specified | Low training cost | Low | Legacy only - cannot teach unknown concepts [7] |
| img2img / Underpainting | **Base model only** (cheapest) | Lowest | Per-run | Fast restyles, colour passes, layout-preserving style transfer |
| ControlNet + Colour (T2I-Adapter) | **~300 MB** adapter (77M params), ~3x faster than ControlNet [13] | Moderate - must load matching adapter downstream [9] | Per-run | Loose spatial colour scheme on SD1.5/SDXL |
| Reference-only ControlNet | Not quantified (SD1.5/SDXL only) | Moderate - three interacting dials [10] | Per-run | Style borrowing with attention/AdaIN control |
| Flux Kontext | **~11-12 GB minimum (fp8)**; GGUF Q4_K_M or lower works <12 GB [12] | **High** - five-node chain, specific sampling settings [12,11] | One-shot edits | Instruction-driven style **and** identity edits |

**Stacking reality check** [15]:  
- SDXL + IP-Adapter Plus + ControlNet pose ~ **13.4 GB** (won't fit 12 GB without aggressive offloading)  
- Full stack (SDXL + ControlNet + IPAdapter + 3 LoRAs + face fix + upscale) peaks **18-20 GB**

---

## 3. Failure Modes (verbatim from sources)

| Method | Failure Mode | Mitigation |
|--------|--------------|------------|
| **IPAdapter** | Excessive weight -> face blur; default `weight_type` drags composition away from prompt [2]; on Flux: outdated CLIP Vision -> "hit and miss," Redux less prone to overfitting at high strength [18,17] | Start `weight_type=precise style transfer` at 0.7-0.9; plus-face <0.8; avoid `composition` for faces [2]; on Flux try Redux first [17] |
| **Style LoRA** | Over-weighting when stacked with IPAdapter [2] | Keep LoRA 0.7-0.8, IPAdapter 0.6-0.7 when combining [2] |
| **Textual Inversion** | Cannot add concepts the base model never knew; largely superseded by LoRA [7] | Don't use for new styles |
| **img2img / Underpainting** | Wrong denoise band: too low -> style never lands; too high -> composition dissolves [8] | Band map: 0.1-0.3 colour fix, 0.4-0.6 style+layout, 0.65-0.8 heavy restyle, 0.9-1.0 near-full regen [8] |
| **ControlNet + Colour** | Expecting ControlNet precision from deliberately coarse palette; forgetting grid does nothing until matching adapter loaded [9]; **SD1.5/SDXL only** [9] | Use `t2ia_color_grid` + `t2iadapter_color` or ControlNet Shuffle for colour scheme [14] |
| **Reference-only ControlNet** | Bimodal: style "barely shows, or takes over completely" [10]; **SD1.5/SDXL only** [10] | If overpowering -> drop apply `strength` first; if faint -> raise `ref_weight` & `style_fidelity` [10] |
| **Flux Kontext** | Broken `scale->encode->ReferenceLatent` chain silently drops identity (text-only generation) [12,5]; plain edits drift whole image [12,5] | Verify all five nodes connected; use masked inpainting for local edits [12,5] |

---

## 4. Decision Tree (when to use what)

```
START: What must you preserve?
|
|-- STYLE ONLY, no training, SD1.5/SDXL/Flux
|   +-- Use IPAdapter `precise style transfer` @ 0.7-0.9 [2]
|       +-- On Flux: try Redux before IPAdapter [17]
|
|-- LAYOUT / COMPOSITION from reference
|   |-- IPAdapter `composition` @ 0.9-1.0 (ideally `ip_plus_composition_sd15/sdxl`) [2]
|   +-- OR Reference-only ControlNet if you accept all-or-nothing behaviour [10]
|
|-- IDENTITY / CHARACTER CONSISTENCY
|   |-- Short runs: IPAdapter plus-face <0.8 [2]
|   |-- One-shot instruction edits: Flux Kontext ReferenceLatent (denoise=1.0, FluxGuidance 2.5, CFG 1.0, 20-30 steps euler/simple) [11,12]
|   +-- Long-term reuse: Style LoRA [6,19]
|
|-- PRODUCTION REUSE (same style across hundreds of gens)
|   +-- Train Style LoRA (5-20+ imgs, min-hrs) [6]
|       +-- Optionally stack under IPAdapter @ 0.6-0.7 [2]
|
|-- COLOUR SCHEME MATCHING (SD1.5/SDXL only)
|   +-- `t2ia_color_grid` + `t2iadapter_color` [14]  OR  ControlNet Shuffle (preprocessor None) [14]
|
|-- LOWEST VRAM / QUICK ITERATION
|   +-- img2img denoise 0.4-0.6 -> then LoRA if needed [8,16]
|
+-- CONCEPTS BASE MODEL ALREADY KNOWS (legacy)
    +-- Textual Inversion - but prefer LoRA [7]
```

---

## 5. Evidence Gaps & Uncertainties (explicit in report)

- **Underpainting**: No dedicated guide in sources; described only as combination of documented img2img denoise bands.  
- **Style LoRA overfitting**: Symptoms not specified beyond "don't max LoRA + IPAdapter together."  
- **SD3.5 native reference input**: Only official ControlNets (canny, blur, depth, pose) confirmed [20]; Kontext-style `ReferenceLatent` **unconfirmed**.  
- **Flux IPAdapter**: Uses outdated CLIP Vision; quality "hit and miss" [17,18].  
- **VRAM for Reference-only ControlNet**: Not quantified in sources.

---

## 6. Quick-Reference Node Cheat Sheet

| Task | Primary Nodes (exact names) |
|------|------------------------------|
| IPAdapter style | `IPAdapter Unified Loader` -> `Apply IPAdapter` (set `weight_type` in `IPAdapter Advanced`) |
| IPAdapter dual image | `IPAdapter Style and Composition` |
| T2I-Adapter colour | `t2ia_color_grid` -> `t2iadapter_color` |
| T2I-Adapter CLIP style | `t2ia_style_clipvision` -> `t2iadapter_style` |
| Reference-only | `ACN_ReferenceControlNet` (or `Reference ControlNet (Finetune)`) |
| Flux Kontext | `FluxKontextImageScale` -> `VAEEncode` -> `ReferenceLatent` |
| img2img denoise | Standard `KSampler` `denoise` parameter |

---

**Bottom line:**  
- **No training + style/composition** -> IPAdapter (watch CLIP Vision pairing).  
- **Repeatable production style** -> LoRA (train once, run light).  
- **Instruction-driven identity+style edits** -> Flux Kontext (needs 12 GB+ or GGUF).  
- **Colour scheme only (SDXL)** -> T2I-Adapter colour grid.  
- **VRAM-constrained** -> img2img denoise bands, then LoRA.  
- **Avoid**: Textual Inversion, Flux IPAdapter (unless Redux fails), stacking >13 GB on 12 GB cards.
