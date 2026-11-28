# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Compile tearline's LaTeX to PDF with lualatex."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from collections.abc import Sequence

from tearline.errors import LaTeXError
from tearline.theme import resource_path


def compile(tex: str, out: str, *, inputs: Sequence[str] = ()) -> None:
    if shutil.which("lualatex") is None:
        raise LaTeXError("no lualatex on PATH")
    resources = resource_path()
    with tempfile.TemporaryDirectory(prefix="tearline-") as build:
        source = os.path.join(build, "document.tex")
        with open(source, "w", encoding="utf-8") as handle:
            handle.write(tex)
        search = os.pathsep.join([resources, *inputs, build, ""])
        command = ["lualatex", "--no-shell-escape", "-interaction=nonstopmode",
                   "-halt-on-error", f"-output-directory={build}", source]
        # Twice: hyperref and the contents write on the first pass, read on the second.
        for _ in range(2):
            result = subprocess.run(
                command, cwd=resources, env={**os.environ, "TEXINPUTS": search},
                capture_output=True, text=True, errors="replace", check=False,
            )
            if result.returncode != 0:
                raise LaTeXError("lualatex failed", log=_log_tail(build))
        shutil.copyfile(os.path.join(build, "document.pdf"), out)


def _log_tail(build: str, lines: int = 20) -> str:
    path = os.path.join(build, "document.log")
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            log = handle.read().splitlines()
    except OSError:
        return ""
    errors = (i for i, line in enumerate(log) if line.startswith("!"))
    start = max(next(errors, len(log) - lines), 0)
    return "\n".join(log[start : start + lines])
