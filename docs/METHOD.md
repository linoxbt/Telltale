# How Telltale works

Telltale is two Volatility 3 plugins in one file, `plugins/linux/telltale.py`. Both read memory
only through Volatility's layers and work on Linux x86-64 captures.

## The idea

Linux loads every process at random addresses. A process's memory is full of pointers to other
places inside itself, so those pointers act like a serial number for that process. When memory is
copied, the pointers come with it. A page that holds several pointers into process A, found in some
other process or in memory nobody owns, is a copy of A's memory.

## Holders: who is holding a copy

1. List every process and its private memory: the writable ranges that are not backed by a file,
   such as heaps and stacks. Ranges that overlap between processes are dropped, because a forked
   child shares its parent's layout and would match both.
2. Read every page of each process's private memory that is in RAM. For each page, count the
   8-byte values that fall inside another process's private ranges. A value that falls anywhere
   inside the page's own process is ignored.
3. A page counts when at least 4 values point into one other process (`MIN_POINTERS`).
4. A holder is labelled COPY when it has at least 16 such pages from one source (`COPY_PAGES`).
   Fewer pages give TRACE.

## Leftovers: whose memory was copied, after the copier is gone

1. Read every physical page that no process maps. That is freed memory the kernel has not reused
   yet.
2. Find the source each page points into, as Holders does.
3. Verify the match. Leftovers searches the live source's private memory for 32-byte pieces of
   the page (`CHUNK`). A piece is searched for only when it holds at least 15 distinct byte values
   (`MIN_DISTINCT`), so runs of zeros and other common patterns cannot match by chance. A page is
   verified when at least 8 of its pieces agree on one place in the source (`MIN_CHUNKS`), and
   that place is not at the start of a page. A match at the start of a page is what fork() leaves
   behind, not a copy.
4. A source is labelled COPY when at least 8 pages are verified (`COPY_VERIFIED`) and at least
   half of them sit at the same offset inside their page. A copy made with one read keeps that
   offset steady. Fewer verified pages give TRACE.

## Why 4 GB

Values below 4 GB are ignored (`LOW`). An ordinary 32-bit number, such as a length or a counter,
looks the same as an address down there. Python's heap sits below 4 GB on these machines, so
without the rule, ordinary numbers would point into Python processes.
`evidence/proofs/low-address.txt` runs Holders on all 18 captures twice: once from a copy of the
plugin with `LOW = 0x10000` and once with the real plugin. Without the rule, Holders printed 33
false TRACE rows on 11 captures. With it, Holders printed only the true copy. Neither printed a false
COPY.

The thresholds are in the first lines of the plugin. None was changed to make a capture pass.

## What it cannot do

- Leftovers needs a capture within minutes of the copy. The source keeps writing to its own
  memory, so after a while the leftover pages no longer match it and cannot be verified.
  `evidence/proofs/lifetime.md` shows the counts.
- Neither plugin says why memory was copied. Debuggers and crash reporters copy memory too. The
  debugger case shows this: gdb's core file is labelled COPY.
- Leftovers names the source, never the copier, because the copier has exited.
- Nothing works when the source has exited as well, or when the copy was encrypted or compressed.

## The lab

Every capture comes from a throwaway Ubuntu 24.04 virtual machine started by `lab/run.sh`. QEMU
runs it without KVM. Two QEMU options are needed:

- `la57=off`, because Volatility 3 2.28.2 listed no processes from a guest using 5-level paging.
- `smap=off`, because without KVM the .NET program crashed after a few minutes with SMAP on.

Inside the machine, `lab/stage.sh` starts three programs: a .NET worker, a Python service and a
Python bystander. Then it runs one scenario and prints `LAB-SNAP` on the serial port when the host
should capture memory. The host pauses the machine, saves its memory with QEMU's
`dump-guest-memory`, and resumes it.

`lab/copier.py` is the copier. It reads every readable region of one lab program through
`/proc/<pid>/mem`, the way published 2026 malware reads GitHub's Runner.Worker process. It sends
nothing anywhere. It prints a `LAB-TRUTH` line naming itself and the source. `run.sh` saves the
serial lines to `evidence/<case>/truth.txt` before Telltale runs on that capture, so the expected
answer is fixed first.

| Scenario | What happens |
| --- | --- |
| clean | Nothing is copied. Three boots. |
| running | The copier reads the Python service and stays open. |
| exited-python | The copier reads the Python service and exits. Captured 1 and 10 minutes later. |
| exited-dotnet | The copier reads the .NET worker and exits. Captured before the copy, then 1, 10 and 60 minutes later. Three boots. |
| pressure | The copier reads the .NET worker and exits. `lab/churn.py` then uses 350 MB and reads every file in `/usr`. |
| debugger | gdb's `gcore` writes a core file of the .NET worker. No copier runs. |

Before a capture is recorded, `linux.pslist` confirms the source process was still alive. A capture
whose source had died would be invalid, and would go in `evidence/failures/`. None did.

## How a check is judged

`evidence/checks.tsv` lists every check: the case, the capture, the plugin and the expected answer.
The answer is `SOURCE>HOLDER` for Holders, `SOURCE>gone` for Leftovers, or `none`. The PIDs come
from that case's `truth.txt`.

`tools/record.py` runs one check and keeps everything Volatility printed. A check passes when the
expected pair is labelled COPY and nothing else is. For a `none` check, it passes when nothing is
labelled COPY. TRACE rows never pass or fail a check. They are shown in the scorecard. Each record
holds the command, the seconds it took, the capture's SHA-256, the plugin's SHA-256 and the
versions used.

`tools/scorecard.py` builds `README.md` and `evidence/INDEX.md` from the records. CI fails if the
README no longer matches them.

## Where this build left the spec

- **No second kernel.** Gate G3 was cut to keep to the deadline. All captures use kernel
  6.8.0-147-generic, so proof P4's three clean machines share one kernel.
- **gdb without a network.** The spec's debugger scenario installed gdb from the Ubuntu archive
  inside the machine. Here the machines have no network. `run.sh` downloads gdb and its packages
  on the host instead, and `stage.sh` installs only the ones the image lacks. No machine gets a
  network.
- **Checks before the copy.** The three captures taken just before the .NET copy are checks too:
  Leftovers should, and did, find nothing from the source in them. They are the baseline for
  `proofs/lifetime.md`.
- **P5 on every capture.** The spec asked for one capture. Running all of them avoids choosing the
  one that looks best.

## Repeat it

```
make setup      # Volatility 3, NumPy and the kernel symbols
make samples    # download the captures and check their hashes
make score      # rerun every check and rebuild README.md
```

To make new captures, install QEMU 8.2, the .NET 8 SDK, genisoimage, socat and zstd, then run
`lab/run.sh SCENARIO`. `evidence/proofs/environment.txt` lists the exact versions used here.
