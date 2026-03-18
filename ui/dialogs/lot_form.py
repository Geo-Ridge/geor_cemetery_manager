"""
Lot Form Dialog

Dialog for creating and editing lot records.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QComboBox, QPushButton,
    QFormLayout, QMessageBox
)
from qgis.PyQt.QtCore import pyqtSignal


class LotFormDialog(QDialog):
    """Dialog for creating/editing lots."""
    
    save_successful = pyqtSignal(dict)
    
    def __init__(self, iface, layer=None, blocks_layer=None, owners_layer=None, feature=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.layer = layer
        self.blocks_layer = blocks_layer
        self.owners_layer = owners_layer
        self.feature = feature
        self.is_edit = feature is not None
        
        self.init_ui()
        
        if self.is_edit:
            self.populate_fields()
            
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Edit Lot" if self.is_edit else "Add Lot")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.cb_block = QComboBox()
        form_layout.addRow("Block:", self.cb_block)
        
        self.edit_lot_number = QLineEdit()
        form_layout.addRow("Lot Number:", self.edit_lot_number)
        
        self.cb_owner = QComboBox()
        self.cb_owner.addItem("(None)", None)
        form_layout.addRow("Owner:", self.cb_owner)
        
        self.edit_notes = QTextEdit()
        self.edit_notes.setMaximumHeight(60)
        form_layout.addRow("Notes:", self.edit_notes)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("Save")
        self.btn_save.clicked.connect(self.save)
        btn_layout.addWidget(self.btn_save)
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)
        
        if self.is_edit:
            self.btn_delete = QPushButton("Delete")
            self.btn_delete.clicked.connect(self.delete)
            btn_layout.addWidget(self.btn_delete)
        
        layout.addLayout(btn_layout)
        
    def populate_blocks(self, section_id=None):
        """Populate block dropdown."""
        if not self.blocks_layer:
            return
            
        self.cb_block.clear()
        
        for feature in self.blocks_layer.getFeatures():
            if section_id is None or feature['SectionID'] == section_id:
                self.cb_block.addItem(feature['Name'], feature.id())
                
    def populate_owners(self):
        """Populate owner dropdown."""
        if not self.owners_layer:
            return
            
        for feature in self.owners_layer.getFeatures():
            name = f"{feature.get('FirstName', '')} {feature.get('LastName', '')}".strip()
            self.cb_owner.addItem(name, feature.id())
                
    def populate_fields(self):
        """Populate fields with existing data."""
        if not self.feature:
            return
            
        self.edit_lot_number.setText(self.feature['LotNumber'] if 'LotNumber' in self.feature else '')
        self.edit_notes.setText(self.feature['Notes'] if 'Notes' in self.feature else '')
        
        block_id = self.feature.get('BlockID')
        if block_id:
            idx = self.cb_block.findData(block_id)
            if idx >= 0:
                self.cb_block.setCurrentIndex(idx)
                
        owner_id = self.feature.get('OwnerID')
        if owner_id:
            idx = self.cb_owner.findData(owner_id)
            if idx >= 0:
                self.cb_owner.setCurrentIndex(idx)
                
    def validate(self) -> bool:
        """Validate form data."""
        if not self.edit_lot_number.text().strip():
            QMessageBox.warning(self, "Validation Error", "Lot Number is required")
            self.edit_lot_number.setFocus()
            return False
            
        if self.cb_block.currentIndex() < 0:
            QMessageBox.warning(self, "Validation Error", "Please select a block")
            return False
            
        return True
        
    def save(self):
        """Save the lot record."""
        if not self.validate():
            return
            
        block_id = self.cb_block.currentData()
        owner_id = self.cb_owner.currentData()
            
        data = {
            'LotNumber': self.edit_lot_number.text().strip(),
            'BlockID': block_id,
            'OwnerID': owner_id if owner_id else None,
            'Notes': self.edit_notes.toPlainText().strip()
        }
        
        try:
            if self.is_edit:
                self.layer.startEditing()
                for field, value in data.items():
                    self.feature[field] = value
                self.layer.commitChanges()
            else:
                if self.layer:
                    self.layer.startEditing()
                    self.layer.addFeature(data)
                    self.layer.commitChanges()
                    
            self.save_successful.emit(data)
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save: {str(e)}")
            
    def delete(self):
        """Delete the lot record."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this lot?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.layer.startEditing()
                self.layer.deleteFeature(self.feature.id())
                self.layer.commitChanges()
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete: {str(e)}")
