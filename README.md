# Telltale

Names the process that a copied piece of memory came from, even after the copier exits.

## Score: 8 of 8 checks passed, 0 innocent processes labelled COPY

| Check | Expected | Telltale said | Result | Seconds | Proof |
| --- | --- | --- | --- | --- | --- |
| Clean machine (Holders) | `none` | `none` | PASS | 12.8 | [output](evidence/clean/holders.txt) |
| Clean machine (Leftovers) | `none` | `none` and 2 TRACE | PASS | 20.4 | [output](evidence/clean/leftovers.txt) |
| Copier still running (Holders) | `966 > 1002` | `966 python3 > 1002 python3` | PASS | 12.4 | [output](evidence/running/holders.txt) |
| Copier still running (Leftovers) | `none` | `none` and 2 TRACE | PASS | 19.4 | [output](evidence/running/leftovers.txt) |
| Python source, copier gone 1 minute (Holders) | `none` | `none` | PASS | 11.5 | [output](evidence/exited-python-1m/holders.txt) |
| Python source, copier gone 1 minute (Leftovers) | `972 > gone` | `972 python3 > gone` and 1 TRACE | PASS | 22.2 | [output](evidence/exited-python-1m/leftovers.txt) |
| Python source, copier gone 10 minutes (Holders) | `none` | `none` | PASS | 12.7 | [output](evidence/exited-python-10m/holders.txt) |
| Python source, copier gone 10 minutes (Leftovers) | `972 > gone` | `972 python3 > gone` and 1 TRACE | PASS | 21.0 | [output](evidence/exited-python-10m/leftovers.txt) |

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
