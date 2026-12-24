"""Shared test setup: make the component and the tools importable."""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
for path in (ROOT, ROOT / "tools", ROOT / "custom_components" / "smartir"):
    sys.path.insert(0, str(path))
