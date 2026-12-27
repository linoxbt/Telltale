#!/usr/bin/env python3
"""Proof that a leftover page is a copy: put it beside the live process's own bytes.

usage: tools/bytes.py CASE IMAGE SOURCE_PID     writes evidence/CASE/bytes.txt
"""

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
case, image, pid = sys.argv[1:4]
base = ["vol", "-q", "-r", "json", "-s", "symbols", "-p", "plugins", "-f", image]

with tempfile.TemporaryDirectory() as folder:
    run = [*base[:1], "-o", folder, *base[1:]]
    out = subprocess.run(
        [*run, "linux.telltale.Leftovers", "--dump"], capture_output=True, text=True, cwd=ROOT
    ).stdout
    row = next(r for r in json.loads(out[out.index("[") :]) if str(r["SourcePID"]) == pid)
    address = row["FirstSourceAddress"]
    copy = (pathlib.Path(folder) / row["File output"]).read_bytes()[:4096]
    subprocess.run([*run, "linux.proc.Maps", "--pid", pid, "--dump"], capture_output=True, cwd=ROOT)
    for path in pathlib.Path(folder).glob("pid.*.vma.*.dmp"):
        start, end = (int(value, 16) for value in path.name.split(".vma.")[1][:-4].split("-"))
        if start <= address < end:
            with open(path, "rb") as handle:
                handle.seek(address - start)
                live = handle.read(4096)

same = sum(a == b for a, b in zip(copy, live))
first = next(
    n
    for n in range(0, 4096 - 64, 16)
    if copy[n : n + 64] == live[n : n + 64] and len(set(copy[n : n + 64])) > 20
)
lines = [
    f"case {case}, source pid {pid}, source address {address:#x}",
    f"{same} of 4096 bytes identical",
    "",
]
lines.append(f"{'offset':8}{'leftover page (no owner)':50}live process memory")
for n in range(first, first + 64, 16):
    lines.append(f"{n:<8x}{copy[n : n + 16].hex(' '):50}{live[n : n + 16].hex(' ')}")
text = "\n".join(lines) + "\n"
(ROOT / "evidence" / case / "bytes.txt").write_text(text)
print(text)
