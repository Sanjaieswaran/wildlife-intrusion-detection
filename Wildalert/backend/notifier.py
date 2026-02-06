# notifier.py (helper module)
from pyfcm import FCMNotification
import requests, os

FCM_API_KEY = os.getenv("FCM_API_KEY")
push_service = FCMNotification(api_key=FCM_API_KEY)

def send_fcm(tokens, title, body, data=None):
    if not tokens: return {"success":0,"failure":0}
    return push_service.notify_multiple_devices(registration_ids=tokens,
                                                message_title=title,
                                                message_body=body,
                                                data_message=data or {})

# telegram fallback
TELEGRAM_BOT_TOKEN = os.getenv("TG_BOT_TOKEN")
TG_ADMIN_CHAT_ID = os.getenv("TG_ADMIN_CHAT_ID")  # group or admin id

def telegram_notify(text):
    if not TELEGRAM_BOT_TOKEN or not TG_ADMIN_CHAT_ID: return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TG_ADMIN_CHAT_ID, "text": text}
    try:
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        print("telegram error", e)

