# Toy proof — the clamp demo from the video

A toy-scale reproduction of Rattle's contract idea in Lean 4. This is
**not** Rattle: the full Rattle bootstrap takes 4–6 hours on 12 cores /
32 GiB per Anthropic's docs, so the video audits those docs and runs
this small version instead. Real runs of a scripted demo.

## Run it

Install Lean 4 via [elan](https://lean-lang.org/), then one command:

```bash
bash run_demo.sh
```

Expected (verified 2026-12-22, Lean 4.37.1):

| File | Contract | Code | Result |
|---|---|---|---|
| `StrongBroken.lean` | result never exceeds the limit | broken (`x + 1`) | **rejected, exit=1** (`omega could not prove the goal`) |
| `WeakBroken.lean` | result is merely positive | same broken code | passes, exit=0 |
| `StrongGood.lean` | result never exceeds the limit | fixed (`min limit x`) | passes, exit=0 |

The point: the checker behaved consistently in every run. The weak
contract asked for almost nothing — a proof is only as good as what
you asked it to prove. That is the seam the video audits in Rattle
itself: the backend from MIR to machine code is proved, while the
frontend that produces the MIR, the AnTT kernel/elaborator, and the
machine model's match to real hardware are trusted or tested, not
proved (Rattle threat model, Dec 17, 2026).

Try it: weaken `StrongGood.lean`'s theorem to `0 < clampGood limit x`
and watch a wrong clamp sail through. Then read the contract like an
adversary.
