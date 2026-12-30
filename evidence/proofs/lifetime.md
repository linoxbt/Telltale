# How long leftovers last

Verified pages that Leftovers found for the .NET source, from each case's
`leftovers.json`. Leftovers says COPY at 8 or more verified pages when at least half
of them sit at the same offset in their page. Each link opens the full output.
No row means Leftovers verified no page from the source.
Written by `tools/lifetime.py`; do not edit by hand.

| | Before the copy | 1 minute | 10 minutes | 60 minutes | After the copy |
|---|---|---|---|---|---|
| Boot 1 | [no row](../before/leftovers.txt) | [COPY, 11 verified](../exited-dotnet-1m/leftovers.txt) | [TRACE, 2 verified](../exited-dotnet-10m/leftovers.txt) | [no row](../exited-dotnet-60m/leftovers.txt) |  |
| Boot 2 | [no row](../before-b2/leftovers.txt) | [COPY, 11 verified](../exited-dotnet-1m-b2/leftovers.txt) | [TRACE, 1 verified](../exited-dotnet-10m-b2/leftovers.txt) |  |  |
| Boot 3 | [no row](../before-b3/leftovers.txt) | [COPY, 9 verified](../exited-dotnet-1m-b3/leftovers.txt) | [TRACE, 2 verified](../exited-dotnet-10m-b3/leftovers.txt) |  |  |
| Pressure |  |  |  |  | [no row](../pressure/leftovers.txt) |
| Debugger |  |  |  |  | [COPY, 405 verified](../debugger/leftovers.txt) |
