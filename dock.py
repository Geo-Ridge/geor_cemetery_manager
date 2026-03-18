"""
Cemetery Manager Dock Widget.

Main dock widget that orchestrates services and UI components.

Responsibility: Coordinate services and UI, handle top-level events.
Single Responsibility: Only orchestrates, doesn't implement UI or business logic.

Architecture:
┌─────────────────────────────────────────────────────────────┐
│                    CemeteryDockWidgetImpl                   │
├─────────────────────────────────────────────────────────────┤
│  Services:                                                  │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│  │ LayerService│ │SearchService │ │ReportService │        │
│  └──────────────┘ └──────────────┘ └──────────────┘        │
│  ┌──────────────┐ ┌──────────────┐                          │
│  │ImportService │ │    ...      │                          │
│  └──────────────┘ └──────────────┘                          │
├─────────────────────────────────────────────────────────────┤
│  UI Components:                                             │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Tabs: DataEntry | Search | Reports | Import       │    │
│  └────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────┐    │
│  │           HierarchySelector                        │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
"""

import os
import sys
from typing import Optional, Any

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QToolBar, QLabel,
    QPushButton, QMenu, QFileDialog, QMessageBox, QDockWidget,
    QAction
)
from qgis.PyQt.QtGui import QIcon, QPixmap

plugin_dir = os.path.dirname(__file__)
if plugin_dir not in sys.path:
    sys.path.insert(0, plugin_dir)

from services.layer_service import LayerService
from services.search_service import SearchService
from services.import_service import ImportService
from services.report_service import ReportService

from ui.tabs import SearchTab, ReportsTab, ImportTab
from ui.widgets.hierarchy_selector import HierarchySelector
from ui.dialogs.cemetery_form import CemeteryFormDialog
from ui.dialogs.section_form import SectionFormDialog
from ui.dialogs.block_form import BlockFormDialog
from ui.dialogs.lot_form import LotFormDialog
from ui.dialogs.gravesite_form import GravesiteFormDialog
from ui.dialogs.owner_form import OwnerFormDialog
from ui.dialogs.burial_form import BurialFormDialog
from utils.digitize_tool import make_digitize_tool


class CemeteryDockWidgetImpl(QWidget):
    """
    Main dock widget - orchestrates services and UI components.
    
    Responsibilities:
    - Initialize services
    - Create and manage UI components
    - Handle top-level events (database selection, loading)
    - Coordinate between services and UI
    
    Single Reason to Change: Overall application orchestration changes.
    """
    
    def __init__(self, iface: Optional[Any] = None) -> None:
        """
        Initialize the dock widget.
        
        Args:
            iface: QGIS interface (optional for compatibility)
        """
        super().__init__()
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        
        self._init_services()
        self._init_ui()
        self._load_settings()
    
    def _init_services(self) -> None:
        """Initialize all services."""
        self.layer_service = LayerService()
        self.search_service = SearchService()
        self.import_service = ImportService()
        self.report_service = ReportService()
    
    def _init_ui(self) -> None:
        """Initialize UI components."""
        layout = QVBoxLayout(self)
        layout.addWidget(self._create_toolbar())
        layout.addWidget(self._create_tabs())
        layout.addWidget(self._create_hierarchy_selector())
        self.setLayout(layout)
    
    def _create_toolbar(self) -> QToolBar:
        """
        Create top toolbar with menu button, entity actions, and status label.
        
        Returns:
            QToolBar widget
        """
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonIconOnly)
        
        btn_menu = QPushButton("☰")
        btn_menu.setMaximumWidth(30)
        btn_menu.setFlat(True)
        
        menu = QMenu()
        menu.addAction("Set Database", self._show_settings)
        btn_menu.setMenu(menu)
        
        toolbar.addWidget(btn_menu)
        
        self._add_toolbar_actions(toolbar)
        
        toolbar.addSeparator()
        
        self.lbl_status = QLabel("No database loaded")
        toolbar.addWidget(self.lbl_status)
        
        return toolbar
    
    def _add_toolbar_actions(self, toolbar: QToolBar) -> None:
        """Add action buttons for entity creation to the toolbar."""
        
        from qgis.PyQt.QtGui import QColor
        
        def create_icon(color_hex, text):
            pix = QPixmap(24, 24)
            pix.fill(QColor(color_hex))
            return pix
        
        def make_action(icon_pixmap, tip):
            action = QAction(QIcon(icon_pixmap), "", self)
            action.setToolTip(tip)
            return action
        
        action_cemetery = make_action(create_icon("#4CAF50", "+"), "Add Cemetery")
        action_cemetery.triggered.connect(self._add_cemetery)
        toolbar.addAction(action_cemetery)
        
        action_section = make_action(create_icon("#2196F3", "="), "Add Section")
        action_section.triggered.connect(self._add_section)
        toolbar.addAction(action_section)
        
        action_block = make_action(create_icon("#FF9800", "#"), "Add Block")
        action_block.triggered.connect(self._add_block)
        toolbar.addAction(action_block)
        
        action_lot = make_action(create_icon("#9C27B0", "L"), "Add Lot")
        action_lot.triggered.connect(self._add_lot)
        toolbar.addAction(action_lot)
        
        action_gravesite = make_action(create_icon("#F44336", "G"), "Add Gravesite")
        action_gravesite.triggered.connect(self._add_gravesite)
        toolbar.addAction(action_gravesite)
        
        toolbar.addSeparator()
        
        action_owner = make_action(create_icon("#00BCD4", "O"), "Add Owner")
        action_owner.triggered.connect(self._add_owner)
        toolbar.addAction(action_owner)
        
        action_burial = make_action(create_icon("#795548", "B"), "Add Burial")
        action_burial.triggered.connect(self._add_burial)
        toolbar.addAction(action_burial)
        
        toolbar.addSeparator()
        
        action_digitize = make_action(create_icon("#607D8B", "::"), "Digitize Gravesite")
        action_digitize.triggered.connect(self._digitize_gravesite)
        toolbar.addAction(action_digitize)
    
    def _add_cemetery(self) -> None:
        """Open cemetery form dialog."""
        layer = self.layer_service.get_layer('Cemeteries')
        dialog = CemeteryFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _add_section(self) -> None:
        """Open section form dialog."""
        layer = self.layer_service.get_layer('Sections')
        dialog = SectionFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _add_block(self) -> None:
        """Open block form dialog."""
        layer = self.layer_service.get_layer('Blocks')
        dialog = BlockFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _add_lot(self) -> None:
        """Open lot form dialog."""
        layer = self.layer_service.get_layer('Lots')
        dialog = LotFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _add_gravesite(self) -> None:
        """Open gravesite form dialog."""
        layer = self.layer_service.get_layer('Gravesites')
        dialog = GravesiteFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _add_owner(self) -> None:
        """Open owner form dialog."""
        layer = self.layer_service.get_layer('Owners')
        dialog = OwnerFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _add_burial(self) -> None:
        """Open burial form dialog."""
        layer = self.layer_service.get_layer('Burials')
        dialog = BurialFormDialog(self.iface, layer=layer)
        dialog.exec_()
    
    def _digitize_gravesite(self) -> None:
        """Activate gravesite digitize tool on map canvas."""
        if not self.iface:
            QMessageBox.warning(self, "No Interface", "QGIS interface not available")
            return
        
        gravesites_layer = self.layer_service.get_layer('Gravesites')
        if not gravesites_layer:
            QMessageBox.warning(
                self, "No Layer",
                "No Gravesites layer loaded. Please load a database first."
            )
            return
        
        try:
            canvas = self.iface.mapCanvas()
            tool = make_digitize_tool(canvas, self)
            tool.set_layer(gravesites_layer)
            
            lot_id = self.hierarchy_selector.get_selected_lot()
            if lot_id:
                tool.set_current_lot(lot_id)
            
            canvas.setMapTool(tool)
        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"Failed to activate digitize tool: {str(e)}"
            )
    
    def _create_tabs(self) -> QWidget:
        """
        Create tab widget with all functional tabs.
        
        Returns:
            QTabWidget containing all tabs
        """
        from qgis.PyQt.QtWidgets import QTabWidget
        
        self.tabs = QTabWidget()
        
        self.search_tab = SearchTab()
        self.search_tab.set_services(self.layer_service, self.search_service)
        self.tabs.addTab(self.search_tab, "Search")
        
        self.reports_tab = ReportsTab()
        self.reports_tab.set_services(self.layer_service, self.report_service)
        self.tabs.addTab(self.reports_tab, "Reports")
        
        self.import_tab = ImportTab()
        self.import_tab.set_services(
            self.layer_service, self.import_service, self.report_service
        )
        self.tabs.addTab(self.import_tab, "Import")
        
        return self.tabs
    
    def _create_hierarchy_selector(self) -> HierarchySelector:
        """
        Create hierarchical entity selector.
        
        Returns:
            HierarchySelector widget
        """
        self.hierarchy_selector = HierarchySelector()
        self.hierarchy_selector.set_layer_service(self.layer_service)
        return self.hierarchy_selector
    
    def _load_settings(self) -> None:
        """Load saved database path and initialize layers."""
        settings_path = self.layer_service.get_settings_path(self.plugin_dir)
        path = self.layer_service.load_settings(settings_path)
        
        if path:
            self.layer_service.set_database_path(path)
            self._on_database_loaded()
    
    def _show_settings(self) -> None:
        """Show dialog to select database file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select GeoPackage Database", "", "GeoPackage (*.gpkg)"
        )
        
        if not file_path:
            return
        
        settings_path = self.layer_service.get_settings_path(self.plugin_dir)
        self.layer_service.save_settings(settings_path, file_path)
        self.layer_service.set_database_path(file_path)
        
        self._on_database_loaded()
        QMessageBox.information(
            self, "Database Set", f"Database set to:\n{file_path}"
        )
    
    def _on_database_loaded(self) -> None:
        """Handle database loaded event - refresh UI with loaded layers."""
        loaded = self.layer_service.load_layers()
        
        if loaded:
            self.lbl_status.setText(f"Loaded: {', '.join(loaded)}")
            self.hierarchy_selector.populate()
        else:
            self.lbl_status.setText("No layers found in database")


class CemeteryDockWidget(QDockWidget):
    """
    QDockWidget wrapper for CemeteryDockWidgetImpl.
    
    Provides the dock widget that can be added to QGIS interface.
    """
    
    def __init__(self, title: str = "GeoR Cemetery Manager", parent: Optional[Any] = None) -> None:
        """Initialize the dock widget."""
        super().__init__(title, parent)
        self.setObjectName("CemeteryManagerDock")
        self.setFeatures(QDockWidget.DockWidgetClosable | QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetVerticalTitleBar)
        
        self._content = CemeteryDockWidgetImpl()
        self.setWidget(self._content)
    
    def show(self) -> None:
        """Show the dock widget."""
        super().show()
        self.raise_()