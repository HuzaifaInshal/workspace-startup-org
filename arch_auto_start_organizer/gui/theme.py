#!/usr/bin/env python3
"""Multi-theme styling definitions for Workspace Startup Organizer."""

THEME_OPTIONS = [
    {
        "id": "spatial_grid",
        "name": "Spatial Mission Control",
        "tagline": "2×2 Monitor Preview Grid & Floating Dock",
        "description": "Visual spatial preview of each virtual desktop like macOS Mission Control with tiled app window cards and a floating status dock.",
        "accent": "#4F75FF",
        "bg_preview": "#101420",
    },
    {
        "id": "master_detail",
        "name": "Smoked Glass Master-Detail",
        "tagline": "Frosted Sidebar, Full-Width Rows & Live KWin Preview",
        "description": "Calm two-pane charcoal glass interface inspired by macOS Sequoia & Craft with live window matching diagnostics.",
        "accent": "#60A5FA",
        "bg_preview": "#14161D",
    },
    {
        "id": "swiss_industrial",
        "name": "Swiss Industrial / Tactile Pro",
        "tagline": "Matte Carbon Grid, Signal-Orange & Boot Ruler",
        "description": "Hardware-inspired Teenage Engineering / Braun aesthetic with 1px structural hairlines, crisp monospace readouts, and a boot timeline ruler.",
        "accent": "#FF5A1F",
        "bg_preview": "#171716",
    },
]

COMMON_DIALOG_QSS = """
QDialog {
    background-color: #161820;
    color: #F2F4F8;
}
QGroupBox {
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 10px;
    margin-top: 14px;
    padding: 14px 12px 12px 12px;
    font-weight: 600;
    color: #CBD5E1;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
QSpinBox, QDoubleSpinBox {
    background-color: #1C1F2B;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 7px;
    color: #F2F4F8;
    padding: 5px 10px;
}
QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #4F75FF;
}
QListWidget {
    background-color: #1A1D28;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 10px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    padding: 8px 10px;
    border-radius: 6px;
}
QListWidget::item:selected {
    background-color: rgba(79, 117, 255, 0.22);
    color: #FFFFFF;
}
"""

BASE_SCROLL_TOOLTIP_QSS = """
QWidget {
    font-family: "Inter", "Cantarell", "Noto Sans", system-ui, -apple-system, sans-serif;
    color: #F2F4F8;
}
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.14);
    border-radius: 3px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(255, 255, 255, 0.28);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    border: none;
    background: transparent;
    height: 6px;
}
QScrollBar::handle:horizontal {
    background: rgba(255, 255, 255, 0.14);
    border-radius: 3px;
    min-width: 24px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
QToolTip {
    background-color: #1D202C;
    color: #F3F4F8;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 11px;
}
QLineEdit {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 8px;
    color: #F3F4F8;
    padding: 7px 12px;
    font-size: 12px;
}
QLineEdit:focus {
    border: 1px solid rgba(96, 165, 250, 0.75);
    background-color: rgba(255, 255, 255, 0.07);
}
QComboBox {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 7px;
    color: #F3F4F8;
    padding: 5px 10px;
    font-size: 12px;
}
QComboBox:hover {
    border-color: rgba(255, 255, 255, 0.25);
}
QComboBox::drop-down {
    border: none;
    width: 18px;
}
QComboBox QAbstractItemView {
    background-color: #1C1F2B;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 8px;
    selection-background-color: #4F75FF;
    selection-color: #FFFFFF;
    padding: 4px;
    outline: none;
}
QPushButton {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 8px;
    color: #F2F4F8;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: rgba(255, 255, 255, 0.11);
    border-color: rgba(255, 255, 255, 0.22);
}
QPushButton:pressed {
    background-color: rgba(255, 255, 255, 0.04);
}
QTableWidget {
    background-color: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    gridline-color: rgba(255, 255, 255, 0.05);
    outline: none;
}
QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}
QTableWidget::item:selected {
    background-color: rgba(79, 117, 255, 0.22);
}
QHeaderView::section {
    background-color: rgba(255, 255, 255, 0.04);
    color: #9CA3AF;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    padding: 8px;
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
"""

SPATIAL_GRID_STYLESHEET = (
    """
QMainWindow {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #0C0F18, stop:0.5 #101422, stop:1 #0B0D15);
}
"""
    + BASE_SCROLL_TOOLTIP_QSS
    + COMMON_DIALOG_QSS
)

MASTER_DETAIL_STYLESHEET = (
    """
QMainWindow {
    background-color: #14161D;
}
"""
    + BASE_SCROLL_TOOLTIP_QSS
    + COMMON_DIALOG_QSS
)

SWISS_INDUSTRIAL_STYLESHEET = (
    """
QMainWindow {
    background-color: #171716;
}
QWidget {
    font-family: "Inter", "IBM Plex Sans", "Noto Sans", system-ui, sans-serif;
    color: #F2F0EC;
}
QDialog {
    background-color: #171716;
    color: #F2F0EC;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #131312;
    border: 1px solid #2E2E2B;
    border-radius: 3px;
    color: #F2F0EC;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #FF5A1F;
}
QPushButton {
    background-color: #20201E;
    border: 1px solid #353531;
    border-radius: 3px;
    color: #F2F0EC;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton:hover {
    border-color: #FF5A1F;
    color: #FFFFFF;
}
QComboBox QAbstractItemView {
    background-color: #1E1E1C;
    border: 1px solid #353531;
    border-radius: 3px;
    selection-background-color: #FF5A1F;
    selection-color: #141413;
}
"""
    + """
QScrollBar:vertical { border: none; background: transparent; width: 6px; }
QScrollBar::handle:vertical { background: #353531; border-radius: 2px; min-height: 24px; }
QScrollBar::handle:vertical:hover { background: #FF5A1F; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip {
    background-color: #1E1E1C;
    color: #F2F0EC;
    border: 1px solid #FF5A1F;
    border-radius: 2px;
    padding: 5px 8px;
    font-size: 11px;
}
"""
)


def get_stylesheet(ui_theme: str) -> str:
    """Returns the complete Qt stylesheet for the selected interface theme."""
    if ui_theme == "spatial_grid":
        return SPATIAL_GRID_STYLESHEET
    if ui_theme == "swiss_industrial":
        return SWISS_INDUSTRIAL_STYLESHEET
    return MASTER_DETAIL_STYLESHEET


# Backwards compatibility constant
PALETTE = {
    "accent_primary": "#4F75FF",
}
GLOBAL_STYLESHEET = MASTER_DETAIL_STYLESHEET
