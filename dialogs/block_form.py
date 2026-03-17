"""
Block Form Dialog

Dialog for creating and editing block records.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QComboBox, QPushButton,
    QFormLayout, QMessageBox
)
from qgis.PyQt.QtCore import pyqtSignal


class BlockFormDialog(QDialog):
    """Dialog for creating/editing blocks."""
    
    save_successful = pyqtSignal(dict)
    
    def __init__(self, iface, layer=None, sections_layer=None, feature=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.layer = layer
        self.sections_layer = sections_layer
        self.feature = feature
        self.is_edit = feature is not None
        
        self.init_ui()
        
        if self.is_edit:
            self.populate_fields()
            
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Edit Block" if self.is_edit else "Add Block")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.cb_section = QComboBox()
        form_layout.addRow("Section:", self.cb_section)
        
        self.edit_name = QLineEdit()
        form_layout.addRow("Name:", self.edit_name)
        
        self.edit_description = QTextEdit()
        self.edit_description.setMaximumHeight(60)
        form_layout.addRow("Description:", self.edit_description)
        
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
        
    def populate_sections(self, cemetery_id=None):
        """Populate section dropdown."""
        if not self.sections_layer:
            return
            
        self.cb_section.clear()
        
        for feature in self.sections_layer.getFeatures():
            if cemetery_id is None or feature['CemeteryID'] == cemetery_id:
                self.cb_section.addItem(feature['Name'], feature.id())
                
    def populate_fields(self):
        """Populate fields with existing data."""
        if not self.feature:
            return
            
        self.edit_name.setText(self.feature['Name'] if 'Name' in self.feature else '')
        self.edit_description.setText(self.feature['Description'] if 'Description' in self.feature else '')
        
        section_id = self.feature.get('SectionID')
        if section_id:
            idx = self.cb_section.findData(section_id)
            if idx >= 0:
                self.cb_section.setCurrentIndex(idx)
                
    def validate(self) -> bool:
        """Validate form data."""
        if not self.edit_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "Name is required")
            self.edit_name.setFocus()
            return False
            
        if self.cb_section.currentIndex() < 0:
            QMessageBox.warning(self, "Validation Error", "Please select a section")
            return False
            
        return True
        
    def save(self):
        """Save the block record."""
        if not self.validate():
            return
            
        section_id = self.cb_section.currentData()
            
        data = {
            'Name': self.edit_name.text().strip(),
            'Description': self.edit_description.toPlainText().strip(),
            'SectionID': section_id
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
        """Delete the block record."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this block?",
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
