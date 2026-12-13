# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""A tearline document: Markdown with its portion marks and footnotes checked."""

from __future__ import annotations

from typing import assert_never

from mistletoe.block_token import (
    BlockCode,
    CodeFence,
    Document,
    Heading,
    SetextHeading,
    Table,
)
from mistletoe.utils import traverse

from tearline import latex
from tearline.diagnostics import Diagnostic, DiagnosticID, errors
from tearline.errors import ContractError, PortionMarkError
from tearline.markdown import footnotes, images, math, portion_marks


class TearlineDocument(Document):
    def __init__(
        self,
        text: str,
        *,
        name: str = "<string>",
    ) -> None:
        with footnotes.enabled(), math.enabled():
            super().__init__(text)
        self.name = name

        found, problems = portion_marks.extract(self, text.split("\n"))
        self.portion_marks = tuple(found)
        #: Whether any portion carries a well-formed mark, sourced or not.
        #: Prose such as "(see below)" is malformed, so it does not count.
        self.has_marks = any(portion.mark is not None for portion in found) or any(
            isinstance(problem, portion_marks.UnsourcedMark) for problem in problems
        )
        self._mark_diagnostics = tuple(
            _portion_diagnostic(problem, name) for problem in problems
        )

        diagnostics = _check_headings(self, name)
        diagnostics.extend(
            _image_diagnostic(problem, name) for problem in images.check(self)
        )
        diagnostics.extend(
            _math_diagnostic(problem, name) for problem in math.check(self)
        )

        self.footnote_definitions, problems = footnotes.resolve(self)
        diagnostics.extend(_footnote_diagnostic(problem, name) for problem in problems)

        self._other_diagnostics = tuple(diagnostics)

    def diagnostics_for(self, marked: bool) -> tuple[Diagnostic, ...]:
        """This document's diagnostics, in source order.

        Args:
            marked: Whether the report is portion-marked. If not, portions
                need no mark, so the portion-mark diagnostics are left out.
        """
        found = self._other_diagnostics
        if marked:
            found += self._mark_diagnostics
        return tuple(sorted(found, key=lambda diagnostic: diagnostic.sort_key))

    @property
    def diagnostics(self) -> tuple[Diagnostic, ...]:
        """Diagnostics as if this document were the whole report.

        It counts as marked if any of its portions carries a mark.
        """
        return self.diagnostics_for(self.has_marks)

    @property
    def is_valid(self) -> bool:
        return not errors(self.diagnostics)

    def raise_for_diagnostics(self) -> TearlineDocument:
        failures = errors(self.diagnostics)
        if failures:
            raise PortionMarkError(failures)
        return self

    def __repr__(self) -> str:
        failures = errors(self.diagnostics)
        state = "valid" if not failures else f"{len(failures)} error(s)"
        return f"<TearlineDocument {self.name!r} {state}>"


# -- portion marks ---------------------------------------------------------


def _portion_diagnostic(
    problem: portion_marks.Problem, source_name: str
) -> Diagnostic:
    kind = type(problem.block).__name__
    match problem:
        case portion_marks.MissingMark(block=Table()):
            code = DiagnosticID.MISSING_MARK
            message = (
                "Table does not have a portion mark; put one on its own "
                "line directly above the table"
            )
        case portion_marks.MissingMark(block=CodeFence()):
            code = DiagnosticID.MISSING_MARK
            message = (
                "CodeFence does not have a portion mark; add "
                'classification="(U)" to its info string'
            )
        case portion_marks.MissingMark(block=BlockCode()):
            code = DiagnosticID.MISSING_MARK
            message = (
                "indented code block cannot carry a portion mark; use a fenced "
                'code block with classification="(U)" in its info string'
            )
        case portion_marks.MissingMark(markup=None):
            code = DiagnosticID.MISSING_MARK
            message = f"{kind} does not begin with a portion mark"
        case portion_marks.MissingMark(markup=markup):
            code = DiagnosticID.MISSING_MARK
            message = (
                f"{kind} does not begin with a portion mark "
                f"(it begins with {markup} markup; "
                "a portion mark must be literal text)"
            )
        case portion_marks.MalformedMark(reason=reason):
            code = DiagnosticID.MALFORMED_MARK
            message = f"{kind} has a malformed portion mark: {reason}"
        case portion_marks.UnsourcedMark(mark=mark):
            code = DiagnosticID.UNSOURCED_MARK
            message = (
                f"{kind} has a portion mark ({mark}) that is not literally "
                "present in the source line; entity-encoded and generated marks "
                "are rejected because a human reader cannot see them"
            )
        case _:
            raise ContractError(f"unknown portion problem: {problem!r}")
    return Diagnostic(code=code, line=problem.line, message=message, filename=source_name)


# -- headings ----------------------------------------------------------------


def _check_headings(document: Document, source_name: str) -> list[Diagnostic]:
    deepest = max(latex.HEADING_COMMANDS)
    return [
        Diagnostic(
            line=heading.line_number,
            code=DiagnosticID.UNSUPPORTED_HEADING,
            message=f"level-{heading.level} heading has no LaTeX equivalent; "
            f"headings go at most {deepest} levels deep",
            filename=source_name,
        )
        for heading, _parent, _depth in traverse(
            document, klass=(Heading, SetextHeading)
        )
        if heading.level not in latex.HEADING_COMMANDS
    ]


# -- images ------------------------------------------------------------------


def _image_diagnostic(problem: images.Problem, source_name: str) -> Diagnostic:
    return Diagnostic(
        code=DiagnosticID.INLINE_IMAGE,
        line=problem.line,
        message=f"image {problem.image.src!r} must stand alone on its own line, "
        "with nothing before it but a portion mark and nothing after it",
        filename=source_name,
    )


# -- math --------------------------------------------------------------------


def _math_diagnostic(problem: math.Problem, source_name: str) -> Diagnostic:
    return Diagnostic(
        code=DiagnosticID.INLINE_DISPLAY_MATH,
        line=problem.line,
        message="display math ($$...$$) must stand alone on its own lines, "
        "with nothing before it but a portion mark and nothing after it",
        filename=source_name,
    )


# -- footnotes ---------------------------------------------------------------


def _footnote_diagnostic(
    problem: footnotes.Problem, source_name: str
) -> Diagnostic:
    match problem:
        case footnotes.UndefinedReference(reference=reference):
            code = DiagnosticID.UNDEFINED_FOOTNOTE
            message = f"footnote [^{reference.label}] is never defined"
        case footnotes.DuplicateDefinition(definition=definition, first=first):
            code = DiagnosticID.DUPLICATE_FOOTNOTE
            message = (
                f"footnote [^{definition.label}] is already defined on line "
                f"{first.line_number}"
            )
        case footnotes.NestedDefinition(definition=definition, enclosing=enclosing):
            code = DiagnosticID.NESTED_FOOTNOTE
            message = (
                f"footnote [^{definition.label}] is defined inside footnote "
                f"[^{enclosing.label}]; footnotes cannot have footnotes"
            )
        case footnotes.NestedReference(reference=reference, enclosing=enclosing):
            code = DiagnosticID.NESTED_FOOTNOTE
            message = (
                f"footnote [^{enclosing.label}] refers to footnote "
                f"[^{reference.label}]; footnotes cannot have footnotes"
            )
        case _:
            assert_never(problem)

    return Diagnostic(code=code, line=problem.line, message=message, filename=source_name)
