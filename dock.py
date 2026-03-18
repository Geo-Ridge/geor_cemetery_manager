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
    QPushButton, QMenu, QFileDialog, QMessageBox, QDockWidget
)

plugin_dir = os.path.dirname(__file__)
if plugin_dir not in sys.path:
    sys.path.insert(0, plugin_dir)

from services.layer_service import LayerService
from services.search_service import SearchService
from services.import_service import ImportService
from services.report_service import ReportService

from ui.tabs import DataEntryTab, SearchTab, ReportsTab, ImportTab
from ui.widgets.hierarchy_selector import HierarchySelector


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
        Create top toolbar with menu button and status label.
        
        Returns:
            QToolBar widget
        """
        toolbar = QToolBar()
        
        btn_menu = QPushButton("☰")
        btn_menu.setMaximumWidth(30)
        btn_menu.setFlat(True)
        
        menu = QMenu()
        menu.addAction("Set Database", self._show_settings)
        btn_menu.setMenu(menu)
        
        toolbar.addWidget(btn_menu)
        self.lbl_status = QLabel("No database loaded")
        toolbar.addWidget(self.lbl_status)
        
        return toolbar
    
    def _create_tabs(self) -> QWidget:
        """
        Create tab widget with all functional tabs.
        
        Returns:
            QTabWidget containing all tabs
        """
        from qgis.PyQt.QtWidgets import QTabWidget
        
        self.tabs = QTabWidget()
        
        self.data_entry_tab = DataEntryTab()
        self.data_entry_tab.set_layer_service(self.layer_service)
        self.tabs.addTab(self.data_entry_tab, "Data Entry")
        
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
        
        self._content = CemeteryDockWidgetImpl()
        self.setWidget(self._content)
    
    def show(self) -> None:
        """Show the dock widget."""
        super().show()
        self.raise_()