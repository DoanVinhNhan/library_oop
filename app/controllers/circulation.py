from flask import Blueprint, request, jsonify
from app.infrastructure.lending_facade import LendingFacade
from app.services.return_service import ReturnService
from app.controllers.decorators import role_required

circulation_bp = Blueprint('circulation', __name__, url_prefix='/circulation')
lending_facade = LendingFacade()
return_service = ReturnService()

@circulation_bp.route('/checkout', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def checkout():
    data = request.json
    loan, error = lending_facade.checkout_book(data.get('member_id'), data.get('barcode'))
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Checkout successful',
        'loan_id': loan.id,
        'due_date': loan.due_date.isoformat()
    }), 201

@circulation_bp.route('/checkin', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def checkin():
    data = request.json
    result, error = return_service.process_return(data.get('barcode'))
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': 'Return successful',
        'details': result
    }), 200

@circulation_bp.route('/hold', methods=['POST'])
@role_required('MEMBER', 'LIBRARIAN', 'ADMIN')
def place_hold():
    data = request.json
    hold, error = lending_facade.place_hold(data.get('member_id'), data.get('biblio_id'))
    
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': 'Hold placed successfully',
        'hold_id': hold.id,
        'queue_position': 1 # Simplified
    }), 201

@circulation_bp.route('/renew', methods=['POST'])
@role_required('MEMBER', 'LIBRARIAN')
def renew_book():
    data = request.json
    loan, error = lending_facade.renew_loan(data.get('loan_id'))
    
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': 'Renewed successfully',
        'new_due_date': loan.due_date.strftime('%Y-%m-%d')
    }), 200
