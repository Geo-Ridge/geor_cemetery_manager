"""
Cemetery Form Dialog.

Dialog for creating and editing cemetery records.

Responsibility: UI for cemetery entity CRUD operations.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QDoubleSpinBox, QPushButton,
    QFormLayout, QMessageBox
)
from qgis.PyQt.QtCore import pyqtSignal


class CemeteryFormDialog(QDialog):
    """Dialog for creating/editing cemeteries."""
    
    save_successful = pyqtSignal(dict)
    
    def __init__(self, iface, layer=None, feature=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.layer = layer
        self.feature = feature
        self.is_edit = feature is not None
        
        self.init_ui()
        
        if self.is_edit:
            self.populate_fields()
            
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Edit Cemetery" if self.is_edit else "Add Cemetery")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.edit_name = QLineEdit()
        form_layout.addRow("Name:", self.edit_name)
        
        self.edit_description = QTextEdit()
        self.edit_description.setMaximumHeight(60)
        form_layout.addRow("Description:", self.edit_description)
        
        self.edit_address = QLineEdit()
        form_layout.addRow("Address:", self.edit_address)
        
        self.spin_acres = QDoubleSpinBox()
        self.spin_acres.setRange(0, 999999)
        self.spin_acres.setSuffix(" acres")
        form_layout.addRow("Total Acres:", self.spin_acres)
        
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
        
    def populate_fields(self):
        """Populate fields with existing data."""
        if not self.feature:
            return
            
        self.edit_name.setText(self.feature['Name'] if 'Name' in self.feature else '')
        self.edit_description.setText(self.feature['Description'] if 'Description' in self.feature else '')
        self.edit_address.setText(self.feature['Address'] if 'Address' in self.feature else '')
        self.spin_acres.setValue(self.feature['TotalAcres'] if 'TotalAcres' in self.feature else 0)
        
    def validate(self) -> bool:
        """Validate form data."""
        if not self.edit_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "Name is required")
            self.edit_name.setFocus()
            return False
        return True
        
    def save(self):
        """Save the cemetery record."""
        if not self.validate():
            return
            
        data = {
            'Name': self.edit_name.text().strip(),
            'Description': self.edit_description.toPlainText().strip(),
            'Address': self.edit_address.text().strip(),
            'TotalAcres': self.spin_acres.value()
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
        """Delete the cemetery record."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this cemetery?",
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
