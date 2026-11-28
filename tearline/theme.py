# Copyright 2026 Dylan Middendorf
# SPDX-License-Identifier: BSD-2-Clause

from importlib import resources

#: The document class every tearline document is set in.
CLASS_NAME = "tearline"


def resource_path() -> str:
    return str(resources.files("tearline").joinpath("resources"))
