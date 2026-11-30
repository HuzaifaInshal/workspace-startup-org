#!/usr/bin/env python3
"""Option 2 UI: Spatial Desktop Mission Control with miniature monitor previews and floating dock."""

from typing import Any, Dict, List
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from arch_auto_start_organizer.core.config import AppConfig, AppItem
from arch_auto_start_organizer.gui.toggle_switch import ToggleSwitch
from arch_auto_start_organizer.gui.views.base_view import (
    BaseInterfaceView,
    elide_text,
    load_app_icon,
)


class MiniWindowTile(QFrame):
    """Miniature application window preview card inside a virtual desktop monitor."""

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
        self.setObjectName("MiniWindowTile")
        self.setMinimumWidth(200)
        self.setMinimumHeight(132)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

        opacity_style = "rgba(21, 26, 42, 0.92)" if self.app.enabled else "rgba(16, 19, 30, 0.55)"
        border_style = "rgba(255, 255, 255, 0.14)" if self.app.enabled else "rgba(255, 255, 255, 0.06)"
        self.setStyleSheet(
            f"""
            QFrame#MiniWindowTile {{
                background-color: {opacity_style};
                border: 1px solid {border_style};
                border-radius: 12px;
            }}
            QFrame#MiniWindowTile:hover {{
                border: 1px solid rgba(79, 117, 255, 0.65);
                background-color: rgba(27, 34, 54, 0.95);
            }}
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        # Mini Window Titlebar
        title_row = QHBoxLayout()
        title_row.setSpacing(8)

        icon_lbl = QLabel()
        icon_lbl.setFixedSize(22, 22)
        icon_lbl.setPixmap(load_app_icon(self.app.icon, 20))
        title_row.addWidget(icon_lbl)

        name_lbl = QLabel(elide_text(self.app.name, 22))
        name_lbl.setToolTip(self.app.name)
        name_font = QFont()
        name_font.setPointSize(11)
        name_font.setBold(True)
        name_lbl.setFont(name_font)
        name_lbl.setStyleSheet(
            "color: #F3F4F8;" if self.app.enabled else "color: #6B7280;"
        )
        title_row.addWidget(name_lbl, stretch=1)

        status_badge = QLabel("Ready" if self.app.enabled else "Off")
        status_badge.setStyleSheet(
            """
            background-color: rgba(34, 197, 94, 0.18);
            color: #4ADE80;
            border: 1px solid rgba(34, 197, 94, 0.35);
            border-radius: 5px;
            padding: 1px 6px;
            font-size: 10px;
            font-weight: 600;
            """
            if self.app.enabled
            else """
            background-color: rgba(255, 255, 255, 0.05);
            color: #6B7280;
            border-radius: 5px;
            padding: 1px 6px;
            font-size: 10px;
            """
        )
        title_row.addWidget(status_badge)

        toggle = ToggleSwitch(
            checked=self.app.enabled, active_color="#4F75FF", off_color="#262C40"
        )
        toggle.toggled.connect(lambda val: self.toggled.emit(self.app.id, val))
        title_row.addWidget(toggle)

        layout.addLayout(title_row)

        # Recessed Miniature Screen Content
        body_frame = QFrame()
        body_frame.setStyleSheet(
            """
            QFrame {
                background-color: rgba(10, 13, 22, 0.72);
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 8px;
            }
            """
        )
        body_layout = QVBoxLayout(body_frame)
        body_layout.setContentsMargins(10, 8, 10, 8)
        body_layout.setSpacing(4)

        cmd_lbl = QLabel(elide_text(self.app.command or "(no command)", 34))
        cmd_lbl.setToolTip(self.app.command)
        cmd_lbl.setStyleSheet("color: #9CA3AF; font-family: monospace; font-size: 11px; border: none; background: transparent;")
        body_layout.addWidget(cmd_lbl)

        rule_lbl = QLabel(f"Rule: {elide_text(self.app.match_rule or 'none', 26)}")
        rule_lbl.setToolTip(f"Match Rule: {self.app.match_rule}")
        rule_lbl.setStyleSheet("color: #7AA2F7; font-size: 10px; border: none; background: transparent;")
        body_layout.addWidget(rule_lbl)

        layout.addWidget(body_frame, stretch=1)

        # Footer Action Bar
        footer = QHBoxLayout()
        footer.setSpacing(6)

        move_combo = QComboBox()
        move_combo.setMinimumWidth(92)
        move_combo.setMaximumWidth(115)
        move_combo.setStyleSheet(
            "background-color: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.09); border-radius: 6px; padding: 2px 6px; font-size: 11px;"
        )
        d_count = max(4, len(self.desktops), self.app.desktop)
        for i in range(1, d_count + 1):
            move_combo.addItem(f"Desktop {i}", userData=i)
        idx = move_combo.findData(self.app.desktop)
        if idx != -1:
            move_combo.setCurrentIndex(idx)
        move_combo.currentIndexChanged.connect(
            lambda _: self.moved.emit(self.app.id, move_combo.currentData())
        )
        footer.addWidget(move_combo)
        footer.addStretch()

        btn_css = """
            QPushButton {
                background-color: rgba(255,255,255,0.05);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 5px;
                padding: 2px 8px;
                font-size: 11px;
                color: #D1D5DB;
            }
            QPushButton:hover {
                background-color: rgba(79, 117, 255, 0.25);
                border-color: #4F75FF;
                color: #FFFFFF;
            }
        """

        run_btn = QPushButton("▶")
        run_btn.setFixedSize(26, 24)
        run_btn.setToolTip("Test launch app")
        run_btn.setStyleSheet(btn_css)
        run_btn.clicked.connect(lambda: self.run_clicked.emit(self.app.id))
        footer.addWidget(run_btn)

        edit_btn = QPushButton("✎")
        edit_btn.setFixedSize(26, 24)
        edit_btn.setToolTip("Edit app")
        edit_btn.setStyleSheet(btn_css)
        edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.app.id))
        footer.addWidget(edit_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(26, 24)
        del_btn.setToolTip("Remove app")
        del_btn.setStyleSheet(
            """
            QPushButton {
                background-color: rgba(248, 113, 113, 0.08);
                border: 1px solid rgba(248, 113, 113, 0.2);
                border-radius: 5px;
                color: #F87171;
                font-size: 11px;
                padding: 0;
            }
            QPushButton:hover {
                background-color: rgba(248, 113, 113, 0.25);
                border-color: #F87171;
            }
            """
        )
        del_btn.clicked.connect(lambda: self.delete_clicked.emit(self.app.id))
        footer.addWidget(del_btn)

        layout.addLayout(footer)


class MonitorPreviewCard(QFrame):
    """Sleek miniature monitor card representing one virtual desktop."""

    add_clicked = pyqtSignal(int)

    def __init__(
        self,
        desktop_num: int,
        desktop_name: str,
        apps: List[AppItem],
        all_desktops: List[Dict[str, Any]],
        parent_view: "SpatialGridView",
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
        self.setObjectName("MonitorPreviewCard")
        self.setMinimumHeight(240)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet(
            """
            QFrame#MonitorPreviewCard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #141A2C, stop:0.5 #0E1322, stop:1 #0B0E18);
                border: 1px solid rgba(255, 255, 255, 0.13);
                border-top: 1px solid rgba(255, 255, 255, 0.22);
                border-radius: 16px;
            }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(12)

        # Monitor Header Pill + Quick Add
        header = QHBoxLayout()
        header.setSpacing(8)

        pill_lbl = QLabel(f"{self.desktop_name}")
        pill_lbl.setStyleSheet(
            """
            background-color: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 7px;
            padding: 4px 10px;
            color: #E5E7EB;
            font-size: 12px;
            font-weight: 600;
            """
        )
        header.addWidget(pill_lbl)

        count_lbl = QLabel(f"{len(self.apps)} window" if len(self.apps) == 1 else f"{len(self.apps)} windows")
        count_lbl.setStyleSheet("color: #6B7280; font-size: 11px;")
        header.addWidget(count_lbl)

        header.addStretch()

        add_btn = QPushButton("+")
        add_btn.setFixedSize(26, 26)
        add_btn.setToolTip(f"Assign app to {self.desktop_name}")
        add_btn.setStyleSheet(
            """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 13px;
                color: #E5E7EB;
                font-weight: bold;
                padding: 0;
            }
            QPushButton:hover {
                background-color: #4F75FF;
                border-color: #4F75FF;
                color: #FFFFFF;
            }
            """
        )
        add_btn.clicked.connect(lambda: self.add_clicked.emit(self.desktop_num))
        header.addWidget(add_btn)

        layout.addLayout(header)

        # Tiles Area (up to 2 tiles per row inside monitor)
        tiles_grid = QGridLayout()
        tiles_grid.setSpacing(10)

        col_idx = 0
        row_idx = 0
        for app in self.apps:
            tile = MiniWindowTile(app=app, desktops=self.all_desktops)
            tile.edit_clicked.connect(self.parent_view.edit_app_requested.emit)
            tile.delete_clicked.connect(self.parent_view.delete_app_requested.emit)
            tile.run_clicked.connect(self.parent_view.test_launch_app_requested.emit)
            tile.toggled.connect(self.parent_view.toggle_app_requested.emit)
            tile.moved.connect(self.parent_view.move_app_desktop_requested.emit)
            tiles_grid.addWidget(tile, row_idx, col_idx)
            col_idx += 1
            if col_idx >= 2:
                col_idx = 0
                row_idx += 1

        # Add "+ Assign App" dashed slot if empty or odd number of tiles
        if len(self.apps) == 0 or (len(self.apps) % 2 == 1 and len(self.apps) < 4):
            assign_btn = QPushButton("+ Assign App")
            assign_btn.setMinimumHeight(132)
            assign_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            assign_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            assign_btn.setStyleSheet(
                """
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.02);
                    border: 1px dashed rgba(255, 255, 255, 0.16);
                    border-radius: 12px;
                    color: #6B7280;
                    font-size: 13px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: rgba(79, 117, 255, 0.08);
                    border-color: rgba(79, 117, 255, 0.6);
                    color: #93C5FD;
                }
                """
            )
            assign_btn.clicked.connect(lambda: self.add_clicked.emit(self.desktop_num))
            tiles_grid.addWidget(assign_btn, row_idx, col_idx)

        layout.addLayout(tiles_grid, stretch=1)


class SpatialGridView(BaseInterfaceView):
    """Option 2: Spatial Desktop Mission Control interface."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._config: AppConfig | None = None
        self._desktops: List[Dict[str, Any]] = []
        self._kwin_ready = False
        self._autostart_active = False
        self._subview_index = 0
        self._init_ui()

    def _init_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(22, 16, 22, 18)
        root.setSpacing(16)

        # -------------------------------------------------------------
        # Top Toolbar
        # -------------------------------------------------------------
        toolbar = QFrame()
        toolbar.setStyleSheet(
            """
            QFrame {
                background-color: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.09);
                border-radius: 12px;
            }
            """
        )
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(16, 10, 16, 10)
        tb_layout.setSpacing(12)

        title = QLabel("Workspace Organizer")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("border: none; background: transparent;")
        tb_layout.addWidget(title)

        tb_layout.addStretch()

        # Segmented Sub-View Switcher (Spatial Grid | Sequence | Table)
        seg_frame = QFrame()
        seg_frame.setStyleSheet(
            """
            QFrame {
                background-color: rgba(0, 0, 0, 0.25);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 9px;
            }
            """
        )
        seg_layout = QHBoxLayout(seg_frame)
        seg_layout.setContentsMargins(3, 3, 3, 3)
        seg_layout.setSpacing(2)

        self.seg_group = QButtonGroup(self)
        seg_btn_qss = """
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 7px;
                color: #9CA3AF;
                padding: 5px 14px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:checked {
                background-color: rgba(255, 255, 255, 0.14);
                color: #FFFFFF;
                font-weight: 600;
            }
            QPushButton:hover:!checked {
                color: #E5E7EB;
            }
        """
        for idx, label in enumerate(["Spatial Grid", "Sequence", "Table"]):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setStyleSheet(seg_btn_qss)
            if idx == 0:
                btn.setChecked(True)
            self.seg_group.addButton(btn, idx)
            seg_layout.addWidget(btn)
        self.seg_group.idClicked.connect(self._on_subview_changed)
        tb_layout.addWidget(seg_frame)

        tb_layout.addStretch()

        test_btn = QPushButton("▶ Test Startup")
        test_btn.clicked.connect(self.test_run_requested.emit)
        tb_layout.addWidget(test_btn)

        settings_btn = QPushButton("⚙ Settings")
        settings_btn.clicked.connect(self.settings_requested.emit)
        tb_layout.addWidget(settings_btn)

        add_btn = QPushButton("+ Add App")
        add_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #3B66F5;
                border: 1px solid #5B82FF;
                border-radius: 8px;
                color: #FFFFFF;
                font-weight: 600;
                padding: 6px 15px;
            }
            QPushButton:hover {
                background-color: #4F75FF;
            }
            """
        )
        add_btn.clicked.connect(lambda: self.add_app_requested.emit(1))
        tb_layout.addWidget(add_btn)

        root.addWidget(toolbar)

        # -------------------------------------------------------------
        # Center Stacked Sub-Views
        # -------------------------------------------------------------
        self.stack = QStackedWidget()

        # Subview 0: 2x2 Spatial Monitor Grid
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)
        self.grid_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.grid_scroll.setStyleSheet("background: transparent;")
        self.grid_container = QWidget()
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setColumnStretch(0, 1)
        self.grid_layout.setColumnStretch(1, 1)
        self.grid_scroll.setWidget(self.grid_container)
        self.stack.addWidget(self.grid_scroll)

        # Subview 1: Execution Sequence List
        self.seq_scroll = QScrollArea()
        self.seq_scroll.setWidgetResizable(True)
        self.seq_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.seq_scroll.setStyleSheet("background: transparent;")
        self.seq_container = QWidget()
        self.seq_layout = QVBoxLayout(self.seq_container)
        self.seq_layout.setContentsMargins(40, 10, 40, 10)
        self.seq_layout.setSpacing(10)
        self.seq_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.seq_scroll.setWidget(self.seq_container)
        self.stack.addWidget(self.seq_scroll)

        # Subview 2: Compact Table View
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Application", "Desktop", "Command", "Match Rule", "Delay", "Status"]
        )
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setDefaultSectionSize(44)
        self.stack.addWidget(self.table)

        root.addWidget(self.stack, stretch=1)

        # -------------------------------------------------------------
        # Bottom Floating Status Dock
        # -------------------------------------------------------------
        dock_row = QHBoxLayout()
        dock_row.addStretch()

        self.dock = QFrame()
        self.dock.setStyleSheet(
            """
            QFrame {
                background-color: rgba(20, 25, 42, 0.92);
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 13px;
            }
            """
        )
        dock_layout = QHBoxLayout(self.dock)
        dock_layout.setContentsMargins(18, 8, 10, 8)
        dock_layout.setSpacing(14)

        self.dock_status_lbl = QLabel("4 Virtual Desktops Active • Phase 2 Autostart Ready • Grace Period: 12s")
        self.dock_status_lbl.setStyleSheet("color: #CBD5E1; font-size: 12px; border: none; background: transparent;")
        dock_layout.addWidget(self.dock_status_lbl)

        new_desk_btn = QPushButton("+ Desktop")
        new_desk_btn.setStyleSheet(
            "background-color: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.12); border-radius: 8px; padding: 5px 10px; font-size: 11px;"
        )
        new_desk_btn.clicked.connect(self.create_desktop_requested.emit)
        dock_layout.addWidget(new_desk_btn)

        run_seq_btn = QPushButton("▶ Run Sequence Now")
        run_seq_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #3B66F5;
                border: 1px solid #6085FF;
                border-radius: 8px;
                color: #FFFFFF;
                font-weight: 600;
                padding: 6px 14px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #4F75FF;
            }
            """
        )
        run_seq_btn.clicked.connect(self.test_run_requested.emit)
        dock_layout.addWidget(run_seq_btn)

        dock_row.addWidget(self.dock)
        dock_row.addStretch()
        root.addLayout(dock_row)

    def _on_subview_changed(self, idx: int) -> None:
        self._subview_index = idx
        self.stack.setCurrentIndex(idx)

    def refresh(
        self,
        config: AppConfig,
        desktops: List[Dict[str, Any]],
        kwin_ready: bool,
        autostart_active: bool,
    ) -> None:
        self._config = config
        self._desktops = desktops
        self._kwin_ready = kwin_ready
        self._autostart_active = autostart_active

        self._render_grid()
        self._render_sequence()
        self._render_table()

        auto_txt = "Phase 2 Autostart Ready" if autostart_active else "Autostart Off"
        kwin_txt = "KWin Ready" if kwin_ready else "KWin Offline"
        self.dock_status_lbl.setText(
            f"{len(desktops)} Virtual Desktops Active  •  {kwin_txt}  •  {auto_txt}  •  Grace Period: {config.settings.grace_period_seconds}s"
        )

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
            d_name = f"Desktop {d_num}"
            for d in self._desktops:
                if d.get("number") == d_num and d.get("name"):
                    d_name = d["name"]
                    break

            card = MonitorPreviewCard(
                desktop_num=d_num,
                desktop_name=d_name,
                apps=grouped.get(d_num, []),
                all_desktops=self._desktops,
                parent_view=self,
            )
            card.add_clicked.connect(self.add_app_requested.emit)
            self.grid_layout.addWidget(card, idx // 2, idx % 2)

    def _render_sequence(self) -> None:
        while self.seq_layout.count():
            item = self.seq_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self._config:
            return

        ordered = sorted(self._config.apps, key=lambda a: (not a.enabled, a.delay, a.desktop))
        for step, app in enumerate(ordered, start=1):
            row = QFrame()
            row.setStyleSheet(
                """
                QFrame {
                    background-color: rgba(20, 25, 42, 0.8);
                    border: 1px solid rgba(255, 255, 255, 0.09);
                    border-radius: 10px;
                }
                """
            )
            rl = QHBoxLayout(row)
            rl.setContentsMargins(16, 12, 16, 12)
            rl.setSpacing(14)

            step_lbl = QLabel(f"#{step:02d}")
            step_lbl.setStyleSheet("color: #4F75FF; font-family: monospace; font-weight: bold; font-size: 13px; border: none;")
            rl.addWidget(step_lbl)

            ico = QLabel()
            ico.setPixmap(load_app_icon(app.icon, 26))
            ico.setStyleSheet("border: none;")
            rl.addWidget(ico)

            name_lbl = QLabel(app.name)
            name_lbl.setStyleSheet("font-weight: 600; font-size: 13px; border: none;")
            rl.addWidget(name_lbl)

            cmd_lbl = QLabel(elide_text(app.command, 44))
            cmd_lbl.setStyleSheet("color: #9CA3AF; font-family: monospace; font-size: 11px; border: none;")
            rl.addWidget(cmd_lbl, stretch=1)

            desk_pill = QLabel(f"→ Desktop {app.desktop}")
            desk_pill.setStyleSheet(
                "background-color: rgba(79, 117, 255, 0.16); color: #93C5FD; border-radius: 6px; padding: 3px 9px; font-size: 11px; border: none;"
            )
            rl.addWidget(desk_pill)

            delay_lbl = QLabel(f"+{app.delay}s" if app.delay > 0 else "Immediate")
            delay_lbl.setStyleSheet("color: #9CA3AF; font-size: 11px; border: none;")
            rl.addWidget(delay_lbl)

            self.seq_layout.addWidget(row)

    def _render_table(self) -> None:
        self.table.setRowCount(0)
        if not self._config:
            return

        apps = self._config.apps
        self.table.setRowCount(len(apps))
        for row, app in enumerate(apps):
            from PyQt6.QtGui import QIcon

            name_item = QTableWidgetItem(app.name)
            name_item.setIcon(QIcon(load_app_icon(app.icon, 22)))
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, QTableWidgetItem(f"Desktop {app.desktop}"))
            self.table.setItem(row, 2, QTableWidgetItem(app.command))
            self.table.setItem(row, 3, QTableWidgetItem(app.match_rule))
            self.table.setItem(row, 4, QTableWidgetItem(f"{app.delay}s"))
            self.table.setItem(row, 5, QTableWidgetItem("Active" if app.enabled else "Disabled"))
