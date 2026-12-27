"""Unit tests for the matching rules, plus the evidence gate. No memory image needed."""

import json
import pathlib
import struct
import sys

import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins"))
from linux import telltale  # noqa: E402

A, B = 0x7A0000000000, 0x7B0000000000


def process(pid, *ranges):
    return telltale.Process(pid, f"p{pid}", None, list(ranges), np.array(sorted(ranges), np.uint64))


def page(*values):
    return struct.pack(f"<{len(values)}Q", *values).ljust(telltale.PAGE, b"\0")


def test_names_the_source():
    sources = telltale.Sources([process(1, (A, A + 0x10000)), process(2, (B, B + 0x10000))])
    assert sources.identify(page(*range(A, A + 64, 8))) == (0, 8)


def test_needs_four_pointers():
    sources = telltale.Sources([process(1, (A, A + 0x10000))])
    assert sources.identify(page(A, A + 8, A + 16)) is None


def test_own_pointers_are_ignored():
    own = process(1, (A, A + 0x10000))
    sources = telltale.Sources([own])
    assert sources.identify(page(*range(A, A + 64, 8)), ignore=own.everything) is None


def test_low_heap_never_identifies_anyone():
    # 0x6969194 is a symbol-version hash found in every program; it caused every early false match
    sources = telltale.Sources([process(1, (0x6861000, 0x6BA2000))])
    assert sources.identify(page(*[0x6969194] * 20)) is None


def test_forked_layouts_never_identify_anyone():
    sources = telltale.Sources([process(1, (A, A + 0x10000)), process(2, (A, A + 0x10000))])
    assert sources.identify(page(*range(A, A + 64, 8))) is None


@pytest.mark.parametrize(
    "path", sorted(ROOT.glob("evidence/*/*.record.json")), ids=lambda p: f"{p.parent.name}-{p.stem}"
)
def test_never_names_the_wrong_process(path):
    # a miss is allowed and stays in the README as FAIL; naming an innocent process is not
    assert json.loads(path.read_text())["false_copies"] == 0
