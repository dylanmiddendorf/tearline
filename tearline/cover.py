# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

import datetime
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ClassificationAuthority:
    """The classification authority block (CAB)."""

    classified_by: str
    derived_from: str
    declassify_on: datetime.date


@dataclass(frozen=True, slots=True)
class CUIDesignationIndicator:
    """The CUI designation indicator block."""

    #: ``(component, office)``.
    controlled_by: tuple[str, str]
    category: str
    distribution_control: str
    poc: str


@dataclass(frozen=True, slots=True)
class Cover:
    """The cover page and the running headers' definitions."""

    title: str
    program: str | None = None
    document_number: str | None = None
    #: Printed verbatim (e.g. "Rev. A", "Version 2.0"); conventions vary too much to format.
    version: str | None = None
    date: datetime.date = field(default_factory=datetime.date.today)
    #: Logo paths, relative to wherever the report's search paths point.
    company_logo: str | None = None
    program_logo: str | None = None
    cab: ClassificationAuthority | None = None
    cui: CUIDesignationIndicator | None = None
