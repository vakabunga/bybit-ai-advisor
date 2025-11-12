# modules/advisor.py

import requests
import pandas as pd
from ta.momentum import RSIIndicator
from modules.portfolio_manager import PortfolioManager

class Advisor:
    def __init__(self, bybit_api, spot_history):
        self.bybit = bybit_api
        self.spot_history = spot_history
        self.portfolio_manager = PortfolioManager()
    
    def fetch_market_data(self, symbol):
        """Получить рыночные данные"""
        ticker = self.bybit.get_ticker(symbol)
        return {
            "price": ticker["last_price"] if ticker else 0.0,
            "volume": ticker["volume_24h"] if ticker else 0.0
        }
    
    def calculate_rsi(self, symbol, period=14):
        """Рассчитать RSI"""
        try:
            ohlcv = self.bybit.exchange.fetch_ohlcv(symbol, '1h', limit=period+1)
            closes = [c[4] for c in ohlcv]
            rsi = RSIIndicator(pd.Series(closes), window=period).rsi().iloc[-1]
            return round(rsi, 2)
        except Exception:
            return None
        
    def fetch_fear_greed_index():
        try:
            data = requests.get("https://api.alternative.me/fng/?limit=1").json()
            value = int(data["data"][0]["value"])
            return value
        except Exception:
            return None
    
    def analyze_position(self, pos):
        """Анализ позиции с использованием мемоизированной средней цены"""
        symbol = pos["symbol"]
        ticker = symbol.split('/')[0]
        
        # Получаем среднюю цену из JSON (мемоизированная)
        entry_price = self.portfolio_manager.get_avg_buy_price(ticker)
        
        if entry_price is None:
            print(f"⚠️  {ticker}: средняя цена не найдена в портфеле")
            return None
        
        # Текущая цена
        current_price = float(pos.get("current_price", 0))
        
        # Изменение цены в процентах
        price_change = ((current_price - entry_price) / entry_price) * 100 if entry_price > 0 else 0
        
        # RSI
        rsi = self.calculate_rsi(symbol)
        
        # Количество
        amount = self.portfolio_manager.get_amount(ticker)

        fear_greed = self.fetch_fear_greed_index()

        # Получаем OHLCV за последние 24 часа (или нужный период)
        ohlcv = self.bybit.exchange.fetch_ohlcv(symbol, '1h', limit=24)
        volumes = [c[5] for c in ohlcv]  # объем для каждого часа
        avg_volume = sum(volumes) / len(volumes) if volumes else 0

        btc_ohlcv = self.bybit.exchange.fetch_ohlcv("BTC/USDT", '1h', limit=24)
        btc_closes = [c[4] for c in btc_ohlcv]
        asset_closes = [c[4] for c in ohlcv]
        btc_corr = pd.Series(asset_closes).corr(pd.Series(btc_closes)) if asset_closes and btc_closes else 0

        
        # Возвращаем полный анализ
        return {
            "symbol": symbol,
            "ticker": ticker,
            "entry_price": entry_price,
            "current_price": current_price,
            "price_change": price_change,  # ← Используется!
            "rsi": rsi,
            "amount": amount,
            "side": pos.get("side", "spot"),
            "avg_volume": avg_volume,
            "btc_corr": btc_corr,
            "fear_greed": fear_greed
        }
    
    def detect_opportunity(self, analysis):
        """Определить возможность выхода на основе анализа"""
        if analysis is None:
            return False, {"score": 0, "triggers": []}
        
        score = 0
        triggers = []
        
        # Правило 1: Рост цены (памп)
        if analysis["price_change"] > 5:
            score += 40
            triggers.append(f"🚀 рост цены +{analysis['price_change']:.2f}%")
        elif analysis["price_change"] > 3:
            score += 20
            triggers.append(f"📈 небольшой рост +{analysis['price_change']:.2f}%")
        
        # Правило 2: RSI (перекупленность)
        if analysis["rsi"] and analysis["rsi"] > 70:
            score += 30
            triggers.append(f"💡 сильная перекупленность (RSI {analysis['rsi']})")
        elif analysis["rsi"] and analysis["rsi"] > 65:
            score += 20
            triggers.append(f"⚠️ перекупленность (RSI {analysis['rsi']})")

        # Мягкий убыток: позиция в минусе более 5%
        if analysis["price_change"] < -5:
            score += 20
            triggers.append(f"🟡 Мягкий убыток ({analysis['price_change']:.2f}%), пересмотри позицию")

        # Критический убыток: минус более 15%
        if analysis["price_change"] < -15:
            score += 40
            triggers.append(f"⛔️ Критический убыток ({analysis['price_change']:.2f}%), рекомендуется выход")

        # Быстрый убыток на фоне роста объёма — срочный выход
        if analysis["price_change"] < -7 and analysis.get("volume", 0) > 1.5 * analysis.get("avg_volume", 0):
            score += 35
            triggers.append(f"🔴 Быстрый убыток {analysis['price_change']:.2f}% на пике объёма — срочный выход")

        # Объем выше среднего — аномалия
        if analysis.get("volume", 0) > 1.5 * analysis.get("avg_volume", 0):
            score += 15
            triggers.append("🟠 Аномальный объем торгов!")

        # Корреляция с BTC низкая — риск
        if analysis.get("btc_corr", 0) < 0.3:
            score += 15
            triggers.append("⚡️ Слабая корреляция с BTC — риск!")

        # Fear & Greed Index — зона страха
        if analysis.get("fear_greed", 0) is not None and analysis["fear_greed"] < 35:
            score += 15
            triggers.append("😱 Рынок в зоне страха (Fear & Greed Index)")
        
        return (score >= 50), {"score": score, "triggers": triggers}
    
    def check_all_positions(self):
        """Проверить все позиции на возможности выхода"""
        positions = self.bybit.get_spot_positions()
        opportunities = []
        
        for pos in positions:
            analysis = self.analyze_position(pos)
            
            if analysis is None:
                continue
            
            is_opportunity, meta = self.detect_opportunity(analysis)
            
            if is_opportunity:
                # Объединяем результаты анализа и метаданные
                opportunity = {**analysis, **meta}
                opportunities.append(opportunity)
                
                print(f"🎯 Возможность: {analysis['ticker']} (score: {meta['score']})")
        
        return opportunities
