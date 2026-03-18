"""
Gravesite Form Dialog

Dialog for creating and editing gravesite records.
"""

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QComboBox, QPushButton,
    QFormLayout, QMessageBox, QWidget
)
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.gui import QgsMapCanvas


class GravesiteFormDialog(QDialog):
    """Dialog for creating/editing gravesites."""
    
    save_successful = pyqtSignal(dict)
    
    def __init__(self, iface, layer=None, lots_layer=None, burials_layer=None, feature=None, 
                 point_geometry=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.layer = layer
        self.lots_layer = lots_layer
        self.burials_layer = burials_layer
        self.feature = feature
        self.point_geometry = point_geometry
        self.is_edit = feature is not None
        
        self.init_ui()
        
        if self.is_edit:
            self.populate_fields()
        elif point_geometry:
            self.populate_coordinates()
            
    def init_ui(self):
        """Initialize the UI."""
        self.setWindowTitle("Edit Gravesite" if self.is_edit else "Add Gravesite")
        self.setMinimumWidth(450)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.cb_lot = QComboBox()
        form_layout.addRow("Lot:", self.cb_lot)
        
        self.edit_gravesite_number = QLineEdit()
        form_layout.addRow("Gravesite Number:", self.edit_gravesite_number)
        
        self.cb_status = QComboBox()
        self.cb_status.addItems(["Available", "Sold", "Occupied"])
        form_layout.addRow("Status:", self.cb_status)
        
        self.cb_burial = QComboBox()
        self.cb_burial.addItem("(None)", None)
        form_layout.addRow("Burial:", self.cb_burial)
        
        self.edit_notes = QTextEdit()
        self.edit_notes.setMaximumHeight(60)
        form_layout.addRow("Notes:", self.edit_notes)
        
        layout.addLayout(form_layout)
        
        self.group_advanced = QWidget()
        advanced_layout = QVBoxLayout(self.group_advanced)
        
        advanced_label = QLabel("Advanced: Manual Coordinate Entry")
        advanced_layout.addWidget(advanced_label)
        
        coord_layout = QHBoxLayout()
        
        self.edit_lat = QLineEdit()
        self.edit_lat.setPlaceholderText("Latitude")
        coord_layout.addWidget(QLabel("Lat:"))
        coord_layout.addWidget(self.edit_lat)
        
        self.edit_lon = QLineEdit()
        self.edit_lon.setPlaceholderText("Longitude")
        coord_layout.addWidget(QLabel("Lon:"))
        coord_layout.addWidget(self.edit_lon)
        
        self.btn_update_map = QPushButton("Update Map")
        self.btn_update_map.clicked.connect(self.update_map_location)
        coord_layout.addWidget(self.btn_update_map)
        
        advanced_layout.addLayout(coord_layout)
        
        self.map_canvas = QgsMapCanvas()
        self.map_canvas.setMinimumHeight(150)
        self.map_canvas.setMaximumHeight(150)
        advanced_layout.addWidget(self.map_canvas)
        
        self.group_advanced.setVisible(False)
        layout.addWidget(self.group_advanced)
        
        btn_layout = QHBoxLayout()
        
        self.btn_advanced = QPushButton("Advanced >>")
        self.btn_advanced.clicked.connect(self.toggle_advanced)
        btn_layout.addWidget(self.btn_advanced)
        
        btn_layout.addStretch()
        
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
        
    def populate_lots(self, block_id=None):
        """Populate lot dropdown."""
        if not self.lots_layer:
            return
            
        self.cb_lot.clear()
        
        for feature in self.lots_layer.getFeatures():
            if block_id is None or feature['BlockID'] == block_id:
                self.cb_lot.addItem(feature['LotNumber'], feature.id())
                
    def populate_burials(self):
        """Populate burial dropdown."""
        if not self.burials_layer:
            return
            
        for feature in self.burials_layer.getFeatures():
            name = f"{feature.get('FirstName', '')} {feature.get('LastName', '')}".strip()
            self.cb_burial.addItem(name, feature.id())
                
    def populate_coordinates(self):
        """Populate coordinates from point geometry."""
        if not self.point_geometry:
            return
            
        point = self.point_geometry.asPoint()
        self.edit_lat.setText(f"{point.y():.8f}")
        self.edit_lon.setText(f"{point.x():.8f}")
        
    def toggle_advanced(self):
        """Toggle advanced section visibility."""
        visible = self.group_advanced.isVisible()
        self.group_advanced.setVisible(not visible)
        self.btn_advanced.setText("Advanced >>" if visible else "<< Advanced")
        
    def update_map_location(self):
        """Update map canvas to show coordinates."""
        try:
            lat = float(self.edit_lat.text())
            lon = float(self.edit_lon.text())
            
            from qgis.core import QgsPoint, QgsRectangle
            point = QgsPoint(lon, lat)
            
            rect = QgsRectangle(point, point)
            self.map_canvas.setExtent(rect)
            self.map_canvas.refresh()
            
        except ValueError:
            QMessageBox.warning(self, "Invalid Coordinates", "Please enter valid numeric coordinates")
        
    def populate_fields(self):
        """Populate fields with existing data."""
        if not self.feature:
            return
            
        self.edit_gravesite_number.setText(self.feature['GravesiteNumber'] if 'GravesiteNumber' in self.feature else '')
        self.edit_notes.setText(self.feature['Notes'] if 'Notes' in self.feature else '')
        
        status = self.feature.get('Status', 'Available')
        idx = self.cb_status.findText(status)
        if idx >= 0:
            self.cb_status.setCurrentIndex(idx)
            
        lot_id = self.feature.get('LotID')
        if lot_id:
            idx = self.cb_lot.findData(lot_id)
            if idx >= 0:
                self.cb_lot.setCurrentIndex(idx)
                
        burial_id = self.feature.get('BurialID')
        if burial_id:
            idx = self.cb_burial.findData(burial_id)
            if idx >= 0:
                self.cb_burial.setCurrentIndex(idx)
                
    def validate(self) -> bool:
        """Validate form data."""
        if not self.edit_gravesite_number.text().strip():
            QMessageBox.warning(self, "Validation Error", "Gravesite Number is required")
            self.edit_gravesite_number.setFocus()
            return False
            
        if self.cb_lot.currentIndex() < 0:
            QMessageBox.warning(self, "Validation Error", "Please select a lot")
            return False
            
        return True
        
    def save(self):
        """Save the gravesite record."""
        if not self.validate():
            return
            
        lot_id = self.cb_lot.currentData()
        burial_id = self.cb_burial.currentData()
            
        data = {
            'GravesiteNumber': self.edit_gravesite_number.text().strip(),
            'LotID': lot_id,
            'Status': self.cb_status.currentText(),
            'BurialID': burial_id if burial_id else None,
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
                    
                    geometry = None
                    
                    if self.point_geometry:
                        geometry = self.point_geometry
                    else:
                        try:
                            lat = float(self.edit_lat.text())
                            lon = float(self.edit_lon.text())
                            from qgis.core import QgsPoint, QgsGeometry
                            point = QgsPoint(lon, lat)
                            geometry = QgsGeometry.fromPoint(point)
                        except ValueError:
                            pass
                    
                    if geometry:
                        self.layer.addFeature(data, geometry)
                    else:
                        self.layer.addFeature(data)
                        
                    self.layer.commitChanges()
                    
            self.save_successful.emit(data)
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save: {str(e)}")
            
    def delete(self):
        """Delete the gravesite record."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this gravesite?",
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
