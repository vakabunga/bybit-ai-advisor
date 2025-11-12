# scripts/collect_historical_data.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ccxt
import pandas as pd
from datetime import datetime
import time

# Создаём папки для данных
os.makedirs('data', exist_ok=True)

# Параметры анализа
START_DATE = '2024-08-01'
END_DATE = '2025-11-10'

# Список монет из реального портфеля
PORTFOLIO_COINS = [
    'ATOM/USDT', 'BTC/USDT', 'ARB/USDT', 'ETH/USDT', 'POL/USDT',
    'TWT/USDT', 'DYDX/USDT', 'OP/USDT', 'TON/USDT', 'WIF/USDT',
    'PEPE/USDT', 'JUP/USDT', 'APT/USDT', 'LDO/USDT', 'NYM/USDT',
    'SEI/USDT', 'CYBER/USDT', 'STRK/USDT', 'ZETA/USDT', 'MAVIA/USDT',
    'ALT/USDT', 'LOOKS/USDT', 'MANTA/USDT', 'SUSHI/USDT'
]

# Инициализация Bybit (публичный API, без ключей)
exchange = ccxt.bybit({
    'enableRateLimit': True,
})

def fetch_historical_data(symbol, start_date, end_date, timeframe='1d'):
    """Загрузка исторических данных"""
    start_ts = int(datetime.strptime(start_date, '%Y-%m-%d').timestamp() * 1000)
    end_ts = int(datetime.strptime(end_date, '%Y-%m-%d').timestamp() * 1000)
    
    all_candles = []
    current_ts = start_ts
    
    print(f"📥 Загрузка {symbol}...", end=' ')
    
    while current_ts < end_ts:
        try:
            candles = exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=current_ts, limit=1000)
            
            if not candles:
                break
            
            all_candles.extend(candles)
            current_ts = candles[-1][0] + 1
            
            time.sleep(exchange.rateLimit / 1000)
            
            if current_ts >= end_ts:
                break
                
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return None
    
    print(f"✅ {len(all_candles)} свечей")
    
    # Преобразуем в DataFrame
    df = pd.DataFrame(all_candles, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['date'] = pd.to_datetime(df['timestamp'], unit='ms')
    df = df[(df['timestamp'] >= start_ts) & (df['timestamp'] <= end_ts)]
    
    return df

def save_to_csv(df, symbol):
    """Сохранение в CSV"""
    safe_symbol = symbol.replace('/', '_')
    filename = f"data/{safe_symbol}_historical.csv"
    df.to_csv(filename, index=False)
    return filename

# Основной цикл загрузки
print("="*70)
print("📊 СБОР ИСТОРИЧЕСКИХ ДАННЫХ")
print(f"📅 Период: {START_DATE} → {END_DATE}")
print("="*70)
print()

successful = 0
failed = []

for symbol in PORTFOLIO_COINS:
    df = fetch_historical_data(symbol, START_DATE, END_DATE, '1d')
    
    if df is not None and len(df) > 0:
        filename = save_to_csv(df, symbol)
        successful += 1
    else:
        failed.append(symbol)
        print(f"   ⚠️ Не удалось загрузить {symbol}")
    
    time.sleep(0.5)  # Пауза между запросами

print()
print("="*70)
print(f"✅ Успешно загружено: {successful}/{len(PORTFOLIO_COINS)}")
if failed:
    print(f"❌ Не удалось загрузить: {', '.join(failed)}")
print("="*70)
print(f"\n💾 Данные сохранены в папке: data/")
