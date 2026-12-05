# utils/notifications.py

import smtplib
from email.mime.text import MIMEText

def trigger_alert(title, message):
    # Simulate alert (can be expanded)
    print(f"[ALERT] {title}: {message}")

def send_email_alert(subject, body, recipient_email):
    sender_email = "your_email@example.com"
    sender_password = "your_app_password"  # Use an app password, not your main password

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = recipient_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
            print("Email sent successfully")
    except Exception as e:
        print("Error sending email:", e)
