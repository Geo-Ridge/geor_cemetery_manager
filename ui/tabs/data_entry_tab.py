"""
Data Entry Tab.

Provides buttons for creating cemetery entities.

Responsibility: Display data entry controls and handle button clicks.
Single Responsibility: Only handles entity creation UI, not the forms themselves.
"""

from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton
)


class DataEntryTab(QWidget):
    """
    Tab widget for data entry operations.
    
    Displays buttons for adding various cemetery entities.
    """
    
    ENTITY_TYPES = [
        "Cemetery", "Section", "Block", "Lot", "Gravesite"
    ]
    
    def __init__(self, parent=None):
        """Initialize the data entry tab."""
        super().__init__(parent)
        self._layer_service = None
        self._init_ui()
    
    def set_layer_service(self, service) -> None:
        """Set the layer service for accessing data."""
        self._layer_service = service
    
    def _init_ui(self) -> None:
        """Initialize the UI components."""
        layout = QVBoxLayout(self)
        
        layout.addLayout(self._create_entity_buttons())
        layout.addLayout(self._create_action_buttons())
        layout.addStretch()
    
    def _create_entity_buttons(self) -> QHBoxLayout:
        """Create buttons for adding entities."""
        layout = QHBoxLayout()
        
        for label in self.ENTITY_TYPES:
            btn = QPushButton(f"Add {label}")
            btn.clicked.connect(lambda checked, l=label: self._add_entity(l))
            layout.addWidget(btn)
        
        return layout
    
    def _create_action_buttons(self) -> QHBoxLayout:
        """Create buttons for special actions."""
        layout = QHBoxLayout()
        
        btn_digitize = QPushButton("Digitize Gravesite")
        btn_digitize.clicked.connect(self._digitize_gravesite)
        layout.addWidget(btn_digitize)
        
        btn_owner = QPushButton("Add Owner")
        btn_owner.clicked.connect(self._add_owner)
        layout.addWidget(btn_owner)
        
        btn_burial = QPushButton("Add Burial")
        btn_burial.clicked.connect(self._add_burial)
        layout.addWidget(btn_burial)
        
        return layout
    
    def _add_entity(self, entity_type: str) -> None:
        """Handle add entity button click."""
        from qgis.PyQt.QtWidgets import QMessageBox
        QMessageBox.information(
            self, f"Add {entity_type}", f"{entity_type} form coming soon"
        )
    
    def _digitize_gravesite(self) -> None:
        """Handle digitize gravesite button click."""
        from qgis.PyQt.QtWidgets import QMessageBox
        QMessageBox.information(self, "Digitize", "Digitize tool coming soon")
    
    def _add_owner(self) -> None:
        """Handle add owner button click."""
        from qgis.PyQt.QtWidgets import QMessageBox
        QMessageBox.information(self, "Add Owner", "Owner form coming soon")
    
    def _add_burial(self) -> None:
        """Handle add burial button click."""
        from qgis.PyQt.QtWidgets import QMessageBox
        QMessageBox.information(self, "Add Burial", "Burial form coming soon")