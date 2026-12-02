# Local model choice for the finale

Measured on the demo laptop on 2 December 2026. Everything here is native Ollama, no cloud.

## The machine

| | |
|---|---|
| GPU | RTX 4050 Laptop, 6.0 GiB, 5.0 GiB usable — **this is what should run the model** |
| iGPU | AMD Radeon 880M, 8–9 GiB shared — Ollama falls back to this if you let it |
| RAM | 23.1 GB |
| CPU | Ryzen AI 9 365, 10 cores / 20 threads |
| Ollama | 0.34.4 (0.40.19 available) |

**Ollama was quietly using the iGPU.** The server log shows
`failure during llama-server GPU discovery ... CUDA GPU discovery watchdog timed out` and then
`selecting single GPU ... library=ROCm name=ROCm0 description="AMD Radeon(TM) 880M Graphics"`.
`ollama ps` still says `100% GPU`, so it looks fine — but `nvidia-smi` shows 0 MiB and the RTX 4050
sits idle. It is a race: sometimes CUDA discovery wins (`library=CUDA ... RTX 4050`), most times the
watchdog fires first and ROCm takes the model.

**The fix is to hide the iGPU.** ROCm is only reached through HIP, so:

```powershell
setx HIP_VISIBLE_DEVICES -1
setx ROCR_VISIBLE_DEVICES -1
```

then restart Ollama. That leaves CUDA as the only backend and it is deterministic. Measured on the
same 4B model, warm:

| Backend | Generation | Resident | `nvidia-smi` during a query |
|---|---|---|---|
| ROCm, Radeon 880M iGPU | 21 tok/s | 3.3 GB | 0 MiB, 0 % |
| CUDA, RTX 4050 | **51 tok/s** | 3.9 GB | 3.9 GB used, ~85 % |

So the card was not slow, it was unused: **2.4× the throughput once it is selected.**

## Measured, same three SOP questions through the real `/api/sop/ask`

Temperature 0.1, `num_ctx` 4096, model warm, seeded demo SOPs.

| Model | Size | tok/s | Answer latency | Correct |
|---|---|---|---|---|
| `qwen2.5:3b` (current default) | 1.9 GB | 79–82 | 2.7–4.4 s | **1 / 6** (two runs) |
| `qwen3.5:4b-q4_K_M` (pulled) | 3.3 GB | 51 | 3.0–4.3 s | **6 / 6** (two runs) |

Judge-visible latency is the same (~3 s) because retrieval and prompt processing dominate a short
answer; the faster card buys headroom, not wall-clock. It matters when a question pulls a long
context or two models are resident.

The questions, from the seeded *Claims and Payments SOP*:

1. "Who approves a refund of Rs 5,000?" → Team Lead (₹2,001–10,000)
2. "What should I do if a claim document is missing a signature?" → Pending – Docs, MSG-04, follow-up 2 working days
3. "When should a payment be put on hold?" → bank details changed in 30 days, or >5% off the PO

`qwen2.5:3b` answered one of the six attempts. On the other five it returned `found=false` and pushed
a question the document answers into the Needs-lead list — including the signature question it got
right on the first run, so the failure is not even stable. In front of judges that is the worst
failure mode the product has: it refuses work the SOP clearly covers.

`qwen3.5:4b` answered all six, with the right source document, at the same latency. Its answers also
came back already point-wise.

**Thinking mode is the trap.** Qwen3.5 reasons by default: the same question took **131 s and
2,646 tokens** before the visible answer. `app/llm.py` already disables it:

```python
if LLM_MODEL.startswith("qwen3"):
    body["think"] = False
```

So keep the model name starting with `qwen3`. If you rename a build, that line silently stops
matching and the demo goes from 3 s to 2 minutes per question.

## What fits

| Model | Download | Verdict |
|---|---|---|
| `qwen3.5:4b-q4_K_M` | 3.3 GB | **recommended** — measured, 3.9 GB resident with 8K context |
| `qwen3.5:4b-q8_0` | 5.2 GB | does not fit — ~5.8 GB resident against 5.0 GiB free |
| `qwen3.5:9b-q4_K_M` | 6.6 GB | 4050 no; the iGPU takes it, expect ~half speed |
| `qwen3.5:27b-q4_K_M` | 17 GB | no |
| `gemma4:12b-it-qat` | 7.2 GB | no |

If a judge asks "can it run a bigger model?", the honest answer is: the 4B is the largest that fits
entirely in the 4050's 5 GiB, and it already gets every test question right — a bigger model would
buy vocabulary, not correctness, and would cost speed.

## The bigger trap: Docker has no GPU

`docker-compose.yml` defines an `ollama` service with no GPU reservation, so inside Docker the
model runs on the **CPU** even though the laptop has a GPU. That is several times slower than the
51 tok/s measured here.

Two ways to demo:

1. **Native (recommended).** `ollama serve` on the host + `uvicorn app.main:app --port 8000`.
   Fastest, no container, nothing to break.
2. **Docker app, host model.** `docker compose up` with `OLLAMA_URL=http://host.docker.internal:11434`
   and the bundled `ollama` service not started. The compose file already documents this override.

Docker stays the way testers run it. It is not the way to present.

## Switch, verify, warm

```dotenv
# .env
LLM_MODEL=qwen3.5:4b-q4_K_M
```

Then restart the app and check `/api/sop/status` shows the model as online with the new name.

**Warm it before presenting.** The first request after a model or context-size change pays the
load: 10 s warm-from-page-cache, up to 70 s if the weights have to come off disk. One throwaway
question at setup turns the first judge question into a 3-second answer.

## Check the card before you present

`ollama ps` says `100% GPU` whether the model is on the RTX 4050 or the Radeon iGPU, so it proves
nothing. Ask the card instead, while a question is running:

```powershell
nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv
```

Expect ~3.9 GB used and 60–90 % utilisation. **0 MiB means Ollama is on the iGPU** — re-apply the
two `setx` lines above and restart Ollama.

One more thing worth knowing: if a kill leaves an orphaned runner behind, two `llama-server.exe`
processes share the 6 GB and VRAM creeps to 5.8 GB. `Get-Process llama-server | Stop-Process` and
restart clears it.

Keep `qwen2.5:3b` pulled. Switching back is one env var and a restart, no download, if anything
misbehaves on the day.
