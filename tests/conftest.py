"""Collect ``tests/spec/**/*.md`` examples as pytest items."""

from __future__ import annotations

import difflib
from pathlib import Path

import pytest

import specfile

SPEC_ROOT = Path(__file__).parent / "spec"


def pytest_collect_file(parent: pytest.Collector, file_path: Path):
    if file_path.suffix == ".md" and SPEC_ROOT in file_path.parents:
        return SpecFile.from_parent(parent, path=file_path)
    return None


class SpecFile(pytest.File):
    def collect(self):
        for example in specfile.parse(self.path):
            yield SpecItem.from_parent(self, name=example.name, example=example)


class SpecMismatch(AssertionError):
    pass


class SpecItem(pytest.Item):
    def __init__(self, *, example: specfile.Example, **kwargs) -> None:
        super().__init__(**kwargs)
        self.example = example

    def runtest(self) -> None:
        actual = specfile.run(self.example.input, marked=self.example.marked)
        expected = self.example.expected
        if actual != expected:
            raise SpecMismatch(expected, actual)

    def repr_failure(self, excinfo):
        if not isinstance(excinfo.value, SpecMismatch):
            return super().repr_failure(excinfo)
        expected, actual = excinfo.value.args
        diff = difflib.unified_diff(
            expected.split("\n"),
            actual.split("\n"),
            "expected",
            "actual",
            lineterm="",
        )
        return f"input:\n{self.example.input}\n" + "\n".join(diff)

    def reportinfo(self):
        return self.path, self.example.line - 1, f"{self.path.name}::{self.name}"
