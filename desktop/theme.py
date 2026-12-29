"""PROVPN Obsidian — giao diện tối hiện đại với điểm nhấn Emerald & Cyan."""

APP_NAME = "PROVPN"
APP_TAGLINE = "VPN → Local Proxy Pool"

try:
    from desktop.app_version import APP_VERSION
except Exception:  # pragma: no cover
    APP_VERSION = "2.0.0"

# Nền #0b0f19 · panel #111827/#161f32 · viền #233044 · accent #10b981 / #38bdf8
STYLE = """
* {
    font-family: "Segoe UI", "Be Vietnam Pro", sans-serif;
}
QMainWindow, QDialog {
    background-color: #0b0f19;
    color: #f8fafc;
}
QWidget {
    background-color: transparent;
    color: #f8fafc;
    font-size: 13px;
}
QWidget#mainPane {
    background-color: #0b0f19;
}
QFrame#sidebar {
    background-color: #0f1624;
    border-right: 1px solid #1e293b;
}
QLabel#brand {
    font-size: 22px;
    font-weight: 800;
    color: #10b981;
    letter-spacing: 0.8px;
}
QLabel#brandSub {
    font-size: 12px;
    color: #94a3b8;
}
QPushButton#navBtn {
    background: transparent;
    color: #e2e8f0;
    border: 1px solid transparent;
    border-radius: 8px;
    text-align: left;
    padding: 9px 12px;
    padding-left: 10px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#navBtn:hover {
    background: #172033;
    border: 1px solid #233044;
    color: #ffffff;
}
QPushButton#navBtnPrimary {
    background: #10b981;
    color: #052e16;
    border: 1px solid #059669;
    border-radius: 8px;
    text-align: left;
    padding: 10px 12px;
    font-size: 13px;
    font-weight: 700;
}
QPushButton#navBtnPrimary:hover {
    background: #34d399;
}
QFrame#statCard {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
}
QLabel#statValue {
    font-size: 22px;
    font-weight: 700;
    color: #f8fafc;
}
QLabel#statValueOn { color: #10b981; font-size: 22px; font-weight: 700; }
QLabel#statValueOff { color: #cbd5e1; font-size: 22px; font-weight: 700; }
QLabel#statValueErr { color: #f87171; font-size: 22px; font-weight: 700; }
QLabel#statLabel {
    font-size: 11px;
    color: #94a3b8;
    font-weight: 700;
    letter-spacing: 0.4px;
}
QLabel#pageTitle {
    font-size: 22px;
    font-weight: 700;
    color: #f8fafc;
}
QLabel#pageSub {
    font-size: 13px;
    color: #94a3b8;
}
QFrame#filterBar {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
}
QTableWidget {
    background: #111827;
    alternate-background-color: #0d1421;
    border: 1px solid #1f2937;
    border-radius: 10px;
    gridline-color: transparent;
    selection-background-color: #132c2c;
    selection-color: #6ee7b7;
    font-size: 13px;
    color: #f8fafc;
    outline: none;
}
QHeaderView::section {
    background: #162032;
    color: #cbd5e1;
    border: none;
    border-bottom: 1px solid #233044;
    padding: 9px 8px;
    font-weight: 700;
    font-size: 12px;
}
QHeaderView::section:hover {
    background: #1e293b;
    color: #34d399;
}
QPushButton {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
    border-radius: 7px;
    padding: 6px 12px;
    min-height: 24px;
    font-size: 13px;
}
QPushButton:hover { background: #293548; }
QPushButton#btnGhost {
    background: #162032;
    color: #cbd5e1;
    border: 1px solid #233044;
    border-radius: 6px;
    padding: 4px 10px;
    min-height: 22px;
    max-height: 28px;
    font-size: 12px;
}
QPushButton#btnGhost:hover {
    color: #ffffff;
    background: #1e293b;
    border-color: #334155;
}
QPushButton#btnMini {
    min-height: 28px;
    max-height: 28px;
    padding: 0 14px;
    font-size: 12px;
    font-weight: 700;
    border-radius: 6px;
    border: none;
    background: #233044;
    color: #f8fafc;
    text-align: center;
}
QPushButton#btnMini:hover { background: #334155; }
QPushButton#btnMini:disabled {
    background: #161f32;
    color: #64748b;
}
QPushButton#btnMiniStart {
    background: #10b981;
    color: #052e16;
}
QPushButton#btnMiniStart:hover { background: #34d399; }
QPushButton#btnMiniStart:disabled {
    background: #161f32;
    color: #475569;
}
QPushButton#btnMiniStop {
    background: #dc2626;
    color: #ffffff;
}
QPushButton#btnMiniStop:hover { background: #ef4444; }
QPushButton#btnMiniStop:disabled {
    background: #161f32;
    color: #475569;
}
QPushButton#btnMiniIp {
    background: #0284c7;
    color: #ffffff;
}
QPushButton#btnMiniIp:hover { background: #0ea5e9; }
QPushButton#btnMiniIp:disabled {
    background: #161f32;
    color: #475569;
}
QPushButton#btnMiniMuted {
    background: #233044;
    color: #f1f5f9;
}
QPushButton#btnMiniMuted:hover { background: #334155; }
QPushButton#btnMiniLocked {
    background: #0f1624;
    color: #475569;
    border: 1px solid #1e293b;
    border-left: 4px solid #475569;
    border-radius: 6px;
    min-height: 28px;
    max-height: 28px;
    padding: 0 10px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton#btnMiniLocked:disabled {
    background: #0f1624;
    color: #475569;
    border: 1px solid #1e293b;
    border-left: 4px solid #334155;
}
QFrame#actionSep {
    background: #233044;
    max-width: 1px;
    min-width: 1px;
    margin: 6px 4px;
}
QListWidget {
    background: #0d1421;
    border: 1px solid #1f2937;
    border-radius: 8px;
    outline: none;
    padding: 4px;
    font-size: 13px;
    color: #f8fafc;
}
QListWidget::item {
    padding: 7px 10px;
    border-radius: 6px;
    margin: 1px 0;
    color: #e2e8f0;
    background: transparent;
}
QListWidget::item:selected {
    background: #132c2c;
    color: #34d399;
    border: 1px solid #10b981;
}
QListWidget::item:hover:!selected {
    background: #172033;
    color: #ffffff;
}
QListWidget::indicator {
    width: 16px;
    height: 16px;
    border-radius: 3px;
    border: 1px solid #475569;
    background: #0d1421;
}
QListWidget::indicator:checked {
    background: #10b981;
    border-color: #059669;
}
QStatusBar {
    background: #0f1624;
    color: #cbd5e1;
    border-top: 1px solid #1e293b;
    font-size: 12px;
}
QProgressBar {
    background: #162032;
    border: 1px solid #233044;
    border-radius: 6px;
    height: 18px;
    min-height: 18px;
    text-align: center;
    color: #052e16;
    font-weight: 700;
    font-size: 12px;
}
QProgressBar::chunk {
    background: #10b981;
    border-radius: 5px;
}
QLineEdit, QSpinBox, QComboBox {
    background: #0d1421;
    border: 1px solid #233044;
    border-radius: 8px;
    padding: 7px 11px;
    color: #f8fafc;
    font-size: 13px;
    selection-background-color: #065f46;
}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
    border: 1px solid #10b981;
    background: #0d1421;
}
QComboBox QAbstractItemView {
    background: #111827;
    color: #f8fafc;
    border: 1px solid #233044;
    selection-background-color: #132c2c;
    selection-color: #34d399;
}
QSpinBox {
    padding-right: 28px;
}
QSpinBox::up-button, QSpinBox::down-button {
    subcontrol-origin: border;
    width: 26px;
    background: #10b981;
    border: none;
}
QSpinBox::up-button {
    subcontrol-position: top right;
    border-top-right-radius: 7px;
    margin: 1px 1px 0 0;
}
QSpinBox::down-button {
    subcontrol-position: bottom right;
    border-bottom-right-radius: 7px;
    margin: 0 1px 1px 0;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background: #34d399;
}
QSpinBox::up-button:pressed, QSpinBox::down-button:pressed {
    background: #059669;
}
QSpinBox::up-button:disabled, QSpinBox::down-button:disabled {
    background: #233044;
}
QSpinBox::up-arrow {
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-bottom: 6px solid #052e16;
}
QSpinBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #052e16;
}
QSpinBox::up-arrow:disabled, QSpinBox::down-arrow:disabled {
    border-bottom-color: #64748b;
    border-top-color: #64748b;
}
QCheckBox { spacing: 8px; color: #f8fafc; }
QCheckBox::indicator {
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 1px solid #334155;
    background: #0d1421;
}
QCheckBox::indicator:checked {
    background: #10b981;
    border-color: #059669;
}
QDialogButtonBox QPushButton {
    min-width: 88px;
    padding: 8px 14px;
}
QPushButton#btnIntervalStep {
    background: #10b981;
    color: #052e16;
    border: none;
    border-radius: 8px;
    font-size: 20px;
    font-weight: 800;
    min-height: 36px;
    max-height: 36px;
    padding: 0;
}
QPushButton#btnIntervalStep:hover { background: #34d399; }
QPushButton#btnIntervalStep:pressed { background: #059669; }
QPushButton#btnIntervalStep:disabled {
    background: #233044;
    color: #64748b;
}
QScrollBar:vertical {
    background: #0f1624;
    width: 10px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #2d3b52;
    border-radius: 4px;
    min-height: 28px;
}
QScrollBar::handle:vertical:hover {
    background: #475569;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QPushButton#btnCreate {
    background: #10b981;
    color: #052e16;
    border: 1px solid #059669;
    border-radius: 8px;
    padding: 8px 16px;
    font-weight: 700;
    font-size: 13px;
    min-height: 30px;
}
QPushButton#btnCreate:hover { background: #34d399; }
QPushButton#btnCreate:disabled {
    background: #1e293b;
    color: #94a3b8;
    border: 1px solid #065f46;
}
QPushButton#btnCreate:disabled:hover {
    background: #263449;
}
QFrame#sideStat {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 8px;
}
QFrame#providerBox {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 12px;
}
QLabel#providerTitle {
    font-size: 12px;
    font-weight: 700;
    color: #cbd5e1;
    letter-spacing: 0.4px;
}
QLabel#providerNote {
    color: #38bdf8;
    font-size: 12px;
    font-weight: 600;
    padding: 2px 0 4px 0;
}
QPushButton#providerChip {
    background: #162032;
    color: #e2e8f0;
    border: 1px solid #233044;
    border-radius: 8px;
    padding: 7px 14px;
    font-weight: 700;
    font-size: 13px;
    min-height: 34px;
    max-height: 36px;
}
QPushButton#providerChip:hover {
    background: #1e293b;
    color: #ffffff;
}
QPushButton#providerChip:checked {
    background: #132c2c;
    color: #34d399;
    border: 1px solid #10b981;
}
QLabel#credHintOk { color: #34d399; font-size: 13px; font-weight: 700; }
QLabel#credHintWarn { color: #fbbf24; font-size: 13px; font-weight: 700; }
QRadioButton { color: #f8fafc; spacing: 8px; }
QRadioButton::indicator {
    width: 18px; height: 18px;
    border-radius: 9px;
    border: 2px solid #475569;
    background: #162032;
}
QRadioButton::indicator:hover {
    border-color: #10b981;
}
QRadioButton::indicator:checked {
    background: #10b981;
    border: 2px solid #10b981;
}
QRadioButton:disabled { color: #475569; }
QTextEdit, QTextBrowser {
    background: #0d1421;
    color: #e2e8f0;
    border: 1px solid #1f2937;
    border-radius: 8px;
    padding: 8px;
}
"""
