import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.infrastructure.offline_sync import OfflineController
from app.services.fine_service import FineService
from app.controllers.decorators import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
offline_ctrl = OfflineController()
fine_service = FineService()

@admin_bp.route('/sync', methods=['POST'])
@role_required('ADMIN')
def sync_offline():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filename = secure_filename(file.filename)
    # Save temp
    filepath = os.path.join('/tmp', filename) 
    file.save(filepath)
    
    result = offline_ctrl.process_file(filepath)
    return jsonify({'message': result}), 200

@admin_bp.route('/payment', methods=['POST'])
@role_required('ADMIN')
def pay_fine():
    data = request.json
    err = fine_service.pay_fine(data['member_id'], float(data['amount']))
    if err:
        return jsonify({'error': err}), 400
    return jsonify({'message': 'Payment successful'}), 200
