import csv
import io
from abc import ABC, abstractmethod

class IExporter(ABC):
    @abstractmethod
    def export(self, data):
        """Returns bytes or string of exported file"""
        pass

class CSVExporter(IExporter):
    def export(self, data):
        output = io.StringIO()
        if not data:
            return ""
        keys = data[0].keys()
        writer = csv.DictWriter(output, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)
        return output.getvalue()

class ExcelExporter(IExporter):
    """Excel exporter using openpyxl"""
    
    def export(self, data):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill
        except ImportError:
            raise ImportError("openpyxl is required for Excel export. Install with: pip install openpyxl")
        
        if not data:
            return b""
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Report"
        
        # Get headers
        headers = list(data[0].keys())
        
        # Write headers with styling
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Write data
        for row_idx, item in enumerate(data, 2):
            for col_idx, header in enumerate(headers, 1):
                ws.cell(row=row_idx, column=col_idx, value=item.get(header, ''))
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Save to bytes
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        return output.getvalue()

class ExportFactory:
    @staticmethod
    def create_exporter(format_type):
        format_upper = format_type.upper()
        if format_upper == 'CSV':
            return CSVExporter()
        elif format_upper in ['EXCEL', 'XLSX', 'XLS']:
            return ExcelExporter()
        raise ValueError(f"Unsupported format: {format_type}")
