import pytest
from datetime import datetime, timedelta
from app.models.user import Member
from app.models.circulation import Loan, LoanStatus
from app.models.catalog import BookItem
from app.services.member_fines_service import MemberFinesService
from app.models import db

class TestMemberFinesService:
    """
    Unit tests for MemberFinesService to verify pending fines calculation.
    """
    
    @pytest.fixture
    def fines_service(self):
        return MemberFinesService()
    
    @pytest.fixture
    def test_member(self, app):
        """Create a test member"""
        with app.app_context():
            member = Member(
                username='test_member',
                email='test@example.com',
                password_hash='hashed',
                full_name='Test Member',
                total_fines=0.0
            )
            db.session.add(member)
            db.session.commit()
            yield member
            # Cleanup
            db.session.delete(member)
            db.session.commit()
    
    def test_calculate_pending_fines_no_loans(self, app, fines_service, test_member):
        """Test that pending fines are 0 when member has no loans"""
        with app.app_context():
            pending = fines_service.calculate_pending_fines(test_member.id)
            assert pending == 0.0
    
    def test_calculate_pending_fines_no_overdue(self, app, fines_service, test_member):
        """Test that pending fines are 0 when member has active loans but none overdue"""
        with app.app_context():
            # Create an active loan that's not overdue
            loan = Loan(
                member_id=test_member.id,
                item_barcode='TEST-001',
                due_date=datetime.utcnow() + timedelta(days=7),  # Due in 7 days
                status=LoanStatus.ACTIVE
            )
            db.session.add(loan)
            db.session.commit()
            
            pending = fines_service.calculate_pending_fines(test_member.id)
            assert pending == 0.0
            
            # Cleanup
            db.session.delete(loan)
            db.session.commit()
    
    def test_calculate_pending_fines_one_overdue(self, app, fines_service, test_member):
        """Test pending fines calculation for one overdue loan"""
        with app.app_context():
            # Create an overdue loan (5 days overdue)
            loan = Loan(
                member_id=test_member.id,
                item_barcode='TEST-002',
                due_date=datetime.utcnow() - timedelta(days=5),
                status=LoanStatus.ACTIVE
            )
            db.session.add(loan)
            db.session.commit()
            
            pending = fines_service.calculate_pending_fines(test_member.id)
            
            # Default fine is 1000 VND per day, so 5 days = 5000 VND
            assert pending == 5000.0
            
            # Cleanup
            db.session.delete(loan)
            db.session.commit()
    
    def test_calculate_pending_fines_multiple_overdue(self, app, fines_service, test_member):
        """Test pending fines calculation for multiple overdue loans"""
        with app.app_context():
            # Create two overdue loans
            loan1 = Loan(
                member_id=test_member.id,
                item_barcode='TEST-003',
                due_date=datetime.utcnow() - timedelta(days=3),
                status=LoanStatus.ACTIVE
            )
            loan2 = Loan(
                member_id=test_member.id,
                item_barcode='TEST-004',
                due_date=datetime.utcnow() - timedelta(days=7),
                status=LoanStatus.ACTIVE
            )
            db.session.add_all([loan1, loan2])
            db.session.commit()
            
            pending = fines_service.calculate_pending_fines(test_member.id)
            
            # loan1: 3 days × 1000 = 3000
            # loan2: 7 days × 1000 = 7000
            # Total: 10000 VND
            assert pending == 10000.0
            
            # Cleanup
            db.session.delete(loan1)
            db.session.delete(loan2)
            db.session.commit()
    
    def test_calculate_total_fines(self, app, fines_service, test_member):
        """Test total fines calculation including stored and pending"""
        with app.app_context():
            # Set stored fines
            test_member.total_fines = 2000.0
            db.session.commit()
            
            # Create an overdue loan
            loan = Loan(
                member_id=test_member.id,
                item_barcode='TEST-005',
                due_date=datetime.utcnow() - timedelta(days=4),
                status=LoanStatus.ACTIVE
            )
            db.session.add(loan)
            db.session.commit()
            
            result = fines_service.calculate_total_fines(test_member.id)
            
            assert result['total_fines'] == 2000.0
            assert result['pending_fines'] == 4000.0
            assert result['total_display'] == 6000.0
            
            # Cleanup
            db.session.delete(loan)
            test_member.total_fines = 0.0
            db.session.commit()
    
    def test_get_overdue_loan_details(self, app, fines_service, test_member):
        """Test getting detailed information about overdue loans"""
        with app.app_context():
            # Create an overdue loan
            due_date = datetime.utcnow() - timedelta(days=3)
            loan = Loan(
                member_id=test_member.id,
                item_barcode='TEST-006',
                due_date=due_date,
                status=LoanStatus.ACTIVE
            )
            db.session.add(loan)
            db.session.commit()
            
            details = fines_service.get_overdue_loan_details(test_member.id)
            
            assert len(details) == 1
            assert details[0]['item_barcode'] == 'TEST-006'
            assert details[0]['days_overdue'] == 3
            assert details[0]['fine_amount'] == 3000.0
            
            # Cleanup
            db.session.delete(loan)
            db.session.commit()
