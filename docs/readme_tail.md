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
