# scripts/convert_portfolio_to_json.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from datetime import datetime

JSON_FILE = 'data/portfolio.json'

print("="*60)
print("📄 КОНВЕРТАЦИЯ ПОРТФЕЛЯ → JSON")
print("="*60)

# Ручной парсинг данных портфеля (только необходимые поля)
manual_data = [
    {'ticker': 'ATOM', 'amount': 120.88, 'avg_price': 6.9577},
    {'ticker': 'BTC', 'amount': 0.00289, 'avg_price': 197509.78},
    {'ticker': 'ARB', 'amount': 917.61, 'avg_price': 0.7155},
    {'ticker': 'ETH', 'amount': 0.05566, 'avg_price': 3592.78},
    {'ticker': 'MATIC', 'amount': 1086.45, 'avg_price': 0.4141},
    {'ticker': 'TWT', 'amount': 146.40, 'avg_price': 1.4016},
    {'ticker': 'DYDX', 'amount': 589.42, 'avg_price': 1.4355},
    {'ticker': 'OP', 'amount': 384.69, 'avg_price': 1.8278},
    {'ticker': 'TON', 'amount': 68.38, 'avg_price': 4.3867},
    {'ticker': 'WIF', 'amount': 239.39, 'avg_price': 1.6709},
    {'ticker': 'PEPE', 'amount': 16525080.0, 'avg_price': 0.00001512},
    {'ticker': 'JUP', 'amount': 266.91, 'avg_price': 0.9366},
    {'ticker': 'APT', 'amount': 32.36, 'avg_price': 9.2678},
    {'ticker': 'LDO', 'amount': 88.80, 'avg_price': 2.1974},
    {'ticker': 'NYM', 'amount': 1569.03, 'avg_price': 0.1276},
    {'ticker': 'SEI', 'amount': 339.68, 'avg_price': 0.6151},
    {'ticker': 'CYBER', 'amount': 41.73, 'avg_price': 4.9525},
    {'ticker': 'STRK', 'amount': 313.54, 'avg_price': 0.6755},
    {'ticker': 'ZETA', 'amount': 275.09, 'avg_price': 0.7786},
    {'ticker': 'MAVIA', 'amount': 222.10, 'avg_price': 1.4230},
    {'ticker': 'ALT', 'amount': 1180.46, 'avg_price': 0.1679},
    {'ticker': 'LOOKS', 'amount': 3106.37, 'avg_price': 0.06522},
    {'ticker': 'MANTA', 'amount': 182.16, 'avg_price': 1.1092},
    {'ticker': 'SUSHI', 'amount': 28.67, 'avg_price': 1.7440},
]

# Минимальная структура JSON
portfolio = {
    "last_updated": datetime.now().isoformat(),
    "coins": {}
}

# Формируем JSON
for coin in manual_data:
    ticker = coin['ticker']
    portfolio["coins"][ticker] = {
        "symbol": f"{ticker}/USDT",
        "amount": coin['amount'],
        "avg_buy_price_usd": coin['avg_price']
    }
    print(f"✅ {ticker:6s} - {coin['amount']:>12.2f} шт. @ ${coin['avg_price']:.6f}")

# Сохраняем JSON
with open(JSON_FILE, 'w', encoding='utf-8') as f:
    json.dump(portfolio, f, indent=2, ensure_ascii=False)

print()
print("="*60)
print(f"✅ Портфель сохранён: {JSON_FILE}")
print(f"📊 Монет в портфеле: {len(portfolio['coins'])}")
print("="*60)
