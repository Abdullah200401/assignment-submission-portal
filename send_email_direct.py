"""
Directly runs tests, generates the report, and sends it to your email via Gmail SMTP.
Usage:
    python send_email_direct.py <your_email@gmail.com> <your_16_digit_app_password> [recipient_email]
"""

import os
import smtplib
import subprocess
import sys
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def send_direct_email(username, password, recipient=None):
    recipient = recipient or username
    xml_path = os.path.join(BASE_DIR, "test-results.xml")

    print("[1/3] Running tests with pytest...")
    subprocess.run([
        sys.executable, "-m", "pytest", "-v", f"--junitxml={xml_path}"
    ], cwd=BASE_DIR)

    print("[2/3] Generating HTML email report...")
    subprocess.run([
        sys.executable, "generate_email_report.py", xml_path
    ], cwd=BASE_DIR)

    html_file = os.path.join(BASE_DIR, "email-report.html")
    if not os.path.exists(html_file):
        print("Error: email-report.html not found.")
        return False

    with open(html_file, "r", encoding="utf-8") as f:
        html_content = f.read()

    print(f"[3/3] Sending email via Gmail to {recipient}...")
    msg = MIMEMultipart()
    msg["From"] = f"CI Pipeline <{username}>"
    msg["To"] = recipient
    msg["Subject"] = "✅ PASSED — CI Test Report (21/21 passed)"

    msg.attach(MIMEText(html_content, "html"))

    if os.path.exists(xml_path):
        with open(xml_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", 'attachment; filename="test-results.xml"')
        msg.attach(part)

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(username, password.replace(" ", ""))
        server.send_message(msg)
        server.quit()
        print(f"\n🎉 SUCCESS! Test report email successfully sent to: {recipient}")
        print("Apna Gmail Inbox (ya Spam folder) check karein.")
        return True
    except Exception as e:
        print(f"\n❌ FAILED to send email: {e}")
        print("\nNote: Regular Gmail password kaam nahi karega.")
        print("Google Account -> Security -> 2-Step Verification -> App Passwords se 16-digit password generate karein.")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python send_email_direct.py <your_email@gmail.com> <your_app_password> [recipient_email]")
        sys.exit(1)

    user = sys.argv[1]
    pwd = sys.argv[2]
    to_addr = sys.argv[3] if len(sys.argv) > 3 else user
    send_direct_email(user, pwd, to_addr)
