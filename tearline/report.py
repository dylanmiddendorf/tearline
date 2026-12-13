# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

import os
from collections.abc import Iterable, Sequence

from mistletoe.block_token import Heading, SetextHeading
from mistletoe.utils import traverse

from tearline import latex, pdf
from tearline.cover import Cover
from tearline.diagnostics import Diagnostic, errors
from tearline.document import TearlineDocument
from tearline.errors import PortionMarkError
from tearline.renderer import LaTeXRenderer
from tearline.theme import CLASS_NAME


class Report:
    def __init__(
        self,
        documents: Iterable[TearlineDocument],
        cover: Cover,
        *,
        classification: str | None = None,
        toc: bool = True,
        watermark: str | None = None,
        search_paths: Sequence[str] = (),
    ) -> None:
        self.documents = tuple(documents)
        for document in self.documents:
            if not isinstance(document, TearlineDocument):
                raise TypeError(
                    f"a Report bundles TearlineDocuments, not "
                    f"{type(document).__name__}"
                )
        self.cover = cover
        #: Whether portions must carry marks: all of them or none. A CAB or
        #: CDIB means the report is marked; so does any mark in any document.
        self.is_marked = bool(
            cover.cab
            or cover.cui
            or any(document.has_marks for document in self.documents)
        )
        if self.is_marked and not classification:
            raise ValueError("a portion-marked report needs a classification banner")
        self.classification = classification
        self.toc = toc
        self.watermark = watermark
        self.search_paths = tuple(search_paths)
        self._diagnostics = tuple(
            diagnostic
            for document in self.documents
            for diagnostic in document.diagnostics_for(self.is_marked)
        )

    # -- checking ---------------------------------------------------------

    @property
    def diagnostics(self) -> tuple[Diagnostic, ...]:
        """Every document's diagnostics, in source order."""
        return self._diagnostics

    @property
    def is_valid(self) -> bool:
        """Whether no diagnostic is an error."""
        return not errors(self._diagnostics)

    def raise_for_diagnostics(self) -> Report:
        """Raise :class:`PortionMarkError` if any diagnostic is an error.

        Returns:
            ``self``, so this can be chained.
        """
        failures = errors(self._diagnostics)
        if failures:
            raise PortionMarkError(failures)
        return self

    # -- setting ----------------------------------------------------------

    def to_latex(self) -> str:
        self.raise_for_diagnostics()
        makecontents = "\\makecontents\n" if self.toc and self._has_headings() else ""
        return (
            f"\\documentclass{{{CLASS_NAME}}}\n"
            f"{_cover_definitions(self.cover, self.classification)}"
            f"\\watermark{{{latex.escape(self.watermark or '')}}}\n"
            "\\begin{document}\n"
            "\\makecover\n"
            f"{makecontents}{self._body()}"
            "\\end{document}\n"
        )

    def write_pdf(self, path: str) -> None:
        pdf.compile(self.to_latex(), path, inputs=self._search_directories())

    def __repr__(self) -> str:
        names = ", ".join(repr(document.name) for document in self.documents)
        failures = errors(self._diagnostics)
        state = "valid" if not failures else f"{len(failures)} error(s)"
        return f"<Report [{names}] {state}>"

    def _has_headings(self) -> bool:
        return any(
            any(traverse(document, klass=(Heading, SetextHeading)))
            for document in self.documents
        )

    def _body(self) -> str:
        label = len(self.documents) > 1
        return "".join(
            (_source_comment(document) if label else "")
            + LaTeXRenderer().render(document)
            for document in self.documents
        )

    def _search_directories(self) -> list[str]:
        return list(dict.fromkeys(os.path.abspath(d or ".") for d in self.search_paths))


def _source_comment(document: TearlineDocument) -> str:
    name = document.name.replace("\r", " ").replace("\n", " ")
    return f"\n% ---- {name} {'-' * max(3, 68 - len(name))}\n"


def _cover_definitions(cover: Cover, classification: str | None) -> str:
    parts = [
        f"\\title{{{latex.escape(cover.title)}}}\n",
        f"\\program{{{latex.escape(cover.program or '')}}}\n",
        f"\\documentnumber{{{latex.escape(cover.document_number or '')}}}\n",
        f"\\version{{{latex.escape(cover.version or '')}}}\n",
        f"\\date{{{cover.date.strftime('%Y%m%d')}}}\n",
        f"\\classification{{{latex.escape(classification or '')}}}\n",
        f"\\companylogo{{{cover.company_logo or ''}}}\n",
        f"\\programlogo{{{cover.program_logo or ''}}}\n",
    ]
    if cover.cab:
        parts.append(
            "\\cab{\n"
            f"  classified-by = {{{latex.escape(cover.cab.classified_by)}}},\n"
            f"  derived-from = {{{latex.escape(cover.cab.derived_from)}}},\n"
            f"  declassify-on = {{{cover.cab.declassify_on.strftime('%Y%m%d')}}}\n"
            "}\n"
        )
    if cover.cui:
        component, office = cover.cui.controlled_by
        parts.append(
            "\\cdib{\n"
            f"  component = {{{latex.escape(component)}}},\n"
            f"  office = {{{latex.escape(office)}}},\n"
            f"  category = {{{latex.escape(cover.cui.category)}}},\n"
            f"  distribution-control = "
            f"{{{latex.escape(cover.cui.distribution_control)}}},\n"
            f"  poc = {{{latex.escape(cover.cui.poc)}}}\n"
            "}\n"
        )
    return "".join(parts)
