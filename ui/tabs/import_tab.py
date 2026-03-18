"""
Import Tab.

Provides CSV and Excel import functionality.

Responsibility: Handle file import UI and trigger import operations.
Single Responsibility: Only handles import file selection and display.
"""

from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton,
    QGroupBox, QLabel, QFileDialog, QInputDialog, QMessageBox
)


class ImportTab(QWidget):
    """
    Tab widget for importing data from external files.
    
    Provides CSV/Excel import with template download.
    """
    
    def __init__(self, parent=None):
        """Initialize the import tab."""
        super().__init__(parent)
        self._layer_service = None
        self._import_service = None
        self._report_service = None
        self._init_ui()
    
    def set_services(self, layer_service, import_service, report_service) -> None:
        """Set the required services."""
        self._layer_service = layer_service
        self._import_service = import_service
        self._report_service = report_service
    
    def _init_ui(self) -> None:
        """Initialize the UI components."""
        layout = QVBoxLayout(self)
        
        layout.addWidget(self._create_import_box())
        
        self.lbl_import_status = QLabel("")
        layout.addWidget(self.lbl_import_status)
        
        layout.addStretch()
    
    def _create_import_box(self) -> QGroupBox:
        """Create the import controls box."""
        box = QGroupBox("Import Data")
        layout = QVBoxLayout()
        
        btn_csv = QPushButton("Import from CSV")
        btn_csv.clicked.connect(self._import_csv)
        layout.addWidget(btn_csv)
        
        btn_excel = QPushButton("Import from Excel")
        btn_excel.clicked.connect(self._import_excel)
        layout.addWidget(btn_excel)
        
        layout.addWidget(QLabel(""))
        
        btn_template = QPushButton("Download Import Template")
        btn_template.clicked.connect(self._download_template)
        layout.addWidget(btn_template)
        
        box.setLayout(layout)
        return box
    
    def _import_file(self, file_type: str) -> None:
        """Common import workflow for CSV/Excel."""
        if not self._layer_service or not self._import_service:
            return
        
        extension = "CSV Files (*.csv)" if file_type == 'csv' else "Excel Files (*.xlsx *.xls)"
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Import {file_type.upper()}", "", extension
        )
        
        if not file_path:
            return
        
        entity_type, ok = QInputDialog.getItem(
            self, "Select Entity Type", "Import into:",
            self._import_service.get_entity_types(), 0, False
        )
        
        if not ok:
            return
        
        layer = self._layer_service.get_layer(entity_type)
        
        if not layer:
            QMessageBox.warning(self, "Error", f"Layer '{entity_type}' not loaded.")
            return
        
        if file_type == 'csv':
            success, errors, msgs = self._import_service.import_csv(file_path, layer)
        else:
            success, errors, msgs = self._import_service.import_excel(file_path, layer)
        
        msg = f"Imported {success} records."
        if errors > 0:
            msg += f"\n{errors} errors."
            msg += "\n".join(msgs[:5])
        
        QMessageBox.information(self, "Import Complete", msg)
        self.lbl_import_status.setText(f"Last import: {success} {entity_type}")
    
    def _import_csv(self) -> None:
        """Import data from CSV file."""
        self._import_file('csv')
    
    def _import_excel(self) -> None:
        """Import data from Excel file."""
        self._import_file('excel')
    
    def _download_template(self) -> None:
        """Download import template for selected layer."""
        if not self._layer_service or not self._report_service:
            return
        
        layer_names = list(self._layer_service.get_all_layers().keys())
        
        if not layer_names:
            QMessageBox.warning(self, "No Layers", "No layers loaded.")
            return
        
        item, ok = QInputDialog.getItem(
            self, "Select Template", "Select layer:", layer_names, 0, False
        )
        
        if not ok or not item:
            return
        
        layer = self._layer_service.get_layer(item)
        if not layer:
            return
        
        fields = self._report_service.generate_template(layer)
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Template", f"{item}_template.csv", "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        success, message = self._report_service.save_template(file_path, fields)
        
        if success:
            QMessageBox.information(self, "Template Saved", message)
        else:
            QMessageBox.critical(self, "Error", message)