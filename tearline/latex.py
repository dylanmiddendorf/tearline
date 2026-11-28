# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from urllib.parse import quote

HEADING_COMMANDS: dict[int, str] = {
    1: r"\section",
    2: r"\subsection",
    3: r"\subsubsection",
    4: r"\paragraph",
    5: r"\subparagraph",
}

_TEXT_ESCAPES = str.maketrans(
    {
        "\\": r"\textbackslash{}",
        "{": r"\{",
        "}": r"\}",
        "$": r"\$",
        "&": r"\&",
        "#": r"\#",
        "^": r"\^{}",
        "_": r"\_",
        "%": r"\%",
        "~": r"\textasciitilde{}",
    }
)

_URL_ESCAPES = str.maketrans({"%": r"\%", "#": r"\#"})

# RFC 3986 reserved set, plus "%"
_URI_RESERVED = ":/?#[]@!$&'()*+,;=%"


def escape(text: str) -> str:
    return text.translate(_TEXT_ESCAPES)


def escape_url(url: str) -> str:
    return quote(url, safe=_URI_RESERVED).translate(_URL_ESCAPES)
