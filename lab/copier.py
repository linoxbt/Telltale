"""Lab copier: reads one lab process's memory, then idles or exits.

usage: copier.py stay|exit NAME
NAME must match a program under /opt/lab. Nothing else is touched and nothing is sent anywhere.
It reads memory the way published 2026 malware does, so Telltale has a known answer to find.
"""

import os
import re
import sys
import time

mode, name = sys.argv[1], sys.argv[2].encode()
target = None
for entry in filter(str.isdigit, os.listdir("/proc")):
    if int(entry) == os.getpid():
        continue
    try:
        with open(f"/proc/{entry}/cmdline", "rb") as handle:
            command = handle.read()
    except OSError:
        continue
    if (
        b"/opt/lab/" in command
        and name in command
        and b"copier.py" not in command
        and b"systemd-run" not in command
    ):
        target = entry
held, total = [], 0
with open(f"/proc/{target}/maps") as maps:
    regions = [line.split() for line in maps]
with open(f"/proc/{target}/mem", "rb", 0) as memory:
    for fields in regions:
        start, end = (int(value, 16) for value in fields[0].split("-"))
        if fields[1][0] != "r" or end - start > 256 << 20:
            continue
        try:
            memory.seek(start)
            data = memory.read(end - start)
        except (OSError, OverflowError, ValueError):
            continue
        total += len(data)
        if mode == "stay" and "w" in fields[1] and fields[4] == "0":
            held.append(data)
        re.findall(rb"(?:ghs_|tok_)[0-9a-f]{32,36}", data)
with open("/dev/ttyS0", "w") as serial:
    serial.write(f"LAB-TRUTH copier={os.getpid()} source={target} read={total} mode={mode}\n")
if mode == "stay":
    time.sleep(10**6)
