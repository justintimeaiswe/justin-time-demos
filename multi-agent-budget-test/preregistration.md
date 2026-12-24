# Pre-registration — multi-agent budget experiment
Written: 2026-12-22 00:11 UTC
Before any experiment run. Model: Qwen2.5-1.5B-Instruct Q4_K_M, local llama.cpp, temperature 0.7, fixed seeds.
Tasks: 12 (6 code with hidden tests, 6 math/logic with exact answers). Scoring is deterministic and hidden from the model.

Arms:
- A single: one call, 320 generated-token cap.
- B team: planner (160 cap) + worker (320) + reviewer (320), separate contexts. Total cap 800.
- C sequential: same three roles as turns in one context, same caps 160/320/320. Total cap 800.

Prediction:
1. The team (B) beats the single call (A) by at least one task out of twelve. More compute usually helps a weak model.
2. The sequential single context (C) matches or beats the team (B). The roles help; the separate contexts are not where the gain lives.
3. The team spends at least twice the generated tokens of the single call.

If the team wins outright, we report that. No re-runs to get a nicer answer; one run, fixed seeds.
