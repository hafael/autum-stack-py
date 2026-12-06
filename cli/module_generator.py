"""Compatibility shim delegating to ``autum.cli.module_generator``."""

from pathlib import Path
import sys

try:
    from autum.cli.module_generator import (  # noqa: F401
        ModuleNames,
        generate_module,
        parse_module_names,
    )
except ImportError:
    _framework_src = (
        Path(__file__).resolve().parent.parent
        / "packages"
        / "autum-framework"
        / "src"
    )
    if _framework_src.exists() and str(_framework_src) not in sys.path:
        sys.path.insert(0, str(_framework_src))
    from autum.cli.module_generator import (  # noqa: F401
        ModuleNames,
        generate_module,
        parse_module_names,
    )
