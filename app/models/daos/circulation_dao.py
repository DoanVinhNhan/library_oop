from datetime import datetime
from app.models import db
from app.models.circulation import Loan, LoanStatus

class LoanDAO:
    def find_active_loan(self, item_barcode):
        return Loan.query.filter_by(
            item_barcode=item_barcode, 
            status=LoanStatus.ACTIVE
        ).first()

    def find_by_id(self, loan_id):
        return Loan.query.get(loan_id)

    def find_active_loans_by_member(self, member_id):
        return Loan.query.filter_by(
            member_id=member_id,
            status=LoanStatus.ACTIVE
        ).all()
        
    def find_overdue_loans(self, current_date):
        return Loan.query.filter(
            Loan.status == LoanStatus.ACTIVE,
            Loan.due_date < current_date
        ).all()

    def find_all_loans_by_member(self, member_id):
        return Loan.query.filter_by(member_id=member_id).order_by(Loan.loan_date.desc()).all()

    def save(self, loan):
        db.session.add(loan)
        db.session.commit()
        return loan


