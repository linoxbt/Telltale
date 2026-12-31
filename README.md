# Telltale

**Names the process that a copied piece of memory came from, even after the copier exits.**

[Write-up](docs/WRITEUP.md) · [Method](docs/METHOD.md) ·
[Memory samples](https://github.com/linoxbt/Telltale/releases/tag/samples-v1) ·
[Evidence index](evidence/INDEX.md)

---

Telltale is two plugins for [Volatility 3](https://github.com/volatilityfoundation/volatility3),
the open-source memory forensics framework. Give it a memory capture of a Linux machine and it
tells you which process had its memory copied, and where the copy is now:

- `linux.telltale.Holders` names a running process that holds a copy of another process's memory.
- `linux.telltale.Leftovers` names the process that was copied from, after the program that made
  the copy has exited.

Telltale is an entry in the 2026 Volatility Plugin Contest. Every number on this page comes from
a file in `evidence/`, and `make score` rebuilds the page from scratch.

## Contents

- [The problem](#the-problem)
- [What Telltale does](#what-telltale-does)
- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [Evidence](#evidence)
- [How to read the table](#how-to-read-the-table)
- [Known misses](#known-misses)
- [Documentation](#documentation)

## The problem

Malware now reads passwords and tokens straight out of other programs' memory. The Shai-Hulud
code published in 2026 finds GitHub's `Runner.Worker` process on a build machine and reads its
memory through `/proc/<pid>/mem`, then searches the result for tokens
([Datadog Security Labs](https://securitylabs.datadoghq.com/articles/shai-hulud-open-source-framework-static-analysis/)).

When an alert fires, an investigator can take a memory capture of the machine. Volatility then
shows every process that was running. It does not show which of them had its memory read, or
which process holds the copy. On the lab captures here, Volatility's `malfind`, `ptrace` and
`lsof` show nothing unusual about the program that made the copy.

## What Telltale does

| Plugin | The question it answers | When it works |
| --- | --- | --- |
| `Holders` | Which running process holds a copy of another process's memory? | While the copier is still running |
| `Leftovers` | Whose memory was copied, now that the copier has exited? | When the capture is taken within minutes of the copy |

Each row Telltale prints names a source process and a label:

- **COPY** means there is enough evidence to name the source: 16 or more of the holder's pages
  point into it (Holders), or 8 or more leftover pages are verified against its live memory
  (Leftovers).
- **TRACE** means a few matching pages, below that line. TRACE rows are printed so you can look,
  but they are not a finding.

Telltale says memory was copied. It cannot say why. Debuggers and crash reporters copy memory
too, and the evidence below includes a debugger case to show it.

## How it works

Linux loads every process at random addresses, so each process's memory is full of pointers into
its own random range. Those pointers act like a serial number. When memory is copied, the
pointers come along, and they still point back at the process they came from.

```
   source process                          copier, or memory nobody owns
  +----------------------+    copied     +----------------------+
  | its data             | ------------> | copied data          |
  | its own random range | <------------ | copied pointers      |
  +----------------------+  still point  +----------------------+
                             back here
```

- **Holders** reads each process's private memory and counts pages full of pointers into one
  other process.
- **Leftovers** reads physical memory that no process owns. When a page points into a live
  process, it checks the page against that process byte by byte before it names it.

Both read memory only through Volatility's layers. They write files only when you add `--dump`,
which saves the copied pages to Volatility's output folder. The full method, every threshold and
the reason for each is in [docs/METHOD.md](docs/METHOD.md).

## Quick start

### Run it on your own capture

Telltale needs Volatility 3 (tested with 2.28.2), NumPy, and a symbol file for the capture's
Linux kernel. Prebuilt symbol files for many kernels are at
[Abyss-W4tcher/volatility3-symbols](https://github.com/Abyss-W4tcher/volatility3-symbols).

```
git clone https://github.com/linoxbt/Telltale && cd Telltale
python3 -m venv .venv && . .venv/bin/activate
pip install volatility3==2.28.2 numpy
vol -s symbols -p plugins -f capture.elf linux.telltale.Holders
vol -s symbols -p plugins -f capture.elf linux.telltale.Leftovers
```

Put the symbol file under `symbols/linux/`. This is what Holders printed on the capture where the
copier was still running, from `evidence/running/holders.txt` with the columns lined up:

```
SourcePID  Source   HolderPID  Holder   Pages  StrayPointers  Label  FirstAddress
966        python3  1002       python3  1049   89295          COPY   0x1318c000
```

Process 1002 held 1049 pages of memory copied from process 966.

### Repeat every check on this page

```
make setup      # Volatility 3, NumPy and the kernel symbols
make samples    # download the 18 lab captures and check their hashes
make score      # rerun every check and rebuild this page
```

The captures come from throwaway Ubuntu 24.04 lab machines. Each machine logged the right answer
before Telltale ran on its capture.

## Evidence

**Score: 28 of 33 checks passed, 0 innocent processes labelled COPY**

| Check | Expected | Telltale said | Result | Seconds | Proof |
| --- | --- | --- | --- | --- | --- |
| Clean machine, boot 1 (Holders) | `none` | `none` | PASS | 18.4 | [output](evidence/clean/holders.txt) |
| Clean machine, boot 1 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 18.3 | [output](evidence/clean/leftovers.txt) |
| Clean machine, boot 2 (Holders) | `none` | `none` | PASS | 17.2 | [output](evidence/clean-b2/holders.txt) |
| Clean machine, boot 2 (Leftovers) | `none` | `none` and 1 TRACE | PASS | 18.1 | [output](evidence/clean-b2/leftovers.txt) |
| Clean machine, boot 3 (Holders) | `none` | `none` | PASS | 19.2 | [output](evidence/clean-b3/holders.txt) |
| Clean machine, boot 3 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 18.1 | [output](evidence/clean-b3/leftovers.txt) |
| Copier still running (Holders) | `966 > 1002` | `966 python3 > 1002 python3` | PASS | 14.6 | [output](evidence/running/holders.txt) |
| Copier still running (Leftovers) | `none` | `none` and 2 TRACE | PASS | 19.3 | [output](evidence/running/leftovers.txt) |
| Python source, copier gone 1 minute (Holders) | `none` | `none` | PASS | 13.8 | [output](evidence/exited-python-1m/holders.txt) |
| Python source, copier gone 1 minute (Leftovers) | `972 > gone` | `972 python3 > gone` and 1 TRACE | PASS | 19.6 | [output](evidence/exited-python-1m/leftovers.txt) |
| Python source, copier gone 10 minutes (Holders) | `none` | `none` | PASS | 14.4 | [output](evidence/exited-python-10m/holders.txt) |
| Python source, copier gone 10 minutes (Leftovers) | `972 > gone` | `972 python3 > gone` and 1 TRACE | PASS | 20.2 | [output](evidence/exited-python-10m/leftovers.txt) |
| .NET source, copier gone 1 minute, boot 1 (Holders) | `none` | `none` | PASS | 17.3 | [output](evidence/exited-dotnet-1m/holders.txt) |
| .NET source, copier gone 1 minute, boot 1 (Leftovers) | `966 > gone` | `966 dotnet > gone` | PASS | 20.6 | [output](evidence/exited-dotnet-1m/leftovers.txt) |
| .NET source, copier gone 1 minute, boot 2 (Holders) | `none` | `none` | PASS | 17.9 | [output](evidence/exited-dotnet-1m-b2/holders.txt) |
| .NET source, copier gone 1 minute, boot 2 (Leftovers) | `968 > gone` | `968 dotnet > gone` | PASS | 20.1 | [output](evidence/exited-dotnet-1m-b2/leftovers.txt) |
| .NET source, copier gone 1 minute, boot 3 (Holders) | `none` | `none` | PASS | 16.1 | [output](evidence/exited-dotnet-1m-b3/holders.txt) |
| .NET source, copier gone 1 minute, boot 3 (Leftovers) | `973 > gone` | `973 dotnet > gone` and 1 TRACE | PASS | 21.3 | [output](evidence/exited-dotnet-1m-b3/leftovers.txt) |
| .NET source, copier gone 10 minutes, boot 1 (Holders) | `none` | `none` | PASS | 15.3 | [output](evidence/exited-dotnet-10m/holders.txt) |
| .NET source, copier gone 10 minutes, boot 1 (Leftovers) | `966 > gone` | `none` and 3 TRACE | FAIL | 21.6 | [output](evidence/exited-dotnet-10m/leftovers.txt) |
| .NET source, copier gone 10 minutes, boot 2 (Holders) | `none` | `none` | PASS | 19.4 | [output](evidence/exited-dotnet-10m-b2/holders.txt) |
| .NET source, copier gone 10 minutes, boot 2 (Leftovers) | `968 > gone` | `none` and 4 TRACE | FAIL | 21.2 | [output](evidence/exited-dotnet-10m-b2/leftovers.txt) |
| .NET source, copier gone 10 minutes, boot 3 (Holders) | `none` | `none` | PASS | 16.0 | [output](evidence/exited-dotnet-10m-b3/holders.txt) |
| .NET source, copier gone 10 minutes, boot 3 (Leftovers) | `973 > gone` | `none` and 4 TRACE | FAIL | 20.7 | [output](evidence/exited-dotnet-10m-b3/leftovers.txt) |
| .NET source, copier gone 60 minutes, boot 1 (Holders) | `none` | `none` | PASS | 15.9 | [output](evidence/exited-dotnet-60m/holders.txt) |
| .NET source, copier gone 60 minutes, boot 1 (Leftovers) | `966 > gone` | `none` and 1 TRACE | FAIL | 25.1 | [output](evidence/exited-dotnet-60m/leftovers.txt) |
| .NET source, heavy memory use after the copy (Holders) | `none` | `none` | PASS | 26.5 | [output](evidence/pressure/holders.txt) |
| .NET source, heavy memory use after the copy (Leftovers) | `967 > gone` | `none` and 1 TRACE | FAIL | 20.9 | [output](evidence/pressure/leftovers.txt) |
| A debugger made the copy (Holders) | `none` | `none` | PASS | 18.1 | [output](evidence/debugger/holders.txt) |
| A debugger made the copy (Leftovers) | `969 > gone` | `969 dotnet > gone` and 2 TRACE | PASS | 44.2 | [output](evidence/debugger/leftovers.txt) |
| .NET source, before the copy, boot 1 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 28.0 | [output](evidence/before/leftovers.txt) |
| .NET source, before the copy, boot 2 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 27.2 | [output](evidence/before-b2/leftovers.txt) |
| .NET source, before the copy, boot 3 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 24.7 | [output](evidence/before-b3/leftovers.txt) |

## How to read the table

Each row is one memory capture from a lab machine. The lab logged the right answer before
Telltale ran on the capture.

- `966 > 1002`: memory from process 966 was found inside process 1002. 966 is the source and
  1002 holds the copy.
- `966 > gone`: memory from process 966 was found in memory that no process owns, because the
  program that copied it has exited.
- `none`: Telltale labelled nothing COPY on that capture.
- COPY is a finding. TRACE means a few matching pages, below the threshold. TRACE rows are
  printed but never count as a finding.

## Known misses

| Situation | Result |
| --- | --- |
| Leftovers 10 minutes or more after the copy, .NET source | MISS |
| Heavy memory use soon after the copy | MISS |
| The source process has exited too | MISS |
| The copy was encrypted or compressed | MISS |
| Naming the copier after it has exited | MISS |
| A second kernel version, Java or Node as the source | NOT TESTED |

## Check a row yourself

```
make setup      # Volatility 3, NumPy and the kernel symbols
make samples    # download the captures and check their hashes
make score      # rerun every check and rebuild this page
```

## Documentation

- [docs/METHOD.md](docs/METHOD.md): how both plugins work, every threshold, and how the lab makes
  each capture.
- [docs/WRITEUP.md](docs/WRITEUP.md): why this matters, in two pages
  ([PDF](docs/WRITEUP.pdf)).
- [evidence/INDEX.md](evidence/INDEX.md): every record, with its command and capture hash.
- [evidence/proofs/](evidence/proofs/): the byte comparison, how long leftovers last, and the
  test environment.

## License

Volatility Software License 1.0. See [LICENSE.txt](LICENSE.txt).
