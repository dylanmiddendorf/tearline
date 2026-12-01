# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Images for mistletoe: an image stands alone in its paragraph."""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass

from mistletoe.block_token import Paragraph
from mistletoe.span_token import Image, LineBreak
from mistletoe.token import Token


@dataclass(frozen=True, slots=True)
class NotStandalone:
    """An image that shares its line, or its paragraph, with other content."""

    image: Image
    line: int | None


Problem = NotStandalone


def check(document: Token) -> list[Problem]:
    """Find every image that is not the only content of its paragraph.

    Run after the portion marks are taken out, so that ``(U) ![a](a.png)``
    leaves the image alone in its paragraph.
    """
    return [
        NotStandalone(image, line)
        for image, parent, line in _images(document)
        if not (isinstance(parent, Paragraph) and parent.children == [image])
    ]


def _images(
    node: Token, line: int | None = None
) -> Generator[tuple[Image, Token, int | None], None, int | None]:
    """Yield ``(image, parent, line)`` for every image, in source order.

    Returns the line ``node`` ends on, so a span after a line break is
    placed on the line it is written on.
    """
    children: list[Token] = list(getattr(node, "children", None) or ())
    header: Token | None = getattr(node, "header", None)
    if header is not None:
        children.insert(0, header)

    for child in children:
        start = getattr(child, "line_number", line)
        if isinstance(child, Image):
            yield child, node, start
        end = yield from _images(child, start)
        if isinstance(child, LineBreak) and end is not None:
            end += 1
        if not hasattr(child, "line_number"):
            line = end  # spans run on; a block does not move its sibling's line
    return line
