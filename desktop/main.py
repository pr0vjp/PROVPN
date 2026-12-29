"""PROVPN — PyQt5 Desktop App"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

import desktop  # noqa: F401 — setup sys.path

from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import QApplication

from app.config import settings
from app.database import init_db
from app.services.rotator import start_scheduler
from app.settings_store import apply_env_to_settings
from desktop.app_icon import apply_window_icon
from desktop.main_window import DARK_STYLE, MainWindow
from desktop.setup_wizard import run_setup_if_needed
from desktop.theme import APP_NAME


def _apply_readable_palette(app: QApplication) -> None:
    """Palette đồng bộ PROVPN Obsidian — placeholder/text rõ nét trên Windows."""
    pal = app.palette()
    pal.setColor(QPalette.WindowText, QColor("#f8fafc"))
    pal.setColor(QPalette.Text, QColor("#f8fafc"))
    pal.setColor(QPalette.ButtonText, QColor("#f8fafc"))
    pal.setColor(QPalette.BrightText, QColor("#ffffff"))
    pal.setColor(QPalette.PlaceholderText, QColor("#64748b"))
    pal.setColor(QPalette.Base, QColor("#0d1421"))
    pal.setColor(QPalette.AlternateBase, QColor("#111827"))
    pal.setColor(QPalette.Window, QColor("#0b0f19"))
    pal.setColor(QPalette.Highlight, QColor("#132c2c"))
    pal.setColor(QPalette.HighlightedText, QColor("#34d399"))
    app.setPalette(pal)


def main():
    apply_env_to_settings(settings)
    init_db()
    start_scheduler()

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    _apply_readable_palette(app)
    app.setStyleSheet(DARK_STYLE)
    apply_window_icon(app)

    app.processEvents()

    if not run_setup_if_needed():
        sys.exit(0)

    window = MainWindow()
    apply_window_icon(window)
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
