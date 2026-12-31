#!/usr/bin/env bash
# Builds docs/WRITEUP.pdf from docs/WRITEUP.md. Needs pandoc and Playwright's Chromium.
# The PDF is made from the Markdown, so the two never say different things.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cat > "$work/style.css" <<'CSS'
body { font: 9.6pt/1.38 "DejaVu Sans", sans-serif; color: #111; }
h1 { font-size: 15pt; margin: 0 0 6pt; }
h2 { font-size: 11pt; margin: 10pt 0 3pt; break-after: avoid; }
p, ul { margin: 0 0 5pt; }
li { margin: 0; }
pre { font: 7.6pt/1.3 "DejaVu Sans Mono", monospace; background: #f4f4f4; padding: 5pt; margin: 3pt 0 6pt; white-space: pre !important; overflow: visible; }
pre code { white-space: pre !important; font-size: inherit; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.6pt; }
table { border-collapse: collapse; margin: 3pt 0 6pt; }
th, td { border: 1px solid #bbb; padding: 2pt 6pt; text-align: left; }
a { color: #114; }
CSS
pandoc docs/WRITEUP.md -s --metadata pagetitle="Telltale write-up" \
  --css "$work/style.css" --embed-resources -o "$work/writeup.html"
node -e '
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto("file://" + process.argv[1]);
  await p.pdf({ path: process.argv[2], format: "A4", printBackground: true,
    margin: { top: "15mm", bottom: "15mm", left: "16mm", right: "16mm" } });
  await b.close();
})();' "$work/writeup.html" "$PWD/docs/WRITEUP.pdf"
echo "wrote docs/WRITEUP.pdf"
