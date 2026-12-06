"""Autum application package with transitional path bootstrap for monorepo development."""

from pathlib import Path
import sys

try:
    import autum  # noqa: F401
except ImportError:
    _framework_src = (
        Path(__file__).resolve().parents[2]
        / "packages"
        / "autum-framework"
        / "src"
    )
    if _framework_src.exists() and str(_framework_src) not in sys.path:
        sys.path.insert(0, str(_framework_src))
