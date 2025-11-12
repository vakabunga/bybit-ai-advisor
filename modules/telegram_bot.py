from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from modules.advisor import Advisor
from modules.spot_history import SpotHistory
from modules.advisor.bybit_client import BybitClient
from modules.advisor.telegram_ui import send_exit_opportunity, handle_callback_query

bybit_api = BybitClient(api_key="YOUR_API_KEY", api_secret="YOUR_SECRET")
spot_history = SpotHistory()
advisor = Advisor(bybit_api, spot_history)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Я бот-советник по торговле. Используй /analyze для рекомендаций по портфелю."
    )

async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    opportunities = advisor.check_all_positions()
    if not opportunities:
        await update.message.reply_text("ℹ️ Возможностей для выхода не найдено")
        return
    for opp in opportunities:
        rec = opp['recommendation']
        await send_exit_opportunity(context.bot, chat_id, opp, rec)

def main():
    app = ApplicationBuilder().token("YOUR_TELEGRAM_BOT_TOKEN").build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(CallbackQueryHandler(handle_callback_query))
    app.run_polling()

if __name__ == "__main__":
    main()
