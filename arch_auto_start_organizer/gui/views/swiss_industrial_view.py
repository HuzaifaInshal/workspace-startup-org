#!/usr/bin/env python3
"""Option 4 UI: Swiss Industrial / Tactile Pro inspired by Teenage Engineering & Braun."""

from typing import Any, Dict, List, Optional
from PyQt6.QtCore import Qt, pyqtSignal, QRectF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from arch_auto_start_organizer.core.config import AppConfig, AppItem
from arch_auto_start_organizer.gui.toggle_switch import ToggleSwitch
from arch_auto_start_organizer.gui.views.base_view import BaseInterfaceView, elide_text


class BootTimelineRuler(QWidget):
    """Custom QPainter hardware-style boot sequence ruler."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._grace_seconds = 12
        self._return_desktop = 1
        self.setMinimumHeight(44)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def setValues(self, grace_seconds: int, return_desktop: int) -> None:
        self._grace_seconds = max(1, grace_seconds)
        self._return_desktop = return_desktop
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        margin_left = 12
        margin_right = 16
        usable_w = max(100, w - margin_left - margin_right)

        # Span positions (0s at ~34%, end of grace at ~74%)
        x0 = margin_left + int(usable_w * 0.30)
        x1 = margin_left + int(usable_w * 0.72)
        baseline_y = h - 10

        # Draw subtle tick marks across entire ruler
        tick_pen = QPen(QColor("#3E3E39"), 1)
        painter.setPen(tick_pen)
        step = 10
        for x in range(margin_left, w - margin_right, step):
            tick_h = 8 if (x - margin_left) % 50 == 0 else 4
            painter.drawLine(x, baseline_y - tick_h, x, baseline_y)

        # Draw active orange horizontal range bar
        orange = QColor("#FF5A1F")
        painter.setPen(QPen(orange, 2))
        painter.drawLine(x0, baseline_y - 3, x1, baseline_y - 3)

        # Draw vertical orange tick anchors starting cleanly below the label row (y=20)
        x_end = w - margin_right - 4
        painter.drawLine(x0, 21, x0, baseline_y + 2)
        painter.drawLine(x1, 21, x1, baseline_y + 2)

        painter.setPen(QPen(QColor("#8C8A82"), 1))
        painter.drawLine(x_end, 21, x_end, baseline_y + 2)

        # Labels cleanly positioned above markers (y=15)
        font = QFont("monospace", 9)
        font.setBold(True)
        painter.setFont(font)

        painter.setPen(QColor("#F2F0EC"))
        painter.drawText(x0 - 6, 15, "0s")

        painter.setPen(orange)
        grace_label = f"{self._grace_seconds}s GRACE PERIOD"
        fm = painter.fontMetrics()
        tw = fm.horizontalAdvance(grace_label)
        center_x = (x0 + x1 - tw) // 2
        painter.drawText(max(x0 + 18, center_x), 15, grace_label)

        painter.setPen(QColor("#F2F0EC"))
        focus_txt = (
            f"FOCUS DESKTOP {self._return_desktop:02d}"
            if self._return_desktop > 0
            else "NO FOCUS SWITCH"
        )
        fw = fm.horizontalAdvance(focus_txt)
        painter.drawText(max(x1 + 12, x_end - fw), 15, focus_txt)


class SwissAppRow(QFrame):
    """Tabular hairline-bordered application row in Swiss Industrial style."""

    edit_clicked = pyqtSignal(str)
    delete_clicked = pyqtSignal(str)
    run_clicked = pyqtSignal(str)
    toggled = pyqtSignal(str, bool)
    moved = pyqtSignal(str, int)

    def __init__(self, app: AppItem, desktops: List[Dict[str, Any]], parent=None):
        super().__init__(parent)
        self.app = app
        self.desktops = desktops
        self._init_ui()

    def _init_ui(self) -> None:
        self.setStyleSheet(
            """
            QFrame {
                background-color: transparent;
                border: none;
                border-top: 1px solid #2B2B28;
            }
            QFrame:hover {
                background-color: rgba(255, 255, 255, 0.025);
            }
            """
        )

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 10, 12, 10)
        row.setSpacing(12)

        # Tactile Status Indicator Dot
        dot = QLabel("●")
        dot.setFixedWidth(16)
        dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dot.setStyleSheet(
            "color: #FF5A1F; font-size: 13px; border: none; background: transparent;"
            if self.app.enabled
            else "color: #4A4A45; font-size: 13px; border: none; background: transparent;"
        )
        row.addWidget(dot)

        # Uppercase App Name
        name_lbl = QLabel(elide_text(self.app.name.upper(), 22))
        name_lbl.setToolTip(self.app.name)
        name_lbl.setMinimumWidth(120)
        name_lbl.setStyleSheet(
            "color: #F2F0EC; font-weight: 700; font-size: 12px; letter-spacing: 0.4px; border: none; background: transparent;"
            if self.app.enabled
            else "color: #6B6A64; font-weight: 600; font-size: 12px; letter-spacing: 0.4px; border: none; background: transparent;"
        )
        row.addWidget(name_lbl)

        # Monospace Command / Match Rule
        cmd_lbl = QLabel(elide_text(self.app.command or self.app.match_rule, 28))
        cmd_lbl.setToolTip(f"Cmd: {self.app.command}\nRule: {self.app.match_rule}")
        cmd_lbl.setStyleSheet(
            "color: #8C8A82; font-family: monospace; font-size: 11px; border: none; background: transparent;"
        )
        row.addWidget(cmd_lbl, stretch=1)

        # Compact Move Selector (D01..D04)
        move_combo = QComboBox()
        move_combo.setFixedWidth(64)
        move_combo.setToolTip("Move Desktop")
        move_combo.setStyleSheet(
            "background-color: #161614; border: 1px solid #2E2E2B; border-radius: 2px; padding: 2px 6px; font-family: monospace; font-size: 11px; color: #A1A09A;"
        )
        d_count = max(4, len(self.desktops), self.app.desktop)
        for i in range(1, d_count + 1):
            move_combo.addItem(f"D{i:02d}", userData=i)
        idx = move_combo.findData(self.app.desktop)
        if idx != -1:
            move_combo.setCurrentIndex(idx)
        move_combo.currentIndexChanged.connect(
            lambda _: self.moved.emit(self.app.id, move_combo.currentData())
        )
        row.addWidget(move_combo)

        # Tactile ON/OFF Toggle Button
        state_btn = QPushButton("ON" if self.app.enabled else "OFF")
        state_btn.setFixedWidth(40)
        state_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        state_btn.setToolTip("Click to toggle ON / OFF")
        state_btn.setStyleSheet(
            """
            QPushButton {
                background-color: transparent;
                border: 1px solid #353531;
                border-radius: 2px;
                color: #F2F0EC;
                font-family: monospace;
                font-size: 11px;
                font-weight: 700;
                padding: 2px 4px;
            }
            QPushButton:hover {
                border-color: #FF5A1F;
                color: #FF5A1F;
            }
            """
            if self.app.enabled
            else """
            QPushButton {
                background-color: transparent;
                border: 1px solid #2A2A27;
                border-radius: 2px;
                color: #6B6A64;
                font-family: monospace;
                font-size: 11px;
                padding: 2px 4px;
            }
            QPushButton:hover {
                border-color: #FF5A1F;
                color: #F2F0EC;
            }
            """
        )
        state_btn.clicked.connect(lambda: self.toggled.emit(self.app.id, not self.app.enabled))
        row.addWidget(state_btn)

        # Minimal Action Buttons
        icon_btn_qss = """
            QPushButton {
                background-color: transparent;
                border: none;
                color: #8C8A82;
                font-size: 12px;
                padding: 2px 4px;
            }
            QPushButton:hover {
                color: #FF5A1F;
                background: transparent;
            }
        """

        run_btn = QPushButton("▶")
        run_btn.setFixedSize(22, 22)
        run_btn.setToolTip("Launch Now")
        run_btn.setStyleSheet(icon_btn_qss)
        run_btn.clicked.connect(lambda: self.run_clicked.emit(self.app.id))
        row.addWidget(run_btn)

        edit_btn = QPushButton("✎")
        edit_btn.setFixedSize(22, 22)
        edit_btn.setToolTip("Edit Rule")
        edit_btn.setStyleSheet(icon_btn_qss)
        edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.app.id))
        row.addWidget(edit_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(22, 22)
        del_btn.setToolTip("Remove")
        del_btn.setStyleSheet(icon_btn_qss)
        del_btn.clicked.connect(lambda: self.delete_clicked.emit(self.app.id))
        row.addWidget(del_btn)


class SwissDesktopBlock(QFrame):
    """Numbered architectural container representing one Virtual Desktop."""

    add_clicked = pyqtSignal(int)

    def __init__(
        self,
        desktop_num: int,
        desktop_name: str,
        apps: List[AppItem],
        all_desktops: List[Dict[str, Any]],
        parent_view: "SwissIndustrialView",
        parent=None,
    ):
        super().__init__(parent)
        self.desktop_num = desktop_num
        self.desktop_name = desktop_name
        self.apps = apps
        self.all_desktops = all_desktops
        self.parent_view = parent_view
        self._init_ui()

    def _init_ui(self) -> None:
        self.setObjectName("SwissDesktopBlock")
        self.setMinimumHeight(210)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet(
            """
            QFrame#SwissDesktopBlock {
                background-color: #1C1C1A;
                border: 1px solid #2E2E2B;
                border-radius: 4px;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header Bar
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(14, 12, 12, 12)
        header_layout.setSpacing(8)

        num_lbl = QLabel(f"<span style='color:#F2F0EC; font-weight:700;'>{self.desktop_num:02d}</span> <span style='color:#6B6A64;'>//</span> <span style='color:#C8C6BE; font-weight:600;'>{self.desktop_name.upper()}</span>")
        num_lbl.setStyleSheet("font-size: 13px; letter-spacing: 0.8px;")
        header_layout.addWidget(num_lbl)

        header_layout.addStretch()

        add_btn = QPushButton("+ ADD")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet(
            """
            QPushButton {
                background-color: transparent;
                border: 1px solid #353531;
                border-radius: 2px;
                color: #8C8A82;
                font-family: monospace;
                font-size: 10px;
                font-weight: 700;
                padding: 3px 8px;
            }
            QPushButton:hover {
                border-color: #FF5A1F;
                color: #FF5A1F;
            }
            """
        )
        add_btn.clicked.connect(lambda: self.add_clicked.emit(self.desktop_num))
        header_layout.addWidget(add_btn)

        layout.addWidget(header)

        # Scrollable Rows Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background: transparent;")

        rows_container = QWidget()
        rows_layout = QVBoxLayout(rows_container)
        rows_layout.setContentsMargins(0, 0, 0, 0)
        rows_layout.setSpacing(0)
        rows_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        if not self.apps:
            empty_lbl = QLabel("[ NO ASSIGNED APPLICATIONS ]")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_lbl.setStyleSheet("color: #55544E; font-family: monospace; font-size: 11px; padding: 32px;")
            rows_layout.addWidget(empty_lbl)
        else:
            for app in self.apps:
                row = SwissAppRow(app=app, desktops=self.all_desktops)
                row.edit_clicked.connect(self.parent_view.edit_app_requested.emit)
                row.delete_clicked.connect(self.parent_view.delete_app_requested.emit)
                row.run_clicked.connect(self.parent_view.test_launch_app_requested.emit)
                row.toggled.connect(self.parent_view.toggle_app_requested.emit)
                row.moved.connect(self.parent_view.move_app_desktop_requested.emit)
                rows_layout.addWidget(row)

        scroll.setWidget(rows_container)
        layout.addWidget(scroll, stretch=1)


class SwissIndustrialView(BaseInterfaceView):
    """Option 4: Swiss Industrial / Tactile Pro interface."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._config: Optional[AppConfig] = None
        self._desktops: List[Dict[str, Any]] = []
        self._init_ui()

    def _init_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # -------------------------------------------------------------
        # Top Structured Header Strip (1px hairline cell partitions)
        # -------------------------------------------------------------
        header = QFrame()
        header.setFixedHeight(56)
        header.setStyleSheet(
            """
            QFrame {
                background-color: #171716;
                border-bottom: 1px solid #2E2E2B;
            }
            """
        )
        hl = QHBoxLayout(header)
        hl.setContentsMargins(20, 0, 16, 0)
        hl.setSpacing(18)

        brand_lbl = QLabel("<span style='color:#F2F0EC; font-weight:800;'>WORKSPACE</span> <span style='color:#6B6A64;'>//</span> <span style='color:#C8C6BE;'>ORGANIZER</span>")
        brand_lbl.setStyleSheet("font-size: 14px; letter-spacing: 1px; border: none;")
        hl.addWidget(brand_lbl)

        hl.addWidget(self._v_divider())

        self.kwin_readout = QLabel("[ KWIN_WAYLAND : READY ]  <span style='color:#FF5A1F;'>●</span>")
        self.kwin_readout.setStyleSheet("font-family: monospace; font-size: 12px; color: #C8C6BE; border: none;")
        hl.addWidget(self.kwin_readout)

        hl.addWidget(self._v_divider())

        desk_box = QHBoxLayout()
        desk_box.setSpacing(8)
        self.desktops_readout = QLabel("[ DESKTOPS : 04 ]")
        self.desktops_readout.setStyleSheet("font-family: monospace; font-size: 12px; color: #C8C6BE; border: none;")
        desk_box.addWidget(self.desktops_readout)

        add_desk_btn = QPushButton("+")
        add_desk_btn.setFixedSize(22, 22)
        add_desk_btn.setToolTip("Create New Virtual Desktop")
        add_desk_btn.setStyleSheet(
            "QPushButton { background: #20201E; border: 1px solid #353531; border-radius: 2px; padding: 0; font-family: monospace; } QPushButton:hover { border-color: #FF5A1F; color: #FF5A1F; }"
        )
        add_desk_btn.clicked.connect(self.create_desktop_requested.emit)
        desk_box.addWidget(add_desk_btn)
        hl.addLayout(desk_box)

        hl.addStretch()
        hl.addWidget(self._v_divider())

        # Autostart Switch
        auto_box = QHBoxLayout()
        auto_box.setSpacing(8)
        self.auto_lbl = QLabel("AUTOSTART <span style='color:#FF5A1F;'>[ON]</span>")
        self.auto_lbl.setStyleSheet("font-family: monospace; font-size: 12px; color: #C8C6BE; border: none;")
        auto_box.addWidget(self.auto_lbl)

        self.auto_toggle = ToggleSwitch(
            checked=True, active_color="#FF5A1F", off_color="#32322E"
        )
        self.auto_toggle.toggled.connect(self.autostart_toggled.emit)
        auto_box.addWidget(self.auto_toggle)
        hl.addLayout(auto_box)

        hl.addWidget(self._v_divider())

        cfg_btn = QPushButton("⚙ CFG")
        cfg_btn.setToolTip("Global Settings & Switch Interface")
        cfg_btn.setStyleSheet(
            "QPushButton { background: #20201E; border: 1px solid #353531; border-radius: 3px; font-family: monospace; padding: 7px 12px; } QPushButton:hover { border-color: #FF5A1F; }"
        )
        cfg_btn.clicked.connect(self.settings_requested.emit)
        hl.addWidget(cfg_btn)

        add_app_btn = QPushButton("+ ADD APP")
        add_app_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_app_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #FF5A1F;
                border: 1px solid #FF7342;
                border-radius: 3px;
                color: #FFFFFF;
                font-family: monospace;
                font-size: 12px;
                font-weight: 800;
                padding: 8px 14px;
                letter-spacing: 0.5px;
            }
            QPushButton:hover {
                background-color: #FF703D;
            }
            """
        )
        add_app_btn.clicked.connect(lambda: self.add_app_requested.emit(1))
        hl.addWidget(add_app_btn)

        root.addWidget(header)

        # -------------------------------------------------------------
        # Main 2x2 Architectural Bento Grid
        # -------------------------------------------------------------
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background-color: #171716;")

        grid_host = QWidget()
        self.grid_layout = QGridLayout(grid_host)
        self.grid_layout.setContentsMargins(18, 18, 18, 18)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setColumnStretch(0, 1)
        self.grid_layout.setColumnStretch(1, 1)
        scroll.setWidget(grid_host)
        root.addWidget(scroll, stretch=1)

        # -------------------------------------------------------------
        # Bottom Boot Sequence Timeline Strip
        # -------------------------------------------------------------
        footer = QFrame()
        footer.setFixedHeight(64)
        footer.setStyleSheet(
            """
            QFrame {
                background-color: #151514;
                border-top: 1px solid #2E2E2B;
            }
            """
        )
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(20, 8, 16, 8)
        fl.setSpacing(18)

        tl_lbl = QLabel("BOOT SEQUENCE TIMELINE")
        tl_lbl.setStyleSheet("font-family: monospace; font-size: 12px; font-weight: 700; color: #C8C6BE; border: none;")
        fl.addWidget(tl_lbl)

        self.ruler = BootTimelineRuler()
        fl.addWidget(self.ruler, stretch=1)

        fl.addWidget(self._v_divider())

        run_btn = QPushButton("RUN SEQUENCE  ▶")
        run_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        run_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #20201E;
                border: 1px solid #353531;
                border-radius: 3px;
                color: #F2F0EC;
                font-family: monospace;
                font-size: 12px;
                font-weight: 700;
                padding: 10px 18px;
                letter-spacing: 0.6px;
            }
            QPushButton:hover {
                border-color: #FF5A1F;
                color: #FF5A1F;
            }
            """
        )
        run_btn.clicked.connect(self.test_run_requested.emit)
        fl.addWidget(run_btn)

        root.addWidget(footer)

    def _v_divider(self) -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setFixedWidth(1)
        line.setStyleSheet("background-color: #2E2E2B; border: none;")
        return line

    def refresh(
        self,
        config: AppConfig,
        desktops: List[Dict[str, Any]],
        kwin_ready: bool,
        autostart_active: bool,
    ) -> None:
        self._config = config
        self._desktops = desktops

        kwin_state = "READY" if kwin_ready else "OFFLINE"
        dot_color = "#FF5A1F" if kwin_ready else "#6B6A64"
        self.kwin_readout.setText(
            f"[ KWIN_WAYLAND : {kwin_state} ]  <span style='color:{dot_color};'>●</span>"
        )
        self.desktops_readout.setText(f"[ DESKTOPS : {len(desktops):02d} ]")

        self.auto_toggle.setChecked(autostart_active, emit_signal=False)
        auto_state = "<span style='color:#FF5A1F;'>[ON]</span>" if autostart_active else "<span style='color:#6B6A64;'>[OFF]</span>"
        self.auto_lbl.setText(f"AUTOSTART {auto_state}")

        self.ruler.setValues(
            config.settings.grace_period_seconds,
            config.settings.return_to_desktop,
        )

        self._render_grid()

    def _render_grid(self) -> None:
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self._config:
            return

        grouped: Dict[int, List[AppItem]] = {}
        for app in self._config.apps:
            grouped.setdefault(app.desktop, []).append(app)

        max_d = max([d.get("number", 1) for d in self._desktops] + [4] + list(grouped.keys()))

        for idx in range(max_d):
            d_num = idx + 1
            d_name = f"Desktop {d_num:02d}"
            for d in self._desktops:
                if d.get("number") == d_num and d.get("name"):
                    d_name = d["name"]
                    break

            block = SwissDesktopBlock(
                desktop_num=d_num,
                desktop_name=d_name,
                apps=grouped.get(d_num, []),
                all_desktops=self._desktops,
                parent_view=self,
            )
            block.add_clicked.connect(self.add_app_requested.emit)
            self.grid_layout.addWidget(block, idx // 2, idx % 2)
