"""Hộp thoại xuất danh sách proxy (Copy clipboard hoặc lưu file .txt)."""

from __future__ import annotations

from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from app.models import ProxyStatus
from desktop.proxy_export import export_proxies_text
from desktop.theme import APP_NAME


class ExportProxiesDialog(QDialog):
    def __init__(
        self,
        *,
        all_proxies: list,
        visible_proxies: list,
        selected_proxies: list,
        parent=None,
    ):
        super().__init__(parent)
        self.setWindowTitle(f"{APP_NAME} — Xuất danh sách Proxy")
        self.setMinimumSize(640, 480)
        self.resize(700, 520)

        self._all = list(all_proxies)
        self._visible = list(visible_proxies)
        self._selected = list(selected_proxies)
        self._running = [p for p in self._all if p.status == ProxyStatus.RUNNING]

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 16)
        root.setSpacing(12)

        title = QLabel("Xuất danh sách Proxy")
        title.setObjectName("pageTitle")
        root.addWidget(title)

        sub = QLabel(
            "Chọn phạm vi, giao thức và định dạng — copy nhanh hoặc lưu file .txt cho GPM / Antidetect / script."
        )
        sub.setObjectName("pageSub")
        sub.setWordWrap(True)
        root.addWidget(sub)

        controls = QHBoxLayout()
        controls.setSpacing(10)

        self.cmb_scope = QComboBox()
        self.cmb_scope.addItem(f"Đang chọn ({len(self._selected)})", "selected")
        self.cmb_scope.addItem(f"Đang chạy ({len(self._running)})", "running")
        self.cmb_scope.addItem(f"Đang hiển thị ({len(self._visible)})", "visible")
        self.cmb_scope.addItem(f"Tất cả ({len(self._all)})", "all")
        if self._selected:
            self.cmb_scope.setCurrentIndex(0)
        elif self._running:
            self.cmb_scope.setCurrentIndex(1)
        elif self._visible:
            self.cmb_scope.setCurrentIndex(2)
        else:
            self.cmb_scope.setCurrentIndex(3)
        self.cmb_scope.currentIndexChanged.connect(self._refresh_preview)
        controls.addWidget(QLabel("Phạm vi:"))
        controls.addWidget(self.cmb_scope, 1)

        self.cmb_proto = QComboBox()
        self.cmb_proto.addItem("SOCKS5", "socks5")
        self.cmb_proto.addItem("HTTP", "http")
        self.cmb_proto.currentIndexChanged.connect(self._refresh_preview)
        controls.addWidget(QLabel("Giao thức:"))
        controls.addWidget(self.cmb_proto)

        self.cmb_fmt = QComboBox()
        self.cmb_fmt.addItem("GPM / Antidetect", "gpm")
        self.cmb_fmt.addItem("URL chuẩn (proto://user:pass@host:port)", "url")
        self.cmb_fmt.addItem("Thuần (host:port:user:pass)", "plain")
        self.cmb_fmt.currentIndexChanged.connect(self._refresh_preview)
        controls.addWidget(QLabel("Định dạng:"))
        controls.addWidget(self.cmb_fmt, 1)
        root.addLayout(controls)

        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet("color: #34d399; font-weight: 700;")
        root.addWidget(self.lbl_count)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setPlaceholderText("Không có proxy nào trong phạm vi đã chọn.")
        root.addWidget(self.preview, 1)

        foot = QHBoxLayout()
        btn_copy = QPushButton("Copy vào Clipboard")
        btn_copy.setObjectName("btnCreate")
        btn_copy.setCursor(Qt.PointingHandCursor)
        btn_copy.clicked.connect(self._copy)
        foot.addWidget(btn_copy)

        btn_save = QPushButton("Lưu file .txt")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.clicked.connect(self._save_file)
        foot.addWidget(btn_save)

        foot.addStretch()
        btn_close = QPushButton("Đóng")
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.clicked.connect(self.accept)
        foot.addWidget(btn_close)
        root.addLayout(foot)

        self._refresh_preview()

    def _current_list(self) -> list:
        scope = self.cmb_scope.currentData()
        if scope == "selected":
            return self._selected
        if scope == "running":
            return self._running
        if scope == "visible":
            return self._visible
        return self._all

    def _refresh_preview(self):
        items = self._current_list()
        proto = self.cmb_proto.currentData() or "socks5"
        fmt = self.cmb_fmt.currentData() or "gpm"
        text = export_proxies_text(items, protocol=proto, fmt=fmt)
        self.preview.setPlainText(text)
        self.lbl_count.setText(f"Sẵn sàng xuất: {len(items)} proxy ({proto.upper()})")

    def _copy(self):
        text = self.preview.toPlainText().strip()
        if not text:
            QMessageBox.information(self, APP_NAME, "Không có proxy nào để copy.")
            return
        QApplication.clipboard().setText(text)
        n = len(text.splitlines())
        QMessageBox.information(self, APP_NAME, f"Đã copy {n} proxy vào Clipboard.")

    def _save_file(self):
        text = self.preview.toPlainText().strip()
        if not text:
            QMessageBox.information(self, APP_NAME, "Không có proxy nào để lưu.")
            return
        proto = self.cmb_proto.currentData() or "socks5"
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Lưu danh sách Proxy",
            f"provpn_{proto}_proxies.txt",
            "Text Files (*.txt);;All Files (*.*)",
        )
        if not path:
            return
        Path(path).write_text(text + "\n", encoding="utf-8")
        n = len(text.splitlines())
        QMessageBox.information(self, APP_NAME, f"Đã lưu {n} proxy vào:\n{path}")
