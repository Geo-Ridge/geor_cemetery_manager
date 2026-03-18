"""
Reports Tab.

Provides report generation and export functionality.

Responsibility: Handle report UI and trigger report generation.
Single Responsibility: Only handles report display and export triggers.
"""

from typing import Optional

from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton,
    QGroupBox, QLabel, QFileDialog, QMessageBox
)


class ReportsTab(QWidget):
    """
    Tab widget for generating reports.
    
    Provides buttons for various report types and CSV export.
    """
    
    def __init__(self, parent=None):
        """Initialize the reports tab."""
        super().__init__(parent)
        self._layer_service = None
        self._report_service = None
        self._init_ui()
    
    def set_services(self, layer_service, report_service) -> None:
        """Set the required services."""
        self._layer_service = layer_service
        self._report_service = report_service
    
    def _init_ui(self) -> None:
        """Initialize the UI components."""
        layout = QVBoxLayout(self)
        
        layout.addWidget(self._create_report_box())
        layout.addStretch()
    
    def _create_report_box(self) -> QGroupBox:
        """Create the report generation box."""
        box = QGroupBox("Generate Reports")
        layout = QVBoxLayout()
        
        btn_ownership = QPushButton("Ownership Certificate")
        btn_ownership.clicked.connect(self._ownership_certificate)
        layout.addWidget(btn_ownership)
        
        btn_burial = QPushButton("Burial List Report")
        btn_burial.clicked.connect(self._burial_list_report)
        layout.addWidget(btn_burial)
        
        btn_occupancy = QPushButton("Occupancy Report")
        btn_occupancy.clicked.connect(self._generate_occupancy_report)
        layout.addWidget(btn_occupancy)
        
        layout.addWidget(QLabel(""))
        
        btn_export = QPushButton("Export Results to CSV")
        btn_export.clicked.connect(self._export_results)
        layout.addWidget(btn_export)
        
        box.setLayout(layout)
        return box
    
    def _ownership_certificate(self) -> None:
        """Generate ownership certificate report."""
        QMessageBox.information(self, "Report", "Ownership certificate coming soon")
    
    def _burial_list_report(self) -> None:
        """Generate burial list report."""
        QMessageBox.information(self, "Report", "Burial list report coming soon")
    
    def _generate_occupancy_report(self) -> None:
        """Generate occupancy statistics report."""
        if not self._layer_service or not self._report_service:
            return
        
        gravesites_layer = self._layer_service.get_layer('Gravesites')
        if not gravesites_layer:
            QMessageBox.warning(self, "No Data", "No gravesites layer loaded.")
            return
        
        report = self._report_service.generate_occupancy_report(gravesites_layer)
        
        message = f"Total Gravesites: {report['total']}\n"
        message += f"Available: {report['available']}\n"
        message += f"Sold: {report['sold']}\n"
        message += f"Occupied: {report['occupied']}\n"
        message += f"Occupancy Rate: {report['percentage']:.1f}%"
        
        QMessageBox.information(self, "Occupancy Report", message)
    
    def _export_results(self) -> None:
        """Export search results to CSV."""
        QMessageBox.information(self, "Export", "Use Export from Search tab")
    
    def get_search_results(self):
        """Get search results table for export - called from parent."""
        # This will be connected to the search tab's results
        return None
    
    def set_search_results_source(self, search_tab) -> None:
        """Set the search tab to get results from for export."""
        self._search_tab = search_tab
    
    def _do_export(self, headers: list, rows: list) -> None:
        """Perform CSV export with provided data."""
        if not self._report_service:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export to CSV", "", "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        success, message = self._report_service.export_to_csv(file_path, headers, rows)
        
        if success:
            QMessageBox.information(self, "Export Complete", message)
        else:
            QMessageBox.critical(self, "Export Error", message)