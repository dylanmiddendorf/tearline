# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Footnotes for mistletoe: ``[^label]``."""

import re
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from mistletoe import block_token, block_tokenizer, span_token
from mistletoe.block_token import BlockToken, List, ListItem, Paragraph, Quote
from mistletoe.block_tokenizer import FileWrapper, ParseBuffer
from mistletoe.token import Token

FOOTNOTE_LABEL = r"[^\s\[\]\\]+"


def normalize(label: str) -> str:
    """Return the key a footnote label is matched by."""
    return label.casefold()


class FootnoteDefinition(BlockToken):
    """A footnote definition, ``[^label]: body``.

    Attributes:
        label: the label between ``[^`` and ``]``.
        number: the note's number, set by :func:`resolve`; ``None`` when the
            note is never referenced.
    """

    pattern = re.compile(r" {0,3}\[\^(?P<label>" + FOOTNOTE_LABEL + r")\]:[ \t]*(.*\n)")
    repr_attributes = BlockToken.repr_attributes + ("label",)

    def __init__(self, result: tuple[str, list]) -> None:
        self.label, parse_buffer = result
        self.number: int | None = None
        self.children = block_tokenizer.make_tokens(parse_buffer)

    @classmethod
    def start(cls, line: str) -> bool:
        return cls.pattern.fullmatch(line) is not None

    @classmethod
    def check_interrupts_paragraph(cls, lines: FileWrapper):
        return cls.start(lines.peek())  # type: ignore

    @classmethod
    def read(cls, lines: FileWrapper) -> tuple[str, ParseBuffer]:
        label, first_line = cls.pattern.fullmatch(next(lines)).groups()  # type: ignore
        start_line = lines.line_number()
        body = [first_line]
        trailing_blanks = 0  # blank lines since the last content line

        while (line := lines.peek()) is not None:
            content = ListItem.parse_continuation(line, 4)

            if content is None:
                # Unindented, so it belongs to the note only as the lazy
                # continuation of a paragraph the note leaves open.
                if (
                    trailing_blanks
                    or cls._interrupts_paragraph(lines)
                    or not _ends_in_paragraph(
                        block_tokenizer.tokenize_block(body, block_token._token_types)
                    )
                ):
                    break
                content = line

            if content == "\n":
                trailing_blanks += 1
            else:
                body += ["\n"] * trailing_blanks
                body.append(content)
                trailing_blanks = 0

            next(lines)

        # Give back trailing blank lines
        for _ in range(trailing_blanks):
            lines.backstep()

        parse_buffer = block_tokenizer.tokenize_block(
            body, block_token._token_types, start_line=start_line
        )

        return label, parse_buffer

    @staticmethod
    def _interrupts_paragraph(lines: FileWrapper) -> bool:
        return any(
            t.check_interrupts_paragraph(lines)
            for t in block_token._token_types
            if hasattr(t, "check_interrupts_paragraph")
        )


class FootnoteReference(span_token.SpanToken):
    """A footnote reference, ``[^label]``.

    Attributes:
        label: the label between ``[^`` and ``]``.
        number: the note's number, set by :func:`resolve`; ``None`` when the
            reference is unresolved.
    """

    pattern = re.compile(r"\[\^(?P<label>" + FOOTNOTE_LABEL + r")\]")
    parse_inner = False
    parse_group = 1
    precedence = span_token.CoreTokens.precedence

    def __init__(self, match: re.Match[str]) -> None:
        self.label = match.group("label")
        self.number: int | None = None

    @classmethod
    def find(cls, string: str) -> Iterator[re.Match[str]]:
        for match in cls.pattern.finditer(string):
            start = i = match.start()

            while i > 0 and string[i - 1] == "\\":
                i -= 1

            if (start - i) % 2 == 0:
                yield match


def _ends_in_paragraph(parse_buffer: ParseBuffer) -> bool:
    """Whether the last, innermost block of ``parse_buffer`` is a paragraph.

    Only such a paragraph can take a lazy continuation line.  Works on read
    results, before any token is made, so nothing is span-parsed.
    """
    while parse_buffer:
        token_type, result, _ = parse_buffer[-1]
        if token_type is Paragraph:
            return isinstance(result, list)  # otherwise a setext heading

        if token_type is Quote:
            parse_buffer = result
        elif token_type is List:
            parse_buffer = result[-1][0]
        elif token_type is FootnoteDefinition:
            parse_buffer = result[1]
        else:
            return False

    return False


@contextmanager
def enabled() -> Generator[None]:
    """Temporarily registers footnote syntax with mistletoe.

    Not thread-safe: mutates mistletoe's global token registries.
    """

    block_token.add_token(FootnoteDefinition, 0)
    span_token.add_token(
        FootnoteReference,
        span_token._token_types.index(span_token.CoreTokens) + 1,
    )

    try:
        yield
    finally:
        block_token.remove_token(FootnoteDefinition)
        span_token.remove_token(FootnoteReference)


# -- resolution --------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class UndefinedReference:
    """A reference to a label that no definition has."""

    reference: FootnoteReference
    line: int | None


@dataclass(frozen=True, slots=True)
class DuplicateDefinition:
    """A definition whose label ``first`` already defined."""

    definition: FootnoteDefinition
    first: FootnoteDefinition
    line: int | None


@dataclass(frozen=True, slots=True)
class NestedReference:
    """A reference inside the definition ``enclosing``."""

    reference: FootnoteReference
    enclosing: FootnoteDefinition
    line: int | None


@dataclass(frozen=True, slots=True)
class NestedDefinition:
    """A definition inside the definition ``enclosing``."""

    definition: FootnoteDefinition
    enclosing: FootnoteDefinition
    line: int | None


Problem = UndefinedReference | DuplicateDefinition | NestedReference | NestedDefinition


def resolve(
    document: BlockToken,
) -> tuple[dict[str, FootnoteDefinition], list[Problem]]:
    """Pair the footnote references in ``document`` with their definitions.

    Returns:
        The definitions by normalized label, in source order, and the
        problems found, unordered.
    """
    footnotes: dict[str, FootnoteDefinition] = {}
    references: list[tuple[int | None, FootnoteReference]] = []
    problems: list[Problem] = []

    for line, item, enclosing in _tokens(document):
        match item:
            case FootnoteReference() if enclosing is not None:
                problems.append(NestedReference(item, enclosing, line))
            case FootnoteReference():
                references.append((line, item))

            case FootnoteDefinition() if enclosing is not None:
                problems.append(NestedDefinition(item, enclosing, line))
            case FootnoteDefinition():
                normalized_label = normalize(item.label)
                if (first := footnotes.get(normalized_label)) is not None:
                    problems.append(DuplicateDefinition(item, first, line))
                else:
                    footnotes[normalized_label] = item

    # Resolve footnotes after every definition is known
    count = 0
    for line, reference in references:
        definition = footnotes.get(normalize(reference.label))

        if definition is None:
            problems.append(UndefinedReference(reference, line))
            continue

        if definition.number is None:
            count += 1
            definition.number = count
        reference.number = definition.number

    _detach_definitions(document)
    return footnotes, problems


def _detach_definitions(block: Token) -> None:
    """Take every footnote definition out of the tree, at any depth."""

    children: list[Token] | None = getattr(block, "children", None)
    if not isinstance(children, list) or not isinstance(block, BlockToken):
        return

    block.children = [c for c in children if not isinstance(c, FootnoteDefinition)]
    for child in block.children:  # pyright: ignore[reportOptionalIterable]
        _detach_definitions(child)


def _tokens(
    node: Token,
    line: int | None = None,
    enclosing: FootnoteDefinition | None = None,
) -> Iterator[tuple[int | None, Token, FootnoteDefinition | None]]:
    """Yield ``(line, token, enclosing footnote definition)`` for every token."""
    children: list[Token] = list(getattr(node, "children", None) or ())
    header: Token | None = getattr(node, "header", None)
    if header is not None:
        children.insert(0, header)

    for child in children:
        child_line: int | None = getattr(child, "line_number", line)
        yield child_line, child, enclosing

        if isinstance(child, FootnoteDefinition):
            yield from _tokens(child, child_line, enclosing or child)
        else:
            yield from _tokens(child, child_line, enclosing)
