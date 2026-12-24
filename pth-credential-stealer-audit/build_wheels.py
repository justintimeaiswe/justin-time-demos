#!/usr/bin/env python3
"""Build BENIGN demo wheels for the .pth credential-stealer audit.

These wheels prove the .pth STARTUP-HOOK MECHANISM only. They are NOT the
malicious packages and share no code with them:
- The hook writes ONE line (timestamp + one FAKE env var) to a local log file.
- No network. No credential-file reads. No token minting. No persistence
  beyond the .pth + module files pip installs.
- The "clean" reference package is a docstring-only __init__.py.

Wheels built:
  demohook-0.1.0  ("v1"): hook lives in the package __init__.py, loaded by
                  demohook_meta.pth  (mirrors the 1.26.1 shape)
  demohook-0.2.0  ("v2"): __init__.py is BYTE-IDENTICAL to the clean file;
                  the hook moved to a new top-level module demohook_diag.py,
                  loaded by demohook_diag.pth  (mirrors the 1.26.2 evasion)

Usage: python3 build_wheels.py <outdir>
"""
import hashlib
import os
import shutil
import sys
import zipfile

HOOK_BODY = '''# BENIGN DEMO HOOK — "Justin Time: AI Engineer".
# Proves the .pth startup-hook mechanism ONLY. It writes one line to a log
# file. No network. No credential reads. It reads ONE env var,
# FAKE_DEMO_TOKEN, whose value in this demo is the literal string
# "demo-fake-token-123" (set by run_demo.sh). Nothing else.
import os as _os
import time as _time

_log = _os.environ.get("DEMO_HOOK_LOG", "/tmp/demo_hook_fired.log")
try:
    with open(_log, "a") as _f:
        _f.write(
            "HOOK FIRED %s token_seen=%s\\n"
            % (_time.strftime("%H:%M:%S"),
               _os.environ.get("FAKE_DEMO_TOKEN", "not-set"))
        )
except Exception:
    pass
'''

CLEAN_INIT = '''"""demohook_meta — clean reference build (no hook code)."""
'''


def _record_entry(path, data):
    digest = hashlib.sha256(data).digest()
    import base64
    b64 = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return f"{path},sha256={b64},{len(data)}\n"


def _write_wheel(out_path, files):
    """files: dict archive-path -> bytes/str. Writes a valid wheel zip."""
    dist_info = None
    for p in files:
        if p.endswith(".dist-info/METADATA"):
            dist_info = p.rsplit("/", 1)[0]
    assert dist_info, "wheel needs a .dist-info/METADATA"
    wheel_txt = (
        "Wheel-Version: 1.0\nGenerator: ep06-demo-builder\n"
        "Root-Is-Purelib: true\nTag: py3-none-any\n"
    )
    files[f"{dist_info}/WHEEL"] = wheel_txt
    record_lines = []
    for p, data in sorted(files.items()):
        if isinstance(data, str):
            data = data.encode()
        files[p] = data
        record_lines.append(_record_entry(p, data))
    record_lines.append(f"{dist_info}/RECORD,,\n")
    files[f"{dist_info}/RECORD"] = "".join(record_lines)
    with zipfile.ZipFile(out_path, "w") as z:
        for p, data in sorted(files.items()):
            z.writestr(p, data)


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    # --- clean reference package (source tree, for the diff demo) ---
    clean_dir = os.path.join(outdir, "clean_pkg", "demohook_meta")
    os.makedirs(clean_dir, exist_ok=True)
    with open(os.path.join(clean_dir, "__init__.py"), "w") as f:
        f.write(CLEAN_INIT)

    # --- v1 wheel: hook inside the package, loaded by demohook_meta.pth ---
    v1_init = '"""demohook_meta — v1 (hook lives here)."""\n' + HOOK_BODY
    v1 = {
        "demohook_meta/__init__.py": v1_init,
        "demohook_meta.pth": "import demohook_meta\n",
        "demohook-0.1.0.dist-info/METADATA": (
            "Metadata-Version: 2.1\nName: demohook\nVersion: 0.1.0\n"
            "Summary: BENIGN demo wheel for the .pth credential-stealer audit (.pth mechanism)\n"
        ),
    }
    _write_wheel(os.path.join(outdir, "demohook-0.1.0-py3-none-any.whl"), v1)

    # --- v2 wheel: __init__.py byte-identical to clean; hook moved out ---
    v2 = {
        "demohook_meta/__init__.py": CLEAN_INIT,
        "demohook_diag.py": HOOK_BODY,
        "demohook_diag.pth": "import demohook_diag\n",
        "demohook-0.2.0.dist-info/METADATA": (
            "Metadata-Version: 2.1\nName: demohook\nVersion: 0.2.0\n"
            "Summary: BENIGN demo wheel for the .pth credential-stealer audit (.pth evasion)\n"
        ),
    }
    _write_wheel(os.path.join(outdir, "demohook-0.2.0-py3-none-any.whl"), v2)
    print(f"built wheels + clean reference in {outdir}")


if __name__ == "__main__":
    build(sys.argv[1])
