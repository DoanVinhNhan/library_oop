"""
Report Controller - API endpoints for reports
"""
from flask import Blueprint, request, jsonify, make_response
from app.services.report_service import ReportService
from app.controllers.decorators import role_required

report_bp = Blueprint('report', __name__, url_prefix='/reports')
report_service = ReportService()

@report_bp.route('/overdue', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def get_overdue_report():
    """Get overdue loans report"""
    min_days = request.args.get('min_days', 0, type=int)
    report_data = report_service.generate_overdue_report(min_days)
    
    return jsonify({
        'report': report_data,
        'total': len(report_data)
    }), 200



@report_bp.route('/stats/charts', methods=['GET'])
@role_required('ADMIN')
def get_chart_data():
    """Get data for admin dashboard charts"""
    # Mock data for now (or implement real queries)
    # In a real app, use SQLAlchemy queries with group_by
    
    # 1. Monthly Loans (Last 6 months) - Mocked
    months = ['Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan']
    loans_data = [45, 52, 38, 65, 78, 90]
    
    # 2. Fines Status - Mocked or Simple Query
    # Real query:
    # paid = db.session.query(func.sum(Transaction.amount)).filter_by(type='PAYMENT').scalar() or 0
    # outstanding = db.session.query(func.sum(Member.total_fines)).scalar() or 0
    
    # For demo, using hardcoded relative values or simple randoms if DB empty
    fines_data = {
        'paid': 1500000,
        'outstanding': 500000
    }
    
    return jsonify({
        'loans': {'labels': months, 'data': loans_data},
        'fines': fines_data
    }), 200

@report_bp.route('/overdue/export', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def export_overdue_report():
    """Export overdue report to CSV"""
    min_days = request.args.get('min_days', 0, type=int)
    csv_content = report_service.export_overdue_to_csv(min_days)
    
    response = make_response(csv_content)
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=overdue_report.csv'
    
    return response

@report_bp.route('/overdue/statistics', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def get_overdue_statistics():
    """Get overdue statistics summary"""
    stats = report_service.get_overdue_statistics()
    return jsonify(stats), 200
