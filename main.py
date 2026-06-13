"""Application entry point for the Smart File Organizer System."""

from __future__ import annotations

import os
from pathlib import Path

from utils.helpers import bootstrap_project


def configure_tk_environment(project_root: Path) -> None:
    """Set Tcl/Tk library paths when Python cannot resolve them automatically."""
    python_root = Path(os.__file__).resolve().parent.parent
    local_theme_root = project_root / "assets" / "themes"
    candidate_pairs = [
        (local_theme_root / "tcl8.6", local_theme_root / "tk8.6"),
        (python_root / "tcl" / "tcl8.6", python_root / "tcl" / "tk8.6"),
        (Path(r"C:\Program Files\Git\mingw64\lib\tcl8.6"), Path(r"C:\Program Files\Git\mingw64\lib\tk8.6")),
    ]

    for tcl_path, tk_path in candidate_pairs:
        if _is_usable_tk_runtime(tcl_path, tk_path):
            os.environ["TCL_LIBRARY"] = str(tcl_path.resolve())
            os.environ["TK_LIBRARY"] = str(tk_path.resolve())
            break
    else:
        # If no pair is usable, force the local theme root as a fallback
        if (local_theme_root / "tcl8.6").exists() and (local_theme_root / "tk8.6").exists():
            os.environ["TCL_LIBRARY"] = str((local_theme_root / "tcl8.6").resolve())
            os.environ["TK_LIBRARY"] = str((local_theme_root / "tk8.6").resolve())


def _is_usable_tk_runtime(tcl_path: Path, tk_path: Path) -> bool:
    """Check whether both Tcl/Tk script folders contain their bootstrap files."""
    return (
        tcl_path.exists()
        and tk_path.exists()
        and (tcl_path / "init.tcl").exists()
        and (tk_path / "tk.tcl").exists()
    )


def main() -> None:
    """Initialize required folders/files and start the UI."""
    project_root = Path(__file__).resolve().parent
    configure_tk_environment(project_root)
    bootstrap_project(project_root)
    from ui.app import SmartFileOrganizerApp

    app = SmartFileOrganizerApp(project_root=project_root)
    app.run()


if __name__ == "__main__":
    main()
