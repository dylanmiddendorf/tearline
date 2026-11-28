# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Custom exceptions raised by tearline."""

from __future__ import annotations

from collections.abc import Iterable

from tearline.diagnostics import Diagnostic, format_diagnostics


class TearlineError(Exception):
    pass


class ContractError(TearlineError):
    pass


class ConfigError(TearlineError):
    def __init__(self, message: str, *, key: str = "") -> None:
        self.key = key
        super().__init__(f"{key}: {message}" if key else message)


class PortionMarkError(TearlineError):
    def __init__(self, diagnostics: Iterable[Diagnostic]) -> None:
        self.diagnostics: tuple[Diagnostic, ...] = tuple(diagnostics)
        super().__init__(format_diagnostics(self.diagnostics))


class DecodeError(ConfigError):
    pass


class LaTeXError(TearlineError):
    def __init__(self, message: str, *, log: str = "") -> None:
        super().__init__(message)
        #: The relevant part of the LaTeX log, or ``""``.
        self.log = log
