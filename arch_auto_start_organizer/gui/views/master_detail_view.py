#!/usr/bin/env python3
"""Option 3 UI: Smoked Glass Master-Detail interface inspired by macOS Sequoia & Craft."""

from typing import Any, Dict, List, Optional
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from arch_auto_start_organizer.core.config import AppConfig, AppItem
from arch_auto_start_organizer.core.kwin import KWinManager
from arch_auto_start_organizer.gui.toggle_switch import ToggleSwitch
from arch_auto_start_organizer.gui.views.base_view import (
    BaseInterfaceView,
    elide_text,
    load_app_icon,
)


class MasterDetailAppCard(QFrame):
    """Spacious full-width application card for the Master-Detail pane."""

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
        self.setObjectName("MasterDetailAppCard")
        bg = "#1B1E28" if self.app.enabled else "rgba(23, 25, 34, 0.55)"
        border = "rgba(255, 255, 255, 0.09)" if self.app.enabled else "rgba(255, 255, 255, 0.04)"
        self.setStyleSheet(
            f"""
            QFrame#MasterDetailAppCard {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 12px;
            }}
            QFrame#MasterDetailAppCard:hover {{
                border: 1px solid rgba(122, 162, 247, 0.45);
                background-color: #1F2330;
            }}
            """
        )

        root = QHBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(16)

        # App Icon
        icon_lbl = QLabel()
        icon_lbl.setFixedSize(46, 46)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setPixmap(load_app_icon(self.app.icon, 42))
        icon_lbl.setStyleSheet("border: none; background: transparent;")
        root.addWidget(icon_lbl)

        # Middle Info Column
        info = QVBoxLayout()
        info.setSpacing(5)

        name_lbl = QLabel(self.app.name)
        name_font = QFont()
        name_font.setPointSize(13)
        name_font.setBold(True)
        name_lbl.setFont(name_font)
        name_lbl.setStyleSheet(
            "color: #F3F4F8; border: none; background: transparent;"
            if self.app.enabled
            else "color: #6B7280; border: none; background: transparent;"
        )
        info.addWidget(name_lbl)

        cmd_lbl = QLabel(elide_text(self.app.command or "(no command)", 68))
        cmd_lbl.setToolTip(self.app.command)
        cmd_lbl.setStyleSheet("color: #8B93A7; font-size: 12px; border: none; background: transparent;")
        info.addWidget(cmd_lbl)

        pills_row = QHBoxLayout()
        pills_row.setSpacing(8)
        rule_pill = QLabel(f"KWin Rule: {elide_text(self.app.match_rule or 'none', 28)}")
        rule_pill.setToolTip(f"Full Match Rule: {self.app.match_rule}")
        rule_pill.setStyleSheet(
            """
            background-color: #11131A;
            color: #CBD5E1;
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 6px;
            padding: 3px 9px;
            font-size: 11px;
            """
        )
        pills_row.addWidget(rule_pill)

        if self.app.delay > 0:
            delay_pill = QLabel(f"Delay: +{self.app.delay}s")
            delay_pill.setStyleSheet(
                "background-color: rgba(251, 191, 36, 0.12); color: #FBBF24; border-radius: 6px; padding: 3px 8px; font-size: 11px; border: none;"
            )
            pills_row.addWidget(delay_pill)

        pills_row.addStretch()
        info.addLayout(pills_row)
        root.addLayout(info, stretch=1)

        # Right Controls Column
        right_col = QVBoxLayout()
        right_col.setSpacing(12)
        right_col.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        top_right = QHBoxLayout()
        top_right.setSpacing(10)
        top_right.addStretch()

        move_combo = QComboBox()
        move_combo.setFixedWidth(108)
        move_combo.setToolTip("Move to another Virtual Desktop")
        move_combo.setStyleSheet(
            "background-color: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 6px; padding: 3px 8px; font-size: 11px; color: #9CA3AF;"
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
        top_right.addWidget(move_combo)

        toggle = ToggleSwitch(
            checked=self.app.enabled, active_color="#7AA2F7", off_color="#2B3040"
        )
        toggle.toggled.connect(lambda val: self.toggled.emit(self.app.id, val))
        top_right.addWidget(toggle)
        right_col.addLayout(top_right)

        # Subtle ghost text buttons: Test | Edit | Remove
        ghost_row = QHBoxLayout()
        ghost_row.setSpacing(14)
        ghost_row.addStretch()

        ghost_qss = """
            QPushButton {
                background-color: transparent;
                border: none;
                color: #9CA3AF;
                padding: 2px 4px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                color: #FFFFFF;
                background: transparent;
            }
        """
        test_btn = QPushButton("Test")
        test_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        test_btn.setStyleSheet(ghost_qss)
        test_btn.clicked.connect(lambda: self.run_clicked.emit(self.app.id))
        ghost_row.addWidget(test_btn)

        edit_btn = QPushButton("Edit")
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setStyleSheet(ghost_qss)
        edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.app.id))
        ghost_row.addWidget(edit_btn)

        rem_btn = QPushButton("Remove")
        rem_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        rem_btn.setStyleSheet(
            """
            QPushButton {
                background-color: transparent;
                border: none;
                color: #9CA3AF;
                padding: 2px 4px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                color: #F87171;
                background: transparent;
            }
            """
        )
        rem_btn.clicked.connect(lambda: self.delete_clicked.emit(self.app.id))
        ghost_row.addWidget(rem_btn)

        right_col.addLayout(ghost_row)
        root.addLayout(right_col)


class MasterDetailView(BaseInterfaceView):
    """Option 3: Smoked Glass Master-Detail view."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._config: Optional[AppConfig] = None
        self._desktops: List[Dict[str, Any]] = []
        self._selected_desktop: int = 1
        self._search_query: str = ""
        self._autostart_active: bool = False
        self._preview_expanded: bool = True
        self._kwin = KWinManager()
        self._cached_windows: List[Dict[str, str]] = []
        self._init_ui()

    def _init_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # -------------------------------------------------------------
        # Left Frosted Sidebar
        # -------------------------------------------------------------
        sidebar = QFrame()
        sidebar.setFixedWidth(258)
        sidebar.setStyleSheet(
            """
            QFrame {
                background-color: #181A22;
                border-right: 1px solid rgba(255, 255, 255, 0.08);
            }
            """
        )
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(14, 18, 14, 16)
        sb_layout.setSpacing(14)

        # Search input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self._on_search_changed)
        sb_layout.addWidget(self.search_input)

        # Section: VIRTUAL DESKTOPS
        vd_header = QLabel("VIRTUAL DESKTOPS")
        vd_header.setStyleSheet(
            "color: #6B7280; font-size: 10px; font-weight: 700; letter-spacing: 0.9px; padding-left: 6px; border: none;"
        )
        sb_layout.addWidget(vd_header)

        self.desktops_list_layout = QVBoxLayout()
        self.desktops_list_layout.setSpacing(4)
        sb_layout.addLayout(self.desktops_list_layout)

        new_desktop_btn = QPushButton("+  New Desktop")
        new_desktop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_desktop_btn.setStyleSheet(
            """
            QPushButton {
                background-color: transparent;
                border: none;
                color: #8B93A7;
                text-align: left;
                padding: 7px 10px;
                border-radius: 8px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.05);
                color: #F3F4F8;
            }
            """
        )
        new_desktop_btn.clicked.connect(self.create_desktop_requested.emit)
        sb_layout.addWidget(new_desktop_btn)

        sb_layout.addSpacing(8)

        # Section: SYSTEM
        sys_header = QLabel("SYSTEM")
        sys_header.setStyleSheet(
            "color: #6B7280; font-size: 10px; font-weight: 700; letter-spacing: 0.9px; padding-left: 6px; border: none;"
        )
        sb_layout.addWidget(sys_header)

        sys_btn_qss = """
            QPushButton {
                background-color: transparent;
                border: none;
                color: #CBD5E1;
                text-align: left;
                padding: 8px 10px;
                border-radius: 8px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.06);
                color: #FFFFFF;
            }
        """

        settings_nav_btn = QPushButton("⚙   Global Settings")
        settings_nav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        settings_nav_btn.setStyleSheet(sys_btn_qss)
        settings_nav_btn.clicked.connect(self.settings_requested.emit)
        sb_layout.addWidget(settings_nav_btn)

        # Autostart Daemon Interactive Row
        autostart_row = QFrame()
        autostart_row.setStyleSheet(
            "QFrame { background: transparent; border: none; border-radius: 8px; } QFrame:hover { background: rgba(255,255,255,0.05); }"
        )
        ar_layout = QHBoxLayout(autostart_row)
        ar_layout.setContentsMargins(10, 6, 10, 6)
        ar_layout.setSpacing(6)

        self.autostart_btn = QPushButton("⚡   Autostart Daemon")
        self.autostart_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.autostart_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #CBD5E1; text-align: left; padding: 0; font-size: 12px; }"
        )
        self.autostart_btn.clicked.connect(
            lambda: self.autostart_toggled.emit(not self._autostart_active)
        )
        ar_layout.addWidget(self.autostart_btn, stretch=1)

        self.autostart_badge = QLabel("● Active")
        self.autostart_badge.setStyleSheet("color: #4ADE80; font-size: 11px; font-weight: 600; border: none;")
        ar_layout.addWidget(self.autostart_badge)
        sb_layout.addWidget(autostart_row)

        logs_nav_btn = QPushButton("📄   Execution Logs")
        logs_nav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logs_nav_btn.setStyleSheet(sys_btn_qss)
        logs_nav_btn.clicked.connect(self.test_run_requested.emit)
        sb_layout.addWidget(logs_nav_btn)

        sb_layout.addStretch()

        root.addWidget(sidebar)

        # -------------------------------------------------------------
        # Right Main Detail Pane
        # -------------------------------------------------------------
        detail_pane = QWidget()
        detail_layout = QVBoxLayout(detail_pane)
        detail_layout.setContentsMargins(34, 28, 34, 24)
        detail_layout.setSpacing(20)

        # Detail Header
        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        title_col = QVBoxLayout()
        title_col.setSpacing(4)
        self.detail_title = QLabel("Desktop 1")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        self.detail_title.setFont(title_font)
        title_col.addWidget(self.detail_title)

        self.detail_subtitle = QLabel("0 applications configured to launch here on login")
        self.detail_subtitle.setStyleSheet("color: #8B93A7; font-size: 13px;")
        title_col.addWidget(self.detail_subtitle)
        header_row.addLayout(title_col, stretch=1)

        add_btn = QPushButton("+ Add Application")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet(
            """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 9px;
                color: #F3F4F8;
                font-size: 13px;
                font-weight: 600;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: rgba(122, 162, 247, 0.22);
                border-color: #7AA2F7;
                color: #FFFFFF;
            }
            """
        )
        add_btn.clicked.connect(lambda: self.add_app_requested.emit(self._selected_desktop))
        header_row.addWidget(add_btn)

        detail_layout.addLayout(header_row)

        # Cards Scroll Area
        cards_scroll = QScrollArea()
        cards_scroll.setWidgetResizable(True)
        cards_scroll.setFrameShape(QFrame.Shape.NoFrame)
        cards_scroll.setStyleSheet("background: transparent;")

        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.cards_layout.setSpacing(12)
        self.cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        cards_scroll.setWidget(self.cards_container)
        detail_layout.addWidget(cards_scroll, stretch=1)

        # Bottom Collapsible: KWin Window Matching Preview
        self.preview_card = QFrame()
        self.preview_card.setObjectName("KWinPreviewCard")
        self.preview_card.setStyleSheet(
            """
            QFrame#KWinPreviewCard {
                background-color: #181A22;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
            }
            """
        )
        pv_layout = QVBoxLayout(self.preview_card)
        pv_layout.setContentsMargins(16, 12, 16, 12)
        pv_layout.setSpacing(10)

        pv_header = QHBoxLayout()
        self.pv_toggle_btn = QPushButton("⌄  KWin Window Matching Preview")
        self.pv_toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pv_toggle_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #E5E7EB; font-weight: 600; font-size: 13px; padding: 0; text-align: left; }"
        )
        self.pv_toggle_btn.clicked.connect(self._toggle_preview_collapse)
        pv_header.addWidget(self.pv_toggle_btn)

        pv_header.addStretch()

        live_pill = QPushButton("Live Window Classes ↻")
        live_pill.setCursor(Qt.CursorShape.PointingHandCursor)
        live_pill.setToolTip("Probe active KWin Wayland windows right now")
        live_pill.setStyleSheet(
            """
            QPushButton {
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.10);
                border-radius: 6px;
                color: #9CA3AF;
                padding: 3px 10px;
                font-size: 11px;
            }
            QPushButton:hover {
                border-color: #7AA2F7;
                color: #FFFFFF;
            }
            """
        )
        live_pill.clicked.connect(self._probe_live_windows)
        pv_header.addWidget(live_pill)
        pv_layout.addLayout(pv_header)

        self.pv_body = QWidget()
        self.pv_body_layout = QVBoxLayout(self.pv_body)
        self.pv_body_layout.setContentsMargins(4, 2, 4, 2)
        self.pv_body_layout.setSpacing(6)
        pv_layout.addWidget(self.pv_body)

        detail_layout.addWidget(self.preview_card)
        root.addWidget(detail_pane, stretch=1)

    def _on_search_changed(self, text: str) -> None:
        self._search_query = text.strip().lower()
        self._render_detail_pane()

    def _toggle_preview_collapse(self) -> None:
        self._preview_expanded = not self._preview_expanded
        self.pv_body.setVisible(self._preview_expanded)
        chevron = "⌄" if self._preview_expanded else "›"
        self.pv_toggle_btn.setText(f"{chevron}  KWin Window Matching Preview")

    def _probe_live_windows(self) -> None:
        self._cached_windows = self._kwin.inspect_open_windows()
        self._render_kwin_preview()

    def refresh(
        self,
        config: AppConfig,
        desktops: List[Dict[str, Any]],
        kwin_ready: bool,
        autostart_active: bool,
    ) -> None:
        self._config = config
        self._desktops = desktops
        self._autostart_active = autostart_active

        # Auto-select desktop with most apps on first load if current is out of range
        max_d = max([d.get("number", 1) for d in desktops] + [4])
        if self._selected_desktop > max_d:
            self._selected_desktop = 1

        if autostart_active:
            self.autostart_badge.setText("● Active")
            self.autostart_badge.setStyleSheet("color: #4ADE80; font-size: 11px; font-weight: 600; border: none;")
        else:
            self.autostart_badge.setText("○ Off")
            self.autostart_badge.setStyleSheet("color: #6B7280; font-size: 11px; border: none;")

        self._render_sidebar_desktops()
        self._render_detail_pane()
        self._render_kwin_preview()

    def _render_sidebar_desktops(self) -> None:
        while self.desktops_list_layout.count():
            item = self.desktops_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self._config:
            return

        counts: Dict[int, int] = {}
        for app in self._config.apps:
            counts[app.desktop] = counts.get(app.desktop, 0) + 1

        max_d = max([d.get("number", 1) for d in self._desktops] + [4] + list(counts.keys()))

        for d_num in range(1, max_d + 1):
            d_name = f"Desktop {d_num}"
            for d in self._desktops:
                if d.get("number") == d_num and d.get("name"):
                    d_name = d["name"]
                    break

            c = counts.get(d_num, 0)
            count_txt = f"{c} app" if c == 1 else f"{c} apps"
            is_selected = d_num == self._selected_desktop and not self._search_query

            row_btn = QPushButton()
            row_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            row_btn.setFixedHeight(36)

            row_layout = QHBoxLayout(row_btn)
            row_layout.setContentsMargins(10, 0, 10, 0)
            row_layout.setSpacing(8)

            lbl = QLabel(f"🖥️  {d_name}")
            lbl.setStyleSheet(
                "color: #FFFFFF; font-weight: 600; font-size: 13px; border: none; background: transparent;"
                if is_selected
                else "color: #CBD5E1; font-size: 13px; border: none; background: transparent;"
            )
            row_layout.addWidget(lbl, stretch=1)

            badge = QLabel(count_txt)
            badge.setStyleSheet(
                """
                background-color: rgba(255, 255, 255, 0.16);
                color: #F3F4F8;
                border-radius: 6px;
                padding: 2px 7px;
                font-size: 11px;
                border: none;
                """
                if is_selected
                else """
                background-color: rgba(255, 255, 255, 0.06);
                color: #8B93A7;
                border-radius: 6px;
                padding: 2px 7px;
                font-size: 11px;
                border: none;
                """
            )
            row_layout.addWidget(badge)

            if is_selected:
                row_btn.setStyleSheet(
                    """
                    QPushButton {
                        background-color: rgba(255, 255, 255, 0.11);
                        border: 1px solid rgba(255, 255, 255, 0.16);
                        border-radius: 9px;
                    }
                    """
                )
            else:
                row_btn.setStyleSheet(
                    """
                    QPushButton {
                        background-color: transparent;
                        border: none;
                        border-radius: 9px;
                    }
                    QPushButton:hover {
                        background-color: rgba(255, 255, 255, 0.05);
                    }
                    """
                )

            row_btn.clicked.connect(lambda _, n=d_num: self._select_desktop(n))
            self.desktops_list_layout.addWidget(row_btn)

    def _select_desktop(self, desktop_num: int) -> None:
        self._selected_desktop = desktop_num
        if self._search_query:
            self.search_input.clear()
        self._render_sidebar_desktops()
        self._render_detail_pane()

    def _render_detail_pane(self) -> None:
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self._config:
            return

        if self._search_query:
            apps = [
                a for a in self._config.apps
                if self._search_query in a.name.lower()
                or self._search_query in a.command.lower()
                or self._search_query in a.match_rule.lower()
            ]
            self.detail_title.setText(f"Search Results")
            self.detail_subtitle.setText(f"{len(apps)} matching application(s) across all virtual desktops")
        else:
            d_name = f"Desktop {self._selected_desktop}"
            for d in self._desktops:
                if d.get("number") == self._selected_desktop and d.get("name"):
                    d_name = d["name"]
                    break
            apps = [a for a in self._config.apps if a.desktop == self._selected_desktop]
            self.detail_title.setText(d_name)
            noun = "application" if len(apps) == 1 else "applications"
            self.detail_subtitle.setText(f"{len(apps)} {noun} configured to launch here on login")

        if not apps:
            empty = QFrame()
            empty.setStyleSheet(
                "QFrame { background-color: rgba(255,255,255,0.02); border: 1px dashed rgba(255,255,255,0.10); border-radius: 12px; }"
            )
            el = QVBoxLayout(empty)
            el.setContentsMargins(20, 40, 20, 40)
            el.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl = QLabel("No applications assigned here yet.\nClick '+ Add Application' above to configure one.")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("color: #6B7280; font-size: 13px; border: none;")
            el.addWidget(lbl)
            self.cards_layout.addWidget(empty)
            return

        for app in apps:
            card = MasterDetailAppCard(app=app, desktops=self._desktops)
            card.edit_clicked.connect(self.edit_app_requested.emit)
            card.delete_clicked.connect(self.delete_app_requested.emit)
            card.run_clicked.connect(self.test_launch_app_requested.emit)
            card.toggled.connect(self.toggle_app_requested.emit)
            card.moved.connect(self.move_app_desktop_requested.emit)
            self.cards_layout.addWidget(card)

    def _render_kwin_preview(self) -> None:
        while self.pv_body_layout.count():
            item = self.pv_body_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self._cached_windows:
            hint = QLabel("Click 'Live Window Classes ↻' to inspect currently open KWin Wayland windows against your rules.")
            hint.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
            self.pv_body_layout.addWidget(hint)
            return

        rules = sorted(
            [a for a in (self._config.apps if self._config else []) if a.enabled and a.match_rule.strip()],
            key=lambda a: len(a.match_rule.strip()),
            reverse=True,
        )

        for w in self._cached_windows[:4]:
            res_class = w.get("resourceClass", "") or w.get("desktopFileName", "")
            ident = (res_class + " " + w.get("desktopFileName", "") + " " + w.get("caption", "")).lower()

            matched_desktop = "Unassigned"
            for r in rules:
                m = r.match_rule.strip().lower()
                if m in ("chrome", "google-chrome") and res_class.lower().startswith("chrome-") and len(res_class) > 15:
                    continue
                if m in ident:
                    matched_desktop = f"Desktop {r.desktop}"
                    break

            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(2, 2, 2, 2)
            left_txt = elide_text(res_class, 38)
            status_word = "matched to" if matched_desktop != "Unassigned" else "unmatched"
            lbl = QLabel(f"<code>{left_txt}</code>  <span style='color:#6B7280;'>— {status_word}</span>")
            lbl.setStyleSheet("color: #CBD5E1; font-size: 12px; border: none;")
            rl.addWidget(lbl, stretch=1)

            right_lbl = QLabel(matched_desktop)
            right_lbl.setStyleSheet(
                "color: #93C5FD; font-size: 12px; font-weight: 500; border: none;"
                if matched_desktop != "Unassigned"
                else "color: #6B7280; font-size: 12px; border: none;"
            )
            rl.addWidget(right_lbl)
            self.pv_body_layout.addWidget(row)
