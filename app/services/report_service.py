from app.models.daos.analytics_dao import AnalyticsDAO
from app.services.export_factory import ExportFactory
from app.models.daos.circulation_dao import LoanDAO
from app.services.circulation_policy import StandardFineStrategy
from datetime import datetime
import csv
import io

class ReportService:
    def __init__(self):
        self.dao = AnalyticsDAO()
        self.loan_dao = LoanDAO()
        self.fine_strategy = StandardFineStrategy()

    def generate_top_books_report(self, export_format=None):
        data = self.dao.get_top_borrowed_books()
        
        if export_format:
            exporter = ExportFactory.create_exporter(export_format)
            return exporter.export(data)
        
        return data
    
    def generate_overdue_report(self, min_days_overdue=0):
        """Generate report of overdue books"""
        overdue_loans = self.loan_dao.find_overdue_loans()
        
        report_data = []
        now = datetime.utcnow()
        
        for loan in overdue_loans:
            days_overdue = (now - loan.due_date).days
            
            if days_overdue < min_days_overdue:
                continue
            
            estimated_fine = self.fine_strategy.calculate_fine(days_overdue)
            
            report_data.append({
                'loan_id': loan.id,
                'member_id': loan.member_id,
                'member_name': loan.member.full_name if loan.member else 'Unknown',
                'member_email': loan.member.email if loan.member else '',
                'book_title': loan.book_item.biblio.title if loan.book_item and loan.book_item.biblio else 'Unknown',
                'book_barcode': loan.item_barcode,
                'loan_date': loan.loan_date.strftime('%Y-%m-%d'),
                'due_date': loan.due_date.strftime('%Y-%m-%d'),
                'days_overdue': days_overdue,
                'estimated_fine': estimated_fine
            })
        
        report_data.sort(key=lambda x: x['days_overdue'], reverse=True)
        return report_data
    
    def export_overdue_to_csv(self, min_days_overdue=0):
        """Export overdue report to CSV"""
        report_data = self.generate_overdue_report(min_days_overdue)
        
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=[
            'loan_id', 'member_name', 'member_email', 'book_title', 
            'book_barcode', 'loan_date', 'due_date', 'days_overdue', 'estimated_fine'
        ])
        
        writer.writeheader()
        writer.writerows(report_data)
        
        return output.getvalue()
    
    def get_overdue_statistics(self):
        """Get summary statistics for overdue loans"""
        report_data = self.generate_overdue_report()
        
        if not report_data:
            return {
                'total_overdue': 0,
                'total_estimated_fines': 0,
                'avg_days_overdue': 0,
                'max_days_overdue': 0
            }
        
        total_fines = sum(item['estimated_fine'] for item in report_data)
        total_days = sum(item['days_overdue'] for item in report_data)
        
        return {
            'total_overdue': len(report_data),
            'total_estimated_fines': total_fines,
            'avg_days_overdue': total_days / len(report_data) if report_data else 0,
            'max_days_overdue': max(item['days_overdue'] for item in report_data)
        }
