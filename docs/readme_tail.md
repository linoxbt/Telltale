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
