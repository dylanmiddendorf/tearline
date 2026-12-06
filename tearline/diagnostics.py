# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import Enum


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"

    def __str__(self) -> str:
        return self.value


class DiagnosticID(Enum):
    MISSING_MARK = ("TL001", Severity.ERROR)
    MALFORMED_MARK = ("TL002", Severity.ERROR)
    UNSOURCED_MARK = ("TL003", Severity.ERROR)
    UNSUPPORTED_HEADING = ("TL004", Severity.ERROR)
    UNDEFINED_FOOTNOTE = ("TL005", Severity.ERROR)
    DUPLICATE_FOOTNOTE = ("TL006", Severity.ERROR)
    NESTED_FOOTNOTE = ("TL007", Severity.ERROR)
    INLINE_IMAGE = ("TL008", Severity.ERROR)
    INLINE_DISPLAY_MATH = ("TL009", Severity.ERROR)

    def __init__(self, code: str, severity: Severity) -> None:
        self.code = code
        self.severity = severity

    def __str__(self) -> str:
        return self.code


@dataclass(frozen=True)
class Diagnostic:
    code: DiagnosticID
    line: int | None
    message: str
    filename: str = "<string>"

    @property
    def severity(self) -> Severity:
        """Whether this stops the compile; see :attr:`Code.severity`."""
        return self.code.severity

    def __str__(self) -> str:
        where = self.filename
        if self.line is not None:
            where = f"{where}:{self.line}"
        return f"{where}: {self.severity}[{self.code}]: {self.message}"

    @property
    def sort_key(self) -> tuple[int, str, str]:
        return (self.line or 0, self.code.value, self.message)


def errors(diagnostics: Iterable[Diagnostic]) -> tuple[Diagnostic, ...]:
    return tuple(d for d in diagnostics if d.severity is Severity.ERROR)


def warnings(diagnostics: Iterable[Diagnostic]) -> tuple[Diagnostic, ...]:
    return tuple(d for d in diagnostics if d.severity is Severity.WARNING)


def format_diagnostics(diagnostics: Sequence[Diagnostic]) -> str:
    if not diagnostics:
        return "no diagnostics"
    counts = []
    for severity, noun in (
        (Severity.ERROR, "portion mark error"),
        (Severity.WARNING, "warning"),
    ):
        count = sum(1 for d in diagnostics if d.severity is severity)
        if count:
            counts.append(f"{count} {noun}{'' if count == 1 else 's'}")
    body = "\n".join(str(diagnostic) for diagnostic in diagnostics)
    return f"{', '.join(counts)}:\n{body}"
