# scripts/portfolio_analysis.py

import sys
import os

# Добавляем корневую папку проекта в путь поиска модулей
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import ccxt

from modules.bybit_api import BybitAPI

# Инициализация
exchange = ccxt.bybit({
    'apiKey': config.BYBIT_API_KEY,
    'secret': config.BYBIT_API_SECRET,
    'enableRateLimit': True,
})
exchange.set_sandbox_mode(config.BYBIT_TESTNET)

bybit_api = BybitAPI()

# Получаем текущие позиции
positions = bybit_api.get_spot_positions()

print("🔍 Монеты в вашем портфеле:\n")
coins = []
for pos in positions:
    symbol = pos['symbol']
    coin = symbol.split('/')[0]
    coins.append(coin)
    print(f"  - {coin} ({symbol})")

print(f"\n📋 Всего монет для анализа: {len(coins)}")
print(f"Список: {', '.join(coins)}")
