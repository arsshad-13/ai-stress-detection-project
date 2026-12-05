import streamlit as st
import smtplib
from email.mime.text import MIMEText

def trigger_alert(title, message):
    st.error(f"{title}\n\n{message}")

def send_email_alert(subject, body, recipient_email):
    try:
        sender_email = "your_email@example.com"     # Replace with your email
        sender_password = "your_email_password"     # Replace with your password
        smtp_server = "smtp.gmail.com"
        smtp_port = 587

        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()

        print("Email sent successfully.")

    except Exception as e:
        print(f"Error sending email: {e}")
