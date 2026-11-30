"""Switchable interface views for Workspace Startup Organizer."""

from arch_auto_start_organizer.gui.views.base_view import BaseInterfaceView
from arch_auto_start_organizer.gui.views.master_detail_view import MasterDetailView
from arch_auto_start_organizer.gui.views.spatial_grid_view import SpatialGridView
from arch_auto_start_organizer.gui.views.swiss_industrial_view import SwissIndustrialView

__all__ = [
    "BaseInterfaceView",
    "SpatialGridView",
    "MasterDetailView",
    "SwissIndustrialView",
]
