from abc import ABC, abstractmethod

class ITemplateEngine(ABC):
    @abstractmethod
    def render(self, template_name, context):
        pass

class SimpleTemplateEngine(ITemplateEngine):
    def render(self, template_name, context):
        # In a real app, this would verify file existence and use jinja2 properly
        # checking against a templates folder.
        # For now, we simulate basic key-value replacement
        return f"Rendered [{template_name}] with {context}"

class EmailAdapter:
    """
    Adapter Pattern for sending emails.
    Wraps external SMTP lib (simulated here).
    """
    def send(self, to_addr, subject, body):
        print(f"--- Sending Email ---\nTo: {to_addr}\nSubject: {subject}\nBody: {body}\n-----------------------")
        return True

class NotificationService:
    """
    Service responsible for sending notifications.
    Could act as an Observer to other services.
    """
    def __init__(self):
        self.adapter = EmailAdapter()
        self.template_engine = SimpleTemplateEngine()

    def send_notification(self, user_email, type, context):
        subject = f"Library Notification: {type}"
        body = self.template_engine.render(type, context)
        self.adapter.send(user_email, subject, body)

    def notify_overdue(self, loan):
        self.send_notification(
            loan.member.email, 
            'OVERDUE_NOTICE', 
            {'title': loan.item_barcode, 'due': loan.due_date}
        )
