# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

import datetime
import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Self

import yaml

from tearline import decode
from tearline.cover import ClassificationAuthority, Cover, CUIDesignationIndicator
from tearline.decode import Decoder
from tearline.errors import ConfigError


@dataclass(frozen=True, slots=True)
class Source:
    """A source file as the configuration lists it."""

    path: str


def _source(value: Any) -> Source:
    return Source(path=decode.path(value))


def _directory(path: str | None) -> str:
    return os.path.dirname(path) if path else ""


def _resolve(sources: Sequence[Source], directory: str) -> tuple[Source, ...]:
    if not directory:
        return tuple(sources)
    return tuple(
        Source(path=os.path.join(directory, source.path))
        for source in sources
    )


def _classification_authority(decoder: Decoder) -> ClassificationAuthority:
    return ClassificationAuthority(
        classified_by=decoder.scalar("classified_by", decode.text),
        derived_from=decoder.scalar("derived_from", decode.text),
        declassify_on=decoder.scalar("declassify_on", decode.date),
    )


def _cui_designation_indicator(decoder: Decoder) -> CUIDesignationIndicator:
    controlled_by = decoder.sequence("controlled_by", decode.text, ())
    if len(controlled_by) != 2:
        raise ConfigError(
            "expected two text elements", key=decoder.path_to("controlled_by")
        )
    component, office = controlled_by
    return CUIDesignationIndicator(
        controlled_by=(component, office),
        category=decoder.scalar("category", decode.text),
        distribution_control=decoder.scalar("distribution_control", decode.text),
        poc=decoder.scalar("poc", decode.text),
    )


def _cover(decoder: Decoder) -> Cover:
    return Cover(
        title=decoder.scalar("title", decode.text),
        program=decoder.scalar("program", decode.text, None),
        document_number=decoder.scalar("document_number", decode.text, None),
        version=decoder.scalar("version", decode.text, None),
        date=decoder.scalar("date", decode.date, datetime.date.today()),
        company_logo=decoder.scalar("company_logo", decode.path, None),
        program_logo=decoder.scalar("program_logo", decode.path, None),
        cab=decoder.mapping("classification_authority", _classification_authority, None),
        cui=decoder.mapping(
            "cui_designation_indicator", _cui_designation_indicator, None
        ),
    )


@dataclass
class Config:
    path: str
    cover: Cover
    #: The banner, printed verbatim; required only if the report is marked.
    classification: str | None
    sources: tuple[Source, ...]
    toc: bool = True
    watermark: str | None = None

    @classmethod
    def from_mapping(cls, data: Any, *, path: str) -> Self:
        with Decoder(data) as decoder:
            return cls(
                path=path,
                cover=decoder.mapping("cover", _cover),
                classification=decoder.scalar("classification", decode.banner, None),
                sources=_resolve(
                    decoder.sequence("sources", _source), _directory(path)
                ),
                toc=decoder.scalar("toc", decode.boolean, True),
                watermark=decoder.scalar("watermark", decode.text, None),
            )

    @classmethod
    def load(cls, path) -> Config:
        name = os.fspath(path)
        try:
            with open(name, "r", encoding="utf-8") as handle:
                text = handle.read()
        except OSError as exc:
            raise ConfigError(f"cannot read {name}: {exc.strerror}") from None
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            raise ConfigError(f"cannot parse {name}: {exc}") from None
        return cls.from_mapping(data, path=name)

    @property
    def directory(self) -> str:
        return _directory(self.path)
