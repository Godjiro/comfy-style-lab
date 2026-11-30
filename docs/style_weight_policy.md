# Style transfer weighting policy

Generated from explicit user feedback and measured on the 2026-11-30
StyleTransferTag renders. This is an inference policy, not a caption rule.

## Measured tonal balance

Reference: Bouguereau A Childhood Idyll (`wikiart_322.jpg`).

| Image | Luminance | Contrast (std) | Highlight frac | Shadow frac | Saturation | MAD to style |
|---|---:|---:|---:|---:|---:|---:|
| style_ref | 0.588 | 0.206 | 0.001 | 0.000 | 0.281 | 0.000 |
| composition_ref | 0.565 | 0.144 | 0.000 | 0.000 | 0.266 | 0.239 |
| baseline | 0.515 | 0.234 | 0.006 | 0.077 | 0.502 | 0.268 |
| ipa_style | 0.576 | 0.229 | 0.025 | 0.000 | 0.333 | 0.196 |
| stylecomp | 0.570 | 0.238 | 0.003 | 0.000 | 0.298 | 0.188 |
| chain | 0.587 | 0.322 | 0.274 | 0.404 | 0.585 | 0.263 |

Full report: `2026-11-30_bouguereau_lora/logs/styletransfer_tonal_stats.json`.

## Why baseline and chain were overbaked

- Baseline had no style adapter. The raw SDXL Lightning prior handled
  "soft afternoon daylight" with its own vivid default palette: saturation
  0.502 versus 0.281 in the reference, plus 7.7 percent clipped shadows and
  p99 luminance 0.971. The negative token "overexposed" alone was too weak.
- Chain stacked `style transfer precise` and `composition precise`. Two
  adapters inject conditioning twice. The result matched reference mean
  luminance by accident, but contrast rose to 0.322, 27.4 percent of pixels
  clipped at the top and 40.4 percent at the bottom, and saturation reached
  0.585. This is a conditioning-overlap failure, not a style-ref failure.
- The composition ref `The Dance` is cooler and lower-contrast than the style
  ref, so putting it on top as a second precise adapter fought the style ref
  instead of stabilizing it.

## Why single-adapter paths were acceptable

- `stylecomp` is the closest tonal match: MAD 0.188, saturation 0.298,
  warmth R-B 0.142 versus style ref 0.151. Keep this path.
- `ipa_style` is also close: MAD 0.196, saturation 0.333. Slightly hotter
  highlights (2.5 percent) than `stylecomp`.
- Remaining hand and face artifacts are model-level artifacts. They are not
  fixed by increasing style weight; that would only push tone further away.

## Weighting rules

1. Use one adapter path only. Do not chain `composition precise` on top of
   `style transfer precise` at weight 1.0.
2. In `IPAdapterStyleComposition`, keep composition at 1.0 only when style is
   around 0.75. This combination produced the best measured match.
3. If a chained path is ever retried, cap composition weight at 0.4-0.5 and
   end composition injection before the final denoising steps.
4. Treat `weight_style` as the primary style knob. Sweep 0.65 / 0.75 / 0.85
   with composition fixed; do not change both knobs in one pass.
5. Add explicit tonal anchors to the prompt and negative prompt. "overexposed"
   by itself is not enough.
6. Accept a render only when all gates pass:
   - absolute luminance delta <= 0.05;
   - contrast delta <= 0.05;
   - highlight fraction <= 0.02;
   - shadow fraction <= 0.02;
   - saturation within 0.08 of the style reference;
   - MAD to style reference <= 0.20.
7. Artifact reduction is a separate pass after tone is locked: change steps,
   CFG or seed strategy only after the weighting gate passes.

## I2I extension

The two-stage i2i path separates scene semantics from style: Stage A renders
the scene on one checkpoint, Stage B repaints it on another checkpoint with a
single style-only IPAdapter. Measured on 2026-12-01 pass 1:

- Stage A init luminance 0.4354 and saturation 0.4259, already far from the
  style reference.
- Stage B denoise 0.35-0.55 with style weight 0.75 raised luminance only to
  0.456-0.495 and left saturation 0.478-0.555.

Therefore low denoise preserves init tone instead of transferring style tone.
For i2i, either fix tone in Stage A or raise Stage B denoise to 0.60-0.70 and
style weight to 0.85. Never compensate by adding a composition adapter.
