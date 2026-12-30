# Fresh clone could not download the captures

On 30 Dec 2026 a fresh clone of the repository ran `make setup`, which passed, and then
`make samples`, which failed: every download from the `samples-v1` release returned HTTP 404. The
release was still a draft, and GitHub does not serve a draft's files to anyone who is not signed
in. Four of the 18 captures (`pressure`, `debugger`, `clean-b2`, `clean-b3`) were also not yet on
the release. The rest of the run was done with the captures copied from the lab machine:
`make score` and `make check` in the same clone. Both passed, and all 33 verdicts matched the lab machine: 28 of 33 checks passed, 0 innocent processes labelled COPY. `log.txt` is the full terminal log, and
`score-log.txt` is the score run. Proof P9 has to be made again after the release is published.
