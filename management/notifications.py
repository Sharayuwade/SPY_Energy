import logging
from django.core.mail import get_connection, EmailMessage
from .models import SystemSetting
from twilio.rest import Client

logger = logging.getLogger(__name__)

def send_sms_notification(phone_number, body):
    """
    Sends an SMS using Twilio if configured and enabled,
    otherwise falls back to printing to the console/log.
    """
    if not phone_number:
        print("[SMS WARNING] No phone number provided, skipping SMS.")
        return False
        
    sys_settings = SystemSetting.get_settings()
    if sys_settings.sms_enabled and sys_settings.twilio_sid and sys_settings.twilio_token and sys_settings.twilio_phone:
        try:
            client = Client(sys_settings.twilio_sid, sys_settings.twilio_token)
            message = client.messages.create(
                body=body,
                from_=sys_settings.twilio_phone,
                to=phone_number
            )
            print(f"[SMS SENT SUCCESS] SID: {message.sid} to {phone_number}")
            return True
        except Exception as e:
            print(f"[SMS TWILIO FAILURE] Error: {e}")
            logger.error(f"Twilio error: {e}")
    
    # Fallback log print
    print(f"\n--- TWILIO SMS MOCK ---\nTo: {phone_number}\nMessage: {body}\n-----------------------\n")
    return False


def send_email_notification(to_email, subject, body):
    """
    Sends an email using database-configured SMTP settings if enabled,
    otherwise falls back to console printing.
    """
    if not to_email:
        print("[EMAIL WARNING] No target email provided, skipping Email.")
        return False
        
    sys_settings = SystemSetting.get_settings()
    if sys_settings.email_enabled and sys_settings.email_user and sys_settings.email_pass:
        try:
            connection = get_connection(
                host=sys_settings.email_host,
                port=sys_settings.email_port,
                username=sys_settings.email_user,
                password=sys_settings.email_pass,
                use_tls=True,
                fail_silently=False
            )
            email = EmailMessage(
                subject=subject,
                body=body,
                from_email=sys_settings.email_user,
                to=[to_email],
                connection=connection
            )
            email.send()
            print(f"[EMAIL SENT SUCCESS] to {to_email}")
            return True
        except Exception as e:
            print(f"[EMAIL SMTP FAILURE] Error: {e}")
            logger.error(f"SMTP error: {e}")
            
    # Fallback log print
    print(f"\n--- SMTP EMAIL MOCK ---\nTo: {to_email}\nSubject: {subject}\nBody: {body}\n-----------------------\n")
    return False
