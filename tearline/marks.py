# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

import re

PORTION_MARK_PATTERN = re.compile(r"\(([^()\n]*)\)[ \t]*")

INFO_STRING_MARK = re.compile(r'\bclassification="([^"]*)"')

_MARK_TEXT = re.compile(r"[A-Z0-9](?:[A-Z0-9 ,/-]*[A-Z0-9])?")


class MarkError(ValueError):
    """Text that was read for a portion mark does not hold one."""


class MissingMarkError(MarkError):
    """The text does not begin with anything in parentheses."""


class MalformedMarkError(MarkError):
    """The text begins with parentheses, but what is inside is not a mark."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def scan_mark(text: str) -> tuple[str, int]:
    match = PORTION_MARK_PATTERN.match(text)
    if match is None:
        raise MissingMarkError("no portion mark at the start of the portion")
    mark = match.group(1)
    if not _MARK_TEXT.fullmatch(mark):
        raise MalformedMarkError(
            f"({mark}) is not a portion mark; a mark holds only uppercase "
            "letters, digits, spaces, commas, '/' and '-', such as (U) or (S//NF)"
        )
    return mark, match.end()
