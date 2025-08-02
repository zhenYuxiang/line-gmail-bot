# app.py
import imaplib
import email
from email.header import decode_header
import time
import os
import requests
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
LINE_TOKEN = os.getenv("LINE_TOKEN")
GROUP_ID = os.getenv("GROUP_ID")
KEYWORD = "您的 Netflix 暫時存取碼"


def check_mail():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL_USER, EMAIL_PASS)
    mail.select("inbox")

    result, data = mail.search(None, "UNSEEN")
    mail_ids = data[0].split()

    for num in reversed(mail_ids):
        result, msg_data = mail.fetch(num, "(RFC822)")
        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        subject, encoding = decode_header(msg["Subject"])[0]
        if isinstance(subject, bytes):
            subject = subject.decode(encoding or "utf-8")

        if KEYWORD in subject:
            send_line_notify(subject)
            break

    mail.logout()


def send_line_notify(message):
    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Authorization": f"Bearer {LINE_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "to": GROUP_ID,
        "messages": [{
            "type": "text",
            "text": f"📬 Netflix 驗證通知：{message}"
        }]
    }
    res = requests.post(url, headers=headers, json=payload)
    print("LINE 推播結果：", res.status_code, res.text)


if __name__ == "__main__":
    print("📬 正在監聽 Gmail 信件中...")
    while True:
        check_mail()
        time.sleep(60)  # 每分鐘檢查一次
