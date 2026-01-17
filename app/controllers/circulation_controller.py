"""
Circulation Controller - Handles circulation-related API endpoints
Includes checkout, checkin, renew, and holds
"""
from flask import Blueprint, request, jsonify, g
from app.services.hold_service import HoldService
from app.services.auth import role_required

circulation_bp = Blueprint('circulation', __name__, url_prefix='/circulation')
hold_service = HoldService()

# ============================================================================
# HOLD ENDPOINTS
# ============================================================================

@circulation_bp.route('/holds', methods=['POST'])
@role_required('MEMBER', 'LIBRARIAN', 'ADMIN')
def request_hold():
    """Request a hold for a book"""
    data = request.json
    biblio_id = data.get('biblio_id')
    
    if not biblio_id:
        return jsonify({'error': 'biblio_id is required'}), 400
    
    # Members can only request holds for themselves
    member_id = g.user.id
    
    hold, error = hold_service.request_hold(member_id, biblio_id)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Hold request placed successfully',
        'hold': hold.to_dict()
    }), 201


@circulation_bp.route('/holds/<int:hold_id>', methods=['DELETE'])
@role_required('MEMBER', 'LIBRARIAN', 'ADMIN')
def cancel_hold(hold_id):
    """Cancel a hold"""
    # Members can only cancel their own holds
    member_id = g.user.id if g.user.role == 'MEMBER' else None
    
    hold, error = hold_service.cancel_hold(hold_id, member_id)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Hold cancelled successfully',
        'hold': hold.to_dict()
    }), 200


@circulation_bp.route('/holds/my', methods=['GET'])
@role_required('MEMBER', 'LIBRARIAN', 'ADMIN')
def get_my_holds():
    """Get current user's holds"""
    active_only = request.args.get('active_only', 'true').lower() == 'true'
    
    holds = hold_service.get_member_holds(g.user.id, active_only)
    
    return jsonify({
        'holds': [h.to_dict() for h in holds]
    }), 200


@circulation_bp.route('/holds/biblio/<int:biblio_id>', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def get_biblio_holds(biblio_id):
    """Get all holds for a specific book (Librarian/Admin only)"""
    holds = hold_service.get_biblio_holds(biblio_id)
    
    return jsonify({
        'biblio_id': biblio_id,
        'holds': [h.to_dict() for h in holds],
        'total_holds': len(holds)
    }), 200


@circulation_bp.route('/holds/<int:hold_id>/fulfill', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def fulfill_hold(hold_id):
    """Mark hold as fulfilled when checking out to holder"""
    hold, error = hold_service.fulfill_hold(hold_id)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Hold fulfilled successfully',
        'hold': hold.to_dict()
    }), 200


@circulation_bp.route('/holds/statistics', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def get_hold_statistics():
    """Get hold statistics"""
    stats = hold_service.get_hold_statistics()
    
    return jsonify(stats), 200
