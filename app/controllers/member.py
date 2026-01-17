from flask import Blueprint, request, jsonify
from app.services.member_service import MemberService

member_bp = Blueprint('member', __name__, url_prefix='/member')
member_service = MemberService()

@member_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    # Basic validation of required fields
    required = ['username', 'password', 'email']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing required fields'}), 400
        
    member, error = member_service.register_member(data)
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({'message': 'Member registered successfully', 'id': member.id}), 201
