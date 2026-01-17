from datetime import timedelta

from app.infrastructure.configuration_manager import ConfigurationManager

class CirculationPolicy:
    # Defaults in case config is missing
    DEFAULT_MAX_BOOKS = {'MEMBER': 5, 'LIBRARIAN': 10}
    DEFAULT_LOAN_PERIOD = {'MEMBER': 14, 'LIBRARIAN': 30}
    DEFAULT_FINE = 1000.0

    @staticmethod
    def is_eligible_for_loan(member, active_loans_count):
        cm = ConfigurationManager()
        # Key format example: MAX_BOOKS_MEMBER
        default_limit = CirculationPolicy.DEFAULT_MAX_BOOKS.get(member.role, 5)
        limit = int(cm.get_setting(f'MAX_BOOKS_{member.role}', default_limit))
        
        if active_loans_count >= limit:
            return False, f"Loan limit reached ({limit})"
        if member.total_fines > 0:
            return False, "Process outstanding fines first"
        return True, None

    @staticmethod
    def get_due_date(member_role):
        cm = ConfigurationManager()
        default_days = CirculationPolicy.DEFAULT_LOAN_PERIOD.get(member_role, 14)
        days = int(cm.get_setting(f'LOAN_PERIOD_{member_role}', default_days))
        return datetime.utcnow() + timedelta(days=days)

from abc import ABC, abstractmethod

class FineCalculationStrategy(ABC):
    @abstractmethod
    def calculate_fine(self, days_overdue):
        pass

class StandardFineStrategy(FineCalculationStrategy):
    
    def calculate_fine(self, days_overdue):
        if days_overdue <= 0:
            return 0.0
        
        cm = ConfigurationManager()
        fine_per_day = float(cm.get_setting('FINE_PER_DAY', CirculationPolicy.DEFAULT_FINE))
        return days_overdue * fine_per_day
