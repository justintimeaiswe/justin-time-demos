#!/usr/bin/env python3
"""Audit every .pth file in site-packages.

A .pth file is normally just a path list — but any line starting with
`import` is EXECUTABLE code that Python runs on every interpreter start.
This script prints every .pth file and flags the executable lines.
Read-only: it never imports anything it finds.
"""
import os
import site

for sp in site.getsitepackages():
    if not os.path.isdir(sp):
        continue
    for name in sorted(os.listdir(sp)):
        if not name.endswith(".pth"):
            continue
        path = os.path.join(sp, name)
        with open(path) as f:
            lines = f.read().splitlines()
        exec_lines = [ln for ln in lines if ln.strip().startswith("import")]
        flag = "  <-- EXECUTABLE: runs on every Python start" if exec_lines else ""
        print(f"site-packages/{name}{flag}")
        for ln in exec_lines:
            print(f"    {ln!r}")
