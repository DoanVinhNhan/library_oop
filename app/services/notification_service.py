"""
Notification Service - Handles email notifications
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

class NotificationService:
    """Service for sending notifications"""
    
    def __init__(self):
        # SMTP Configuration from environment variables
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.from_email = os.getenv('FROM_EMAIL', 'library@example.com')
        
        # Check if SMTP is configured
        self.smtp_enabled = bool(self.smtp_username and self.smtp_password)
    
    def send_email(self, to_email, subject, body_html):
        """
        Send an email
        
        Args:
            to_email: Recipient email
            subject: Email subject
            body_html: HTML body content
        """
        if not self.smtp_enabled:
            # Fallback to console logging if SMTP not configured
            print(f"[EMAIL] To: {to_email}")
            print(f"[EMAIL] Subject: {subject}")
            print(f"[EMAIL] Body: {body_html[:200]}...")
            return True
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach HTML body
            html_part = MIMEText(body_html, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"[EMAIL ERROR] Failed to send email: {e}")
            return False
    
    def notify_overdue(self, loan):
        """Send overdue notification"""
        # Check preference
        if hasattr(loan.member, 'notify_overdue') and not loan.member.notify_overdue:
            return False
            
        subject = "Library: Overdue Book Reminder"
        
        try:
            from flask import render_template, url_for
            body = render_template('email/overdue.html',
                member_name=loan.member.full_name,
                title=loan.book_item.biblio.title,
                due_date=loan.due_date.strftime('%Y-%m-%d'),
                days_overdue=(datetime.utcnow() - loan.due_date).days,
                fine_amount=getattr(loan, 'fine_amount', 0) or 0,
                login_url=url_for('auth.login', _external=True),
                settings_url=url_for('user.notification_settings_page', _external=True)
            )
        except Exception:
            # Fallback if template rendering fails (e.g. outside request context)
            body = f"Book '{loan.book_item.biblio.title}' is overdue since {loan.due_date.strftime('%Y-%m-%d')}."
            
        return self.send_email(loan.member.email, subject, body)
    
    def notify_hold_ready(self, hold):
        """Send hold ready notification"""
        # Check preference
        if hasattr(hold.member, 'notify_hold_ready') and not hold.member.notify_hold_ready:
            return False

        subject = "Library: Your Hold is Ready for Pickup"
        
        try:
            from flask import render_template, url_for
            body = render_template('email/hold_ready.html',
                member_name=hold.member.full_name,
                title=hold.biblio.title,
                author=hold.biblio.author,
                expiry_date=hold.expiry_date.strftime('%Y-%m-%d'),
                holds_url=url_for('circulation.my_holds', _external=True),
                settings_url=url_for('user.notification_settings_page', _external=True)
            )
        except Exception:
             body = f"Hold for '{hold.biblio.title}' is ready for pickup until {hold.expiry_date.strftime('%Y-%m-%d')}."

        return self.send_email(hold.member.email, subject, body)
    
    def notify_due_soon(self, loan, days_until_due):
        """Send due soon notification"""
        # Check preference
        if hasattr(loan.member, 'notify_due_soon') and not loan.member.notify_due_soon:
            return False

        subject = "Library: Book Due Soon"
        
        try:
            from flask import render_template, url_for
            body = render_template('email/due_soon.html',
                member_name=loan.member.full_name,
                title=loan.book_item.biblio.title,
                due_date=loan.due_date.strftime('%Y-%m-%d'),
                days_until_due=days_until_due,
                login_url=url_for('auth.login', _external=True),
                settings_url=url_for('user.notification_settings_page', _external=True)
            )
        except Exception:
            body = f"Book '{loan.book_item.biblio.title}' is due in {days_until_due} days."

        return self.send_email(loan.member.email, subject, body)
