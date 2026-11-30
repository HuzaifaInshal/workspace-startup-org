#!/usr/bin/env python3
"""Base interface view class and shared icon/formatting helpers."""

from typing import Any, Dict, List
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QWidget

from arch_auto_start_organizer.core.config import AppConfig


def load_app_icon(icon_name: str, size: int = 28) -> QPixmap:
    """Resolves a system theme or file-path icon to a crisp QPixmap."""
    icon = QIcon.fromTheme(icon_name)
    if icon.isNull() and icon_name and "/" in icon_name:
        icon = QIcon(icon_name)
    if icon.isNull():
        icon = QIcon.fromTheme("application-x-executable")
    return icon.pixmap(size, size)


def elide_text(text: str, max_len: int = 42) -> str:
    """Truncates long strings with a clean ellipsis while preserving readability."""
    if not text:
        return ""
    return text if len(text) <= max_len else text[: max_len - 3] + "..."


class BaseInterfaceView(QWidget):
    """Abstract base widget defining the contract for all UI interface themes."""

    add_app_requested = pyqtSignal(int)
    edit_app_requested = pyqtSignal(str)
    delete_app_requested = pyqtSignal(str)
    toggle_app_requested = pyqtSignal(str, bool)
    move_app_desktop_requested = pyqtSignal(str, int)
    test_launch_app_requested = pyqtSignal(str)
    create_desktop_requested = pyqtSignal()
    autostart_toggled = pyqtSignal(bool)
    test_run_requested = pyqtSignal()
    settings_requested = pyqtSignal()
    refresh_requested = pyqtSignal()

    def refresh(
        self,
        config: AppConfig,
        desktops: List[Dict[str, Any]],
        kwin_ready: bool,
        autostart_active: bool,
    ) -> None:
        """Re-renders the view using the latest configuration and KWin state."""
        raise NotImplementedError
