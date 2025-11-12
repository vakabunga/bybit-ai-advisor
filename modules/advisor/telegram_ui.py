from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import CallbackContext

def build_exit_keyboard(symbol):
    """
    Формирует клавиатуру для выбора действия по выходу из позиции.
    """
    keyboard = [
        [
            InlineKeyboardButton("✅ Закрыть 25%", callback_data=f"close25:{symbol}"),
            InlineKeyboardButton("🔄 Закрыть 50%", callback_data=f"close50:{symbol}"),
            InlineKeyboardButton("📤 Закрыть 100%", callback_data=f"close100:{symbol}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"skip:{symbol}")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

async def send_exit_opportunity(bot, chat_id, opp, recommendation):
    """
    Отправляет пользователю предложение по выходу с клавиатурой выбора.
    opp — dict анализа позиции
    recommendation — dict бизнес-стратегии выхода
    """
    msg = (
        f"🟢 Найдена возможность выхода\n\n"
        f"🪙 {opp['ticker']} ({opp['symbol']})\n"
        f"📊 Средняя цена закупа: ${opp['entry_price']:.4f}\n"
        f"💰 Текущая цена: ${opp['current_price']:.4f}\n"
        f"📉 PnL: {opp.get('pnl', 0):.2f}%\n"
        f"🔢 Score: {opp.get('score', 0):.1f}\n"
        f"🖇 Триггеры: {', '.join(opp.get('triggers', []))}\n\n"
        f"🧠 Рекомендация: {recommendation['note']}\n"
        f"Действие: {recommendation['action']}, доля позиции {recommendation['percentage']}%\n"
    )
    markup = build_exit_keyboard(opp['symbol'])
    await bot.send_message(chat_id=chat_id, text=msg, reply_markup=markup)

def handle_callback_query(update: Update, context: CallbackContext):
    """
    Обработка нажатия кнопок выхода из позиции.
    """
    query = update.callback_query
    data = query.data.split(':')
    action, symbol = data[0], data[1]

    # Пример реакции — действия следует интегрировать с бизнес-логикой
    if action == "close25":
        # Здесь вызвать функцию выхода на 25%
        query.answer("Запрос на выход 25% принят.")
    elif action == "close50":
        # Функция выхода на 50%
        query.answer("Запрос на выход 50% принят.")
    elif action == "close100":
        query.answer("Запрос на выход 100% принят.")
    elif action == "skip":
        query.answer("Заявка отклонена.")
    else:
        query.answer("Неизвестное действие.")

    query.edit_message_reply_markup(None)  # убираем клавиатуру после выбора

# Обработка ошибок (по желанию)
def handle_error(update: Update, context: CallbackContext):
    print(f"Ошибка Telegram: {context.error}")
