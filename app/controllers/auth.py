from flask import Blueprint, request, jsonify
from app.services.auth_service import AuthService
from app.services.user_factory import UserFactory
from app.models.daos.user_dao import AccountDAO

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
auth_service = AuthService()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    session_id, error = auth_service.login(username, password)
    if error:
        return jsonify({'error': error}), 401
    
    return jsonify({'session_id': session_id, 'message': 'Login successful'}), 200

# Include a setup route to seed an admin user for initial access
@auth_bp.route('/setup', methods=['POST'])
def setup():
    dao = AccountDAO()
    if dao.find_by_username('admin'):
        return jsonify({'message': 'Admin already exists'}), 400
        
    pw = AuthService.hash_password('admin123')
    admin = UserFactory.create_user('ADMIN', username='admin', email='admin@lms.com', password_hash=pw, full_name='System Admin')
    dao.save(admin)
    return jsonify({'message': 'Admin created'}), 201

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request a password reset token"""
    from app.services.password_reset_service import PasswordResetService
    
    data = request.json
    email = data.get('email')
    
    if not email:
        return jsonify({'error': 'Email is required'}), 400
    
    service = PasswordResetService()
    token, error = service.request_reset(email)
    
    # Always return success to avoid revealing if email exists
    return jsonify({
        'message': 'If an account exists with this email, a password reset link has been sent.'
    }), 200

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password using a valid token"""
    from app.services.password_reset_service import PasswordResetService
    
    data = request.json
    token = data.get('token')
    new_password = data.get('new_password')
    
    if not token or not new_password:
        return jsonify({'error': 'Token and new password are required'}), 400
    
    service = PasswordResetService()
    success, error = service.reset_password(token, new_password)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({'message': 'Password reset successfully'}), 200
