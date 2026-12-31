# AGENTS.md: working rules for Telltale

You are building Telltale, two Volatility 3 plugins for the 2026 Volatility Plugin Contest.
The build spec is `docs/SPEC.pdf`. If this file and the spec disagree, this file wins. Lino
makes the decisions; you do the work.

## The one thing to protect
Every claim must be true and repeatable by a stranger. The judges write memory forensics
software for a living. One number they cannot reproduce costs more than ten missing features.

## Order of work
In every new shell run `source .venv/bin/activate` first. The scripts call `vol` by name.
Follow gates G0 to G7 in the spec. Finish one gate, commit, report, then start the next. Never
start a gate while an earlier one is failing. If a gate fails twice for the same reason, stop
and tell Lino what you tried.

## Say "copied", never "stolen"
Telltale shows that memory from process A is present in process B, or in memory nobody owns.
It cannot show intent. Debuggers and crash reporters copy memory too. Use: copied, copy,
copier, source, holder, leftover. Do not use: stolen, theft, thief, attacker, malicious,
infected, for anything Telltale itself reports.

## Evidence rules
1. No number appears anywhere without a file in `evidence/` that contains it.
2. Records are written by `tools/record.py`. Never write or edit a record, output file or hash
   by hand.
3. `truth.txt` comes from the lab VM's own serial log and is saved before Telltale runs on
   that capture.
4. Keep failures. A failed check stays in `checks.tsv` and shows as FAIL. A broken run goes in
   `evidence/failures/` with one paragraph on what went wrong.
5. Changing the plugin makes all evidence stale. Run `make score` again before you commit.
6. Never change a threshold to make one capture pass. If you change one, say why in
   `docs/METHOD.md`, rerun every check and report the new totals.
7. Only lab data. Never put a real person's memory, key, token or customer data in this repo.

## README rules
`README.md` is a scorecard. It is generated from `evidence/` by `tools/scorecard.py`. Do not
edit it by hand.
- Order: name, one sentence, links, what Telltale is, the problem, what each plugin does, how it
  works in short, quick start, then the score and the table of checks. Lino chose this order on
  31 Dec. The opening text lives in `docs/readme_head.md`.
- Every row: what was tested, what should happen, what Telltale said, PASS or FAIL, seconds,
  link to proof.
- Known misses are on the page, marked MISS.
- Not allowed in the README: roadmaps, badges, logos, adjectives.
- The full method goes in `docs/METHOD.md`. Why it matters goes in `docs/WRITEUP.md`.

## Writing rules
Applies to the README, docs, code comments, docstrings, commit messages, release notes and the
video script.
- `tools/wording.py` blocks the words in `tools/banned-words.txt`. CI fails on any hit.
  Reword; do not add exceptions.
- Short sentences. Plain words. Say who did what. Put the result first.
- No hype, no rhetorical questions, no "not X but Y", no lists of three adjectives, no emoji,
  no em dashes.
- Before: "Telltale leverages a robust, innovative approach to seamlessly detect memory
  theft."
- After: "Telltale named the source in 5 of 6 copies and never named an innocent process."

## Code rules
- Python 3.8 syntax, because Volatility 3 supports it. NumPy is the only extra dependency.
- Follow Volatility's CODING_STYLE.md: Ruff clean, no bare `except`, no wildcard imports,
  `_version` on every plugin.
- Read memory only through Volatility layers. No network calls. Never write outside the output
  folder Volatility gives.
- Comments explain why, not what. Delete dead code. No TODO left at submission.
- Look up Volatility calls in the installed 2.28.2 source, not from memory.

## Do not build
Web interface, dashboard, AI summary, Windows or macOS support, secret-pattern scanner, a
third plugin, a logo.

## Only Lino can do these. Ask, then wait.
- Request, read and sign the ICLA. Send any email. Submit the entry.
- Confirm he owns the copyright in the code and is happy to submit it. Tell him about any code
  you copied and its licence. If the ICLA asks about AI-written code, he answers it
  truthfully.
- Make the repository or a release public. Record the video voice. Give payment details to the
  Foundation.

## Report after each gate, in this shape
Gate: G3
Result: PASS
Proof: evidence/exited-dotnet-1m/leftovers.txt
Changed: 2 files
Next: G4
Need from Lino: nothing
