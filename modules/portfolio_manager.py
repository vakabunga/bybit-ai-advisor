# modules/portfolio_manager.py

import json
import os
from datetime import datetime

class PortfolioManager:
    """Управление портфелем с мемоизацией средней цены закупа"""
    
    def __init__(self, json_file='data/portfolio.json'):
        self.json_file = json_file
        self.portfolio = self.load()
    
    def load(self):
        """Загрузить портфель из JSON"""
        if not os.path.exists(self.json_file):
            return self._create_empty_portfolio()
        
        with open(self.json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save(self):
        """Сохранить портфель в JSON"""
        self.portfolio['last_updated'] = datetime.now().isoformat()
        
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(self.portfolio, f, indent=2, ensure_ascii=False)
    
    def _create_empty_portfolio(self):
        """Создать пустую структуру портфеля"""
        return {
            "last_updated": datetime.now().isoformat(),
            "coins": {}
        }
    
    def get_coin(self, ticker):
        """Получить данные монеты по тикеру"""
        return self.portfolio['coins'].get(ticker)
    
    def get_avg_buy_price(self, ticker):
        """Получить среднюю цену закупа (мемоизированная)"""
        coin = self.get_coin(ticker)
        return coin['avg_buy_price_usd'] if coin else None
    
    def get_amount(self, ticker):
        """Получить количество монет"""
        coin = self.get_coin(ticker)
        return coin['amount'] if coin else 0.0
    
    def add_purchase(self, ticker, amount, price_usd):
        """
        Добавить новую покупку и пересчитать среднюю цену
        
        Формула средневзвешенной цены:
        new_avg = (old_avg * old_amount + price * new_amount) / (old_amount + new_amount)
        """
        coin = self.get_coin(ticker)
        
        if coin is None:
            # Новая монета в портфеле
            symbol = f"{ticker}/USDT"
            self.portfolio['coins'][ticker] = {
                "symbol": symbol,
                "amount": amount,
                "avg_buy_price_usd": price_usd
            }
            print(f"✅ Добавлена новая монета: {ticker} - {amount} шт. @ ${price_usd:.4f}")
        else:
            # Докупка существующей монеты
            old_amount = coin['amount']
            old_avg = coin['avg_buy_price_usd']
            
            new_amount = old_amount + amount
            new_avg = (old_avg * old_amount + price_usd * amount) / new_amount
            
            self.portfolio['coins'][ticker]['amount'] = new_amount
            self.portfolio['coins'][ticker]['avg_buy_price_usd'] = new_avg
            
            print(f"✅ {ticker}: {old_amount:.4f} → {new_amount:.4f} шт.")
            print(f"   Средняя цена: ${old_avg:.4f} → ${new_avg:.4f}")
        
        self.save()
        return True
    
    def sell_coin(self, ticker, amount):
        """Продать часть/все монеты"""
        coin = self.get_coin(ticker)
        
        if coin is None:
            print(f"❌ Монета {ticker} не найдена")
            return False
        
        if amount > coin['amount']:
            print(f"❌ Недостаточно монет для продажи")
            return False
        
        # При продаже средняя цена закупа НЕ меняется (FIFO логика)
        self.portfolio['coins'][ticker]['amount'] -= amount
        
        if self.portfolio['coins'][ticker]['amount'] <= 0.00001:
            # Полностью продано - удаляем из портфеля
            del self.portfolio['coins'][ticker]
            print(f"✅ {ticker} полностью продан и удалён из портфеля")
        else:
            print(f"✅ Продано {amount} {ticker}")
        
        self.save()
        return True
    
    def get_all_tickers(self):
        """Получить список всех тикеров"""
        return list(self.portfolio['coins'].keys())
    
    def get_all_symbols(self):
        """Получить список всех символов (TICKER/USDT)"""
        return [coin['symbol'] for coin in self.portfolio['coins'].values()]
    
    def get_summary(self):
        """Получить сводку портфеля"""
        return {
            'total_coins': len(self.portfolio['coins']),
            'tickers': self.get_all_tickers(),
            'last_updated': self.portfolio['last_updated']
        }
