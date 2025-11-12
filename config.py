# config.py

import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# ============================================
# BYBIT CONFIGURATION
# ============================================
BYBIT_API_KEY = os.getenv('BYBIT_API_KEY')
BYBIT_API_SECRET = os.getenv('BYBIT_API_SECRET')
BYBIT_TESTNET = os.getenv('BYBIT_TESTNET', 'True').lower() == 'true'

# ============================================
# TELEGRAM CONFIGURATION
# ============================================
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_USER_ID = int(os.getenv('TELEGRAM_USER_ID', 0))

# ============================================
# TRADING PARAMETERS
# ============================================
CHECK_INTERVAL_MINUTES = int(os.getenv('CHECK_INTERVAL_MINUTES', 5))
MIN_OPPORTUNITY_SCORE = int(os.getenv('MIN_OPPORTUNITY_SCORE', 50))
MAX_DAILY_TRADES = int(os.getenv('MAX_DAILY_TRADES', 5))

# Ограничения безопасности
MAX_POSITION_CLOSE_PERCENT = 50  # Максимум 50% за раз
MIN_POSITION_SIZE_USD = 10  # Минимальный размер для анализа

# ============================================
# ANALYSIS PARAMETERS
# ============================================
# Параметры для определения возможностей выхода
PRICE_PUMP_THRESHOLD = 5.0  # Рост цены на 5%+ = возможность
VOLUME_INCREASE_THRESHOLD = 1.5  # Объем в 1.5x выше среднего
RSI_OVERBOUGHT = 65  # RSI выше 65 = перекупленность

# ============================================
# LOGGING
# ============================================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'logs/advisor.log'

# ============================================
# VALIDATION
# ============================================
def validate_config():
    """Проверка, что все обязательные параметры заданы"""
    errors = []
    
    if not BYBIT_API_KEY:
        errors.append("BYBIT_API_KEY не установлен в .env")
    if not BYBIT_API_SECRET:
        errors.append("BYBIT_API_SECRET не установлен в .env")
    if not TELEGRAM_BOT_TOKEN:
        errors.append("TELEGRAM_BOT_TOKEN не установлен в .env")
    if TELEGRAM_USER_ID == 0:
        errors.append("TELEGRAM_USER_ID не установлен в .env")
    
    if errors:
        print("❌ ОШИБКИ КОНФИГУРАЦИИ:")
        for error in errors:
            print(f"  - {error}")
        return False
    
    print("✅ Конфигурация валидна")
    return True

if __name__ == "__main__":
    validate_config()
