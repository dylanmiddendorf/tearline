# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

from collections.abc import Mapping

from mistletoe.base_renderer import BaseRenderer
from mistletoe.span_token import Image, LineBreak

from tearline import latex
from tearline.document import TearlineDocument
from tearline.markdown.footnotes import FootnoteDefinition
from tearline.markdown.math import Math


class LaTeXRenderer(BaseRenderer):
    def __init__(self) -> None:
        super().__init__()
        self.render_map.update(
            TearlineDocument=self.render_document,
            FootnoteReference=self.render_footnote_reference,
            Math=self.render_math,
        )

        self._notes: Mapping[int, FootnoteDefinition] = {}
        self._set_notes: set[int] = set()
        self._in_table_header = False
        self._deferred_footnotes: list[str] | None = None

    def render_document(self, token: TearlineDocument) -> str:
        self._notes = {
            note.number: note
            for note in token.footnote_definitions.values()
            if note.number
        }
        self._set_notes = set()
        try:
            return self.render_inner(token)
        finally:
            self._notes = {}
            self._set_notes = set()

    @staticmethod
    def render_portion_mark(token) -> str:
        portion_mark = getattr(token, "portion_mark", None)
        if portion_mark is None:
            return ""

        return f"\\portionmark{{{latex.escape(portion_mark)}}}"

    @staticmethod
    def render_block_mark(token) -> str:
        """A block's mark, as the argument its environment takes."""
        return f"{{{latex.escape(getattr(token, 'portion_mark', None) or '')}}}"

    # -- span tokens ------------------------------------------------------

    def render_raw_text(self, token) -> str:
        return latex.escape(token.content)

    def render_footnote_reference(self, token) -> str:
        footnote = self._notes.get(token.number)
        if footnote is None:
            return latex.escape(f"[^{token.label}]")
        if footnote.number in self._set_notes:
            return f"\\repeatnotemark{{{footnote.number}}}"
        self._set_notes.add(footnote.number)
        return self.render_footnote(footnote)

    def render_footnote(self, footnote: FootnoteDefinition) -> str:
        notes, self._notes = self._notes, {}
        try:
            text = "\n\n".join(
                self.render(block).strip() for block in footnote.children
            )
        finally:
            self._notes = notes
        save = f"\\savenotemark{{{footnote.number}}}"
        if self._deferred_footnotes is not None:
            self._deferred_footnotes.append(text)
            return f"\\footnotemark{{}}{save}"
        return f"\\footnote{{{text}}}{save}"

    @staticmethod
    def render_math(token) -> str:
        if token.display:
            return f"\\[\n{token.content}\n\\]"
        return f"\\({token.content}\\)"

    def render_strong(self, token) -> str:
        return f"\\textbf{{{self.render_inner(token)}}}"

    def render_emphasis(self, token) -> str:
        return f"\\textit{{{self.render_inner(token)}}}"

    def render_strikethrough(self, token) -> str:
        return f"\\sout{{{self.render_inner(token)}}}"

    @staticmethod
    def render_inline_code(token) -> str:
        return f"\\texttt{{{latex.escape(token.children[0].content)}}}"

    def render_escape_sequence(self, token) -> str:
        return self.render_inner(token)

    @staticmethod
    def render_line_break(token) -> str:
        return "\n" if token.soft else "\\newline\n"

    def render_link(self, token) -> str:
        target = latex.escape_url(token.target)
        return f"\\href{{{target}}}{{{self.render_inner(token)}}}"

    @staticmethod
    def render_auto_link(token) -> str:
        return f"\\url{{{latex.escape_url(token.target)}}}"

    @staticmethod
    def render_image(token) -> str:
        return f"\n\\includegraphics{{{token.src}}}\n"

    def render_heading(self, token) -> str:
        inner = f"{self.render_portion_mark(token)}{self.render_inner(token)}"
        command = latex.HEADING_COMMANDS.get(
            token.level, latex.HEADING_COMMANDS[max(latex.HEADING_COMMANDS)]
        )
        return f"\n{command}{{{inner}}}\n"

    def render_paragraph(self, token) -> str:
        if (block := _standalone_block(token)) is not None:
            environment = "image" if isinstance(block, Image) else "portion"
            return (
                f"\n\\begin{{{environment}}}{self.render_block_mark(token)}\n"
                f"{self.render(block).strip()}\n"
                f"\\end{{{environment}}}\n"
            )
        return f"\n{self.render_portion_mark(token)}{self.render_inner(token)}\n"

    def render_quote(self, token) -> str:
        return f"\\begin{{quote}}\n{self.render_inner(token)}\\end{{quote}}\n"

    def render_block_code(self, token) -> str:
        mark = self.render_block_mark(token)
        language = _code_language(getattr(token, "info_string", None) or "")
        # First letter only: str.capitalize would turn "JSON" into "Json".
        language = language[:1].upper() + language[1:]
        label = f"[{latex.escape(language)}]" if language else ""
        content = token.children[0].content if token.children else ""
        return f"\n\\begin{{code}}{label}{mark}\n{content}\\end{{code}}\n"

    def render_list(self, token) -> str:
        environment = "enumerate" if token.start is not None else "itemize"
        opening = ""
        if token.start is not None and token.start != 1:
            opening = f"\\setcounter{{enumi}}{{{token.start - 1}}}\n"
        return (
            f"\\begin{{{environment}}}\n"
            f"{opening}{self.render_inner(token)}"
            f"\\end{{{environment}}}\n"
        )

    def render_list_item(self, token) -> str:
        inner = self.render_inner(token).strip()
        return f"\\item {inner}\n"

    def render_table(self, token) -> str:
        deferred, self._deferred_footnotes = self._deferred_footnotes, []
        try:
            header = ""
            if hasattr(token, "header"):
                header = self.render_table_cells(token.header, header=True)
            body = self.render_inner(token)
            texts = self._deferred_footnotes
        finally:
            self._deferred_footnotes = deferred

        mark = self.render_block_mark(token)
        return (
            f"\n\\begin{{datatable}}{mark}{{{_column_spec(token)}}}{{{header}}}\n"
            f"{body}"
            "\\end{datatable}\n"
            f"{_footnote_texts(texts)}"
        )

    def render_table_row(self, token) -> str:
        return self.render_table_cells(token) + " \\\\\n"

    def render_table_cells(self, token, header: bool = False) -> str:
        was_header, self._in_table_header = self._in_table_header, header
        try:
            return " & ".join(self.render(cell) for cell in token.children)
        finally:
            self._in_table_header = was_header

    def render_table_cell(self, token) -> str:
        inner = self.render_inner(token)
        if self._in_table_header:
            inner = f"\\thead{{{inner}}}"
        return inner

    @staticmethod
    def render_thematic_break(token) -> str:
        return "\n{\\color{hairline}\\hrulefill}\n"


def _code_language(info_string: str) -> str:
    """A fence's language: its first word (``python ...``), or its first
    class in attribute braces (``{.sh ...}``); empty when it names none."""
    if info_string.startswith("{"):
        attributes = info_string.strip("{} ").split()
        return next(
            (a[1:] for a in attributes if a.startswith(".") and len(a) > 1), ""
        )
    first = info_string.split(maxsplit=1)[0] if info_string.strip() else ""
    return "" if "=" in first else first


def _standalone_block(paragraph):
    """The image or display math that is all of ``paragraph``, if one is.

    The checks in :mod:`tearline.markdown.images` and
    :mod:`tearline.markdown.math` turn away any other place for them.
    """
    match paragraph.children:
        case [Image() as image]:
            return image
        case [Math(display=True) as math]:
            return math
        case [LineBreak(soft=True), Math(display=True) as math]:
            return math  # its mark was on the line above
    return None


def _column_spec(token) -> str:
    alignments = {None: "l", 0: "c", 1: "r"}
    try:
        return " ".join(alignments[column] for column in token.column_align)
    except KeyError:
        raise RuntimeError(
            f"unrecognized column alignment in {token.column_align!r}"
        ) from None


def _footnote_texts(texts: list[str]) -> str:
    if not texts:
        return ""
    notes = "".join(
        f"\\stepcounter{{footnote}}\\footnotetext{{{text}}}\n" for text in texts
    )
    return f"\\addtocounter{{footnote}}{{-{len(texts)}}}\n{notes}"
