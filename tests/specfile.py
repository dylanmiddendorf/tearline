"""Spec files: Markdown examples paired with the output tearline must give.

A spec file is ordinary Markdown. Each example is a fence of exactly 32
backticks (as in the CommonMark spec) with the info string ``example``.
Lines holding only ``.`` split the body into the Markdown input, the
expected LaTeX, and, optionally, the expected diagnostics, one
``<code> <line>`` per line::

    ```````````````````````````````` example
    (U) Hello *world*
    .
    \\portionmark{U}Hello \\textit{world}
    ````````````````````````````````

Leaving out the second ``.`` means the example expects no diagnostics. An
error stops the compile, so an example that expects one leaves the LaTeX
section empty::

    ```````````````````````````````` example
    ###### (U) Six
    .
    .
    TL004 1
    ````````````````````````````````

An example runs as one document of a portion-marked report. The info string
``example unmarked`` runs it in an unmarked report instead, where portions
need no mark.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from tearline.diagnostics import errors
from tearline.document import TearlineDocument
from tearline.renderer import LaTeXRenderer

FENCE = "`" * 32
_OPEN = re.compile(re.escape(FENCE) + r" *example(?: +(unmarked))?")
_HEADING = re.compile(r"#{1,6} +(.*?)")
SEPARATOR = "."


@dataclass(frozen=True)
class Example:
    name: str
    #: 1-based line of the opening fence, for failure reports.
    line: int
    input: str
    latex: str
    diagnostics: str
    #: Whether the example runs as part of a portion-marked report.
    marked: bool = True

    @property
    def expected(self) -> str:
        return format_expected(self.latex, self.diagnostics)


class SpecError(Exception):
    """A spec file is malformed."""


def format_expected(latex: str, diagnostics: str) -> str:
    """The canonical text of an example's expected output."""
    latex, diagnostics = latex.strip(), diagnostics.strip()
    if not diagnostics:
        return latex
    if not latex:
        return f"{SEPARATOR}\n{diagnostics}"
    return f"{latex}\n{SEPARATOR}\n{diagnostics}"


def parse(path: Path) -> Iterator[Example]:
    lines = path.read_text(encoding="utf-8").split("\n")
    heading = path.stem
    counts: dict[str, int] = {}
    index = 0
    while index < len(lines):
        line = lines[index]
        if found := _HEADING.fullmatch(line):
            heading = found.group(1)
        if not (opening := _OPEN.fullmatch(line)):
            index += 1
            continue

        start = index
        try:
            close = lines.index(FENCE, start + 1)
        except ValueError:
            raise SpecError(f"{path}:{start + 1}: example is never closed") from None
        body = lines[start + 1 : close]
        splits = [i for i, text in enumerate(body) if text == SEPARATOR]
        if len(splits) not in (1, 2):
            raise SpecError(
                f"{path}:{start + 1}: example needs one or two {SEPARATOR!r} lines"
            )
        first = splits[0]
        second = splits[1] if len(splits) == 2 else len(body)

        slug = re.sub(r"\W+", "-", heading).strip("-") or path.stem
        counts[slug] = counts.get(slug, 0) + 1
        yield Example(
            name=f"{slug}-{counts[slug]}",
            line=start + 1,
            input="\n".join(body[:first]) + "\n",
            latex="\n".join(body[first + 1 : second]),
            diagnostics="\n".join(body[second + 1 :]),
            marked=opening.group(1) is None,
        )
        index = close + 1


def run(markdown: str, *, marked: bool = True) -> str:
    """Compile ``markdown`` and format the result like an example's output."""
    document = TearlineDocument(markdown)
    found = document.diagnostics_for(marked)
    # An error stops the compile, so nothing would be rendered.
    latex = "" if errors(found) else LaTeXRenderer().render(document)
    diagnostics = "\n".join(f"{d.code} {d.line}" for d in found)
    return format_expected(latex, diagnostics)
