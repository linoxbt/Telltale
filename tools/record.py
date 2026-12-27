#!/usr/bin/env python3
"""Run one Telltale command, keep everything it printed, and write the evidence record.

usage: tools/record.py CASE IMAGE PLUGIN EXPECT [plugin options...]
  EXPECT uses the PIDs in evidence/CASE/truth.txt: "959>965", "970>gone", or "none"
"""

import datetime
import hashlib
import json
import pathlib
import platform
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def judge(rows, expect):
    """Pass means the right pair is labelled COPY and nothing else is."""
    copies = [row for row in rows if row["Label"] == "COPY"]
    pairs = [f"{row['SourcePID']}>{row.get('HolderPID', 'gone')}" for row in copies]
    named = [
        f"{row['SourcePID']} {row['Source']} > "
        + (f"{row['HolderPID']} {row['Holder']}" if "Holder" in row else "gone")
        for row in copies
    ]
    wrong = sum(pair != expect for pair in pairs)
    return pairs == ([] if expect == "none" else [expect]), named, wrong


def main():
    case, image, plugin, expect, *options = sys.argv[1:]
    folder = ROOT / "evidence" / case
    folder.mkdir(parents=True, exist_ok=True)
    base = ["vol", "-q", "-s", "symbols", "-p", "plugins", "-f", image]
    stem = plugin.lower()
    started = time.time()
    text = subprocess.run(
        base + [f"linux.telltale.{plugin}", *options], capture_output=True, text=True, cwd=ROOT
    )
    seconds = round(time.time() - started, 1)
    data = subprocess.run(
        base[:1] + ["-r", "json"] + base[1:] + [f"linux.telltale.{plugin}", *options],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    (folder / f"{stem}.txt").write_text(text.stdout + text.stderr)
    (folder / f"{stem}.json").write_text(data.stdout)
    rows = json.loads(data.stdout[data.stdout.index("[") :])
    passed, named, wrong = judge(rows, expect)
    record = {
        "case": case,
        "plugin": plugin,
        "command": " ".join(["vol", *base[1:], f"linux.telltale.{plugin}", *options]),
        "expected": expect.replace(">", " > "),
        "found": named or ["none"],
        "passed": passed,
        "rows": len(rows),
        "false_copies": wrong,
        "seconds": seconds,
        "image_sha256": sha256(ROOT / image),
        "plugin_sha256": sha256(ROOT / "plugins/linux/telltale.py"),
        "volatility": text.stdout.splitlines()[0].strip(),
        "python": platform.python_version(),
        "recorded_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    (folder / f"{stem}.record.json").write_text(json.dumps(record, indent=2) + "\n")
    print("PASS" if passed else "FAIL", case, plugin, "expected", expect, "found", named or "none")
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
