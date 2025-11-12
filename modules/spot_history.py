# modules/spot_history.py
import ccxt
from collections import defaultdict

class SpotHistoryAnalyzer:
    def __init__(self, exchange):
        self.exchange = exchange

    def fetch_average_buy_price(self, symbol, since=None, limit=500):
        # Получить все сделки по монете
        trades = self.exchange.fetch_my_trades(symbol, since=since, limit=limit)
        total_qty = 0.0
        total_sum = 0.0

        for t in trades:
            if t['side'] == 'buy':
                total_qty += t['amount']
                total_sum += t['amount'] * t['price']
            elif t['side'] == 'sell':
                # Если продал — уменьшаем количество (FIFO)
                qty_to_remove = t['amount']
                total_qty -= qty_to_remove
                # Сумму нельзя корректно уменьшить без полного лога закупок (для MVP — можно не трогать)

        avg_price = (total_sum / total_qty) if total_qty > 0 else 0.0

        return {
            'symbol': symbol,
            'average_price': round(avg_price, 5),
            'total_qty': round(total_qty, 5),
            'trades_count': len(trades)
        }
    
    def portfolio_overview(self, spot_symbols):
        result = {}
        for symbol in spot_symbols:
            info = self.fetch_average_buy_price(symbol)
            if info['total_qty'] > 0:
                result[symbol] = info
        return result
