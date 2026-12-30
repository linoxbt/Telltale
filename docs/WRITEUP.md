# Telltale: naming the process that copied memory came from

## The problem

Malware now reads passwords and tokens straight out of other programs' memory. The Shai-Hulud
code published in 2026 finds GitHub's Runner.Worker process and reads its memory through
`/proc/<pid>/maps` and `/proc/<pid>/mem`, then searches the result for tokens [S2]. StepSecurity's
runbook says that after a successful read like this, the job's secrets may have been exposed [S3].
Afterwards, a memory capture shows the programs that were running, but not which of them had its
memory read.

## The idea

Linux loads each process at random addresses, and a process's memory is full of pointers into
itself. Those pointers act like a serial number. When memory is copied, the serial number comes
with it.

```
   source process                          copier, or memory nobody owns
  +----------------------+    copied     +----------------------+
  | its data             | ------------> | copied data          |
  | its own random range | <------------ | copied pointers      |
  +----------------------+  still point  +----------------------+
                             back here
```

Two Volatility 3 plugins use this:

- `linux.telltale.Holders` names a running process that holds a copy of another process's memory.
- `linux.telltale.Leftovers` works after the copier has exited. It finds pages nobody owns that
  point into a live process, checks them against that process byte by byte, and names it.

## What it found

All captures come from a lab of throwaway Ubuntu 24.04 machines where the right answer is logged
before Telltale runs. The scorecard in `README.md` is generated from the evidence records.

**28 of 33 checks passed, and no innocent process was labelled COPY.**

- Holders named the running copier and its source: 966 python3 > 1002 python3, 1049 pages.
- One minute after the copier exited, Leftovers named the .NET source on all three boots, with
  11, 11 and 9 verified pages. It named the Python source at 1 and 10 minutes, with 33 verified
  pages each time.
- When gdb's `gcore` copied the .NET program, Leftovers named it with 405 verified pages. The
  label says copied. It does not say why, and a debugger is a normal reason.
- On three clean machines, neither plugin labelled anything COPY.
- Volatility's own `malfind`, `ptrace` and `lsof` show nothing unusual about the running copier.

A leftover page set beside the live process, from `evidence/exited-dotnet-1m/bytes.txt`:

```
case exited-dotnet-1m, source pid 966, source address 0x76970760c850
4096 of 4096 bytes identical

offset  leftover page (no owner)                          live process memory
420     00 00 00 00 00 39 37 36 00 35 8b a4 77 eb e3 08   00 00 00 00 00 39 37 36 00 35 8b a4 77 eb e3 08
430     00 00 00 00 00 00 00 00 be c5 ea 87 97 76 00 00   00 00 00 00 00 00 00 00 be c5 ea 87 97 76 00 00
```

## What it misses

| Situation | Result |
| --- | --- |
| Leftovers 10 minutes or more after the copy, .NET source | MISS on all four captures |
| Heavy memory use soon after the copy | MISS |
| The source process has exited too | MISS |
| The copy was encrypted or compressed | MISS |
| Naming the copier after it has exited | MISS |
| A second kernel version, Java or Node as the source | Not tested |

Leftovers fades because the source keeps writing to its own memory. Ten minutes after the .NET copy,
Leftovers still found pages pointing at the program but could verify only 2, 1 and 2 of them,
below the 8 it needs. At 60 minutes it found none. `evidence/proofs/lifetime.md` has every count.

## Where it fits

GitHub's hosted runners are thrown away after each job [S4], so there is no machine left to capture.
Telltale is for self-hosted runners and servers that keep running after an alert. Holders works for
as long as the copier holds the copy. Leftovers needs memory captured within minutes, which in
practice means a snapshot triggered by the alert itself.

## Why it should win

On the same capture where Volatility's `malfind`, `ptrace` and `lsof` show nothing unusual,
Telltale names both the copier and the process it read. Reading another process's memory is how 2026 malware takes secrets from build machines. Every
number here comes with the capture, the command and the expected answer, so a judge can rerun
`make score` and get the same table.

## Sources

- [S2] Datadog Security Labs, "Shai-Hulud goes open source", 13 May 2026.
  https://securitylabs.datadoghq.com/articles/shai-hulud-open-source-framework-static-analysis/
- [S3] StepSecurity, "Triaging Runner.Worker memory read".
  https://docs.stepsecurity.io/github-actions/harden-runner/runbooks/triaging-runner.worker-memory-read
- [S4] GitHub Docs, "Using GitHub-hosted runners".
  https://docs.github.com/en/actions/how-tos/manage-runners/github-hosted-runners/use-github-hosted-runners
