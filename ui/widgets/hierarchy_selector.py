"""
Hierarchy Selector Widget.

Cascading dropdown selector for Cemetery → Section → Block → Lot.

Responsibility: Display hierarchical entity selection.
Single Responsibility: Only handles selection UI, not data loading logic.
"""

from typing import Optional, Callable

from qgis.PyQt.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QComboBox
)
from qgis.PyQt.QtCore import pyqtSignal


class HierarchySelector(QWidget):
    """
    Hierarchical dropdown selector for cemetery entities.
    
    Provides cascading selection:
    Cemetery → Section → Block → Lot
    
    Emits signals when selections change to allow parent to react.
    """
    
    cemetery_changed = pyqtSignal(int)
    section_changed = pyqtSignal(int)
    block_changed = pyqtSignal(int)
    lot_changed = pyqtSignal(int)
    
    def __init__(self, parent=None):
        """Initialize the hierarchy selector."""
        super().__init__(parent)
        self._layer_service = None
        self._init_ui()
    
    def set_layer_service(self, service) -> None:
        """Set the layer service for data access."""
        self._layer_service = service
    
    def _init_ui(self) -> None:
        """Initialize the UI components."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        
        self.cb_cemetery = QComboBox()
        self.cb_cemetery.currentIndexChanged.connect(self._on_cemetery_changed)
        layout.addWidget(QLabel("Cemetery:"))
        layout.addWidget(self.cb_cemetery)
        
        self.cb_section = QComboBox()
        self.cb_section.currentIndexChanged.connect(self._on_section_changed)
        layout.addWidget(QLabel("Section:"))
        layout.addWidget(self.cb_section)
        
        self.cb_block = QComboBox()
        self.cb_block.currentIndexChanged.connect(self._on_block_changed)
        layout.addWidget(QLabel("Block:"))
        layout.addWidget(self.cb_block)
        
        self.cb_lot = QComboBox()
        self.cb_lot.currentIndexChanged.connect(self._on_lot_changed)
        layout.addWidget(QLabel("Lot:"))
        layout.addWidget(self.cb_lot)
        
        layout.addStretch()
    
    def populate(self) -> None:
        """Populate the hierarchy from loaded layers."""
        if not self._layer_service:
            return
        
        cemetery_layer = self._layer_service.get_layer('Cemeteries')
        if not cemetery_layer:
            return
        
        self.cb_cemetery.clear()
        for feature in cemetery_layer.getFeatures():
            self.cb_cemetery.addItem(feature['Name'], feature.id())
    
    def _on_cemetery_changed(self, index: int) -> None:
        """Handle cemetery selection change."""
        self.cb_section.clear()
        self.cb_block.clear()
        self.cb_lot.clear()
        
        if index < 0:
            return
        
        cemetery_id = self.cb_cemetery.currentData()
        section_layer = self._layer_service.get_layer('Sections')
        
        if section_layer:
            for feature in section_layer.getFeatures():
                if feature['CemeteryID'] == cemetery_id:
                    self.cb_section.addItem(feature['Name'], feature.id())
        
        self.cemetery_changed.emit(cemetery_id)
    
    def _on_section_changed(self, index: int) -> None:
        """Handle section selection change."""
        self.cb_block.clear()
        self.cb_lot.clear()
        
        if index < 0:
            return
        
        section_id = self.cb_section.currentData()
        block_layer = self._layer_service.get_layer('Blocks')
        
        if block_layer:
            for feature in block_layer.getFeatures():
                if feature['SectionID'] == section_id:
                    self.cb_block.addItem(feature['Name'], feature.id())
        
        self.section_changed.emit(section_id)
    
    def _on_block_changed(self, index: int) -> None:
        """Handle block selection change."""
        self.cb_lot.clear()
        
        if index < 0:
            return
        
        block_id = self.cb_block.currentData()
        lot_layer = self._layer_service.get_layer('Lots')
        
        if lot_layer:
            for feature in lot_layer.getFeatures():
                if feature['BlockID'] == block_id:
                    self.cb_lot.addItem(feature['LotNumber'], feature.id())
        
        self.block_changed.emit(block_id)
    
    def _on_lot_changed(self, index: int) -> None:
        """Handle lot selection change."""
        if index >= 0:
            lot_id = self.cb_lot.currentData()
            self.lot_changed.emit(lot_id)
    
    def get_selected_cemetery(self) -> Optional[int]:
        """Get selected cemetery ID."""
        return self.cb_cemetery.currentData() if self.cb_cemetery.currentIndex() >= 0 else None
    
    def get_selected_section(self) -> Optional[int]:
        """Get selected section ID."""
        return self.cb_section.currentData() if self.cb_section.currentIndex() >= 0 else None
    
    def get_selected_block(self) -> Optional[int]:
        """Get selected block ID."""
        return self.cb_block.currentData() if self.cb_block.currentIndex() >= 0 else None
    
    def get_selected_lot(self) -> Optional[int]:
        """Get selected lot ID."""
        return self.cb_lot.currentData() if self.cb_lot.currentIndex() >= 0 else None
    
    def clear(self) -> None:
        """Clear all selections."""
        self.cb_cemetery.clear()
        self.cb_section.clear()
        self.cb_block.clear()
        self.cb_lot.clear()