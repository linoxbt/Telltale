# This file is Copyright 2026 Lino and licensed under the Volatility Software License 1.0
# which is available at https://www.volatilityfoundation.org/license/vsl-v1.0
# Donated under Volatility Foundation, Inc. Individual Contributor Licensing Agreement
"""Telltale: find memory that was copied out of one process and name the process it came from.

Every process is loaded at random addresses. A copy of its memory keeps pointers that only make
sense in the original process, so those stray pointers identify the source.
"""

import collections
import logging
from typing import Dict, Iterator, List, NamedTuple, Optional, Tuple

import numpy as np
from volatility3.framework import exceptions, interfaces, renderers
from volatility3.framework.configuration import requirements
from volatility3.framework.objects import utility
from volatility3.framework.renderers import format_hints
from volatility3.plugins.linux import pslist

vollog = logging.getLogger(__name__)

PAGE = 0x1000
LOW = 1 << 32  # below 4 GB a pointer cannot be told apart from an ordinary 32-bit number
HIGH = 0x7FFFFFFFFFFF  # top of x86-64 user space with 4-level paging
MIN_POINTERS = 4  # a page counts only with this many stray pointers to one source
COPY_PAGES = 16  # pages needed before a holder is labelled COPY
CHUNK = 32  # bytes compared when verifying a leftover page
MIN_DISTINCT = 15  # distinct byte values a chunk needs before it is worth comparing
MIN_CHUNKS = 8  # chunks on one page that must agree on a single source address
COPY_VERIFIED = 8  # verified pages needed before leftovers are labelled COPY


class Process(NamedTuple):
    pid: int
    name: str
    layer: interfaces.layers.TranslationLayerInterface
    private: List[Tuple[int, int]]  # writable, not backed by a file: heap, stack, anonymous
    everything: np.ndarray  # every mapped range, sorted by start


class Sources:
    """Maps an address to the one process that could own it."""

    def __init__(self, processes: List[Process]) -> None:
        rows = sorted(
            (start, end, index)
            for index, process in enumerate(processes)
            for start, end in process.private
            if start >= LOW
        )
        clean, highest = [], 0
        for position, (start, end, index) in enumerate(rows):
            following = rows[position + 1][0] if position + 1 < len(rows) else 1 << 63
            # forked processes share a layout, so an overlapping range identifies nobody
            if start >= highest and end <= following:
                clean.append((start, end, index))
            highest = max(highest, end)
        self.start = np.array([row[0] for row in clean], np.uint64)
        self.end = np.array([row[1] for row in clean], np.uint64)
        self.owner = np.array([row[2] for row in clean], np.int64)

    def identify(
        self, page: bytes, ignore: Optional[np.ndarray] = None
    ) -> Optional[Tuple[int, int]]:
        """Returns (source index, stray pointer count) for a page, or None."""
        values = np.frombuffer(page, np.uint64)
        values = values[(values >= LOW) & (values <= HIGH)]
        if ignore is not None and len(values):
            slot = np.searchsorted(ignore[:, 0], values, "right").astype(np.int64) - 1
            inside = (slot >= 0) & (values < ignore[np.maximum(slot, 0), 1])
            values = values[~inside]
        if not len(values) or not len(self.start):
            return None
        slot = np.searchsorted(self.start, values, "right").astype(np.int64) - 1
        inside = (slot >= 0) & (values < self.end[np.maximum(slot, 0)])
        if inside.sum() < MIN_POINTERS:
            return None
        owners, counts = np.unique(self.owner[slot[inside]], return_counts=True)
        best = int(counts.argmax())
        if counts[best] < MIN_POINTERS:
            return None
        return int(owners[best]), int(counts[best])


def list_processes(context, kernel_name: str) -> List[Process]:
    found = []
    for task in pslist.PsList.list_tasks(context, kernel_name):
        if not task.mm:
            continue
        try:
            layer_name = task.add_process_layer()
        except exceptions.InvalidAddressException:
            continue
        if not layer_name:
            continue
        private, everything = [], []
        for vma in task.mm.get_vma_iter():
            try:
                start, end = int(vma.vm_start), int(vma.vm_end)
                everything.append((start, end))
                if vma.vm_file == 0 and "w" in vma.get_protection():
                    private.append((start, end))
            except exceptions.InvalidAddressException:
                vollog.debug("Unreadable memory area in pid %d", task.pid)
        if everything:
            found.append(
                Process(
                    pid=int(task.pid),
                    name=utility.array_to_string(task.comm),
                    layer=context.layers[layer_name],
                    private=private,
                    everything=np.array(sorted(everything), np.uint64),
                )
            )
    return found


def resident_pages(context, layer, start: int, end: int) -> Iterator[Tuple[int, bytes]]:
    """Yields (virtual address, contents) for each page of a range that is in memory."""
    for offset, _, mapped, length, lower in layer.mapping(start, end - start, ignore_errors=True):
        data = context.layers[lower].read(mapped, length, pad=True)
        for position in range(0, length - PAGE + 1, PAGE):
            yield offset + position, data[position : position + PAGE]


class Holders(interfaces.plugins.PluginInterface):
    """Lists running processes that hold a copy of another process's memory."""

    _required_framework_version = (2, 13, 0)
    _version = (1, 0, 0)

    @classmethod
    def get_requirements(cls) -> List[interfaces.configuration.RequirementInterface]:
        return [
            requirements.ModuleRequirement(
                name="kernel", description="Linux kernel", architectures=["Intel64"]
            ),
            requirements.VersionRequirement(
                name="pslist", component=pslist.PsList, version=(4, 0, 0)
            ),
            requirements.BooleanRequirement(
                name="dump",
                description="Save the copied pages to a file",
                default=False,
                optional=True,
            ),
        ]

    def _generator(self):
        processes = list_processes(self.context, self.config["kernel"])
        sources = Sources(processes)
        hits: Dict[Tuple[int, int], List[Tuple[int, int, bytes]]] = collections.defaultdict(list)
        for index, process in enumerate(processes):
            self._progress_callback(100.0 * index / len(processes), "Reading process memory")
            for start, end in process.private:
                for address, data in resident_pages(self.context, process.layer, start, end):
                    match = sources.identify(data, ignore=process.everything)
                    if match and match[0] != index:
                        keep = data if self.config["dump"] else b""
                        hits[(index, match[0])].append((address, match[1], keep))
        for (holder, source), pages in sorted(hits.items(), key=lambda item: -len(item[1])):
            output = "Disabled"
            if self.config["dump"]:
                name = f"telltale.{processes[holder].pid}.from.{processes[source].pid}.bin"
                with self.open(name) as handle:
                    for _, _, data in pages:
                        handle.write(data)
                    output = handle.preferred_filename
            yield (
                0,
                (
                    processes[source].pid,
                    processes[source].name,
                    processes[holder].pid,
                    processes[holder].name,
                    len(pages),
                    sum(count for _, count, _ in pages),
                    "COPY" if len(pages) >= COPY_PAGES else "TRACE",
                    format_hints.Hex(min(address for address, _, _ in pages)),
                    output,
                ),
            )

    def run(self) -> renderers.TreeGrid:
        columns = [
            ("SourcePID", int),
            ("Source", str),
            ("HolderPID", int),
            ("Holder", str),
            ("Pages", int),
            ("StrayPointers", int),
            ("Label", str),
            ("FirstAddress", format_hints.Hex),
            ("File output", str),
        ]
        return renderers.TreeGrid(columns, self._generator())


class Leftovers(interfaces.plugins.PluginInterface):
    """Finds copies of a live process's memory in pages that no process owns."""

    _required_framework_version = (2, 13, 0)
    _version = (1, 0, 0)

    @classmethod
    def get_requirements(cls) -> List[interfaces.configuration.RequirementInterface]:
        return [
            requirements.ModuleRequirement(
                name="kernel", description="Linux kernel", architectures=["Intel64"]
            ),
            requirements.VersionRequirement(
                name="pslist", component=pslist.PsList, version=(4, 0, 0)
            ),
            requirements.BooleanRequirement(
                name="all",
                description="Also list sources with no verified copy",
                default=False,
                optional=True,
            ),
            requirements.BooleanRequirement(
                name="dump",
                description="Save the verified pages to a file",
                default=False,
                optional=True,
            ),
        ]

    def _unowned(self, processes: List[Process], sources: Sources) -> Dict[int, List[bytes]]:
        """Groups pages that no process maps by the process their pointers belong to."""
        owned = set()
        for process in processes:
            for start, end in process.everything.tolist():
                for _, _, mapped, length, _ in process.layer.mapping(
                    start, end - start, ignore_errors=True
                ):
                    owned.update(range(mapped // PAGE, (mapped + length + PAGE - 1) // PAGE))
        kernel = self.context.layers[self.context.modules[self.config["kernel"]].layer_name]
        physical = self.context.layers[kernel.config["memory_layer"]]
        total = physical.maximum_address // PAGE
        grouped = collections.defaultdict(list)
        for frame in range(total):
            if frame % 4096 == 0:
                self._progress_callback(100.0 * frame / total, "Reading unowned memory")
            if frame in owned or not physical.is_valid(frame * PAGE, PAGE):
                continue
            data = physical.read(frame * PAGE, PAGE)
            match = sources.identify(data)
            if match:
                grouped[match[0]].append(data)
        return grouped

    def _verify(self, process: Process, pages: List[bytes]) -> List[Tuple[bytes, int]]:
        """Returns (page, source address) for pages the live process still has a match for."""
        needles = collections.defaultdict(list)
        for number, data in enumerate(pages):
            for position in range(0, PAGE - CHUNK + 1, 8):
                chunk = data[position : position + CHUNK]
                if len(set(chunk)) >= MIN_DISTINCT:
                    needles[chunk].append((number, position))
        if not needles:
            return []
        first_words = np.unique(
            np.array([int.from_bytes(c[:8], "little") for c in needles], np.uint64)
        )
        votes = [collections.Counter() for _ in pages]
        for start, end in process.private:
            for address, live in resident_pages(self.context, process.layer, start, end):
                words = np.frombuffer(live, np.uint64)[: (PAGE - CHUNK) // 8 + 1]
                for slot in np.nonzero(np.isin(words, first_words))[0].tolist():
                    for number, position in needles.get(live[slot * 8 : slot * 8 + CHUNK], ()):
                        votes[number][address + slot * 8 - position] += 1
        verified = []
        for data, counter in zip(pages, votes):
            if counter:
                base, agreeing = counter.most_common(1)[0]
                # offset 0 means the page never moved: a remnant of fork(), not a copy
                if agreeing >= MIN_CHUNKS and base % PAGE:
                    verified.append((data, base))
        return sorted(verified, key=lambda item: item[1])

    def _generator(self):
        processes = list_processes(self.context, self.config["kernel"])
        rows = []
        for index, pages in self._unowned(processes, Sources(processes)).items():
            verified = self._verify(processes[index], pages)
            if verified or self.config["all"]:
                rows.append((processes[index], len(pages), verified))
        for process, seen, verified in sorted(rows, key=lambda row: -len(row[2])):
            offset, same = 0, 0
            if verified:
                offset, same = collections.Counter(base % PAGE for _, base in verified).most_common(
                    1
                )[0]
            steady = same * 2 >= len(verified)
            output = "Disabled"
            if self.config["dump"] and verified:
                with self.open(f"telltale.leftovers.from.{process.pid}.bin") as handle:
                    for data, _ in verified:
                        handle.write(data)
                    output = handle.preferred_filename
            label = (
                "COPY"
                if len(verified) >= COPY_VERIFIED and steady
                else "TRACE"
                if verified
                else "NONE"
            )
            yield (
                0,
                (
                    process.pid,
                    process.name,
                    seen,
                    len(verified),
                    same,
                    format_hints.Hex(offset),
                    label,
                    format_hints.Hex(min((base for _, base in verified), default=0)),
                    output,
                ),
            )

    def run(self) -> renderers.TreeGrid:
        columns = [
            ("SourcePID", int),
            ("Source", str),
            ("PagesSeen", int),
            ("Verified", int),
            ("SameOffset", int),
            ("Offset", format_hints.Hex),
            ("Label", str),
            ("FirstSourceAddress", format_hints.Hex),
            ("File output", str),
        ]
        return renderers.TreeGrid(columns, self._generator())
