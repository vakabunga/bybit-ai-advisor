# modules/telegram_bot.py

from telegram import Update
from telegram.ext import CommandHandler, CallbackQueryHandler, ContextTypes

import config
from modules.bybit_api import BybitAPI

class TelegramBot:
    """Telegram бот для управления портфелем Bybit."""

    def __init__(self, bybit_api):
        self.bot_token = config.TELEGRAM_BOT_TOKEN
        self.allowed_user_id = config.TELEGRAM_USER_ID
        self.bybit = bybit_api

    def is_authorized(self, user_id: int) -> bool:
        """Проверка авторизации пользователя."""
        return user_id == self.allowed_user_id

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start."""
        user_id = update.effective_user.id

        if not self.is_authorized(user_id):
            await update.message.reply_text(
                "❌ Доступ запрещен.\n"
                f"Ваш ID: {user_id}\n"
                "Добавьте этот ID в файл .env"
            )
            return

        welcome_message = (
            "🤖 Добро пожаловать в Bybit AI Advisor!\n\n"
            "Я буду анализировать ваш портфель и предлагать оптимальные моменты для выхода из позиций.\n\n"
            "📋 Доступные команды:\n"
            "/status - Текущий статус портфеля\n"
            "/positions - Список открытых позиций\n"
            "/balance - Баланс счета\n"
            "/help - Список всех команд\n"
            "✅ Бот активирован и готов к работе!"
        )

        await update.message.reply_text(welcome_message)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help."""
        if not self.is_authorized(update.effective_user.id):
            return

        help_text = (
            "📖 КОМАНДЫ БОТА:\n\n"
            "🔹 Основные:\n"
            "/start - Запуск бота\n"
            "/help - Это сообщение\n"
            "/status - Общий статус портфеля\n"
            "🔹 Информация:\n"
            "/balance - Баланс счета\n"
            "/positions - Открытые позиции\n"
            "/pnl - Profit & Loss отчет\n"
            "🔹 Настройки:\n"
            "/settings - Текущие настройки\n"
            "/pause - Приостановить анализ\n"
            "/resume - Возобновить анализ\n"
            "🔹 Статистика:\n"
            "/history - История рекомендаций\n"
            "/stats - Статистика решений\n"
            "⚙️ Режим: TESTNET"
        )

        await update.message.reply_text(help_text)

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /status."""
        if not self.is_authorized(update.effective_user.id):
            return

        status_msg = await update.message.reply_text("⏳ Загружаю данные...")

        try:
            positions = self.bybit.get_positions()
            await status_msg.delete()

            if not positions:
                await update.message.reply_text("📊 Открытых позиций нет")
                return

            total_pnl = sum(float(pos.get('unrealizedPnl', 0)) for pos in positions)
            num_positions = len(positions)
            profitable = sum(1 for pos in positions if float(pos.get('unrealizedPnl', 0)) > 0)
            losing = num_positions - profitable

            status_message = (
                f"📊 СТАТУС ПОРТФЕЛЯ\n\n"
                f"Открыто позиций: {num_positions}\n"
                f"🟢 В прибыли: {profitable}\n"
                f"🔴 В убытке: {losing}\n\n"
                f"💰 Общий нереализованный PnL: ${total_pnl:,.2f}\n"
                f"{'📈 Портфель в прибыли!' if total_pnl >= 0 else '📉 Портфель в убытке'}\n"
                f"Используйте /positions для деталей"
            )

            await update.message.reply_text(status_message)

        except Exception as e:
            try:
                await status_msg.delete()
            except Exception:
                pass
            await update.message.reply_text(f"❌ Ошибка: {e}")

    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /balance."""
        if not self.is_authorized(update.effective_user.id):
            return

        status_msg = await update.message.reply_text("⏳ Загружаю баланс...")

        try:
            balance_text = self.bybit.format_balance_display()
            await status_msg.delete()
            await update.message.reply_text(balance_text)
        except Exception as e:
            try:
                await status_msg.delete()
            except Exception:
                pass
            await update.message.reply_text(f"❌ Ошибка: {e}")

    async def positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /positions."""
        if not self.is_authorized(update.effective_user.id):
            return

        status_msg = await update.message.reply_text("⏳ Загружаю позиции...")

        try:
            positions_text = self.bybit.format_positions_display()
            await status_msg.delete()
            await update.message.reply_text(positions_text)
        except Exception as e:
            try:
                await status_msg.delete()
            except Exception:
                pass
            await update.message.reply_text(f"❌ Ошибка: {e}")

    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик нажатий на inline-кнопки."""
        query = update.callback_query

        if not self.is_authorized(query.from_user.id):
            await query.answer("❌ Доступ запрещен")
            return

        # Подтверждаем получение callback (убирает "часики")
        await query.answer()

        # Парсим данные кнопки (формат: "action:symbol")
        data = query.data
        action, symbol = data.split(':', 1)

        if action == 'skip':
            # Отклонить предложение
            await query.edit_message_text(
                f"❌ Операция отклонена\n\n"
                f"Возможность по {symbol} пропущена."
            )
            print(f"🚫 Пользователь отклонил операцию: {symbol}")

        elif action.startswith('close'):
            # Извлекаем процент (close25 или close50)
            percent = int(action.replace('close', ''))

            # TODO: Здесь будет логика реального закрытия позиции через Bybit API
            await query.edit_message_text(
                f"⏳ Закрываю {percent}% позиции {symbol}...\n\n"
                f"⚠️ ВНИМАНИЕ: Функция закрытия позиций пока в разработке.\n"
                f"Для реального исполнения нужно:\n"
                f"1. Добавить права 'Trade' для API ключа\n"
                f"2. Реализовать логику размещения market ордеров\n\n"
                f"Сейчас это только симуляция."
            )
            print(f"📊 Запрос на закрытие {percent}% {symbol}")

        else:
            await query.answer("❌ Неизвестная команда")


# =============================
# Блок регистрации handler-ов
# =============================

def register_command_handlers(app, bot_logic):
    """Регистрирует обработчики команд и кнопок."""
    app.add_handler(CommandHandler("start", bot_logic.start_command))
    app.add_handler(CommandHandler("help", bot_logic.help_command))
    app.add_handler(CommandHandler("status", bot_logic.status_command))
    app.add_handler(CommandHandler("balance", bot_logic.balance_command))
    app.add_handler(CommandHandler("positions", bot_logic.positions_command))
    
    # ← ДОБАВЛЕНО: Обработчик inline-кнопок
    app.add_handler(CallbackQueryHandler(bot_logic.button_callback))
