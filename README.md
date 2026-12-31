# Telltale

Names the process that a copied piece of memory came from, even after the copier exits.

## Score: 28 of 33 checks passed, 0 innocent processes labelled COPY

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

## Run it on your own capture

```
vol -s symbols -p plugins -f capture.elf linux.telltale.Holders
vol -s symbols -p plugins -f capture.elf linux.telltale.Leftovers
```

Holders names a running process that holds a copy of another process's memory. Its row gives
the source, the holder, and how many of the holder's pages point into the source. Leftovers
works after the copier has exited. It finds pages nobody owns that point into a live process,
checks them byte by byte against that process, and names it.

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

[Method](docs/METHOD.md) · [Write-up](docs/WRITEUP.md) · [Evidence index](evidence/INDEX.md)
