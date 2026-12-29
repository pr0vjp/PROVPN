"""Load icon.ico cạnh phần mềm hoặc trong gói PyInstaller (_MEIPASS)."""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt5.QtGui import QIcon


def app_root_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def app_icon_path() -> str | None:
    candidates = [app_root_dir() / "icon.ico"]
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / "icon.ico")
    for icon in candidates:
        if icon.is_file():
            return str(icon)
    return None


def apply_window_icon(widget) -> None:
    path = app_icon_path()
    if path:
        widget.setWindowIcon(QIcon(path))
