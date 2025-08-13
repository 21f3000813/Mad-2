from celery import Celery
from celery.schedules import crontab
import os
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import json
import requests

# Initialize Celery
celery_app = Celery('parking_app')
celery_app.conf.update(
    broker_url=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    result_backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
    timezone='Asia/Kolkata',  # Indian timezone
    enable_utc=True,
    beat_schedule={
        'daily-user-reminders': {
            'task': 'celery_tasks.reminders.send_daily_reminders',
            'schedule': crontab(hour=18, minute=0),  # Daily at 6 PM IST
        },
        'monthly-activity-reports': {
            'task': 'celery_tasks.reports.send_monthly_reports',
            'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of every month at 9 AM
        },
    }
)

def send_email(to_email, subject, html_content, text_content=None, attachments=None):
    """Send email using SMTP"""
    try:
        smtp_server = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('MAIL_PORT', 587))
        smtp_username = os.getenv('MAIL_USERNAME')
        smtp_password = os.getenv('MAIL_PASSWORD')
        
        if not smtp_username or not smtp_password:
            print("Email credentials not configured")
            return False
        
        # Create message
        message = MIMEMultipart('alternative')
        message['From'] = smtp_username
        message['To'] = to_email
        message['Subject'] = subject
        
        # Add text content
        if text_content:
            text_part = MIMEText(text_content, 'plain')
            message.attach(text_part)
        
        # Add HTML content
        html_part = MIMEText(html_content, 'html')
        message.attach(html_part)
        
        # Add attachments
        if attachments:
            for attachment in attachments:
                with open(attachment['file_path'], 'rb') as file:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(file.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {attachment["filename"]}'
                    )
                    message.attach(part)
        
        # Send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_username, smtp_password)
        text = message.as_string()
        server.sendmail(smtp_username, to_email, text)
        server.quit()
        
        return True
        
    except Exception as e:
        print(f"Failed to send email: {str(e)}")
        return False

def send_google_chat_notification(webhook_url, message):
    """Send notification to Google Chat"""
    try:
        payload = {
            'text': message
        }
        response = requests.post(webhook_url, json=payload)
        return response.status_code == 200
    except Exception as e:
        print(f"Failed to send Google Chat notification: {str(e)}")
        return False

def send_sms_notification(phone_number, message):
    """Send SMS notification (placeholder for SMS service integration)"""
    try:
        # This is a placeholder for SMS service integration
        # You would integrate with services like Twilio, AWS SNS, etc.
        print(f"SMS to {phone_number}: {message}")
        return True
    except Exception as e:
        print(f"Failed to send SMS: {str(e)}")
        return False
