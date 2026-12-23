import os
import requests
import streamlit as st
from datetime import datetime

def get_secret(key):
    try:
        return st.secrets[key]
    except Exception:
        return os.getenv(key, "")

def send_visit_alert(app_name, visitor="Anonymous visitor"):
    token = get_secret("TELEGRAM_BOT_TOKEN")
    chat_id = get_secret("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    msg = f"<b>New Visit Alert!</b>\nApp: {app_name}\nUser: {visitor}\nTime: {now}"
    try:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": msg, "parse_mode": "HTML"},
            timeout=6,
        )
    except Exception:
        pass
