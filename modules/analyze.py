from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from modules.notifications import send_telegram_notification

async def analyze_and_notify(advisor, chat_id):
    """
    Анализирует портфель и отправляет рекомендации по выходу через Telegram.
    advisor: экземпляр класса Advisor.
    chat_id: идентификатор пользователя или группы.
    """
    opportunities = advisor.check_all_positions()
    if not opportunities:
        print("ℹ️ Возможностей для выхода не найдено")
        return

    for opp in opportunities:
        rec = opp["recommendation"]
        keyboard = [
            [
                InlineKeyboardButton("✅ Закрыть 25%", callback_data=f"close25:{opp['symbol']}"),
                InlineKeyboardButton("🔄 Закрыть 50%", callback_data=f"close50:{opp['symbol']}"),
                InlineKeyboardButton("❌ Отклонить", callback_data=f"skip:{opp['symbol']}")
            ]
        ]
        markup = InlineKeyboardMarkup(keyboard)
        msg = (
            f"🟢 Найдена возможность выхода\n\n"
            f"🪙 {opp['ticker']} ({opp['symbol']})\n"
            f"📊 Средняя цена закупа: ${opp['entry_price']:.4f}\n"
            f"💰 Текущая цена: ${opp['current_price']:.4f}\n"
            f"📉 PnL: {opp.get('pnl', 0):.2f}%\n"
            f"🔢 Score: {opp.get('score', 0):.1f}\n"
            f"🖇 Триггеры: {', '.join(opp.get('triggers', []))}\n\n"
            f"🧠 Рекомендация: {rec['note']}\n"
            f"Действие: {rec['action']}, доля позиции {rec['percentage']}%\n"
        )
        await send_telegram_notification(msg, reply_markup=markup, chat_id=chat_id)
