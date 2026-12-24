# Microsoft's Agent Framework Shipped a Credential Stealer — demo code

The benign demo from the video. It proves the `.pth` startup-hook
mechanism only: a harmless wheel drops a 28-byte `.pth` file whose
single import line runs on every Python start, with no import in
your code. The hook writes one line to a local log and reads one
fake env var (`FAKE_DEMO_TOKEN`). No network, no credential-file
reads, no token minting. The real poisoned releases were never
installed and the real payload was never run.

## Files

- `audit_pth.py` — read-only check: lists every `.pth` file in
  site-packages and flags lines starting with `import` (executable
  on every Python start). It never imports what it finds.
- `build_wheels.py` — builds the two benign wheels: `demohook`
  0.1.0 (hook in the package, loaded by `demohook_meta.pth`) and
  0.2.0 (init file byte-identical to the clean reference, hook
  moved to a new module — the diff-evasion shape).
- `run_demo.sh` — the full scripted demo: sealed venvs, fake
  credentials only.

## Run it

```bash
bash run_demo.sh
```

Requires Python 3 with `venv`, plus `unzip` for the diff step.
Everything runs locally in `./sandbox/` (created by the script);
pip installs use `--no-index` against the locally built wheels, so
nothing is downloaded. Expected beats:

1. `python --version` leaves the hook log empty (it exits before
   site processing); `python -c` with no import fires the hook.
2. The 0.2.0 wheel's init file diffs identical to clean, and the
   hook still fires under its new name.
3. `audit_pth.py` flags `demohook_meta.pth` as EXECUTABLE.
4. Removing the hook files with shell tools (never
   `pip uninstall` — that starts Python and runs the hook once
   more) leaves the log empty.

## Check your own machine

```bash
python3 audit_pth.py
```

If you suspect you installed `agent-framework` 1.26.1 or 1.26.2,
do not run Python in that environment at all — use shell tools
and follow Microsoft's notice (linked in the video description).
Checked Dec 21, 2026, that notice still said pin
`agent-framework==1.26.0` and hold, even though newer releases
had since shipped; re-check it before acting on the pin.

## Honest limits

Toy model, real bytes. The real payload harvested environment
variables and credential files, read other processes'
environments, minted fresh Azure/OIDC tokens, and posted one
compressed JSON document to a webhook.site address. None of that
is reproduced here — only the startup-hook doorway it used.
