#!/usr/bin/env python3
"""Global preferences and interface selector dialog."""

from typing import Any, Dict, List, Optional
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)

from arch_auto_start_organizer.core.config import GlobalSettings
from arch_auto_start_organizer.gui.theme import THEME_OPTIONS


class InterfaceOptionCard(QFrame):
    """Clickable visual selector card for an interface design theme."""

    clicked = pyqtSignal(str)

    def __init__(self, option: Dict[str, str], selected: bool = False, parent=None):
        super().__init__(parent)
        self.option = option
        self.theme_id = option["id"]
        self._selected = selected
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._init_ui()
        self.set_selected(selected)

    def _init_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(14)

        # Mini Swatch Preview Box
        swatch = QFrame()
        swatch.setFixedSize(46, 36)
        bg = self.option["bg_preview"]
        accent = self.option["accent"]
        swatch.setStyleSheet(
            f"""
            QFrame {{
                background-color: {bg};
                border: 2px solid {accent};
                border-radius: 7px;
            }}
            """
        )
        sw_layout = QVBoxLayout(swatch)
        sw_layout.setContentsMargins(6, 6, 6, 6)
        bar = QFrame()
        bar.setFixedHeight(5)
        bar.setStyleSheet(f"background-color: {accent}; border: none; border-radius: 2px;")
        sw_layout.addWidget(bar)
        sw_layout.addStretch()
        layout.addWidget(swatch)

        # Text Column
        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        title_row = QHBoxLayout()
        title_lbl = QLabel(self.option["name"])
        tf = QFont()
        tf.setBold(True)
        tf.setPointSize(11)
        title_lbl.setFont(tf)
        title_lbl.setStyleSheet("color: #F3F4F8; border: none; background: transparent;")
        title_row.addWidget(title_lbl)

        tag_lbl = QLabel(self.option["tagline"])
        tag_lbl.setStyleSheet(
            f"color: {accent}; font-size: 11px; font-weight: 600; border: none; background: transparent;"
        )
        title_row.addWidget(tag_lbl)
        title_row.addStretch()
        text_col.addLayout(title_row)

        desc_lbl = QLabel(self.option["description"])
        desc_lbl.setWordWrap(True)
        desc_lbl.setMinimumHeight(28)
        desc_lbl.setStyleSheet("color: #9CA3AF; font-size: 11px; border: none; background: transparent;")
        text_col.addWidget(desc_lbl)

        self.setMinimumHeight(78)

        layout.addLayout(text_col, stretch=1)

        # Active Indicator Pill
        self.active_dot = QLabel("●")
        self.active_dot.setFixedWidth(18)
        self.active_dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.active_dot)

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        accent = self.option["accent"]
        if selected:
            self.setStyleSheet(
                f"""
                InterfaceOptionCard {{
                    background-color: rgba(255, 255, 255, 0.08);
                    border: 1px solid {accent};
                    border-radius: 10px;
                }}
                """
            )
            self.active_dot.setStyleSheet(f"color: {accent}; font-size: 16px; border: none; background: transparent;")
            self.active_dot.setText("●")
        else:
            self.setStyleSheet(
                """
                InterfaceOptionCard {
                    background-color: rgba(255, 255, 255, 0.025);
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 10px;
                }
                InterfaceOptionCard:hover {
                    background-color: rgba(255, 255, 255, 0.05);
                    border-color: rgba(255, 255, 255, 0.18);
                }
                """
            )
            self.active_dot.setStyleSheet("color: #4B5563; font-size: 16px; border: none; background: transparent;")
            self.active_dot.setText("○")

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.theme_id)
        super().mousePressEvent(event)


class SettingsDialog(QDialog):
    """Configuration dialog for UI interface selection and KWin startup options."""

    def __init__(
        self,
        settings: GlobalSettings,
        desktops: Optional[List[Dict[str, Any]]] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.settings = settings
        self.desktops = desktops or []
        self._selected_theme = settings.ui_theme
        self._theme_cards: Dict[str, InterfaceOptionCard] = {}

        self.setWindowTitle("Global Settings & Interface")
        self.resize(650, 690)

        self._init_ui()
        self._load_data()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        # 1. Interface Selector Group
        ui_group = QGroupBox("Interface && Visual Style")
        ui_layout = QVBoxLayout(ui_group)
        ui_layout.setSpacing(10)

        ui_hint = QLabel("Choose your workspace organizer interface. Changes apply immediately on Save:")
        ui_hint.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        ui_layout.addWidget(ui_hint)

        for opt in THEME_OPTIONS:
            card = InterfaceOptionCard(opt, selected=(opt["id"] == self._selected_theme))
            card.clicked.connect(self._on_theme_selected)
            self._theme_cards[opt["id"]] = card
            ui_layout.addWidget(card)

        layout.addWidget(ui_group)

        # 2. KDE Plasma & KWin Group
        group = QGroupBox("KDE Plasma && KWin Integration")
        form = QFormLayout(group)
        form.setSpacing(10)

        self.autostart_check = QCheckBox("Launch automatically at login")
        self.autostart_check.setToolTip(
            "Registers an XDG Autostart entry with X-KDE-autostart-phase=2 in ~/.config/autostart."
        )
        form.addRow("Autostart on Login:", self.autostart_check)

        self.grace_spin = QSpinBox()
        self.grace_spin.setRange(1, 60)
        self.grace_spin.setSuffix(" seconds")
        self.grace_spin.setToolTip(
            "Duration the KWin window router listens and captures newly launched application windows before detaching."
        )
        form.addRow("Window Router Grace Period:", self.grace_spin)

        self.return_combo = QComboBox()
        self._populate_return_desktops()
        form.addRow("Switch Focus to Desktop:", self.return_combo)

        self.min_desktops_spin = QSpinBox()
        self.min_desktops_spin.setRange(1, 16)
        self.min_desktops_spin.setToolTip(
            "Automatically creates virtual desktops in KWin if the session has fewer than this count."
        )
        form.addRow("Ensure Minimum Desktops:", self.min_desktops_spin)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 60)
        self.timeout_spin.setSuffix(" seconds")
        self.timeout_spin.setToolTip(
            "Maximum time the startup daemon waits for KWin to finish initializing during login."
        )
        form.addRow("KWin DBus Readiness Timeout:", self.timeout_spin)

        layout.addWidget(group)

        # Dialog Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._save_and_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def _on_theme_selected(self, theme_id: str) -> None:
        self._selected_theme = theme_id
        for tid, card in self._theme_cards.items():
            card.set_selected(tid == theme_id)

    def _populate_return_desktops(self) -> None:
        self.return_combo.clear()
        self.return_combo.addItem("Do not change active desktop", userData=0)
        count = max(4, len(self.desktops))
        for i in range(1, count + 1):
            name = f"Desktop {i}"
            for d in self.desktops:
                if d.get("number") == i and d.get("name"):
                    name = f"{d['name']} (Desktop {i})"
                    break
            self.return_combo.addItem(name, userData=i)

    def _load_data(self) -> None:
        self.autostart_check.setChecked(self.settings.autostart_enabled)
        self.grace_spin.setValue(self.settings.grace_period_seconds)
        self.min_desktops_spin.setValue(self.settings.ensure_min_desktops)
        self.timeout_spin.setValue(self.settings.kwin_wait_timeout)

        idx = self.return_combo.findData(self.settings.return_to_desktop)
        if idx != -1:
            self.return_combo.setCurrentIndex(idx)

    def _save_and_accept(self) -> None:
        self.settings.ui_theme = self._selected_theme
        self.settings.autostart_enabled = self.autostart_check.isChecked()
        self.settings.grace_period_seconds = self.grace_spin.value()
        self.settings.ensure_min_desktops = self.min_desktops_spin.value()
        self.settings.kwin_wait_timeout = self.timeout_spin.value()
        self.settings.return_to_desktop = self.return_combo.currentData()
        if self.settings.return_to_desktop is None:
            self.settings.return_to_desktop = 1
        self.accept()

    def get_settings(self) -> GlobalSettings:
        return self.settings
