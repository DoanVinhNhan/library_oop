from flask import Blueprint, render_template, g, request
from app.models.catalog import Biblio
from app.models.circulation import Loan
from app.models.user import Member
from datetime import datetime

ui_bp = Blueprint('ui', __name__)

@ui_bp.route('/')
def home():
    if g.user:
        stats = {}
        my_loans = []

        if g.user.role == 'MEMBER':
            from app.models.daos.circulation_dao import LoanDAO
            my_loans = LoanDAO().find_all_loans_by_member(g.user.id)
        else:
            # Fetch Real Stats
            total_books = Biblio.query.count()
            total_members = Member.query.count()
            active_loans = Loan.query.filter_by(return_date=None).count()
            stats = {
                'books': total_books, 
                'members': total_members,
                'loans': active_loans
            }
            
            # Fetch Recent Activity (last 10 transactions)
            recent_loans = Loan.query.order_by(Loan.loan_date.desc()).limit(10).all()
            recent_activity = []
            for loan in recent_loans:
                activity_type = 'RETURN' if loan.return_date else 'CHECKOUT'
                timestamp = loan.return_date if loan.return_date else loan.loan_date
                
                # Get member name
                from app.models.daos.user_dao import MemberDAO
                member = MemberDAO().find_by_id(loan.member_id)
                member_name = member.full_name if member else 'Unknown'
                
                # Get book title
                from app.models.daos.catalog_dao import ItemDAO
                item = ItemDAO().find_by_barcode(loan.item_barcode)
                book_title = item.biblio.title if (item and item.biblio) else 'Unknown Book'
                
                # Details
                details = f"Barcode: {loan.item_barcode}"
                if loan.fine_amount and loan.fine_amount > 0:
                    details += f" | Fine: {loan.fine_amount:,.0f} VND"
                
                recent_activity.append({
                    'type': activity_type,
                    'timestamp': timestamp,
                    'member_name': member_name,
                    'book_title': book_title,
                    'details': details
                })
        
        return render_template('dashboard.html', 
                               current_user=g.user,
                               current_date=datetime.now().strftime("%Y-%m-%d"),
                               stats=stats,
                               my_loans=my_loans,
                               recent_activity=recent_activity if g.user.role in ['LIBRARIAN', 'ADMIN'] else [])
    else:
        return render_template('landing.html')

@ui_bp.route('/ui/catalog')
def catalog_page():
    return render_template('catalog.html', current_user=g.user)

@ui_bp.route('/ui/catalog/<int:biblio_id>')
def book_details(biblio_id):
    if not g.user:
        return render_template('landing.html') # Redirect or show error
        
    from app.models.daos.catalog_dao import BiblioDAO
    book = BiblioDAO().find_by_id(biblio_id)
    return render_template('book_details.html', current_user=g.user, book=book)

@ui_bp.route('/ui/circulation')
def circulation_page():
    # Double check permission, though checks are also in template or should be.
    # Decorator-based check is better for actions, but for page view 403 is fine.
    if not g.user or g.user.role not in ['LIBRARIAN', 'ADMIN']:
        return render_template('error.html', message="Unauthorized Access"), 403
    
    # Get ready holds for librarian view
    from app.services.hold_service import HoldService
    hold_service = HoldService()
    from app.models.daos.hold_dao import HoldDAO
    ready_holds = HoldDAO().get_ready_holds()
    
    return render_template('circulation.html', current_user=g.user, ready_holds=ready_holds)

@ui_bp.route('/ui/holds')
def holds_page():
    """Member holds page"""
    if not g.user:
        return render_template('error.html', message="Please login"), 401
    
    from app.services.hold_service import HoldService
    hold_service = HoldService()
    holds = hold_service.get_member_holds(g.user.id, active_only=False)
    
    return render_template('holds.html', holds=holds)

@ui_bp.route('/ui/members')
def members_page():
    if not g.user or g.user.role not in ['LIBRARIAN', 'ADMIN']:
        return "Unauthorized", 403
        
    from app.services.member_service import MemberService
    from app.services.member_fines_service import MemberFinesService
    
    # Get search query
    search_query = request.args.get('q', '').strip()
    
    member_service = MemberService()
    fines_service = MemberFinesService()
    
    # Get all members or filtered members
    if search_query:
        # Filter members by name, username, or email
        all_members = member_service.get_all_members()
        members = [
            m for m in all_members
            if search_query.lower() in (m.full_name or '').lower()
            or search_query.lower() in m.username.lower()
            or search_query.lower() in m.email.lower()
        ]
    else:
        members = member_service.get_all_members()
    
    # Calculate pending fines for each member
    members_with_fines = []
    for member in members:
        fines_data = fines_service.calculate_total_fines(member.id)
        # Add fines data as attributes to member object for template access
        member.pending_fines = fines_data['pending_fines']
        member.total_display_fines = fines_data['total_display']
        members_with_fines.append(member)
    
    return render_template('members.html', current_user=g.user, members=members_with_fines, search_query=search_query)

@ui_bp.route('/ui/admin')
def admin_page():
    if not g.user or g.user.role != 'ADMIN':
        return render_template('error.html', message="Unauthorized Access"), 403
    
    # Get Config
    from app.infrastructure.configuration_manager import ConfigurationManager
    cm = ConfigurationManager()
    settings = {
        'MAX_BOOKS_MEMBER': cm.get_setting('MAX_BOOKS_MEMBER', 5),
        'LOAN_PERIOD_MEMBER': cm.get_setting('LOAN_PERIOD_MEMBER', 14),
        'FINE_PER_DAY': cm.get_setting('FINE_PER_DAY', 1000.0)
    }

    # Basic Reports Data (for now)
    from app.models.circulation import Loan, LoanStatus
    overdue_count = Loan.query.filter(Loan.status == LoanStatus.ACTIVE, Loan.due_date < datetime.now()).count()
    
    return render_template('admin.html', current_user=g.user, settings=settings, overdue_count=overdue_count)

@ui_bp.route('/ui/manage/books')
def manage_books_page():
    if not g.user or g.user.role not in ['LIBRARIAN', 'ADMIN']:
        return "Unauthorized", 403
        
    query = request.args.get('q', '')
    
    from app.services.catalog_service import CatalogService
    svc = CatalogService()
    # Assuming search_books with empty query returns all (verified via dao.ilike('%%'))
    books = svc.search_books(query)
    
    return render_template('manage_books.html', current_user=g.user, books=books)

@ui_bp.route('/ui/admin/staff')
def staff_page():
    if not g.user or g.user.role != 'ADMIN':
        return render_template('error.html', message="Unauthorized Access"), 403
        
    from app.models.user import User
    # In real app, create StaffDAO or similar.
    # Here just query Users where role='LIBRARIAN'
    staff = User.query.filter_by(role='LIBRARIAN').all()
    return render_template('staff.html', current_user=g.user, staff=staff)

@ui_bp.route('/ui/admin/rules', methods=['POST'])
def update_rules():
    if not g.user or g.user.role != 'ADMIN':
        return "Unauthorized", 403
    
    from flask import redirect, url_for, flash
    from app.infrastructure.configuration_manager import ConfigurationManager
    
    cm = ConfigurationManager()
    try:
        cm.set_setting('MAX_BOOKS_MEMBER', request.form.get('max_books_member'))
        cm.set_setting('LOAN_PERIOD_MEMBER', request.form.get('loan_period_member'))
        cm.set_setting('FINE_PER_DAY', request.form.get('fine_per_day'))
        # flash('Rules updated successfully', 'success') # Need flash support in base.html
    except Exception as e:
        # flash(f'Error updating rules: {str(e)}', 'error')
        pass
        
    return redirect(url_for('ui.admin_page'))

@ui_bp.route('/ui/admin/reports/export')
def export_report():
    if not g.user or g.user.role != 'ADMIN':
        return "Unauthorized", 403
    
    report_type = request.args.get('type', 'financial')
    import csv
    from io import StringIO
    from flask import Response
    from datetime import datetime
    
    si = StringIO()
    cw = csv.writer(si)

    filename = f"report_{report_type}.csv"

    if report_type == 'financial':
        cw.writerow(['Date', 'Total Fines Collected (VND)', 'Number of Transactions'])
        
        # Calculate real fines from returned loans
        from app.models.circulation import Loan, LoanStatus
        
        # Get all returned loans with fines
        returned_loans = Loan.query.filter(
            Loan.status == LoanStatus.RETURNED,
            Loan.fine_amount > 0
        ).all()
        
        # Group by date
        from collections import defaultdict
        fines_by_date = defaultdict(lambda: {'total': 0, 'count': 0})
        
        for loan in returned_loans:
            date_key = loan.return_date.strftime('%Y-%m-%d') if loan.return_date else 'Unknown'
            fines_by_date[date_key]['total'] += loan.fine_amount
            fines_by_date[date_key]['count'] += 1
        
        # Write data
        total_fines = 0
        total_transactions = 0
        for date, data in sorted(fines_by_date.items()):
            cw.writerow([date, f"{data['total']:,.0f}", data['count']])
            total_fines += data['total']
            total_transactions += data['count']
        
        # Add summary row
        cw.writerow([''])
        cw.writerow(['TOTAL', f"{total_fines:,.0f}", total_transactions])
        
        filename = "financial_report.csv"
    
    elif report_type == 'top_books':
        cw.writerow(['Rank', 'Book Title', 'Total Loans'])
        
        # Real query
        from app.models import db
        from sqlalchemy import func
        from app.models.catalog import Biblio, BookItem
        from app.models.circulation import Loan

        results = db.session.query(Biblio.title, func.count(Loan.id)) \
            .join(BookItem, Biblio.items) \
            .join(Loan, BookItem.loans) \
            .group_by(Biblio.id) \
            .order_by(func.count(Loan.id).desc()) \
            .limit(20) \
            .all()
            
        for idx, (title, count) in enumerate(results, 1):
            cw.writerow([idx, title, count])
            
        filename = "top_circulation_report.csv"
    
    output = si.getvalue()
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename={filename}"}
    )
