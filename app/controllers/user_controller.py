from flask import Blueprint, request, jsonify, g, render_template
from app.services.member_service import MemberService
from app.controllers.decorators import role_required, login_required

user_bp = Blueprint('user', __name__, url_prefix='/users')
member_service = MemberService()

@user_bp.route('/members', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def list_members():
    members = member_service.get_all_members()
    
    # Import fines service to calculate pending fines
    from app.services.member_fines_service import MemberFinesService
    fines_service = MemberFinesService()
    
    result = []
    for m in members:
        fines_data = fines_service.calculate_total_fines(m.id)
        result.append({
            'id': m.id,
            'username': m.username,
            'full_name': m.full_name,
            'email': m.email,
            'status': m.status,
            'total_fines': fines_data['total_fines'],
            'pending_fines': fines_data['pending_fines'],
            'total_display_fines': fines_data['total_display']
        })
    
    return jsonify(result), 200

@user_bp.route('/members/<int:member_id>/block', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def block_member(member_id):
    member, error = member_service.block_member(member_id)
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': f"Member status changed to {member.status}",
        'new_status': member.status
    }), 200

@user_bp.route('/members/<int:member_id>/pay_fine', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def pay_fine(member_id):
    data = request.json or {}
    amount = data.get('amount')  # None means pay all
    
    member, error = member_service.pay_fine(member_id, amount)
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': "Fine paid successfully",
        'total_fines': member.total_fines
    }), 200

@user_bp.route('/members/<int:member_id>/waive_fine', methods=['POST'])
@role_required('ADMIN')  # Admin only
def waive_fine(member_id):
    data = request.json
    amount = data.get('amount')
    reason = data.get('reason', '')
    
    if not amount:
        return jsonify({'error': 'Amount is required'}), 400
    
    member, error = member_service.waive_fine(
        member_id=member_id,
        amount=float(amount),
        reason=reason,
        waived_by_admin_id=g.user.id
    )
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': f"Waived {amount} VND successfully",
        'total_fines': member.total_fines
    }), 200

@user_bp.route('/members/<int:member_id>/transactions', methods=['GET'])
@role_required('LIBRARIAN', 'ADMIN')
def get_member_transactions(member_id):
    limit = request.args.get('limit', type=int)
    transactions = member_service.get_member_transactions(member_id, limit)
    
    return jsonify({
        'transactions': [t.to_dict() for t in transactions]
    }), 200

@user_bp.route('/settings/notifications', methods=['GET'])
# Assuming login_required is imported or defined elsewhere, e.g., from app.controllers.decorators
# For this example, let's assume it's available or add a placeholder import if needed.
# from app.controllers.decorators import login_required
# If not, this would cause an error. For now, I'll assume it's meant to be there.
# If it's not defined, the user would need to add it.
# For the purpose of this task, I will just add the code as provided.
# If login_required is not defined, it would need to be imported.
# from app.controllers.decorators import login_required, role_required
# Since role_required is already imported, login_required might be in the same file.
# I will add it to the existing import line.
@login_required
def notification_settings_page():
    return render_template('notification_settings.html')

@user_bp.route('/settings/notifications', methods=['POST'])
@login_required
def update_notification_settings():
    data = request.json or {}
    
    # Only members have these settings, but User is polymorphic
    # Assuming current_user is a Member or has these fields
    if not hasattr(g.user, 'notify_overdue'):
        return jsonify({'error': 'User type does not support notification settings'}), 400
        
    try:
        g.user.notify_overdue = data.get('notify_overdue', True)
        g.user.notify_hold_ready = data.get('notify_hold_ready', True)
        g.user.notify_due_soon = data.get('notify_due_soon', True)
        
        from app import db
        db.session.commit()
        
        return jsonify({'message': 'Settings updated'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/members', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def create_member():
    data = request.json
    # Validate required fields
    if not all(k in data for k in ('username', 'password', 'email', 'full_name')):
         return jsonify({'error': 'Missing required fields'}), 400
         
    member, error = member_service.register_member(data)
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': 'Member registered successfully',
        'id': member.id
    }), 201

@user_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    if not g.user:
        return jsonify({'error': 'Unauthorized'}), 401
        
    if request.method == 'GET':
        return jsonify({
            'username': g.user.username,
            'full_name': g.user.full_name,
            'email': g.user.email
        })
    
    # POST - Update Profile
    data = request.json
    # We should move this to service, but for speed:
    from app.models.daos.user_dao import AccountDAO
    from app.models.user import User
    
    # Update fields
    if 'full_name' in data:
        g.user.full_name = data['full_name']
    if 'email' in data:
        new_email = data['email']
        # Check email uniqueness if changed
        if new_email != g.user.email:
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user:
                return jsonify({'error': 'Email already in use by another account'}), 400
        g.user.email = new_email
        
    AccountDAO().save(g.user)
    return jsonify({'message': 'Profile updated successfully'}), 200

@user_bp.route('/staff', methods=['POST'])
@role_required('ADMIN')
def create_staff():
    data = request.json
    # Ensure role is LIBRARIAN
    data['role'] = 'LIBRARIAN'
    
    # Validate required fields
    if not all(k in data for k in ('username', 'password', 'email', 'full_name')):
         return jsonify({'error': 'Missing required fields'}), 400
         
    staff, error = member_service.register_member(data)
    if error:
        return jsonify({'error': error}), 400
        
    return jsonify({
        'message': 'Staff registered successfully',
        'id': staff.id
    }), 201

@user_bp.route('/change-password', methods=['POST'])
def change_password():
    """Change password for authenticated user"""
    if not g.user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    from app.services.password_reset_service import PasswordResetService
    
    data = request.json
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    
    if not current_password or not new_password:
        return jsonify({'error': 'Current password and new password are required'}), 400
    
    service = PasswordResetService()
    success, error = service.change_password(g.user.id, current_password, new_password)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({'message': 'Password changed successfully'}), 200
