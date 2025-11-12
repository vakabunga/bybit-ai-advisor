# modules/bybit_api.py

import ccxt
import pandas as pd
from datetime import datetime
import sys
import os

# Добавляем корневую папку в путь для импорта config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class BybitAPI:
    """Класс для работы с Bybit API"""
    
    def __init__(self):
        """Инициализация подключения к Bybit"""
        try:
            self.exchange = ccxt.bybit({
                'apiKey': config.BYBIT_API_KEY,
                'secret': config.BYBIT_API_SECRET,
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'future',  # 'spot' или 'future'
                }
            })
            
            # Использовать testnet если включено
            if config.BYBIT_TESTNET:
                self.exchange.set_sandbox_mode(True)
                print("🧪 Режим TESTNET активирован")
            else:
                print("⚠️  Режим PRODUCTION активирован")
            
            print("✅ Подключение к Bybit установлено")
            
        except Exception as e:
            print(f"❌ Ошибка подключения к Bybit: {e}")
            raise
    
    def test_connection(self):
        """Проверка подключения"""
        try:
            # Получаем баланс для проверки
            balance = self.exchange.fetch_balance()
            print("✅ Тест подключения успешен")
            return True
        except Exception as e:
            print(f"❌ Тест подключения не пройден: {e}")
            return False
    
    def get_balance(self):
        """Получение баланса счета"""
        try:
            balance = self.exchange.fetch_balance()
            
            # Фильтруем только ненулевые балансы
            non_zero_balance = {
                currency: amounts 
                for currency, amounts in balance['total'].items() 
                if amounts > 0
            }
            
            return non_zero_balance
        except Exception as e:
            print(f"❌ Ошибка получения баланса: {e}")
            return {}
    
    def get_positions(self):
        """Получение открытых позиций"""
        try:
            positions = self.exchange.fetch_positions()
            
            # Фильтруем только открытые позиции
            open_positions = [
                pos for pos in positions 
                if pos['contracts'] and float(pos['contracts']) != 0
            ]
            
            return open_positions
        except Exception as e:
            print(f"❌ Ошибка получения позиций: {e}")
            return []
    
    def get_position_info(self, symbol):
        """Получение детальной информации о позиции"""
        try:
            positions = self.get_positions()
            
            for pos in positions:
                if pos['symbol'] == symbol:
                    # Рассчитываем дополнительные метрики
                    entry_price = float(pos.get('entryPrice', 0))
                    current_price = float(pos.get('markPrice', 0))
                    size = float(pos.get('contracts', 0))
                    unrealized_pnl = float(pos.get('unrealizedPnl', 0))
                    
                    # Процент изменения
                    if entry_price > 0:
                        price_change_percent = ((current_price - entry_price) / entry_price) * 100
                    else:
                        price_change_percent = 0
                    
                    return {
                        'symbol': symbol,
                        'side': pos.get('side'),
                        'size': size,
                        'entry_price': entry_price,
                        'current_price': current_price,
                        'unrealized_pnl': unrealized_pnl,
                        'price_change_percent': price_change_percent,
                        'leverage': pos.get('leverage', 1),
                        'liquidation_price': pos.get('liquidationPrice', 0),
                    }
            
            return None
        except Exception as e:
            print(f"❌ Ошибка получения информации о позиции: {e}")
            return None
    
    def get_spot_wallet(self):
        """Получение спот-баланса по монетам"""
        balance = self.exchange.fetch_balance()
        actives = {coin: amount for coin, amount in balance['total'].items() if amount > 0}
        return actives

    def get_spot_positions(self):
        """Преобразовать балансы в формат позиций для анализа"""
        wallet = self.get_spot_wallet()
        positions = []
        
        # Список базовых валют, которые нужно игнорировать
        ignore_currencies = ['USDT', 'USDC', 'USD', 'BUSD']
        
        for coin, amount in wallet.items():
            # Пропускаем базовые валюты
            if coin in ignore_currencies:
                continue
                
            symbol = f"{coin}/USDT"
            try:
                ticker = self.get_ticker(symbol)
                if ticker:
                    positions.append({
                        'symbol': symbol,
                        'side': 'spot',
                        'contracts': amount,
                        'current_price': ticker['last_price'],
                    })
            except Exception as e:
                # Если не удалось получить тикер - пропускаем эту монету
                print(f"⚠️ Не удалось получить данные для {symbol}: {e}")
                continue
        return positions
    
    def get_ticker(self, symbol):
        """Получение текущей цены и данных тикера"""
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return {
                'symbol': symbol,
                'last_price': ticker['last'],
                'bid': ticker['bid'],
                'ask': ticker['ask'],
                'volume_24h': ticker['quoteVolume'],
                'change_24h_percent': ticker['percentage'],
                'high_24h': ticker['high'],
                'low_24h': ticker['low'],
            }
        except Exception as e:
            print(f"❌ Ошибка получения тикера {symbol}: {e}")
            return None
    
    def format_balance_display(self):
        """Форматированный вывод баланса"""
        balance = self.get_balance()
        
        if not balance:
            return "Нет активов на балансе"
        
        output = "💰 БАЛАНС СЧЕТА:\n\n"
        for currency, amount in balance.items():
            output += f"  {currency}: {amount:,.4f}\n"
        
        return output
    
    def format_positions_display(self):
        """Форматированный вывод позиций"""
        positions = self.get_positions()
        
        if not positions:
            return "📊 Открытых позиций нет"
        
        output = "📊 ОТКРЫТЫЕ ПОЗИЦИИ:\n\n"
        total_pnl = 0
        
        for pos in positions:
            symbol = pos['symbol']
            side = pos.get('side', 'N/A')
            size = float(pos.get('contracts', 0))
            entry = float(pos.get('entryPrice', 0))
            current = float(pos.get('markPrice', 0))
            pnl = float(pos.get('unrealizedPnl', 0))
            
            # Эмодзи в зависимости от направления
            side_emoji = "🟢" if side == "long" else "🔴"
            pnl_emoji = "📈" if pnl >= 0 else "📉"
            
            # Процент изменения
            if entry > 0:
                change_pct = ((current - entry) / entry) * 100
            else:
                change_pct = 0
            
            output += f"{side_emoji} {symbol}\n"
            output += f"  Направление: {side.upper()}\n"
            output += f"  Размер: {size}\n"
            output += f"  Вход: ${entry:,.2f}\n"
            output += f"  Текущая: ${current:,.2f} ({change_pct:+.2f}%)\n"
            output += f"  {pnl_emoji} PnL: ${pnl:,.2f}\n\n"
            
            total_pnl += pnl
        
        output += f"{'='*30}\n"
        output += f"💵 Общий PnL: ${total_pnl:,.2f}\n"
        
        return output

# ============================================
# ТЕСТИРОВАНИЕ (запускается при python bybit_api.py)
# ============================================
if __name__ == "__main__":
    print("🚀 Тестирование подключения к Bybit...\n")
    
    # Создаем экземпляр API
    api = BybitAPI()
    
    # Тест 1: Проверка подключения
    print("\n📡 Тест 1: Проверка подключения")
    if api.test_connection():
        print("✅ Подключение работает")
    else:
        print("❌ Проблема с подключением")
        exit(1)
    
    # Тест 2: Получение баланса
    print("\n📡 Тест 2: Получение баланса")
    print(api.format_balance_display())
    
    # Тест 3: Получение позиций
    print("\n📡 Тест 3: Получение позиций")
    print(api.format_positions_display())
    
    print("\n✅ Все тесты завершены!")
