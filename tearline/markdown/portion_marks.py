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
    PORTION_MARK_PATTERN,
    MalformedMarkError,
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
    """A portion-bearing block and the mark it carries.

    Attributes:
        block: the block; a table's mark line is not a portion of its own.
        mark: the mark without its parentheses, or ``None`` when the portion
            has a problem or is empty.
        line: the line the block starts on.
    """

    block: BlockToken
    mark: str | None
    line: int | None


# -- problems ----------------------------------------------------------------
#
# ``line`` is where the mark is, or should be: for a table with a mark line,
# that line rather than the table's own.


@dataclass(frozen=True, slots=True)
class MissingMark:
    """A portion with no mark.

    Attributes:
        markup: the kind of markup the portion begins with where a mark was
            expected, lowercased, or ``None`` when it begins with plain text
            or the block takes its mark some other way.
    """

    block: BlockToken
    line: int | None
    markup: str | None = None


@dataclass(frozen=True, slots=True)
class MalformedMark:
    """A portion whose mark does not have the shape of one; ``reason`` says why."""

    block: BlockToken
    line: int | None
    reason: str


@dataclass(frozen=True, slots=True)
class UnsourcedMark:
    """A portion whose ``mark`` is not literally written in its source line."""

    block: BlockToken
    line: int | None
    mark: str


Problem = MissingMark | MalformedMark | UnsourcedMark


# -- extraction --------------------------------------------------------------


def extract(
    document: BlockToken, lines: Sequence[str]
) -> tuple[list[PortionMark], list[Problem]]:
    """Lift the portion marks in ``document`` out of its text.

    Every portion-bearing block gets a ``portion_mark`` attribute, the same
    value as its :class:`PortionMark`'s ``mark``, and loses the mark from its
    text.  A table's mark line leaves the tree.

    Args:
        document: the parsed tree; modified in place.
        lines: the source ``document`` was parsed from, split into lines.

    Returns:
        The portions in source order, and the problems found, unordered.
    """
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
    """Give each table the mark written on the line directly above it.

    A line holding nothing but a mark, with no blank line before the table,
    parses as a one-line paragraph followed by the table.  That paragraph
    becomes ``table.portion_mark_line`` and leaves the tree, since the mark
    is rendered with the table.
    """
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
            and PORTION_MARK_PATTERN.fullmatch(above.children[0].content)
        ):
            continue
        table.portion_mark_line = above
        parent.children = siblings[: index - 1] + siblings[index:]


def _source_line(lines: Sequence[str], line_number: int) -> str:
    """Return the 1-based source line, or ``""`` when out of range."""
    if 1 <= line_number <= len(lines):
        return lines[line_number - 1]
    return ""


def _read_mark(block: BlockToken, lines: Sequence[str]) -> str | Problem | None:
    """Return the mark of one bearing block, or what is wrong with it.

    ``None`` means the block has nothing to mark.
    """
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
    """Read and remove the mark that begins the text of ``text``.

    ``text`` is ``block`` itself, or the mark line of the table ``block``.
    """
    children = text.children or []
    if not children:
        return None # empty ATX heading ("#")

    line: int = text.line_number  # type: ignore
    first = children[0]
    if not isinstance(first, RawText):
        # A bolded mark parses to a Strong first child, not RawText.  Rejecting
        # it is the right answer -- "**(U)**" is not a mark -- but it is a
        # deliberate decision, not a discovery (design doc §5.3).
        return MissingMark(block, line, markup=type(first).__name__.lower())

    try:
        mark, end = scan_mark(first.content)
    except MalformedMarkError as exc:
        return MalformedMark(block, line, exc.reason)
    except MissingMarkError:
        return MissingMark(block, line)

    # The source text is authoritative (design doc §3.3, §7.4).  mistletoe runs
    # fallback text through `html.unescape`, so "&#40;U&#41;" reaches us as the
    # string "(U)".  Accepting that would let a portion look marked to the
    # compiler and unmarked to a human reviewing the Markdown -- exactly the
    # divergence a marking tool must refuse.
    if f"({mark})" not in _source_line(lines, line):
        return UnsourcedMark(block, line, mark)

    first.content = first.content[end:]
    if not first.content and len(children) > 1:
        # Drop the empty leading RawText the mark left behind, so renderers
        # do not have to special-case it (design doc §7.7).
        text.children = list(children[1:])

    return mark


def _read_code_mark(
    code: BlockCode | CodeFence, lines: Sequence[str]
) -> str | Problem:
    """Read the ``classification="(...)"`` in a code block's info string."""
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

    # CommonMark decodes entities in info strings too; see _read_text_mark.
    if found.group(0) not in _source_line(lines, line):
        return UnsourcedMark(code, line, mark)
    return mark
