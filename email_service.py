from flask_mail import Mail, Message
from flask import current_app, render_template
import threading

mail = Mail()

def send_async_email(app, msg):
    with app.app_context():
        mail.send(msg)

def send_email(subject, recipients, body, html=None):
    app = current_app._get_current_object()
    msg = Message(subject, recipients=recipients)
    msg.body = body
    if html:
        msg.html = html
    threading.Thread(target=send_async_email, args=(app, msg)).start()
    return True

def send_confirmation_email(registrant):
    subject = f"🎟️ Confirmation for Event Registration"
    
    # Render HTML email template
    html_content = render_template(
        'emails/confirmation.html',
        registrant=registrant,
        event_name="Your Amazing Event"
    )
    
    return send_email(subject, [registrant['email']], 
                     f"Thank you for registering, {registrant['first_name']}!", 
                     html_content)

def send_internal_notification(registrant):
    subject = f"📊 New Event Registration: {registrant['first_name']} {registrant['last_name']}"
    
    html_content = render_template(
        'emails/internal_notification.html',
        registrant=registrant
    )
    
    internal_email = current_app.config['MAIL_DEFAULT_SENDER']
    return send_email(subject, [internal_email], 
                     f"New registration from {registrant['email']}", 
                     html_content)

def send_reminder_email(registrant, days_until_event):
    subject = f"⏰ Reminder: Event in {days_until_event} day{'s' if days_until_event != 1 else ''}!"
    
    html_content = render_template(
        'emails/reminder.html',
        registrant=registrant,
        days_until_event=days_until_event
    )
    
    return send_email(subject, [registrant['email']], 
                     f"Friendly reminder about our upcoming event!", 
                     html_content)

def send_payment_confirmation(registrant, payment):
    subject = f"💰 Payment Confirmation for Event Registration"
    
    html_content = render_template(
        'emails/payment_confirmation.html',
        registrant=registrant,
        payment=payment
    )
    
    return send_email(subject, [registrant['email']], 
                     f"Payment confirmed for {registrant['first_name']} {registrant['last_name']}", 
                     html_content)