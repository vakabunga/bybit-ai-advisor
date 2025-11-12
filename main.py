import asyncio
import config
import ccxt

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram.ext import Application

from modules.advisor import Advisor
from modules.analyze import analyze_and_notify
from modules.bybit_api import BybitAPI
from modules.spot_history import SpotHistoryAnalyzer
from modules.telegram_bot import TelegramBot, register_command_handlers

# 1. Инициализация API/Bot компонентов
async def main():
    # Инициализация
    exchange = ccxt.bybit({
        'apiKey': config.BYBIT_API_KEY,
        'secret': config.BYBIT_API_SECRET,
        'enableRateLimit': True,
    })
    exchange.set_sandbox_mode(config.BYBIT_TESTNET)

    bybit_api = BybitAPI()
    spot_history = SpotHistoryAnalyzer(exchange)
    advisor = Advisor(bybit_api, spot_history)

    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    bot_logic = TelegramBot(bybit_api)
    register_command_handlers(app, bot_logic)

    # Планировщик только ТУТ!
    scheduler = AsyncIOScheduler()
    scheduler.add_job(analyze_and_notify, "interval", minutes=10, args=[advisor])
    scheduler.start()

    # Запуск Telegram Application
    await app.initialize()
    await app.start()
    await app.updater.start_polling(allowed_updates=None)

    # Для "вечного" запуска:
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
