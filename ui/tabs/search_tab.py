"""
Search Tab.

Provides search functionality across gravesites, owners, and burials.

Responsibility: Handle search UI and display results.
Single Responsibility: Only handles search display and interaction.
"""

from typing import Optional, List, Any

from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QLineEdit, QDateEdit, QPushButton,
    QGroupBox, QTableWidget, QTableWidgetItem
)
from qgis.PyQt.QtCore import Qt, QDate


class SearchTab(QWidget):
    """
    Tab widget for searching cemetery data.
    
    Provides search by name/date across multiple entity types.
    """
    
    SEARCH_TYPES = ["Gravesites", "Owners", "Burials"]
    
    def __init__(self, parent=None):
        """Initialize the search tab."""
        super().__init__(parent)
        self._layer_service = None
        self._search_service = None
        self._init_ui()
    
    def set_services(self, layer_service, search_service) -> None:
        """Set the required services."""
        self._layer_service = layer_service
        self._search_service = search_service
    
    def _init_ui(self) -> None:
        """Initialize the UI components."""
        layout = QVBoxLayout(self)
        
        layout.addWidget(self._create_search_box())
        self._create_results_table()
        layout.addWidget(self.search_results)
    
    def _create_search_box(self) -> QGroupBox:
        """Create the search criteria box."""
        box = QGroupBox("Search Criteria")
        layout = QVBoxLayout()
        
        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Search:"))
        
        self.cb_search_type = QComboBox()
        self.cb_search_type.addItems(self.SEARCH_TYPES)
        row1.addWidget(self.cb_search_type)
        
        self.edit_search_name = QLineEdit()
        self.edit_search_name.setPlaceholderText("Name...")
        row1.addWidget(self.edit_search_name)
        layout.addLayout(row1)
        
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Date from:"))
        
        self.edit_date_from = QDateEdit()
        self.edit_date_from.setCalendarPopup(True)
        row2.addWidget(self.edit_date_from)
        
        row2.addWidget(QLabel("to:"))
        
        self.edit_date_to = QDateEdit()
        self.edit_date_to.setCalendarPopup(True)
        self.edit_date_to.setDate(QDate.currentDate())
        row2.addWidget(self.edit_date_to)
        
        btn_search = QPushButton("Search")
        btn_search.clicked.connect(self._perform_search)
        row2.addWidget(btn_search)
        
        btn_clear = QPushButton("Clear")
        btn_clear.clicked.connect(self._clear_search)
        row2.addWidget(btn_clear)
        row2.addStretch()
        
        layout.addLayout(row2)
        box.setLayout(layout)
        return box
    
    def _create_results_table(self) -> None:
        """Create the search results table."""
        self.search_results = QTableWidget()
        self.search_results.setColumnCount(4)
        self.search_results.setHorizontalHeaderLabels(["Name", "Date", "Location", "ID"])
    
    def _perform_search(self) -> None:
        """Execute the search and display results."""
        if not self._layer_service or not self._search_service:
            return
        
        search_type = self.cb_search_type.currentText()
        search_text = self.edit_search_name.text().strip()
        
        self.search_results.setRowCount(0)
        
        layer = self._layer_service.get_layer(search_type)
        if not layer:
            from qgis.PyQt.QtWidgets import QMessageBox
            QMessageBox.warning(self, "No Layer", f"Layer '{search_type}' not loaded.")
            return
        
        date_from = self.edit_date_from.date().toString("yyyy-MM-dd")
        date_to = self.edit_date_to.date().toString("yyyy-MM-dd")
        
        results, display_fields = self._search_service.search(
            layer, search_type, search_text,
            date_from_str=date_from, date_to_str=date_to
        )
        
        for i, feature in enumerate(results):
            result = self._search_service.format_result(feature, display_fields, search_type)
            self.search_results.insertRow(i)
            self.search_results.setItem(i, 0, QTableWidgetItem(result['name']))
            self.search_results.setItem(i, 1, QTableWidgetItem(result['date']))
            self.search_results.setItem(i, 2, QTableWidgetItem(result['location']))
            self.search_results.setItem(i, 3, QTableWidgetItem(str(result['id'])))
    
    def _clear_search(self) -> None:
        """Clear search results and inputs."""
        self.edit_search_name.clear()
        self.search_results.setRowCount(0)