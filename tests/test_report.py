"""Whether a report is portion-marked: all of it or none of it."""

from __future__ import annotations

import datetime

import pytest

from tearline.config import Config
from tearline.cover import ClassificationAuthority, Cover, CUIDesignationIndicator
from tearline.diagnostics import DiagnosticID
from tearline.document import TearlineDocument
from tearline.report import Report

COVER = Cover(title="Guide")
CAB = ClassificationAuthority(
    classified_by="Someone",
    derived_from="Somewhere",
    declassify_on=datetime.date(2051, 8, 1),
)
CDIB = CUIDesignationIndicator(
    controlled_by=("Component", "Office"),
    category="CTI",
    distribution_control="X",
    poc="poc@example.com",
)

MARKED = "(U) Marked.\n"
UNMARKED = "Unmarked.\n\nAlso unmarked.\n"


def documents(*texts: str) -> list[TearlineDocument]:
    return [TearlineDocument(text, name=f"{i}.md") for i, text in enumerate(texts)]


def missing(report: Report) -> list[tuple[str, int | None]]:
    return [
        (d.filename, d.line)
        for d in report.diagnostics
        if d.code is DiagnosticID.MISSING_MARK
    ]


def test_no_marks_is_unmarked_and_valid():
    report = Report(documents(UNMARKED, "(see below) prose\n"), COVER)
    assert not report.is_marked
    assert report.diagnostics == ()


def test_unmarked_needs_no_banner():
    latex = Report(documents(UNMARKED), COVER).to_latex()
    assert "\\classification{}\n" in latex
    assert "\\portionmark" not in latex


def test_unmarked_may_have_a_banner():
    latex = Report(documents(UNMARKED), COVER, classification="PROPRIETARY").to_latex()
    assert "\\classification{PROPRIETARY}\n" in latex


def test_one_mark_marks_every_document():
    report = Report(documents(MARKED, UNMARKED), COVER, classification="UNCLASSIFIED")
    assert report.is_marked
    assert missing(report) == [("1.md", 1), ("1.md", 3)]


def test_unsourced_mark_counts_as_a_mark():
    report = Report(documents("&#40;U&#41; Hidden.\n"), COVER, classification="U")
    assert report.is_marked
    assert [d.code for d in report.diagnostics] == [DiagnosticID.UNSOURCED_MARK]


def test_malformed_parenthetical_does_not_count():
    report = Report(documents("(see below) prose\n"), COVER)
    assert not report.is_marked


@pytest.mark.parametrize(
    "cover",
    [
        Cover(title="Guide", cab=CAB),
        Cover(title="Guide", cui=CDIB),
    ],
    ids=["cab", "cdib"],
)
def test_authority_block_marks_the_report(cover):
    report = Report(documents(UNMARKED), cover, classification="SECRET")
    assert report.is_marked
    assert missing(report) == [("0.md", 1), ("0.md", 3)]


def test_marked_report_needs_a_banner():
    with pytest.raises(ValueError, match="classification banner"):
        Report(documents(MARKED), COVER)


def test_config_classification_is_optional():
    config = Config.from_mapping(
        {"cover": {"title": "Guide"}, "sources": ["a.md"]}, path="tearline.yaml"
    )
    assert config.classification is None
