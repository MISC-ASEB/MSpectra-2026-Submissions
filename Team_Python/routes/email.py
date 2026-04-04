from flask import Blueprint, request, jsonify
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

email_bp = Blueprint("email", __name__)

SENDER_EMAIL = os.getenv("EMAIL")
SENDER_APP_PASSWORD = os.getenv("EMAIL_PASS")

@email_bp.route('/api/send-email', methods=['POST'])
def send_email():
    data = request.json

    recipient_email = data.get('to')
    subject = data.get('subject', "Interview Update")
    message = data.get('message', "")

    # 🔒 Basic validation
    if not recipient_email:
        return jsonify({"error": "Recipient email is required"}), 400

    # Build email
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = recipient_email
    msg['Subject'] = subject

    body = f"""
Hello,

{message}

Best regards,  
Haveloc AI Recruitment System
"""

    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(msg)
        server.quit()

        return jsonify({
            "status": "success",
            "message": f"Email sent to {recipient_email}"
        })

    except Exception as e:
        print("EMAIL ERROR:", e)
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500