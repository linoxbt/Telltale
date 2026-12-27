# Telltale

Names the process that a copied piece of memory came from, even after the copier exits.

## Score: 0 of 0 checks passed, 0 innocent processes labelled COPY

| Check | Expected | Telltale said | Result | Seconds | Proof |
| --- | --- | --- | --- | --- | --- |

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
