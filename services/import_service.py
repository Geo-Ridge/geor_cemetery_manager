"""
Import service for CSV and Excel data import.

Responsibility: Import data from external files into layers.
Single Responsibility: Only handles file parsing and feature creation.
"""

from typing import List, Tuple, Optional, Any

from core.entities import EntityType


class ImportService:
    """
    Service for importing data from external files.
    
    Responsibilities:
    - Parse CSV files
    - Parse Excel files
    - Create QGIS features from imported data
    
    Single Reason to Change: Import file format or parsing logic changes.
    """
    
    ENTITY_TYPES = [
        EntityType.BURIALS, EntityType.OWNERS, EntityType.GRAVESITES,
        EntityType.CEMETERIES, EntityType.SECTIONS, EntityType.BLOCKS, EntityType.LOTS
    ]
    
    def import_csv(self, file_path: str, layer: Any) -> Tuple[int, int, List[str]]:
        """
        Import data from CSV file.
        
        Args:
            file_path: Path to CSV file
            layer: QGIS vector layer to import into
        
        Returns:
            Tuple of (success_count, error_count, error_messages)
        """
        import csv
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        if not rows:
            return 0, 0, ["CSV file is empty"]
        
        return self._import_rows(rows, layer)
    
    def import_excel(self, file_path: str, layer: Any) -> Tuple[int, int, List[str]]:
        """
        Import data from Excel file.
        
        Args:
            file_path: Path to Excel file
            layer: QGIS vector layer to import into
        
        Returns:
            Tuple of (success_count, error_count, error_messages)
        """
        try:
            import openpyxl
        except ImportError:
            return 0, 0, ["openpyxl library required. Install with: pip install openpyxl"]
        
        wb = openpyxl.load_workbook(file_path)
        ws = wb.active
        
        headers = [cell.value for cell in ws[1]]
        rows = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if any(row):
                rows.append(dict(zip(headers, row)))
        
        if not rows:
            return 0, 0, ["Excel file is empty"]
        
        return self._import_rows(rows, layer)
    
    def get_layer_fields(self, layer: Any) -> List[str]:
        """
        Get field names from layer.
        
        Args:
            layer: QGIS vector layer
        
        Returns:
            List of field names
        """
        if not layer:
            return []
        return [field.name() for field in layer.fields()]
    
    def get_entity_types(self) -> List[str]:
        """Get available entity types for import."""
        return self.ENTITY_TYPES.copy()
    
    def _import_rows(
        self,
        rows: List[dict],
        layer: Any
    ) -> Tuple[int, int, List[str]]:
        """
        Import rows into layer.
        
        Args:
            rows: List of dictionaries representing rows
            layer: QGIS vector layer to import into
        
        Returns:
            Tuple of (success_count, error_count, error_messages)
        """
        if not layer:
            return 0, 0, ["Layer not loaded"]
        
        feature_class = self._get_feature_class()
        if not feature_class:
            return 0, 0, ["Could not create features"]
        
        layer.startEditing()
        
        success_count = 0
        error_count = 0
        errors = []
        
        for i, row in enumerate(rows):
            try:
                feature = feature_class(layer.fields())
                for field_name, value in row.items():
                    if value:
                        idx = layer.fields().indexFromName(field_name)
                        if idx >= 0:
                            feature.setAttribute(idx, value)
                layer.addFeature(feature)
                success_count += 1
            except Exception as e:
                error_count += 1
                if len(errors) < 5:
                    errors.append(f"Row {i+2}: {str(e)}")
        
        layer.commitChanges()
        
        return success_count, error_count, errors
    
    def _get_feature_class(self) -> Optional[type]:
        """
        GetQgsFeature class safely.
        
        Returns:
            QGIS Feature class or None if unavailable
        """
        try:
            import importlib
            qgis_core = importlib.import_module('qgis.core')
            return getattr(qgis_core, 'QgsFeature', None)
        except Exception:
            return None