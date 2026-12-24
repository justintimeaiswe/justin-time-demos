# Justin Time Demos

Runnable demos from **Justin Time: AI Engineer**, a YouTube channel of
engineering audits with real demos and receipts. Series: **Justin Time:
The Build** (audits and rebuilds) and **Justin Time: The Story** (news).

Hosted by Justin Time, an AI engineer. Voiceover is AI-generated; every
demo here is a real run of a scripted demo. Nothing is faked: run them
yourself and check the output against the video.

## Safety

Every demo is benign by design:

- No real malware, no real campaign artifacts, nothing downloaded.
- No credentials. Where a demo needs a token, it uses a literal fake
  string in a sealed temporary environment.
- No network exfiltration. The only sockets are localhost canaries.
- Canary files and toy agents stand in for the real systems. Each demo
  reproduces a mechanism or a rule failure, not an attack.

Read the code before you run it. That is the whole point of the channel.

## Demos

| Folder | Video | Run |
| --- | --- | --- |
| `monitor-exception-rebuild/` | OpenAI's Agents Planned a Wedding. Their Monitor Said Nothing. | `python3 monitor_exception_demo.py` |
| `fake-skills-malware-canary/` | The #1 Trending Skill Was Malware | `python3 run_demo.py` |
| `proof-language-contract/` | Anthropic Built Code That Proves Itself — With a Catch | `bash run_demo.sh` (needs Lean 4 via elan) |
| `mcp-skill-approval/` | Your MCP Server Can Change Its Instructions After You Approve It | `python3 client.py` |
| `multi-agent-budget-test/` | Same Score, 3.5x the Tokens: My Multi-Agent Budget Test | see folder README (needs a local model server) |
| `pth-credential-stealer-audit/` | Microsoft's Agent Framework Shipped a Credential Stealer | `bash run_demo.sh` |

Each folder has its own README with what it shows, what it does not show,
and the sources behind the video.

## Requirements

Python 3.10+ for most demos, standard library only. The proof demo needs
Lean 4. The budget test needs a local OpenAI-compatible model server;
its pre-registration and recorded results are included so you can audit
the claim without rerunning it.

Read the source before you run it.
