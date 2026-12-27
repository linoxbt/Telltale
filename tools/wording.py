#!/usr/bin/env python3
"""Fail if any prose in the repo uses a banned word. Reads tools/banned-words.txt."""

import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {"tools/banned-words.txt", "AGENTS.md", "LICENSE.txt"}
KINDS = {".md", ".py", ".sh", ".txt", ".yml", ".toml"}
rules = [
    line.strip()
    for line in (ROOT / "tools/banned-words.txt").read_text().splitlines()
    if line.strip() and not line.startswith("#")
]
pattern = re.compile(r"(?<![\w-])(?:" + "|".join(rules) + r")(?![\w-])", re.IGNORECASE)
names = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=ROOT).stdout.split(
    "\n"
)
bad = 0
for name in names:
    if name in SKIP or name.startswith("evidence/") or pathlib.Path(name).suffix not in KINDS:
        continue
    for number, line in enumerate((ROOT / name).read_text(errors="replace").splitlines(), 1):
        for hit in pattern.finditer(line):
            print(f"{name}:{number}: {hit.group(0)}")
            bad += 1
sys.exit(1 if bad else 0)
