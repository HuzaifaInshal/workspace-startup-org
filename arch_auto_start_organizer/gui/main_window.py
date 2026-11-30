#!/usr/bin/env python3
"""Multi-interface Main Window controller for CachyOS Workspace Startup Organizer."""

from typing import Any, Dict, List, Optional
from PyQt6.QtWidgets import QMainWindow, QMessageBox

from arch_auto_start_organizer.core.autostart import AutostartManager
from arch_auto_start_organizer.core.config import ConfigManager
from arch_auto_start_organizer.core.kwin import KWinManager
from arch_auto_start_organizer.core.launcher import AppLauncher
from arch_auto_start_organizer.gui.app_dialog import AppDialog
from arch_auto_start_organizer.gui.settings_dialog import SettingsDialog
from arch_auto_start_organizer.gui.test_runner_dialog import TestRunnerDialog
from arch_auto_start_organizer.gui.theme import get_stylesheet
from arch_auto_start_organizer.gui.views import (
    BaseInterfaceView,
    MasterDetailView,
    SpatialGridView,
    SwissIndustrialView,
)


class MainWindow(QMainWindow):
    """Unified window shell supporting 3 switchable high-craft interfaces."""

    def __init__(self, config_mgr: Optional[ConfigManager] = None):
        super().__init__()
        self.config_mgr = config_mgr or ConfigManager()
        self.kwin = KWinManager()
        self.autostart_mgr = AutostartManager()
        self.launcher = AppLauncher()

        self.desktops: List[Dict[str, Any]] = []
        self.active_view: Optional[BaseInterfaceView] = None
        self._current_theme: str = ""

        self.setWindowTitle("Workspace Startup Organizer")
        self.resize(1240, 780)
        self.setMinimumSize(960, 600)

        self._refresh_desktops_data()
        self._load_interface(self.config_mgr.config.settings.ui_theme)

    def _refresh_desktops_data(self) -> None:
        """Queries active virtual desktops from KDE KWin."""
        self.desktops = self.kwin.get_virtual_desktops()

    def _create_view_instance(self, ui_theme: str) -> BaseInterfaceView:
        if ui_theme == "spatial_grid":
            return SpatialGridView(self)
        if ui_theme == "swiss_industrial":
            return SwissIndustrialView(self)
        return MasterDetailView(self)

    def _load_interface(self, ui_theme: str) -> None:
        """Instantiates and mounts the chosen UI design theme cleanly."""
        if ui_theme not in ("spatial_grid", "master_detail", "swiss_industrial"):
            ui_theme = "master_detail"

        self._current_theme = ui_theme
        self.setStyleSheet(get_stylesheet(ui_theme))

        view = self._create_view_instance(ui_theme)
        view.add_app_requested.connect(self._open_add_app_dialog)
        view.edit_app_requested.connect(self._on_edit_app)
        view.delete_app_requested.connect(self._on_delete_app)
        view.toggle_app_requested.connect(self._on_toggle_app_enabled)
        view.move_app_desktop_requested.connect(self._on_change_app_desktop)
        view.test_launch_app_requested.connect(self._on_test_launch_app)
        view.create_desktop_requested.connect(self._on_create_virtual_desktop)
        view.autostart_toggled.connect(self._on_autostart_toggled)
        view.test_run_requested.connect(self._open_test_runner)
        view.settings_requested.connect(self._open_settings)
        view.refresh_requested.connect(self._on_refresh_all)

        old_view = self.active_view
        self.active_view = view
        self.setCentralWidget(view)
        if old_view is not None:
            old_view.deleteLater()

        self._refresh_active_view()

    def _refresh_active_view(self) -> None:
        if not self.active_view:
            return
        kwin_ready = self.kwin.is_kwin_running()
        autostart_active = (
            self.config_mgr.config.settings.autostart_enabled
            and self.autostart_mgr.is_installed()
        )
        self.active_view.refresh(
            config=self.config_mgr.config,
            desktops=self.desktops,
            kwin_ready=kwin_ready,
            autostart_active=autostart_active,
        )

    # -----------------------------------------------------------------
    # Controller Handlers
    # -----------------------------------------------------------------
    def _open_add_app_dialog(self, target_desktop: int = 1) -> None:
        dlg = AppDialog(
            desktops=self.desktops,
            default_desktop=target_desktop,
            parent=self,
        )
        if dlg.exec() == AppDialog.DialogCode.Accepted:
            new_app = dlg.get_app_item()
            if new_app:
                self.config_mgr.add_app(new_app)
                self._refresh_active_view()

    def _on_edit_app(self, app_id: str) -> None:
        app = next((a for a in self.config_mgr.config.apps if a.id == app_id), None)
        if not app:
            return
        dlg = AppDialog(
            app_item=app,
            desktops=self.desktops,
            parent=self,
        )
        if dlg.exec() == AppDialog.DialogCode.Accepted:
            updated_app = dlg.get_app_item()
            if updated_app:
                self.config_mgr.update_app(app_id, updated_app)
                self._refresh_active_view()

    def _on_delete_app(self, app_id: str) -> None:
        app = next((a for a in self.config_mgr.config.apps if a.id == app_id), None)
        if not app:
            return

        confirm = QMessageBox.question(
            self,
            "Confirm Removal",
            f"Are you sure you want to remove '{app.name}' from your startup apps?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.config_mgr.remove_app(app_id)
            self._refresh_active_view()

    def _on_toggle_app_enabled(self, app_id: str, enabled: bool) -> None:
        app = next((a for a in self.config_mgr.config.apps if a.id == app_id), None)
        if app:
            app.enabled = enabled
            self.config_mgr.save()
            self._refresh_active_view()

    def _on_change_app_desktop(self, app_id: str, new_desktop: int) -> None:
        app = next((a for a in self.config_mgr.config.apps if a.id == app_id), None)
        if app and app.desktop != new_desktop:
            app.desktop = new_desktop
            self.config_mgr.save()
            self._refresh_active_view()

    def _on_test_launch_app(self, app_id: str) -> None:
        app = next((a for a in self.config_mgr.config.apps if a.id == app_id), None)
        if app:
            self.launcher.launch(app)

    def _on_create_virtual_desktop(self) -> None:
        count = self.kwin.get_desktop_count()
        self.kwin.ensure_minimum_desktops(count + 1)
        self._refresh_desktops_data()
        self._refresh_active_view()

    def _on_autostart_toggled(self, checked: bool) -> None:
        self.config_mgr.config.settings.autostart_enabled = checked
        self.config_mgr.save()
        self.autostart_mgr.sync(checked)
        self._refresh_active_view()

    def _open_test_runner(self) -> None:
        dlg = TestRunnerDialog(config_mgr=self.config_mgr, parent=self)
        dlg.exec()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(
            settings=self.config_mgr.config.settings,
            desktops=self.desktops,
            parent=self,
        )
        if dlg.exec() == SettingsDialog.DialogCode.Accepted:
            self.config_mgr.config.settings = dlg.get_settings()
            self.config_mgr.save()
            self.autostart_mgr.sync(self.config_mgr.config.settings.autostart_enabled)

            new_theme = self.config_mgr.config.settings.ui_theme
            if new_theme != self._current_theme:
                self._load_interface(new_theme)
            else:
                self._refresh_active_view()

    def _on_refresh_all(self) -> None:
        self._refresh_desktops_data()
        self.config_mgr.config = self.config_mgr.load()
        if self.config_mgr.config.settings.ui_theme != self._current_theme:
            self._load_interface(self.config_mgr.config.settings.ui_theme)
        else:
            self._refresh_active_view()
