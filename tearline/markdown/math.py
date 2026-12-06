# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Math for mistletoe: ``$inline$`` and ``$$display$$``.

Mostly compatible with GitHub, Obsidian, and Pandoc.  Display math is a
block, as an image is: it stands alone in its paragraph.
"""

from __future__ import annotations

import re
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from mistletoe import span_token
from mistletoe.block_token import Paragraph
from mistletoe.span_token import LineBreak
from mistletoe.token import Token

_PATTERN = re.compile(
    r"\$\$(?P<display>(?:[^$\\]|\\.|\$(?!\$))+?)\$\$"
    r"|\$(?![\s$])(?P<inline>(?:[^$\\]|\\.)+?)(?<!\s)\$(?!\d)",
    re.DOTALL,
)


class Math(span_token.SpanToken):
    """Math, ``$...$`` or ``$$...$$``.

    Attributes:
        content: the LaTeX between the dollars, verbatim.
        display: whether it is display math, ``$$...$$``.
        source: the math as written, dollars and all.
    """

    pattern = _PATTERN
    parse_inner = False
    parse_group = 0
    precedence = 5  # as code spans: math is not parsed for emphasis
    repr_attributes = ("content", "display")

    def __init__(self, match: re.Match[str]) -> None:
        self.display = match.group("display") is not None
        content = match.group("display") if self.display else match.group("inline")
        self.content: str = content.strip() if self.display else content
        self.source: str = match.group(0)

    @classmethod
    def find(cls, string: str) -> Iterator[re.Match[str]]:
        position = 0
        while (match := cls.pattern.search(string, position)) is not None:
            start = i = match.start()
            while i > 0 and string[i - 1] == "\\":
                i -= 1
            if (start - i) % 2 == 0:
                yield match
                position = match.end()
            else:
                position = start + 1  # an escaped "$" opens nothing


@contextmanager
def enabled() -> Generator[None]:
    """Temporarily registers math syntax with mistletoe.

    Not thread-safe: mutates mistletoe's global token registries.
    """
    span_token.add_token(Math, 0)
    try:
        yield
    finally:
        span_token.remove_token(Math)


# -- checks ------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class NotStandalone:
    """Display math that shares its lines, or its paragraph, with other
    content, or sits in a heading, a table cell, or other markup."""

    math: Math
    line: int | None


Problem = NotStandalone


def check(document: Token) -> list[Problem]:
    """Find every display math that is not the only content of its paragraph."""
    return [
        NotStandalone(math, line)
        for math, parent, line in _displays(document)
        if not _alone(math, parent)
    ]


def _alone(math: Math, parent: Token) -> bool:
    """Whether ``math`` is all of ``parent``, a paragraph.

    The portion mark may sit on the line above, ``(U)`` then ``$$x$$``,
    which leaves a soft line break before the math once the mark is out.
    """
    if not isinstance(parent, Paragraph):
        return False
    match parent.children:
        case [only] if only is math:
            return True
        case [LineBreak(soft=True), only] if only is math:
            return True
    return False


def _displays(
    node: Token, line: int | None = None
) -> Generator[tuple[Math, Token, int | None], None, int | None]:
    """Yield ``(math, parent, line)`` for every display math, in source order.

    Returns the line ``node`` ends on, so a span after a line break is
    placed on the line it is written on.  Display math may itself span
    lines, so its newlines move the line too.
    """
    children: list[Token] = list(getattr(node, "children", None) or ())
    header: Token | None = getattr(node, "header", None)
    if header is not None:
        children.insert(0, header)

    for child in children:
        start = getattr(child, "line_number", line)
        if isinstance(child, Math) and child.display:
            yield child, node, start
        end = yield from _displays(child, start)
        if end is not None:
            if isinstance(child, LineBreak):
                end += 1
            elif isinstance(child, Math):
                end += child.source.count("\n")
        if not hasattr(child, "line_number"):
            line = end  # spans run on; a block does not move its sibling's line
    return line
