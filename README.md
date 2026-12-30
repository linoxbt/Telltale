# Telltale

Names the process that a copied piece of memory came from, even after the copier exits.

## Score: 28 of 33 checks passed, 0 innocent processes labelled COPY

| Check | Expected | Telltale said | Result | Seconds | Proof |
| --- | --- | --- | --- | --- | --- |
| Clean machine, boot 1 (Holders) | `none` | `none` | PASS | 9.1 | [output](evidence/clean/holders.txt) |
| Clean machine, boot 1 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 17.5 | [output](evidence/clean/leftovers.txt) |
| Copier still running (Holders) | `966 > 1002` | `966 python3 > 1002 python3` | PASS | 9.4 | [output](evidence/running/holders.txt) |
| Copier still running (Leftovers) | `none` | `none` and 2 TRACE | PASS | 18.7 | [output](evidence/running/leftovers.txt) |
| Python source, copier gone 1 minute (Holders) | `none` | `none` | PASS | 9.2 | [output](evidence/exited-python-1m/holders.txt) |
| Python source, copier gone 1 minute (Leftovers) | `972 > gone` | `972 python3 > gone` and 1 TRACE | PASS | 18.4 | [output](evidence/exited-python-1m/leftovers.txt) |
| Python source, copier gone 10 minutes (Holders) | `none` | `none` | PASS | 9.1 | [output](evidence/exited-python-10m/holders.txt) |
| Python source, copier gone 10 minutes (Leftovers) | `972 > gone` | `972 python3 > gone` and 1 TRACE | PASS | 19.0 | [output](evidence/exited-python-10m/leftovers.txt) |
| .NET source, copier gone 1 minute, boot 1 (Holders) | `none` | `none` | PASS | 9.6 | [output](evidence/exited-dotnet-1m/holders.txt) |
| .NET source, copier gone 1 minute, boot 1 (Leftovers) | `966 > gone` | `966 dotnet > gone` | PASS | 20.6 | [output](evidence/exited-dotnet-1m/leftovers.txt) |
| .NET source, copier gone 1 minute, boot 2 (Holders) | `none` | `none` | PASS | 9.2 | [output](evidence/exited-dotnet-1m-b2/holders.txt) |
| .NET source, copier gone 1 minute, boot 2 (Leftovers) | `968 > gone` | `968 dotnet > gone` | PASS | 22.2 | [output](evidence/exited-dotnet-1m-b2/leftovers.txt) |
| .NET source, copier gone 1 minute, boot 3 (Holders) | `none` | `none` | PASS | 8.9 | [output](evidence/exited-dotnet-1m-b3/holders.txt) |
| .NET source, copier gone 1 minute, boot 3 (Leftovers) | `973 > gone` | `973 dotnet > gone` and 1 TRACE | PASS | 20.1 | [output](evidence/exited-dotnet-1m-b3/leftovers.txt) |
| .NET source, copier gone 10 minutes, boot 1 (Holders) | `none` | `none` | PASS | 9.4 | [output](evidence/exited-dotnet-10m/holders.txt) |
| .NET source, copier gone 10 minutes, boot 1 (Leftovers) | `966 > gone` | `none` and 3 TRACE | FAIL | 19.9 | [output](evidence/exited-dotnet-10m/leftovers.txt) |
| .NET source, copier gone 10 minutes, boot 2 (Holders) | `none` | `none` | PASS | 9.0 | [output](evidence/exited-dotnet-10m-b2/holders.txt) |
| .NET source, copier gone 10 minutes, boot 2 (Leftovers) | `968 > gone` | `none` and 4 TRACE | FAIL | 19.2 | [output](evidence/exited-dotnet-10m-b2/leftovers.txt) |
| .NET source, copier gone 10 minutes, boot 3 (Holders) | `none` | `none` | PASS | 9.1 | [output](evidence/exited-dotnet-10m-b3/holders.txt) |
| .NET source, copier gone 10 minutes, boot 3 (Leftovers) | `973 > gone` | `none` and 4 TRACE | FAIL | 20.4 | [output](evidence/exited-dotnet-10m-b3/leftovers.txt) |
| .NET source, copier gone 60 minutes, boot 1 (Holders) | `none` | `none` | PASS | 10.3 | [output](evidence/exited-dotnet-60m/holders.txt) |
| .NET source, copier gone 60 minutes, boot 1 (Leftovers) | `966 > gone` | `none` and 1 TRACE | FAIL | 22.0 | [output](evidence/exited-dotnet-60m/leftovers.txt) |
| .NET source, heavy memory use after the copy (Holders) | `none` | `none` | PASS | 10.4 | [output](evidence/pressure/holders.txt) |
| .NET source, heavy memory use after the copy (Leftovers) | `967 > gone` | `none` and 1 TRACE | FAIL | 21.3 | [output](evidence/pressure/leftovers.txt) |
| A debugger made the copy (Holders) | `none` | `none` | PASS | 9.7 | [output](evidence/debugger/holders.txt) |
| A debugger made the copy (Leftovers) | `969 > gone` | `969 dotnet > gone` and 2 TRACE | PASS | 40.3 | [output](evidence/debugger/leftovers.txt) |
| .NET source, before the copy, boot 1 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 21.2 | [output](evidence/before/leftovers.txt) |
| .NET source, before the copy, boot 2 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 19.6 | [output](evidence/before-b2/leftovers.txt) |
| .NET source, before the copy, boot 3 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 19.1 | [output](evidence/before-b3/leftovers.txt) |
| Clean machine, boot 2 (Holders) | `none` | `none` | PASS | 9.6 | [output](evidence/clean-b2/holders.txt) |
| Clean machine, boot 2 (Leftovers) | `none` | `none` and 1 TRACE | PASS | 17.7 | [output](evidence/clean-b2/leftovers.txt) |
| Clean machine, boot 3 (Holders) | `none` | `none` | PASS | 9.3 | [output](evidence/clean-b3/holders.txt) |
| Clean machine, boot 3 (Leftovers) | `none` | `none` and 2 TRACE | PASS | 17.7 | [output](evidence/clean-b3/leftovers.txt) |

## Known misses

| Situation | Result |
| --- | --- |
| The source process has exited too | MISS |
| The copy was encrypted or compressed | MISS |
| Naming the copier after it has exited | MISS |

## Check a row yourself

```
make setup      # Volatility 3, NumPy and the kernel symbols
make samples    # download the captures and check their hashes
make score      # rerun every check and rebuild this page
```

[Method](docs/METHOD.md) · [Write-up](docs/WRITEUP.md) · [Evidence index](evidence/INDEX.md)
