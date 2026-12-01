import smtplib
from email.message import EmailMessage
import streamlit as st

def send_email_alert(manager_email, ticket_id, priority, risk, penalty):
    # ============================================================
    # 🔐 YOUR DETAILS
    # ============================================================
    sender_email = "slaviolation01@gmail.com"        
    app_password = "yhbf cdyv armv qthd"   # <--- PASTE HERE
    # ============================================================

    msg = EmailMessage()
    msg.set_content(f"""
🚨 HIGH RISK SLA ALERT 🚨

Ticket ID: {ticket_id}
Priority: {priority}
Risk Percentage: {risk}%
Estimated Penalty: ${penalty}

Action Required: Escalate immediately to prevent SLA breach!
""")
    msg['Subject'] = f"SLA Violation Alert - Ticket {ticket_id}"
    msg['From'] = sender_email
    msg['To'] = manager_email

    try:
        # Connects to Gmail's secure server
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
        st.success(f"✅ Email sent successfully to {manager_email}!")
    except Exception as e:
        st.error(f"❌ Email failed: {e}")