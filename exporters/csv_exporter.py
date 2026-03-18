"""
CSV Exporter.

Responsibility: Serialize data to CSV format.
Single Responsibility: Only handles CSV file writing.
"""

from typing import List, Tuple, Optional


class CsvExporter:
    """Exports data to CSV format."""
    
    @staticmethod
    def export(file_path: str, headers: List[str], rows: List[List]) -> Tuple[bool, str]:
        """
        Export data to CSV file.
        
        Args:
            file_path: Path to output CSV file
            headers: Column headers
            rows: Data rows to export
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not file_path:
            return False, "No file path provided"
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(','.join(headers) + '\n')
                for row in rows:
                    f.write(','.join(str(cell) for cell in row) + '\n')
            return True, f"Exported to {file_path}"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def generate_template(field_names: List[str]) -> str:
        """
        Generate CSV template from field names.
        
        Args:
            field_names: List of field names for template
        
        Returns:
            CSV formatted string with headers
        """
        return ','.join(field_names) + '\n'
    
    @staticmethod
    def save_template(file_path: str, field_names: List[str]) -> Tuple[bool, str]:
        """
        Save template to CSV file.
        
        Args:
            file_path: Path to save template
            field_names: List of field names
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not file_path:
            return False, "No file path provided"
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(','.join(field_names) + '\n')
            return True, f"Template saved to {file_path}"
        except Exception as e:
            return False, str(e)