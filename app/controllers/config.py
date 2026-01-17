from flask import Blueprint, jsonify, Response
from app.services.report_service import ReportService
from app.infrastructure.configuration_manager import ConfigurationManager

config_bp = Blueprint('config', __name__, url_prefix='/admin')
report_service = ReportService()
config_man = ConfigurationManager()

@config_bp.route('/report/top-books', methods=['GET'])
def get_top_books():
    export = 'CSV' # Hardcoded validation for now
    csv_data = report_service.generate_top_books_report('CSV')
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=top_books.csv"}
    )

@config_bp.route('/config', methods=['GET', 'POST'])
def manage_config():
    if request.method == 'POST':
        # Stub: Update logic
        return jsonify({'message': 'Config updated'}), 200
    
    return jsonify(config_man.get_all_settings()), 200
