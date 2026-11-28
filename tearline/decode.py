# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

import datetime
from collections.abc import Callable, Mapping, Sequence
from types import TracebackType
from typing import Any, Protocol, Self, overload

from typing_extensions import Sentinel

from tearline.errors import DecodeError

type Converter[T] = Callable[[Any], T]

#: Decodes a mapping: takes its :class:`Decoder` and returns the value.
type DecodeFunction[T] = Callable[[Decoder], T]


class Decodable(Protocol):
    @classmethod
    def decode(cls, decoder: Decoder) -> Self: ...


def text(value: Any) -> str:
    if isinstance(value, str):
        return value
    raise ValueError(f"expected text, found {type(value).__name__}")


def boolean(value: Any) -> bool:
    """A YAML boolean; unlike ``bool``, the text ``"false"`` is an error, not true."""
    if isinstance(value, bool):
        return value
    raise ValueError(f"expected true or false, found {value!r}")


def date(value: Any) -> datetime.date:
    match value:
        case datetime.datetime():
            return value.date()
        case datetime.date():
            return value
        case int() | str():
            try:
                return datetime.date.fromisoformat(str(value))
            except ValueError:
                raise ValueError(f"expected date, found {value!r}") from None
    raise ValueError(f"expected date, found {type(value).__name__}")


def banner(value: Any) -> str:
    """The document's banner marking, taken as written; tearline does not check it."""
    marking = text(value).strip()
    if not marking:
        raise ValueError("expected a banner marking, found nothing")
    return marking


def path(value: Any) -> str:
    file_path = text(value)
    if file_path.startswith("/"):
        raise ValueError(f"expected a relative path, got: {file_path!r}")
    return file_path


REQUIRED = Sentinel("REQUIRED")


class Decoder:
    def __init__(self, data: Mapping | None, path: str = "") -> None:
        if data is not None and not isinstance(data, Mapping):
            raise DecodeError(
                f"expected a mapping, found {type(data).__name__}", key=path
            )
        self._data = {} if data is None else dict(data)
        self._path = path

    def path_to(self, key: str) -> str:
        return f"{self._path}.{key}" if self._path else key

    @overload
    def scalar[T](self, key: str, converter: Converter[T]) -> T: ...
    @overload
    def scalar[T, D](self, key: str, converter: Converter[T], default: D) -> T | D: ...
    def scalar[T, D](
        self, key: str, converter: Converter[T], default: D | REQUIRED = REQUIRED
    ) -> T | D:
        if key not in self._data:
            return self._resolve_missing(key, default)
        return self._convert(self._data.pop(key), converter, key)

    @overload
    def sequence[T](self, key: str, converter: Converter[T]) -> tuple[T, ...]: ...
    @overload
    def sequence[T, D](
        self, key: str, converter: Converter[T], default: D
    ) -> tuple[T, ...] | D: ...
    def sequence[T, D](
        self,
        key: str,
        converter: Converter[T],
        default: D | REQUIRED = REQUIRED,
    ) -> tuple[T, ...] | D:
        if key not in self._data:
            return self._resolve_missing(key, default)

        if (value := self._data.pop(key)) is None:
            return ()
        if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            return tuple(
                self._convert(item, converter, f"{key}[{idx}]")
                for idx, item in enumerate(value)
            )
        return (self._convert(value, converter, key),)

    @overload
    def mapping[T: Decodable](self, key: str, kind: type[T]) -> T: ...
    @overload
    def mapping[T: Decodable, D](
        self, key: str, kind: type[T], default: D
    ) -> T | D: ...
    @overload
    def mapping[T](self, key: str, kind: DecodeFunction[T]) -> T: ...
    @overload
    def mapping[T, D](
        self, key: str, kind: DecodeFunction[T], default: D
    ) -> T | D: ...
    def mapping[T, D](
        self,
        key: str,
        kind: type[Decodable] | DecodeFunction[T],
        default: D | REQUIRED = REQUIRED,
    ) -> T | D:
        """Decode the mapping at ``key``.

        ``kind`` is either a :class:`Decodable` type, decoded with its
        ``decode`` classmethod, or a function taking the nested
        :class:`Decoder`.
        """
        if key not in self._data:
            return self._resolve_missing(key, default)
        return self.decode(kind, self._data.pop(key), self.path_to(key))

    @overload
    @classmethod
    def decode[D: Decodable](
        cls, kind: type[D], data: Mapping | None, path: str = ""
    ) -> D: ...
    @overload
    @classmethod
    def decode[T](
        cls, kind: DecodeFunction[T], data: Mapping | None, path: str = ""
    ) -> T: ...
    @classmethod
    def decode(cls, kind, data: Mapping | None, path: str = ""):
        function = kind.decode if isinstance(kind, type) else kind
        with cls(data, path) as decoder:
            return function(decoder)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            return

        if self._data:
            unknown = ", ".join(sorted(self._data))
            where = self._path or "the configuration"
            raise DecodeError(f"unknown key(s) in {where}: {unknown}")

    def _resolve_missing[D](self, key: str, default: D | REQUIRED) -> D:
        if default is REQUIRED:
            raise DecodeError("required key is missing", key=self.path_to(key))
        return default

    def _convert[T](self, value: Any, converter: Converter[T], key: str) -> T:
        try:
            return converter(value)
        except ValueError as e:
            raise DecodeError(str(e), key=self.path_to(key)) from None
