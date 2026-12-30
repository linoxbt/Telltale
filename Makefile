SHELL := /bin/bash
export PATH := $(CURDIR)/.venv/bin:$(PATH)
KERNEL := Ubuntu_6.8.0-147-generic_6.8.0-147.147_amd64.json.xz
ISF := https://github.com/Abyss-W4tcher/volatility3-symbols/releases/download
SYMBOLS := $(ISF)/isf-Ubuntu-amd64-6.8.0/$(KERNEL)
RELEASE := https://github.com/linoxbt/Telltale/releases/download/samples-v1

setup:            ## Volatility 3, NumPy and the kernel symbols
	python3 -m venv .venv
	.venv/bin/pip install -q -r requirements-dev.txt
	mkdir -p symbols/linux
	test -f symbols/linux/$(KERNEL) || curl -fsSL -o symbols/linux/$(KERNEL) $(SYMBOLS)

samples:          ## download the captures and check their hashes
	cd samples && while read -r _ name; do test -f "$${name%.zst}" || \
	  { curl -fL -O "$(RELEASE)/$$name" && grep " $$name" SHA256SUMS | sha256sum -c - \
	  && zstd -q -d --rm "$$name"; }; done < SHA256SUMS

score:            ## rerun every check, rebuild README.md and evidence/INDEX.md
	tools/score.sh

check:            ## everything CI runs; needs no memory capture
	ruff check .
	ruff format --check .
	pytest -q
	python tools/wording.py
	python tools/scorecard.py --check

compress:         ## make the files to upload to the GitHub release
	cd samples && for f in *.elf; do \
	  zstd -q -19 -T0 -f "$$(readlink -f $$f)" -o "$$f.zst"; done && sha256sum *.zst > SHA256SUMS

pack:             ## the archive to attach to the contest email
	mkdir -p dist && git archive --format=zip --prefix=telltale/ -o dist/telltale.zip HEAD
	sha256sum dist/telltale.zip

.PHONY: setup samples score check compress pack
