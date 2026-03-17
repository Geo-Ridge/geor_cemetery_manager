"""
Burial Form Dialog

Dialog for creating and editing burial records.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QDateEdit, QComboBox, QPushButton,
    QFormLayout, QMessageBox
)
from qgis.PyQt.QtCore import pyqtSignal, QDate
from qgis.PyQt.QtWidgets import QTextEdit


class BurialFormDialog(QDialog):
    """Dialog for creating/editing burials."""
    
    save_successful = pyqtSignal(dict)
    
    def __init__(self, iface, layer=None, gravesites_layer=None, feature=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.layer = layer
        self.gravesites_layer = gravesites_layer
        self.feature = feature
        self.is_edit = feature is not None
        
        self.init_ui()
        
        if self.is_edit:
            self.populate_fields()
            
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Edit Burial" if self.is_edit else "Add Burial")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.edit_first_name = QLineEdit()
        form_layout.addRow("First Name:", self.edit_first_name)
        
        self.edit_last_name = QLineEdit()
        form_layout.addRow("Last Name:", self.edit_last_name)
        
        self.edit_dob = QDateEdit()
        self.edit_dob.setCalendarPopup(True)
        self.edit_dob.setSpecialValueText("Unknown")
        form_layout.addRow("Date of Birth:", self.edit_dob)
        
        self.edit_dod = QDateEdit()
        self.edit_dod.setCalendarPopup(True)
        form_layout.addRow("Date of Death:", self.edit_dod)
        
        self.edit_burial_date = QDateEdit()
        self.edit_burial_date.setCalendarPopup(True)
        self.edit_burial_date.setDate(QDate.currentDate())
        form_layout.addRow("Date Buried:", self.edit_burial_date)
        
        self.cb_gravesite = QComboBox()
        self.cb_gravesite.addItem("(None)", None)
        form_layout.addRow("Gravesite:", self.cb_gravesite)
        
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
        
    def populate_gravesites(self, lot_id=None):
        """Populate gravesite dropdown."""
        if not self.gravesites_layer:
            return
            
        self.cb_gravesite.clear()
        self.cb_gravesite.addItem("(None)", None)
        
        for feature in self.gravesites_layer.getFeatures():
            if lot_id is None or feature.get('LotID') == lot_id:
                gravesite_num = feature.get('GravesiteNumber', 'Unknown')
                self.cb_gravesite.addItem(gravesite_num, feature.id())
                
    def populate_fields(self):
        """Populate fields with existing data."""
        if not self.feature:
            return
            
        self.edit_first_name.setText(self.feature['FirstName'] if 'FirstName' in self.feature else '')
        self.edit_last_name.setText(self.feature['LastName'] if 'LastName' in self.feature else '')
        self.edit_notes.setText(self.feature['Notes'] if 'Notes' in self.feature else '')
        
        if 'DateOfBirth' in self.feature and self.feature['DateOfBirth']:
            self.edit_dob.setDate(self.feature['DateOfBirth'])
            
        if 'DateOfDeath' in self.feature and self.feature['DateOfDeath']:
            self.edit_dod.setDate(self.feature['DateOfDeath'])
            
        if 'DateBuried' in self.feature and self.feature['DateBuried']:
            self.edit_burial_date.setDate(self.feature['DateBuried'])
            
        gravesite_id = self.feature.get('GravesiteID')
        if gravesite_id:
            idx = self.cb_gravesite.findData(gravesite_id)
            if idx >= 0:
                self.cb_gravesite.setCurrentIndex(idx)
                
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
        """Save the burial record."""
        if not self.validate():
            return
            
        gravesite_id = self.cb_gravesite.currentData()
        
        dob = self.edit_dob.date()
        dod = self.edit_dod.date()
        buried = self.edit_burial_date.date()
        
        data = {
            'FirstName': self.edit_first_name.text().strip(),
            'LastName': self.edit_last_name.text().strip(),
            'DateOfBirth': dob.toString("yyyy-MM-dd") if dob.isValid() else None,
            'DateOfDeath': dod.toString("yyyy-MM-dd") if dod.isValid() else None,
            'DateBuried': buried.toString("yyyy-MM-dd") if buried.isValid() else None,
            'GravesiteID': gravesite_id if gravesite_id else None,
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
        """Delete the burial record."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this burial record?",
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
