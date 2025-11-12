# modules/notifications.py

import config
import requests

def send_telegram_notification(message, reply_markup=None):
    """
    Отправка текстового сообщения в Telegram (с опциональной кнопочной клавиатурой).
    reply_markup передавайте в формате dict (через to_dict() если используете Telegram InlineKeyboardMarkup).
    """
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_USER_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    response = requests.post(url, json=payload)
    if not response.ok:
        print(f"❌ Не удалось отправить уведомление в Telegram: {response.text}")
    return response

def send_admin_alert(message):
    # Можно поднять отдельный чат_id или прямо TELEGRAM_USER_ID
    send_telegram_notification(f"⚠️ <b>Админ-уведомление</b>:\n{message}")
