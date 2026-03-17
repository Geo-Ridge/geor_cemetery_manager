"""
Owner Form Dialog

Dialog for creating and editing owner records.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QDateEdit, QPushButton,
    QFormLayout, QMessageBox
)
from qgis.PyQt.QtCore import pyqtSignal, QDate
from qgis.PyQt.QtWidgets import QTextEdit


class OwnerFormDialog(QDialog):
    """Dialog for creating/editing owners."""
    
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
        self.setWindowTitle("Edit Owner" if self.is_edit else "Add Owner")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.edit_first_name = QLineEdit()
        form_layout.addRow("First Name:", self.edit_first_name)
        
        self.edit_last_name = QLineEdit()
        form_layout.addRow("Last Name:", self.edit_last_name)
        
        self.edit_address = QLineEdit()
        form_layout.addRow("Address:", self.edit_address)
        
        self.edit_phone = QLineEdit()
        form_layout.addRow("Phone:", self.edit_phone)
        
        self.edit_email = QLineEdit()
        form_layout.addRow("Email:", self.edit_email)
        
        self.edit_purchase_date = QDateEdit()
        self.edit_purchase_date.setCalendarPopup(True)
        self.edit_purchase_date.setDate(QDate.currentDate())
        form_layout.addRow("Purchase Date:", self.edit_purchase_date)
        
        self.edit_deed_number = QLineEdit()
        form_layout.addRow("Deed Number:", self.edit_deed_number)
        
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
        
    def populate_fields(self):
        """Populate fields with existing data."""
        if not self.feature:
            return
            
        self.edit_first_name.setText(self.feature['FirstName'] if 'FirstName' in self.feature else '')
        self.edit_last_name.setText(self.feature['LastName'] if 'LastName' in self.feature else '')
        self.edit_address.setText(self.feature['Address'] if 'Address' in self.feature else '')
        self.edit_phone.setText(self.feature['Phone'] if 'Phone' in self.feature else '')
        self.edit_email.setText(self.feature['Email'] if 'Email' in self.feature else '')
        self.edit_deed_number.setText(self.feature['DeedNumber'] if 'DeedNumber' in self.feature else '')
        self.edit_notes.setText(self.feature['Notes'] if 'Notes' in self.feature else '')
        
        if 'PurchaseDate' in self.feature and self.feature['PurchaseDate']:
            self.edit_purchase_date.setDate(self.feature['PurchaseDate'])
                
    def validate(self) -> bool:
        """Validate form data."""
        if not self.edit_first_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "First Name is required")
            self.edit_first_name.setFocus()
            return False
            
        if not self.edit_last_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "Last Name is required")
            self.edit_last_name.setFocus()
            return False
            
        return True
        
    def save(self):
        """Save the owner record."""
        if not self.validate():
            return
            
        data = {
            'FirstName': self.edit_first_name.text().strip(),
            'LastName': self.edit_last_name.text().strip(),
            'Address': self.edit_address.text().strip(),
            'Phone': self.edit_phone.text().strip(),
            'Email': self.edit_email.text().strip(),
            'PurchaseDate': self.edit_purchase_date.date().toString("yyyy-MM-dd"),
            'DeedNumber': self.edit_deed_number.text().strip(),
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
        """Delete the owner record."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this owner?",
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
