# modules/analyze.py

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from modules.notifications import send_telegram_notification

async def analyze_and_notify(advisor):
    """Анализ портфеля и отправка уведомлений через notifications.py"""
    # Получаем все возможности
    opportunities = advisor.check_all_positions()
    if not opportunities:
        print("ℹ️ Возможностей для выхода не найдено")
        return

    for opp in opportunities:
        # Формируем клавиатуру с вариантами действий
        keyboard = [
            [InlineKeyboardButton("✅ Закрыть 25%", callback_data=f"close25:{opp['symbol']}"),
             InlineKeyboardButton("🔄 Закрыть 50%", callback_data=f"close50:{opp['symbol']}"),
             InlineKeyboardButton("❌ Отклонить", callback_data=f"skip:{opp['symbol']}")]
        ]
        markup = InlineKeyboardMarkup(keyboard)
        msg = (
            f"🟢 <b>Найдена возможность выхода</b>\n\n"
            f"🪙 <b>{opp['ticker']}</b> ({opp['symbol']})\n"
            f"📊 <b>Средняя цена закупа:</b> ${opp['entry_price']:.4f}\n"
            f"💰 <b>Текущая цена:</b> ${opp['current_price']:.4f}\n"
            f"📈 <b>Изменение:</b> {opp['price_change']:+.2f}%\n"
            f"📉 <b>RSI</b>: {opp['rsi']}\n"
            f"⚡ <b>Score:</b> {opp['score']}/100\n\n"
            f"Причины: {', '.join(opp['triggers'])}\n\n"
            f"Что делаем?"
        )
        # Используем notifications.py для отправки
        send_telegram_notification(msg, reply_markup=markup.to_dict())
        print(f"📨 Уведомление отправлено: {opp['ticker']}")
