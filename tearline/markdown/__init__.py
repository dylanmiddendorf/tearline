# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

"""Markdown as tearline reads it: what is added to, and found in, mistletoe's tree.

Modules here import mistletoe and :mod:`tearline.marks`, and nothing else of
tearline's.  They report problems as values of their own;
:mod:`tearline.document` turns those into diagnostics.

An ``*Error`` is raised; a ``Problem`` is returned.  Each module's
``Problem`` is the union of its problem dataclasses, named to be read with
the module: ``footnotes.UndefinedReference``, ``portion_marks.MissingMark``.
"""
