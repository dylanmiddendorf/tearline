# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Portion marks for mistletoe: the blocks that carry a portion mark."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from mistletoe.block_token import (
    BlockCode,
    BlockToken,
    CodeFence,
    Heading,
    Paragraph,
    SetextHeading,
    Table,
)
from mistletoe.span_token import RawText
from mistletoe.utils import traverse

from tearline.marks import (
    INFO_STRING_MARK,
    MalformedMarkError,
    MarkError,
    MissingMarkError,
    scan_mark,
)

#: Block types that must carry a portion mark.
PORTION_BEARING: tuple[type, ...] = (
    Paragraph,
    Heading,
    SetextHeading,
    Table,
    BlockCode,
    CodeFence,
)


@dataclass(frozen=True, slots=True)
class PortionMark:
    block: BlockToken
    mark: str | None
    line: int | None


# -- problems ----------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class MissingMark:
    block: BlockToken
    line: int | None
    markup: str | None = None


@dataclass(frozen=True, slots=True)
class MalformedMark:
    block: BlockToken
    line: int | None
    reason: str


@dataclass(frozen=True, slots=True)
class UnsourcedMark:
    block: BlockToken
    line: int | None
    mark: str


Problem = MissingMark | MalformedMark | UnsourcedMark


# -- extraction --------------------------------------------------------------


def extract(
    document: BlockToken, lines: Sequence[str]
) -> tuple[list[PortionMark], list[Problem]]:
    portions: list[PortionMark] = []
    problems: list[Problem] = []

    _attach_table_marks(document)
    for block, _p, _d in traverse(document, klass=PORTION_BEARING):
        found = _read_mark(block, lines)

        if isinstance(found, Problem):
            problems.append(found)

        portion_mark = found if isinstance(found, str) else None
        line_number = getattr(block, "line_number", None)
        block.portion_mark = portion_mark
        portions.append(PortionMark(block, portion_mark, line_number))

    # traverse() is breadth-first.
    portions.sort(key=lambda portion: portion.line or 0)
    return portions, problems


def _attach_table_marks(document: BlockToken) -> None:
    for table, parent, _d in list(traverse(document, klass=Table)):
        table.portion_mark_line = None
        siblings = parent.children
        index = next(i for i, child in enumerate(siblings) if child is table)
        if index == 0:
            continue
        above = siblings[index - 1]
        if not (
            isinstance(above, Paragraph)
            and above.line_number == table.line_number - 1
            and len(above.children) == 1
            and isinstance(above.children[0], RawText)
            and _is_bare_mark(above.children[0].content)
        ):
            continue
        table.portion_mark_line = above
        parent.children = siblings[: index - 1] + siblings[index:]


def _is_bare_mark(text: str) -> bool:
    """Whether ``text`` is a well-formed mark and nothing else.

    Prose such as "(see below)" above a table stays a paragraph of its own.
    """
    try:
        _mark, end = scan_mark(text)
    except MarkError:
        return False
    return end == len(text)


def _source_line(lines: Sequence[str], line_number: int) -> str:
    if 1 <= line_number <= len(lines):
        return lines[line_number - 1]
    return ""


def _read_mark(block: BlockToken, lines: Sequence[str]) -> str | Problem | None:
    if isinstance(block, Table):
        if block.portion_mark_line is None:
            return MissingMark(block, block.line_number)
        return _read_text_mark(block, block.portion_mark_line, lines)
    if isinstance(block, (BlockCode, CodeFence)):
        return _read_code_mark(block, lines)
    return _read_text_mark(block, block, lines)


def _read_text_mark(
    block: BlockToken, text: BlockToken, lines: Sequence[str]
) -> str | Problem | None:
    children = text.children or []
    if not children:
        return None # empty ATX heading ("#")

    line: int = text.line_number  # type: ignore
    first = children[0]
    if not isinstance(first, RawText):
        # "**(U)**" is not a mark.
        return MissingMark(block, line, markup=type(first).__name__.lower())

    try:
        mark, end = scan_mark(first.content)
    except MalformedMarkError as exc:
        return MalformedMark(block, line, exc.reason)
    except MissingMarkError:
        return MissingMark(block, line)

    # mistletoe unescapes entities, so "&#40;U&#41;" arrives as "(U)". The
    # source must show the mark literally.
    if f"({mark})" not in _source_line(lines, line):
        return UnsourcedMark(block, line, mark)

    first.content = first.content[end:]
    if not first.content and len(children) > 1:
        text.children = list(children[1:])

    return mark


def _read_code_mark(
    code: BlockCode | CodeFence, lines: Sequence[str]
) -> str | Problem:
    line = code.line_number
    if not isinstance(code, CodeFence):
        # An indented code block has no info string to carry a mark.
        return MissingMark(code, line)
    found = INFO_STRING_MARK.search(code.info_string or "")
    if found is None:
        return MissingMark(code, line)

    value = found.group(1)
    try:
        mark, end = scan_mark(value)
    except MalformedMarkError as exc:
        return MalformedMark(code, line, exc.reason)
    except MissingMarkError:
        return MalformedMark(
            code,
            line,
            f'classification="{value}" is not a mark in parentheses, '
            "such as (U) or (S//NF)",
        )
    if value[end:]:
        return MalformedMark(
            code, line, f"unexpected text {value[end:]!r} after ({mark})"
        )

    if found.group(0) not in _source_line(lines, line):
        return UnsourcedMark(code, line, mark)
    return mark
