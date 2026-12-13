# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""The ``tearline`` command: portion-marked Markdown to LaTeX, or to PDF."""

import argparse
import os
import sys
from collections.abc import Sequence

from tearline import __version__
from tearline.config import Config
from tearline.diagnostics import errors
from tearline.document import TearlineDocument
from tearline.errors import ConfigError, ContractError, LaTeXError
from tearline.report import Report

EXIT_SUCCESS = 0
EXIT_FAILURE = 1

#: What ``-o`` can end in, and so what tearline writes.
OUTPUT_FORMATS = (".tex", ".pdf")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tearline",
        description="Compile portion-marked Markdown to LaTeX or PDF.",
    )
    parser.add_argument("-c", "--config", metavar="FILE", required=True)
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        default="main.tex",
        help="where to write: a .tex file gets LaTeX, a .pdf file the compiled "
        "document (default: %(default)s)",
    )
    parser.add_argument(
        "--version", action="version", version=f"tearline {__version__}"
    )
    return parser


def load_report(config: Config) -> Report:
    paths = [source.path for source in config.sources]
    documents = []
    for path in paths:
        with open(path, "r", encoding="utf-8") as handle:
            documents.append(TearlineDocument(handle.read(), name=path))
    try:
        return Report(
            documents,
            config.cover,
            classification=config.classification,
            toc=config.toc,
            watermark=config.watermark,
            search_paths=[
                config.directory,
                *(os.path.dirname(path) for path in paths),
            ],
        )
    except ValueError as exc:
        raise ConfigError(str(exc), key="classification") from None


def build(config_path: str, output: str) -> bool:
    report = load_report(Config.load(config_path))
    for diagnostic in report.diagnostics:
        print(diagnostic, file=sys.stderr)
    if not report.is_valid:
        count = len(errors(report.diagnostics))
        print(f"tearline: {count} error{'' if count == 1 else 's'}", file=sys.stderr)
        return False

    if output.endswith(".pdf"):
        report.write_pdf(output)
    else:
        with open(output, "w", encoding="utf-8") as handle:
            handle.write(report.to_latex())
    return True


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.output.endswith(OUTPUT_FORMATS):
        parser.error(f"-o must end in .tex or .pdf, not {args.output!r}")

    try:
        return EXIT_SUCCESS if build(args.config, args.output) else EXIT_FAILURE
    except ConfigError as exc:
        print(f"tearline: {exc}", file=sys.stderr)
    except OSError as exc:
        print(f"tearline: {exc.filename}: {exc.strerror or exc}", file=sys.stderr)
    except LaTeXError as exc:
        print(f"tearline: {exc}", file=sys.stderr)
        if exc.log:
            print(exc.log, file=sys.stderr)
    except ContractError as exc:
        print(f"tearline: internal error: {exc}", file=sys.stderr)
    return EXIT_FAILURE


if __name__ == "__main__":
    sys.exit(main())
