#!/usr/bin/env python3
"""Write evidence/proofs/lifetime.md from the Leftovers records: how many copied pages
Leftovers verified for the .NET source before the copy, and 1, 10 and 60 minutes after it.

usage: tools/lifetime.py
"""

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence"

# Captures from one boot share PIDs, so each row is one boot.
BOOTS = [
    ("Boot 1", ["before", "exited-dotnet-1m", "exited-dotnet-10m", "exited-dotnet-60m"]),
    ("Boot 2", ["before-b2", "exited-dotnet-1m-b2", "exited-dotnet-10m-b2", None]),
    ("Boot 3", ["before-b3", "exited-dotnet-1m-b3", "exited-dotnet-10m-b3", None]),
    ("Pressure", [None, None, None, None, "pressure"]),
    ("Debugger", [None, None, None, None, "debugger"]),
]
COLUMNS = ["Before the copy", "1 minute", "10 minutes", "60 minutes", "After the copy"]


def source_pid(case):
    """The copied .NET process: named by the lab's truth line, or found in the process list."""
    truth = (EVIDENCE / case / "truth.txt").read_text()
    found = re.search(r"^LAB-TRUTH .*\bsource=(\d+)", truth, re.M)
    if found:
        return int(found.group(1))
    found = re.search(r"^LAB-PS\s+(\d+)\s+dotnet\s", truth, re.M)
    return int(found.group(1)) if found else None


def cell(case):
    if case is None:
        return ""
    path = EVIDENCE / case / "leftovers.json"
    if not path.exists():
        return "not recorded"
    pid = source_pid(case)
    rows = [row for row in json.loads(path.read_text()) if row["SourcePID"] == pid]
    if not rows:
        return f"[no row](../{case}/leftovers.txt)"
    row = rows[0]
    return f"[{row['Label']}, {row['Verified']} verified](../{case}/leftovers.txt)"


def main():
    lines = [
        "# How long leftovers last",
        "",
        "Verified pages that Leftovers found for the .NET source, from each case's",
        "`leftovers.json`. Leftovers says COPY at 8 or more verified pages when at least half",
        "of them sit at the same offset in their page. Each link opens the full output.",
        "No row means Leftovers verified no page from the source.",
        "Written by `tools/lifetime.py`; do not edit by hand.",
        "",
        "| | " + " | ".join(COLUMNS) + " |",
        "|---" * (len(COLUMNS) + 1) + "|",
    ]
    for name, cases in BOOTS:
        cases = cases + [None] * (len(COLUMNS) - len(cases))
        lines.append(f"| {name} | " + " | ".join(cell(case) for case in cases) + " |")
    out = EVIDENCE / "proofs" / "lifetime.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
