"""Compatibility shim delegating to ``autum.cli.main``."""

from pathlib import Path
import sys

try:
    from autum.cli.main import (  # noqa: F401
        build_parser,
        cmd_init,
        cmd_key_generate,
        cmd_migrate,
        cmd_new,
        cmd_publish,
        cmd_rollback,
        cmd_seed,
        cmd_test,
        main,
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
    from autum.cli.main import (  # noqa: F401
        build_parser,
        cmd_init,
        cmd_key_generate,
        cmd_migrate,
        cmd_new,
        cmd_publish,
        cmd_rollback,
        cmd_seed,
        cmd_test,
        main,
    )

if __name__ == "__main__":
    raise SystemExit(main())
