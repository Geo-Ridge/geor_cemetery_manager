"""
Report service for generating cemetery reports.

Responsibility: Generate reports from cemetery data.
Single Responsibility: Only handles report generation logic.
"""

from typing import List, Dict, Any, Optional, Tuple

from core.repository import get_feature_value
from exporters.csv_exporter import CsvExporter


class ReportService:
    """
    Service for generating reports from cemetery data.
    
    Responsibilities:
    - Generate occupancy statistics
    - Generate burial lists
    - Generate ownership certificates
    - Export to CSV
    - Generate import templates
    
    Single Reason to Change: Report generation requirements change.
    """
    
    def __init__(self) -> None:
        """Initialize with CSV exporter."""
        self._csv_exporter = CsvExporter()
    
    def generate_occupancy_report(self, gravesites_layer: Any) -> Optional[Dict[str, Any]]:
        """
        Generate occupancy statistics report.
        
        Args:
            gravesites_layer: QGIS vector layer for gravesites
        
        Returns:
            Dictionary with occupancy statistics or None if layer invalid
        """
        if not gravesites_layer:
            return None
        
        status_counts: Dict[str, int] = {}
        for feature in gravesites_layer.getFeatures():
            status = get_feature_value(feature, 'Status')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        total = sum(status_counts.values())
        occupied = status_counts.get('Occupied', 0)
        available = status_counts.get('Available', 0)
        sold = status_counts.get('Sold', 0)
        
        percentage = (occupied / total * 100) if total > 0 else 0
        
        return {
            'total': total,
            'available': available,
            'sold': sold,
            'occupied': occupied,
            'percentage': percentage,
            'status_counts': status_counts
        }
    
    def generate_burial_list(
        self,
        burial_layer: Any,
        cemetery_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate burial list report.
        
        Args:
            burial_layer: QGIS vector layer for burials
            cemetery_id: Optional cemetery ID to filter by
        
        Returns:
            List of burial record dictionaries
        """
        if not burial_layer:
            return []
        
        burials = []
        for feature in burial_layer.getFeatures():
            if cemetery_id and get_feature_value(feature, 'CemeteryID') != cemetery_id:
                continue
            
            burial = {
                'first_name': get_feature_value(feature, 'FirstName', ''),
                'last_name': get_feature_value(feature, 'LastName', ''),
                'date': get_feature_value(feature, 'DateBuried', ''),
                'id': feature.id()
            }
            burials.append(burial)
        
        return burials
    
    def generate_ownership_certificate(
        self,
        lot_layer: Any,
        lot_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        Generate ownership certificate for a lot.
        
        Args:
            lot_layer: QGIS vector layer for lots
            lot_id: ID of the lot to get certificate for
        
        Returns:
            Dictionary with lot ownership details or None if not found
        """
        if not lot_layer:
            return None
        
        for feature in lot_layer.getFeatures():
            if feature.id() == lot_id:
                return {
                    'lot_number': get_feature_value(feature, 'LotNumber', ''),
                    'block_id': get_feature_value(feature, 'BlockID', ''),
                    'owner_id': get_feature_value(feature, 'OwnerID', ''),
                    'id': feature.id()
                }
        
        return None
    
    def export_to_csv(
        self,
        file_path: str,
        headers: List[str],
        rows: List[List]
    ) -> Tuple[bool, str]:
        """
        Export data to CSV file.
        
        Args:
            file_path: Path to output CSV file
            headers: Column headers
            rows: Data rows to export
        
        Returns:
            Tuple of (success, message)
        """
        return self._csv_exporter.export(file_path, headers, rows)
    
    def generate_template(self, layer: Any) -> List[str]:
        """
        Generate CSV template from layer fields.
        
        Args:
            layer: QGIS vector layer
        
        Returns:
            List of field names
        """
        if not layer:
            return []
        
        return [field.name() for field in layer.fields()]
    
    def save_template(
        self,
        file_path: str,
        field_names: List[str]
    ) -> Tuple[bool, str]:
        """
        Save template to CSV file.
        
        Args:
            file_path: Path to save template
            field_names: List of field names
        
        Returns:
            Tuple of (success, message)
        """
        return self._csv_exporter.save_template(file_path, field_names)