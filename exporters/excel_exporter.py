"""
Excel Exporter.

Responsibility: Serialize data to Excel format.
Single Responsibility: Only handles Excel file writing.
"""

from typing import List, Tuple, Optional


class ExcelExporter:
    """Exports data to Excel format using openpyxl."""
    
    @staticmethod
    def export(file_path: str, headers: List[str], rows: List[List]) -> Tuple[bool, str]:
        """
        Export data to Excel file.
        
        Args:
            file_path: Path to output Excel file
            headers: Column headers
            rows: Data rows to export
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not file_path:
            return False, "No file path provided"
        
        try:
            import openpyxl
        except ImportError:
            return False, "openpyxl library required. Install with: pip install openpyxl"
        
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Data"
            
            for col_idx, header in enumerate(headers, start=1):
                ws.cell(row=1, column=col_idx, value=header)
            
            for row_idx, row_data in enumerate(rows, start=2):
                for col_idx, cell_value in enumerate(row_data, start=1):
                    ws.cell(row=row_idx, column=col_idx, value=cell_value)
            
            wb.save(file_path)
            return True, f"Exported to {file_path}"
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def generate_template(field_names: List[str]) -> List[List[str]]:
        """
        Generate Excel template from field names.
        
        Args:
            field_names: List of field names for template
        
        Returns:
            List of rows (first row is headers)
        """
        return [field_names]
    
    @staticmethod
    def save_template(file_path: str, field_names: List[str]) -> Tuple[bool, str]:
        """
        Save template to Excel file.
        
        Args:
            file_path: Path to save template
            field_names: List of field names
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not file_path:
            return False, "No file path provided"
        
        try:
            import openpyxl
        except ImportError:
            return False, "openpyxl library required. Install with: pip install openpyxl"
        
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Template"
            
            for col_idx, field_name in enumerate(field_names, start=1):
                ws.cell(row=1, column=col_idx, value=field_name)
            
            wb.save(file_path)
            return True, f"Template saved to {file_path}"
        except Exception as e:
            return False, str(e)