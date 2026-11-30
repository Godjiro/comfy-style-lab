# Model Routing Guide for OpenCode (Pollinations)

Purpose: pick the right model for the job in one glance.
All models are available through the Pollinations provider; no API keys in this file.

---

## Quick decision tree

```
START: What is the task?
|
|-- DEEP RESEARCH / multi-source synthesis / long-form analysis
|   +-- USE: nvidia/nemotron-3-ultra
|       Reasoning: high, max-tokens 6000+, stream off
|
|-- MCP / ComfyUI workflows / code generation / debugging
|   +-- USE: tencent/hy4-flash
|       Fast, tool-use capable, 524k context
|
|-- SYNTHESIS / summarisation / report writing from supplied sources
|   +-- USE: z-ai/glm-5.3-flash
|       Concise, structured output, 1M context
|
|-- QUICK CODING / refactoring / small edits / one-file tasks
|   |-- openai/gpt-5.4-nano    (very fast, 32k out)
|   |-- openai/gpt-5.3-codex   (code-tuned, 400k ctx)
|   +-- moonshotai/kimi-k2.6    (balanced, 262k ctx)
|
|-- IMAGE GENERATION / style transfer prompts
|   +-- USE: Pollinations plugin tool `generate_image`
|       Model: black-forest-labs/flux.1-schnell
|       Cost: ~0.002 USD/image, no extra model switch
|
|-- VIDEO / AUDIO (requires paid balance - currently blocked)
|   +-- NOT AVAILABLE (Quest balance only, no top-up from RU)
|
+-- GENERAL CHAT / fallback
    +-- opencode/big-pickle (default)
```

---

## Detailed model cards

| Model ID | Best for | Context | Max out | Tool call | Notes |
|---|---|---|---|---|---|
| `nvidia/nemotron-3-ultra` | Deep research, multi-step reasoning, long reports | 262k | 32k | Yes | Use `reasoning: high`, `--max-tokens 6000` via CLI |
| `tencent/hy4-flash` | MCP, ComfyUI, coding, agentic tool use | 524k | 32k | Yes | Primary workhorse for technical tasks |
| `z-ai/glm-5.3-flash` | Synthesis, structured summaries, report assembly | 1M | 32k | Yes | Best when you already have sources |
| `openai/gpt-5.4-nano` | Quick edits, tiny tasks, low latency | 400k | 32k | Yes | Cheap & fast |
| `openai/gpt-5.3-codex` | Code-heavy sessions, repo-wide changes | 400k | 32k | Yes | Codex-tuned |
| `moonshotai/kimi-k2.6` | Balanced general + code, long context | 262k | 32k | Yes | Good fallback |
| `mistralai/mistral-large-4` | Multilingual, reasoning, large context | 524k | 32k | Yes | Strong non-English |
| `google/gemini-4-neon` | Long-context reading, multimodal input | 1M | 32k | Yes | If you need >500k ctx |
| `opencode/big-pickle` | Default, chat, fallback | 400k | 32k | Yes | OpenCode native, free |

---

## How to switch in OpenCode

### Per session (TUI)
```
/model
-> pollinations
-> nvidia/nemotron-3-ultra
```

### One-off CLI
```powershell
opencode --model pollinations/nvidia/nemotron-3-ultra
```

### Pollinations CLI (for scripts / async research)
```powershell
$polli = 'C:\Users\user\.local\share\pollinations-cli\node_modules\.bin\polli.cmd'
Get-Content prompt.txt | & $polli gen text --model nvidia/nemotron-3-ultra --reasoning high --max-tokens 6000 --no-stream --output out.txt
```

---

## Tavily web research + Nemotron pipeline (tested 2026-11-30)

```powershell
# 1. Deep research (async, 20 sources, ~47 s)
$tvly = 'C:\Users\user\.local\share\tavily-cli\node_modules\.bin\tvly.cmd'
& $tvly research "Your topic" --model mini --no-wait --json --output research.json

# 2. Build prompt from research.json (see build_prompt.js)

# 3. Synthesize with Nemotron
Get-Content prompt.txt | & $polli gen text --model nvidia/nemotron-3-ultra --reasoning high --max-tokens 6000 --no-stream --output synthesis.txt
```

---

## Cost / budget notes

- All text models above: **free on Quest balance** (pollen credits)
- Image generation: `black-forest-labs/flux.1-schnell` ~ 0.002 USD/image (pollen)
- Video / paid models: **require paid balance ($0.05+), not available from RU**
- Current pollen balance: ~2.24 (after tests)
- `key_budget`: ~4.99 USD equivalent

---

## Files created during testing

- `C:\Users\user\AppData\Local\Temp\opencode\style_transfer_research.json` - Tavily research output
- `C:\Users\user\AppData\Local\Temp\opencode\nemotron_style_transfer_full.txt` - Nemotron synthesis
- `E:\AI\Comfy\DaylyArt\model_selection_research_notes.md` - Accumulated findings (ASCII-only)
- `E:\AI\Comfy\DaylyArt\model_routing_guide.md` - This file

---

## Maintenance

Run periodically to refresh free model list:
```powershell
python C:\VideoAI\scripts\update_free_models.py
```

Update this guide when:
- New Pollinations models appear
- Quest balance policies change
- You find a better model for a category

---

Last updated: 2026-11-30
Tested models: nemotron-3-ultra, hy4-flash, glm-5.3-flash, gpt-5.4-nano, gpt-5.3-codex, kimi-k2.6, mistral-large-4, big-pickle