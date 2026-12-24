# Same Score, 3.5x the Tokens — experiment code

The pre-registered three-arm budget test from the video. One Python
file, one small local model, deterministic hidden scoring, every token
counted — prompt re-reads included.

- **Arm A — single:** one call, 320 generated-token cap.
- **Arm B — team:** planner (160 cap) + worker (320) + reviewer (320),
  each in a fresh context. Total generated cap 800.
- **Arm C — sequential:** the same three roles as turns in one
  context, same caps (160/320/320). B vs C is the matched pair.

12 tasks: 6 code tasks scored by hidden tests, 6 math tasks scored
against exact answers (the answer must end with a `FINAL: <number>`
line — format drops count as wrong under strict scoring, which is
itself one of the findings).

## Before you run it: write your prediction

`preregistration.md` is the prediction written before the original
run (its SHA-256 is printed at the top of every run). Replace it with
your own prediction first — that is the whole point of the exercise.
Keep a copy of the original if you want to compare; the original hash
is `7f575a4316a82c028f7ce0101e0c89442d6b8e6179a94e2916a176b04e2632e3`.

## Run it

You need a local model server. The original run used
Qwen2.5-1.5B-Instruct (Q4_K_M GGUF) served by llama.cpp — **you have
to download the model weights yourself**, plus llama.cpp:

- Model: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF
- llama.cpp: https://github.com/ggml-org/llama.cpp

```bash
# terminal 1: serve the model (rename the .gguf to qwen.gguf or adjust)
llama-server -m qwen.gguf --port 8911 -c 4096

# terminal 2: run the three arms (12 tasks x 3 arms)
python3 experiment.py
```

Requires Python 3, standard library only. The script talks to
`http://127.0.0.1:8911/v1/chat/completions` and reads token counts
from the server's usage fields. Temperature 0.7, fixed seeds. The
original run took about 13 minutes of wall time on a laptop-class
CPU; yours will differ. Nothing leaves your machine.

**Warning:** the run overwrites `results.json` in this folder. The
shipped `results.json` is the original run's output — copy it aside
first if you want to keep it for comparison.

## What the original run got

Strict scoring: single 4/12 (2,067 total tokens), team 4/12 (7,163
total tokens — 3.47x total, 1.71x generated), sequential 3/12 (9,718
total tokens). Counting content instead of the FINAL-line format:
single 6, team 7, sequential 6. The pre-registered prediction (team
beats single; sequential matches team; team spends at least 2x
generated tokens) was mostly wrong on all three counts.

Your model, quantization, and hardware will give different numbers.
The method — matched generated-token caps, prompt re-reads in the
ledger, prediction written first — is the deliverable.

## Honest limits

12 tasks on a 1.5B-parameter local model illustrates the
budget-matching method; it settles nothing about frontier systems.
The single-call arm had a smaller generated cap (320) than the team
and sequential arms (800) by design — the matched comparison is team
vs sequential. Total tokens include prompt re-reads with no
prompt-cache discount. One run, fixed seeds, no re-runs for a nicer
answer.
