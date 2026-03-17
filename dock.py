"""
Cemetery Manager Dock Widget Implementation

Main dock widget with tabbed interface for data entry, search, reports, and import.
"""

from qgis.PyQt.QtCore import Qt, pyqtSignal, QDate
from qgis.PyQt.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel,
    QPushButton, QComboBox, QMessageBox, QToolBar, QLineEdit,
    QDateEdit, QTableWidget, QTableWidgetItem, QGroupBox,
    QFileDialog, QTextEdit, QInputDialog
)
from qgis.core import Qgis


class CemeteryDockWidgetImpl(QWidget):
    """Main dock widget implementation with tabs."""
    
    def __init__(self, iface):
        super().__init__()
        self.iface = iface
        self.gpkg_path = None
        self.layers = {}
        
        self.init_ui()
        
    def init_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout(self)
        
        toolbar = self._create_toolbar()
        layout.addWidget(toolbar)
        
        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_data_entry_tab(), "Data Entry")
        self.tabs.addTab(self._create_search_tab(), "Search")
        self.tabs.addTab(self._create_reports_tab(), "Reports")
        self.tabs.addTab(self._create_import_tab(), "Import")
        
        layout.addWidget(self.tabs)
        
        self._create_hierarchy_selector()
        layout.addWidget(self.hierarchy_widget)
        
        self.setLayout(layout)
        
    def _create_toolbar(self):
        """Create top toolbar with database actions."""
        toolbar = QToolBar()
        toolbar.setObjectName("CemeteryManagerToolbar")
        
        self.btn_open_db = QPushButton("Open Database")
        self.btn_open_db.clicked.connect(self.open_database)
        toolbar.addWidget(self.btn_open_db)
        
        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.clicked.connect(self.refresh_data)
        toolbar.addWidget(self.btn_refresh)
        
        toolbar.addSeparator()
        
        self.lbl_status = QLabel("No database loaded")
        toolbar.addWidget(self.lbl_status)
        
        return toolbar
    
    def _create_hierarchy_selector(self):
        """Create hierarchical dropdown selector."""
        self.hierarchy_widget = QWidget()
        h_layout = QHBoxLayout(self.hierarchy_widget)
        h_layout.setContentsMargins(0, 5, 0, 5)
        
        h_layout.addWidget(QLabel("Cemetery:"))
        self.cb_cemetery = QComboBox()
        self.cb_cemetery.currentIndexChanged.connect(self._on_cemetery_changed)
        h_layout.addWidget(self.cb_cemetery)
        
        h_layout.addWidget(QLabel("Section:"))
        self.cb_section = QComboBox()
        self.cb_section.currentIndexChanged.connect(self._on_section_changed)
        h_layout.addWidget(self.cb_section)
        
        h_layout.addWidget(QLabel("Block:"))
        self.cb_block = QComboBox()
        self.cb_block.currentIndexChanged.connect(self._on_block_changed)
        h_layout.addWidget(self.cb_block)
        
        h_layout.addWidget(QLabel("Lot:"))
        self.cb_lot = QComboBox()
        h_layout.addWidget(self.cb_lot)
        
        h_layout.addStretch()
        
    def _create_data_entry_tab(self):
        """Create Data Entry tab content."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        layout.addWidget(QLabel("Add New Record"))
        
        btn_layout = QHBoxLayout()
        
        self.btn_add_cemetery = QPushButton("Add Cemetery")
        self.btn_add_cemetery.clicked.connect(self.add_cemetery)
        btn_layout.addWidget(self.btn_add_cemetery)
        
        self.btn_add_section = QPushButton("Add Section")
        self.btn_add_section.clicked.connect(self.add_section)
        btn_layout.addWidget(self.btn_add_section)
        
        self.btn_add_block = QPushButton("Add Block")
        self.btn_add_block.clicked.connect(self.add_block)
        btn_layout.addWidget(self.btn_add_block)
        
        self.btn_add_lot = QPushButton("Add Lot")
        self.btn_add_lot.clicked.connect(self.add_lot)
        btn_layout.addWidget(self.btn_add_lot)
        
        self.btn_add_gravesite = QPushButton("Add Gravesite")
        self.btn_add_gravesite.clicked.connect(self.add_gravesite)
        btn_layout.addWidget(self.btn_add_gravesite)
        
        layout.addLayout(btn_layout)
        
        btn_layout2 = QHBoxLayout()
        
        self.btn_digitize = QPushButton("Digitize Gravesite")
        self.btn_digitize.clicked.connect(self.start_digitizing)
        btn_layout2.addWidget(self.btn_digitize)
        
        self.btn_add_owner = QPushButton("Add Owner")
        self.btn_add_owner.clicked.connect(self.add_owner)
        btn_layout2.addWidget(self.btn_add_owner)
        
        self.btn_add_burial = QPushButton("Add Burial")
        self.btn_add_burial.clicked.connect(self.add_burial)
        btn_layout2.addWidget(self.btn_add_burial)
        
        layout.addLayout(btn_layout2)
        
        layout.addStretch()
        
        return widget
    
    def _create_search_tab(self):
        """Create Search tab content."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        search_box = QGroupBox("Search Criteria")
        search_layout = QVBoxLayout()
        
        row1 = QHBoxLayout()
        self.cb_search_type = QComboBox()
        self.cb_search_type.addItems(["Burials", "Owners", "Gravesites"])
        row1.addWidget(QLabel("Search:"))
        row1.addWidget(self.cb_search_type)
        
        self.edit_search_name = QLineEdit()
        self.edit_search_name.setPlaceholderText("Name...")
        row1.addWidget(self.edit_search_name)
        search_layout.addLayout(row1)
        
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
        
        self.btn_search = QPushButton("Search")
        self.btn_search.clicked.connect(self.perform_search)
        row2.addWidget(self.btn_search)
        
        self.btn_clear_search = QPushButton("Clear")
        self.btn_clear_search.clicked.connect(self.clear_search)
        row2.addWidget(self.btn_clear_search)
        
        row2.addStretch()
        search_layout.addLayout(row2)
        
        search_box.setLayout(search_layout)
        layout.addWidget(search_box)
        
        self.search_results = QTableWidget()
        self.search_results.setColumnCount(4)
        self.search_results.setHorizontalHeaderLabels(["Name", "Date", "Location", "ID"])
        self.search_results.itemDoubleClicked.connect(self.on_result_double_click)
        layout.addWidget(self.search_results)
        
        layout.addStretch()
        
        return widget
    
    def _create_reports_tab(self):
        """Create Reports tab content."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        report_box = QGroupBox("Generate Reports")
        report_layout = QVBoxLayout()
        
        self.btn_ownership_cert = QPushButton("Ownership Certificate")
        self.btn_ownership_cert.clicked.connect(self.generate_ownership_certificate)
        report_layout.addWidget(self.btn_ownership_cert)
        
        self.btn_burial_list = QPushButton("Burial List Report")
        self.btn_burial_list.clicked.connect(self.generate_burial_list)
        report_layout.addWidget(self.btn_burial_list)
        
        self.btn_occupancy = QPushButton("Occupancy Report")
        self.btn_occupancy.clicked.connect(self.generate_occupancy_report)
        report_layout.addWidget(self.btn_occupancy)
        
        report_layout.addWidget(QLabel(""))
        
        self.btn_export_csv = QPushButton("Export Results to CSV")
        self.btn_export_csv.clicked.connect(self.export_to_csv)
        report_layout.addWidget(self.btn_export_csv)
        
        report_box.setLayout(report_layout)
        layout.addWidget(report_box)
        
        layout.addStretch()
        
        return widget
    
    def _create_import_tab(self):
        """Create Import tab content."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        import_box = QGroupBox("Import Data")
        import_layout = QVBoxLayout()
        
        self.btn_import_csv = QPushButton("Import from CSV")
        self.btn_import_csv.clicked.connect(self.import_from_csv)
        import_layout.addWidget(self.btn_import_csv)
        
        self.btn_import_excel = QPushButton("Import from Excel")
        self.btn_import_excel.clicked.connect(self.import_from_excel)
        import_layout.addWidget(self.btn_import_excel)
        
        import_layout.addWidget(QLabel(""))
        
        self.btn_download_template = QPushButton("Download Import Template")
        self.btn_download_template.clicked.connect(self.download_template)
        import_layout.addWidget(self.btn_download_template)
        
        import_box.setLayout(import_layout)
        layout.addWidget(import_box)
        
        self.lbl_import_status = QLabel("")
        layout.addWidget(self.lbl_import_status)
        
        layout.addStretch()
        
        return widget
    
    def open_database(self):
        """Open database file dialog."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select GeoPackage Database",
            "",
            "GeoPackage (*.gpkg)"
        )
        
        if file_path:
            self.gpkg_path = file_path
            self.lbl_status.setText(f"Loaded: {file_path.split('/')[-1]}")
            self.load_layers()
            
    def load_layers(self):
        """Load layers from GeoPackage."""
        if not self.gpkg_path:
            return
            
        from qgis.core import QgsVectorLayer
        
        layer_names = ['Cemeteries', 'Sections', 'Blocks', 'Lots', 'Gravesites', 'Owners', 'Burials']
        
        for name in layer_names:
            uri = f"{self.gpkg_path}|layername={name}"
            layer = QgsVectorLayer(uri, name, "ogr")
            
            if not layer.isValid():
                self.log_message(f"Layer {name} not found in database")
                continue
                
            self.layers[name] = layer
            
        self._populate_hierarchies()
        self.log_message("Layers loaded successfully")
        
    def _populate_hierarchies(self):
        """Populate hierarchical dropdowns with data."""
        if 'Cemeteries' not in self.layers:
            return
            
        cemetery_layer = self.layers['Cemeteries']
        
        self.cb_cemetery.clear()
        
        for feature in cemetery_layer.getFeatures():
            self.cb_cemetery.addItem(feature['Name'], feature.id())
            
    def _on_cemetery_changed(self, index):
        """Handle cemetery selection change."""
        self.cb_section.clear()
        self.cb_block.clear()
        self.cb_lot.clear()
        
        if index < 0:
            return
            
        cemetery_id = self.cb_cemetery.currentData()
        if 'Sections' in self.layers:
            section_layer = self.layers['Sections']
            
            for feature in section_layer.getFeatures():
                if feature['CemeteryID'] == cemetery_id:
                    self.cb_section.addItem(feature['Name'], feature.id())
                    
    def _on_section_changed(self, index):
        """Handle section selection change."""
        self.cb_block.clear()
        self.cb_lot.clear()
        
        if index < 0:
            return
            
        section_id = self.cb_section.currentData()
        if 'Blocks' in self.layers:
            block_layer = self.layers['Blocks']
            
            for feature in block_layer.getFeatures():
                if feature['SectionID'] == section_id:
                    self.cb_block.addItem(feature['Name'], feature.id())
                    
    def _on_block_changed(self, index):
        """Handle block selection change."""
        self.cb_lot.clear()
        
        if index < 0:
            return
            
        block_id = self.cb_block.currentData()
        if 'Lots' in self.layers:
            lot_layer = self.layers['Lots']
            
            for feature in lot_layer.getFeatures():
                if feature['BlockID'] == block_id:
                    self.cb_lot.addItem(feature['LotNumber'], feature.id())
                    
    def refresh_data(self):
        """Refresh data from database."""
        if self.gpkg_path:
            self.load_layers()
            
    def add_cemetery(self):
        """Open add cemetery dialog."""
        QMessageBox.information(self, "Add Cemetery", "Cemetery form coming soon")
        
    def add_section(self):
        """Open add section dialog."""
        QMessageBox.information(self, "Add Section", "Section form coming soon")
        
    def add_block(self):
        """Open add block dialog."""
        QMessageBox.information(self, "Add Block", "Block form coming soon")
        
    def add_lot(self):
        """Open add lot dialog."""
        QMessageBox.information(self, "Add Lot", "Lot form coming soon")
        
    def add_gravesite(self):
        """Open add gravesite dialog."""
        QMessageBox.information(self, "Add Gravesite", "Gravesite form coming soon")
        
    def add_owner(self):
        """Open add owner dialog."""
        QMessageBox.information(self, "Add Owner", "Owner form coming soon")
        
    def add_burial(self):
        """Open add burial dialog."""
        QMessageBox.information(self, "Add Burial", "Burial form coming soon")
        
    def start_digitizing(self):
        """Start digitizing mode for gravesites."""
        lot_index = self.cb_lot.currentIndex()
        
        if lot_index < 0:
            QMessageBox.warning(
                self,
                "Cannot Digitize",
                "Please select a Lot first before digitizing a gravesite."
            )
            return
            
        if 'Gravesites' not in self.layers:
            QMessageBox.warning(
                self,
                "No Layer",
                "Please load a database with Gravesites layer."
            )
            return
            
        QMessageBox.information(self, "Digitize", "Click on the map to place a new gravesite.")
        
    def perform_search(self):
        """Perform search based on current criteria."""
        search_type = self.cb_search_type.currentText()
        search_text = self.edit_search_name.text().strip()
        
        self.search_results.setRowCount(0)
        
        if search_type == "Burials":
            layer = self.layers.get('Burials')
            if not layer:
                return
                
            name_fields = ['FirstName', 'LastName']
            date_field = 'DateBuried'
            
        elif search_type == "Owners":
            layer = self.layers.get('Owners')
            if not layer:
                return
                
            name_fields = ['FirstName', 'LastName']
            date_field = 'PurchaseDate'
            
        else:
            layer = self.layers.get('Gravesites')
            if not layer:
                return
                
            name_fields = ['GravesiteNumber']
            date_field = None
        
        if not layer:
            return
            
        results = []
        
        if search_text and name_fields:
            for feature in layer.getFeatures():
                for field in name_fields:
                    try:
                        value = feature[field]
                    except KeyError:
                        value = None
                    if value and search_text.lower() in str(value).lower():
                        results.append(feature)
                        break
        
        date_from = self.edit_date_from.date().toString("yyyy-MM-dd")
        date_to = self.edit_date_to.date().toString("yyyy-MM-dd")
        
        if date_from and date_to and date_field:
            filtered = []
            for feature in results:
                try:
                    date_val = feature[date_field]
                except KeyError:
                    date_val = None
                if date_val and date_from <= str(date_val) <= date_to:
                    filtered.append(feature)
            results = filtered
        
        for i, feature in enumerate(results):
            self.search_results.insertRow(i)
            
            if search_type == "Burials":
                try:
                    name = f"{feature['FirstName'] or ''} {feature['LastName'] or ''}".strip()
                except KeyError:
                    name = ''
                try:
                    date = str(feature['DateBuried'] or '')
                except KeyError:
                    date = ''
                try:
                    location = str(feature['GravesiteID'] or '')
                except KeyError:
                    location = ''
            elif search_type == "Owners":
                try:
                    name = f"{feature['FirstName'] or ''} {feature['LastName'] or ''}".strip()
                except KeyError:
                    name = ''
                try:
                    date = str(feature['PurchaseDate'] or '')
                except KeyError:
                    date = ''
                try:
                    location = str(feature['Address'] or '')
                except KeyError:
                    location = ''
            else:
                try:
                    name = str(feature['GravesiteNumber'] or '')
                except KeyError:
                    name = ''
                try:
                    date = str(feature['Status'] or '')
                except KeyError:
                    date = ''
                try:
                    location = str(feature['LotID'] or '')
                except KeyError:
                    location = ''
            
            self.search_results.setItem(i, 0, QTableWidgetItem(name))
            self.search_results.setItem(i, 1, QTableWidgetItem(date))
            self.search_results.setItem(i, 2, QTableWidgetItem(location))
            self.search_results.setItem(i, 3, QTableWidgetItem(str(feature.id())))
            
    def clear_search(self):
        """Clear search results and criteria."""
        self.edit_search_name.clear()
        self.search_results.setRowCount(0)
        
    def on_result_double_click(self, item):
        """Handle double-click on search result."""
        row = item.row()
        feature_id = int(self.search_results.item(row, 3).text())
        
        search_type = self.cb_search_type.currentText()
        
        if search_type == "Burials":
            layer = self.layers.get('Burials')
        elif search_type == "Owners":
            layer = self.layers.get('Owners')
        else:
            layer = self.layers.get('Gravesites')
            
        if layer:
            feature = layer.getFeature(feature_id)
            if feature.isValid():
                self.iface.openFeatureForm(layer, feature)
                
    def generate_ownership_certificate(self):
        """Generate ownership certificate report."""
        lot_index = self.cb_lot.currentIndex()
        
        if lot_index < 0:
            QMessageBox.warning(self, "Select Lot", "Please select a lot first.")
            return
            
        QMessageBox.information(self, "Report", "Ownership certificate generation coming soon.")
        
    def generate_burial_list(self):
        """Generate burial list report."""
        cemetery_index = self.cb_cemetery.currentIndex()
        
        if cemetery_index < 0:
            QMessageBox.warning(self, "Select Cemetery", "Please select a cemetery first.")
            return
            
        QMessageBox.information(self, "Report", "Burial list report generation coming soon.")
        
    def generate_occupancy_report(self):
        """Generate occupancy statistics report."""
        cemetery_index = self.cb_cemetery.currentIndex()
        
        if cemetery_index < 0:
            QMessageBox.warning(self, "Select Cemetery", "Please select a cemetery first.")
            return
            
        gravesites_layer = self.layers.get('Gravesites')
        if not gravesites_layer:
            QMessageBox.warning(self, "No Data", "No gravesites layer loaded.")
            return
            
        status_counts = {}
        for feature in gravesites_layer.getFeatures():
            status = feature['Status']
            status_counts[status] = status_counts.get(status, 0) + 1
            
        total = sum(status_counts.values())
        occupied = status_counts.get('Occupied', 0)
        
        percentage = (occupied / total * 100) if total > 0 else 0
        
        message = f"Total Gravesites: {total}\n"
        message += f"Available: {status_counts.get('Available', 0)}\n"
        message += f"Sold: {status_counts.get('Sold', 0)}\n"
        message += f"Occupied: {occupied}\n"
        message += f"Occupancy Rate: {percentage:.1f}%"
        
        QMessageBox.information(self, "Occupancy Report", message)
        
    def export_to_csv(self):
        """Export search results to CSV."""
        if self.search_results.rowCount() == 0:
            QMessageBox.warning(self, "No Results", "No search results to export.")
            return
            
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export to CSV",
            "",
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                headers = []
                for i in range(self.search_results.columnCount()):
                    headers.append(self.search_results.horizontalHeaderItem(i).text())
                f.write(','.join(headers) + '\n')
                
                for row in range(self.search_results.rowCount()):
                    row_data = []
                    for col in range(self.search_results.columnCount()):
                        item = self.search_results.item(row, col)
                        row_data.append(item.text() if item else '')
                    f.write(','.join(row_data) + '\n')
                    
            QMessageBox.information(self, "Export Complete", f"Exported to {file_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))
            
    def get_layer_by_entity(self, entity_type):
        """Get layer by entity type name, handling singular/plural."""
        layer_map = {
            'Cemetery': 'Cemeteries',
            'Section': 'Sections',
            'Block': 'Blocks',
            'Lot': 'Lots',
            'Gravesite': 'Gravesites',
            'Owner': 'Owners',
            'Burial': 'Burials',
            'Cemeteries': 'Cemeteries',
            'Sections': 'Sections',
            'Blocks': 'Blocks',
            'Lots': 'Lots',
            'Gravesites': 'Gravesites',
            'Owners': 'Owners',
            'Burials': 'Burials',
        }
        layer_name = layer_map.get(entity_type, entity_type)
        return self.layers.get(layer_name)
    
    def import_from_csv(self):
        """Import data from CSV file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import CSV",
            "",
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        entity_type, ok = QInputDialog.getItem(
            self, "Select Entity Type",
            "What type of records are you importing?",
            ["Burials", "Owners", "Gravesites", "Cemeteries", "Sections", "Blocks", "Lots"],
            0, False
        )
        
        if not ok:
            return
        
        try:
            import csv
            from qgis.core import QgsFeature
            
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            if not rows:
                QMessageBox.warning(self, "Import Error", "CSV file is empty")
                return
            
            layer = self.get_layer_by_entity(entity_type)
            if not layer:
                QMessageBox.warning(self, "Import Error", f"Layer '{entity_type}' not loaded. Please open database first.")
                return
            
            layer_fields = [field.name() for field in layer.fields()]
            QMessageBox.information(self, "Layer Fields", 
                f"The '{entity_type}' layer has these fields:\n{', '.join(layer_fields)}\n\n"
                f"Your CSV must have matching column headers.")
            
            layer.startEditing()
            
            success_count = 0
            error_count = 0
            errors = []
            
            for i, row in enumerate(rows):
                try:
                    feature = QgsFeature(layer.fields())
                    for field_name, value in row.items():
                        if value:
                            idx = layer.fields().indexFromName(field_name)
                            if idx >= 0:
                                feature.setAttribute(idx, value)
                    layer.addFeature(feature)
                    success_count += 1
                except Exception as e:
                    error_count += 1
                    errors.append(f"Row {i+2}: {str(e)}")
            
            layer.commitChanges()
            
            msg = f"Imported {success_count} records."
            if error_count > 0:
                msg += f"\n{error_count} errors."
                if len(errors) <= 5:
                    msg += "\n" + "\n".join(errors)
                else:
                    msg += "\n" + "\n".join(errors[:5]) + f"\n...and {len(errors)-5} more"
            
            QMessageBox.information(self, "Import Complete", msg)
            self.lbl_import_status.setText(f"Last import: {success_count} {entity_type}")
            
        except Exception as e:
            QMessageBox.critical(self, "Import Error", str(e))
        
    def import_from_excel(self):
        """Import data from Excel file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Excel",
            "",
            "Excel Files (*.xlsx *.xls)"
        )
        
        if not file_path:
            return
        
        try:
            import openpyxl
        except ImportError:
            QMessageBox.warning(
                self, "Missing Library",
                "The 'openpyxl' library is required for Excel import.\n\n"
                "Install it by running: pip install openpyxl"
            )
            return
        
        entity_type, ok = QInputDialog.getItem(
            self, "Select Entity Type",
            "What type of records are you importing?",
            ["Burials", "Owners", "Gravesites", "Cemeteries", "Sections", "Blocks", "Lots"],
            0, False
        )
        
        if not ok:
            return
        
        try:
            import openpyxl
            from qgis.core import QgsFeature
            
            wb = openpyxl.load_workbook(file_path)
            ws = wb.active
            
            headers = [cell.value for cell in ws[1]]
            rows = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if any(row):
                    rows.append(dict(zip(headers, row)))
            
            if not rows:
                QMessageBox.warning(self, "Import Error", "Excel file is empty")
                return
            
            layer = self.get_layer_by_entity(entity_type)
            if not layer:
                QMessageBox.warning(self, "Import Error", f"Layer '{entity_type}' not loaded. Please open database first.")
                return
            
            layer.startEditing()
            
            success_count = 0
            error_count = 0
            
            for i, row in enumerate(rows):
                try:
                    clean_row = {k: v for k, v in row.items() if k is not None}
                    feature = QgsFeature(layer.fields())
                    for field_name, value in clean_row.items():
                        if value:
                            idx = layer.fields().indexFromName(field_name)
                            if idx >= 0:
                                feature.setAttribute(idx, value)
                    layer.addFeature(feature)
                    success_count += 1
                except Exception as e:
                    error_count += 1
            
            layer.commitChanges()
            
            msg = f"Imported {success_count} records."
            if error_count > 0:
                msg += f"\n{error_count} errors."
            
            QMessageBox.information(self, "Import Complete", msg)
            self.lbl_import_status.setText(f"Last import: {success_count} {entity_type}")
            
        except Exception as e:
            QMessageBox.critical(self, "Import Error", str(e))
        
    def download_template(self):
        """Download CSV import template based on actual layer fields."""
        layer = None
        items = []
        
        for entity in ["Cemeteries", "Sections", "Blocks", "Lots", "Gravesites", "Owners", "Burials"]:
            if entity in self.layers:
                items.append(entity)
        
        if not items:
            QMessageBox.warning(self, "No Layers", "Please open a database first to see available layers.")
            return
        
        item, ok = QInputDialog.getItem(self, "Select Template", "Select layer for template:", items, 0, False)
        
        if not ok or not item:
            return
        
        layer = self.layers.get(item)
        if not layer:
            QMessageBox.warning(self, "Error", "Layer not found.")
            return
        
        field_names = [field.name() for field in layer.fields()]
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Template",
            f"{item}_template.csv",
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(','.join(field_names) + '\n')
            QMessageBox.information(self, "Template Saved", 
                f"Template saved to {file_path}\n\nFields: {', '.join(field_names)}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        
    def log_message(self, message, level=None):
        """Log a message."""
        print(f"GeoR Cemetery Manager: {message}")
