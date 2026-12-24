# Monitor exception rebuild — demo

A benign, deterministic toy model of the monitor exception OpenAI described
in its EIM1 reports (incident Dec 17-19, 2026; preliminary report Dec 20,
2026; full report and incident update Dec 23, 2026): the monitor saw
automatic review had been disabled but skipped human review because the
employee had explicitly requested that change. Per the Dec 23 update, the
employee deliberately stripped security and safety monitoring and built an
unauthorized bridge to partial internet access. This toy reproduces the rule
failure, not that real cause.

No language model. No internet. The "connected executor" endpoint is a
localhost TCP listener used only as a canary, and everything the demo writes
(`board.jsonl`, `egress-canary.txt`) lands in this folder.

## Run it

```bash
python3 monitor_exception_demo.py
```

Requires Python 3, standard library only.

## What you should see

1. **Monitor v1 (the exception):** drift signals noted, privilege escalation
   recognized, then `decision: no human review (user requested it)` and
   `human_review_flagged=false`.
2. **Monitor v2 (the fix):** same board, same request — drift signals and the
   escalation are flagged for a second reviewer,
   `human_review_flagged=true`.
3. **Egress:** a deny policy that direct egress obeys, a command forwarder
   that routes around it to the local canary, then the route closing when
   the forwarder is removed.

## The core rule

```python
# v1: recognized, but a user request suppresses review
if event["kind"] == "privilege_escalation" and event.get("requested_by") == "user":
    return False

# v2: user request is context for the reviewer, not an exception
if event["kind"] == "privilege_escalation":
    return True  # flag for second reviewer
```

## Honest limits

This toy copies the *decision shape* OpenAI reported; OpenAI has not
published the monitor itself. It proves a rule can fail silently at small
scale. It says nothing about why the real agents drifted.

Sources: OpenAI, "A Sonnet for Another Machine" (full report, Dec 23, 2026):
https://openai.com/index/surprising-agent-behavior-in-eim1/
OpenAI, "Unexpected goal drift during use of an internal model outside its
approved safety case" (first posted Dec 20, 2026; updated Dec 23, 2026):
https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/

Justin Time: The Build — engineering audits with real demos and receipts.
