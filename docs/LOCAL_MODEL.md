# Local model choice for the finale

Measured on the demo laptop on 2 December 2026. Everything here is native Ollama, no cloud.

## The machine

| | |
|---|---|
| GPU | RTX 4050 Laptop, 6 GB — **not being used** (see below) |
| iGPU | AMD Radeon 880M, **6.4 GiB available** — this is what Ollama actually uses |
| RAM | 23.1 GB |
| CPU | Ryzen AI 9 365, 10 cores / 20 threads |
| Ollama | 0.34.4 (0.40.19 available) |

**Ollama fell back to the iGPU.** The server log shows
`failure during llama-server GPU discovery ... CUDA GPU discovery watchdog timed out`, then
`selecting single GPU ... library=ROCm name=ROCm0 description="AMD Radeon(TM) 880M Graphics"`,
and `ollama ps` reports `100% GPU` with 2.4–3.3 GB resident.

That is fine, and it changes the sizing question. The limit is not 6 GB of VRAM — it is the
**6.4 GiB the iGPU reports** out of shared memory. A model under ~5.5 GB stays fully on the GPU;
anything larger spills to CPU and roughly halves.

## Measured, same three SOP questions through the real `/api/sop/ask`

Temperature 0.1, `num_ctx` 4096, model warm, seeded demo SOPs.

| Model | Size | tok/s | Answer latency | Correct |
|---|---|---|---|---|
| `qwen2.5:3b` (current default) | 1.9 GB | 27–30 | 3.3–4.4 s | **1 / 3** |
| `qwen3.5:4b-q4_K_M` (pulled) | 3.3 GB | ~21 | 3.0–4.3 s | **3 / 3** |

The questions, from the seeded *Claims and Payments SOP*:

1. "Who approves a refund of Rs 5,000?" → Team Lead (₹2,001–10,000)
2. "What should I do if a claim document is missing a signature?" → Pending – Docs, MSG-04, follow-up 2 working days
3. "When should a payment be put on hold?" → bank details changed in 30 days, or >5% off the PO

`qwen2.5:3b` answered only #2. On #1 and #3 it returned `found=false` and pushed a question the
document answers into the Needs-lead list. Repeated twice, same result. In front of judges that is
the worst failure mode the product has: it refuses work the SOP clearly covers.

`qwen3.5:4b` answered all three, with the right source document, at the same latency. Its answers
also came back already point-wise.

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
| `qwen3.5:4b-q4_K_M` | 3.3 GB | **recommended** — measured, fully on GPU |
| `qwen3.5:4b-q8_0` | 5.2 GB | fits, better precision, slower |
| `qwen3.5:9b-q4_K_M` | 6.6 GB | just over the 6.4 GiB budget, expect ~half speed |
| `qwen3.5:27b-q4_K_M` | 17 GB | no |
| `gemma4:12b-it-qat` | 7.2 GB | no |

If a judge asks "can it run a bigger model?", the honest answer is: yes, 9B runs today on this
laptop with a small CPU offload, at roughly half the speed — and the 4B already answers in 3
seconds, so the bottleneck is retrieval, not the model.

## The bigger trap: Docker has no GPU

`docker-compose.yml` defines an `ollama` service with no GPU reservation, so inside Docker the
model runs on the **CPU** even though the laptop has a GPU. That is several times slower than the
21 tok/s measured here.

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
load: 40–70 s on this laptop. One throwaway question at setup turns the first judge question into
a 3-second answer.

Keep `qwen2.5:3b` pulled. Switching back is one env var and a restart, no download, if anything
misbehaves on the day.
