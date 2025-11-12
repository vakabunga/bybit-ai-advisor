import requests
import pandas as pd
from ta.momentum import RSIIndicator
from modules.portfolio_manager import PortfolioManager
from modules.advisor.scoring import calculate_score
from modules.advisor.strategy import recommend_exit

class Advisor:
    def __init__(self, bybit_api, spot_history):
        self.bybit = bybit_api
        self.spot_history = spot_history
        self.portfolio_manager = PortfolioManager()

    def fetch_market_data(self, symbol):
        ticker = self.bybit.get_ticker(symbol)
        return {
            "price": float(ticker["last_price"]) if ticker else 0.0,
            "volume": float(ticker["volume_24h"]) if ticker else 0.0
        }

    def calculate_rsi(self, symbol, period=14):
        try:
            ohlcv = self.bybit.fetch_ohlcv(symbol, '1h', limit=period + 1)
            closes = [c[4] for c in ohlcv]
            rsi = RSIIndicator(pd.Series(closes), window=period).rsi().iloc[-1]
            return round(rsi, 2)
        except Exception:
            return None

    @staticmethod
    def fetch_fear_greed_index():
        try:
            data = requests.get("https://api.alternative.me/fng/?limit=1").json()
            value = int(data["data"][0]["value"])
            return value
        except Exception:
            return None

    def analyze_position(self, pos):
        symbol = pos["symbol"]
        ticker = self.fetch_market_data(symbol)
        rsi = self.calculate_rsi(symbol)
        entry_price = self.portfolio_manager.get_avg_buy_price(symbol)
        current_price = float(ticker["price"])
        price_change = (current_price - entry_price) / entry_price * 100 if entry_price else 0.0
        volume = float(ticker["volume"])
        avg_volume = self.spot_history.get_avg_volume(symbol)
        btccorr = pos.get("btccorr", 0)
        fear_greed = self.fetch_fear_greed_index()

        analysis = {
            "symbol": symbol,
            "ticker": symbol,
            "entry_price": entry_price,
            "current_price": current_price,
            "price_change": price_change,
            "volume": volume,
            "avgvolume": avg_volume,
            "rsi": rsi,
            "btccorr": btccorr,
            "feargreed": fear_greed
        }
        score, triggers = calculate_score(analysis)
        analysis["score"] = score
        analysis["triggers"] = triggers

        recommendation = recommend_exit(analysis)
        analysis["recommendation"] = recommendation
        return analysis

    def check_all_positions(self):
        positions = self.portfolio_manager.get_all_positions()
        results = []
        for pos in positions:
            analysis = self.analyze_position(pos)
            results.append(analysis)
        return results
