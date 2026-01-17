import threading
import time
from datetime import datetime
from app.infrastructure.notification_service import NotificationService
from app.models.daos.circulation_dao import LoanDAO

class DailyJobScheduler:
    """
    Simple background scheduler to run daily tasks.
    """
    def __init__(self, app_context_provider):
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run_loop)
        self.app_context_provider = app_context_provider

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._thread.join()

    def _run_loop(self):
        while not self._stop_event.is_set():
            # Check if it's time to run (e.g., 00:00). 
            # For demo, we just run once and sleep long.
            self.run_daily_tasks()
            # Sleep 24h: 86400
            self._stop_event.wait(86400)

    def run_daily_tasks(self):
        print(f"[{datetime.now()}] Running Daily Inspector...")
        # Need application context to access DB
        if self.app_context_provider:
             with self.app_context_provider():
                 self._inspect_overdue()

    def _inspect_overdue(self):
        dao = LoanDAO()
        loans = dao.find_overdue_loans(datetime.utcnow())
        notifier = NotificationService()
        
        # Import fine calculation service
        from app.services.circulation_policy import StandardFineStrategy
        from app.models import db
        
        fine_strategy = StandardFineStrategy()
        now = datetime.utcnow()
        
        print(f"Found {len(loans)} overdue loans.")
        
        # Track members we've already updated to avoid duplicate updates
        updated_members = set()
        
        for loan in loans:
            # Calculate fine for this loan
            days_overdue = (now - loan.due_date).days
            current_fine = fine_strategy.calculate_fine(days_overdue)
            
            # Update member's total fines if not already updated today
            if loan.member_id not in updated_members:
                # Calculate total pending fines for this member
                from app.services.member_fines_service import MemberFinesService
                fines_service = MemberFinesService()
                pending_fines = fines_service.calculate_pending_fines(loan.member_id)
                
                # Update member's total_fines to include pending fines
                # Note: This accumulates pending fines. When book is returned,
                # the return service will add the final fine amount.
                # To avoid double-counting, we store pending separately or
                # we can just update the display logic. For now, we'll just
                # ensure the member object has the latest pending amount.
                # Actually, let's NOT update total_fines here to avoid confusion.
                # Instead, we'll rely on the UI to show pending + stored fines.
                
                updated_members.add(loan.member_id)
            
            # Send notification
            notifier.notify_overdue(loan)
        
        # Commit any changes
        db.session.commit()
