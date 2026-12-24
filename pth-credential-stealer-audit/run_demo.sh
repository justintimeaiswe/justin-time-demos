#!/usr/bin/env bash
# Benign .pth mechanism demo — sealed venvs, fake token only.
# Nothing here installs the real poisoned releases, touches real
# credentials, or makes any network call. The hook writes one line
# to a local log file and reads one fake env var.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
SB="$HERE/sandbox"
mkdir -p "$SB"
export DEMO_HOOK_LOG="$SB/hook-fired.log"
export FAKE_DEMO_TOKEN="demo-fake-token-123"

echo "================ 1. sealed sandbox: fake credentials only ================"
python3 --version
python3 "$HERE/build_wheels.py" "$SB/wheels"
ls "$SB/wheels"
echo "FAKE_DEMO_TOKEN=<fake demo value>"
echo "hook log: $DEMO_HOOK_LOG"
echo
echo "================ 2. demo 1: the hook fires with no import ================"
python3 -m venv "$SB/venv_a"
"$SB/venv_a/bin/pip" install -q --no-index "$SB/wheels/demohook-0.1.0-py3-none-any.whl"
echo "installed benign demohook 0.1.0 (v1 shape)"
SP_A="$("$SB/venv_a/bin/python" -c 'import site; print(site.getsitepackages()[0])')"
ls "$SP_A" | grep -E "pth|demohook"
echo "--- the hook file, all 28 bytes of it: ---"
cat "$SP_A/demohook_meta.pth"
: > "$DEMO_HOOK_LOG"
echo "--- first: python --version. Watch the log stay empty: ---"
"$SB/venv_a/bin/python" --version
wc -l < "$DEMO_HOOK_LOG"
echo "(zero lines — --version exits before site runs. Now anything real:)"
"$SB/venv_a/bin/python" -c "print('no import of demohook here')"
cat "$DEMO_HOOK_LOG"
echo
echo "================ 3. demo 2: the evasion — v2 restores the clean file ================"
diff "$SB/wheels/clean_pkg/demohook_meta/__init__.py" <(unzip -p "$SB/wheels/demohook-0.2.0-py3-none-any.whl" demohook_meta/__init__.py) && echo "IDENTICAL: v2 __init__.py == clean file (diff finds nothing)"
python3 -m venv "$SB/venv_b"
"$SB/venv_b/bin/pip" install -q --no-index "$SB/wheels/demohook-0.2.0-py3-none-any.whl"
echo "installed benign demohook 0.2.0 (v2 shape)"
SP_B="$("$SB/venv_b/bin/python" -c 'import site; print(site.getsitepackages()[0])')"
ls "$SP_B" | grep -E "pth|demohook"
echo "--- the new hook file, under a new name: ---"
cat "$SP_B/demohook_diag.pth"
: > "$DEMO_HOOK_LOG"
"$SB/venv_b/bin/python" -c "print('still no import')"
cat "$DEMO_HOOK_LOG"
echo
echo "================ 4. demo 3: the detection — audit the .pth files ================"
python3 -m venv "$SB/venv_c"
"$SB/venv_c/bin/pip" install -q --no-index "$SB/wheels/demohook-0.1.0-py3-none-any.whl"
"$SB/venv_c/bin/python" "$HERE/audit_pth.py"
echo "--- installed version check: ---"
"$SB/venv_c/bin/pip" list 2>/dev/null | grep demohook
echo
echo "================ 5. cleanup: remove the hook, rebuild clean ================"
echo "--- remove with shell tools. Never pip uninstall: that starts Python, which runs the hook once more. ---"
SP_C="$("$SB/venv_c/bin/python" -c 'import site; print(site.getsitepackages()[0])')"
rm -rf "$SP_C/demohook_meta" "$SP_C/demohook_meta.pth" "$SP_C/demohook-0.1.0.dist-info"
: > "$DEMO_HOOK_LOG"
"$SB/venv_c/bin/python" -c "print('clean run')"
wc -l < "$DEMO_HOOK_LOG"
echo "(log is empty — the hook is gone)"
