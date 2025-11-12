import pandas as pd
from ta.momentum import RSIIndicator

def calculate_rsi(closes, window=14):
    if not closes or len(closes) < window:
        return None
    try:
        rsi = RSIIndicator(pd.Series(closes), window=window).rsi().iloc[-1]
        return round(rsi, 2)
    except Exception:
        return None

def calculate_score(analysis):
    score = 0
    triggers = []
    price_change = analysis.get("pricechange", 0)
    rsi = analysis.get("rsi")
    volume = analysis.get("volume", 0)
    avg_volume = analysis.get("avgvolume", 0)
    btccorr = analysis.get("btccorr", 0)
    feargreed = analysis.get("feargreed")

    if price_change > 5:
        score += 40
        triggers.append(f"pricechange {price_change:.2f}")
    elif price_change > 3:
        score += 20
        triggers.append(f"pricechange {price_change:.2f}")

    if rsi is not None and rsi >= 70:
        score += 30
        triggers.append(f"RSI {rsi}")
    elif rsi is not None and rsi >= 65:
        score += 20
        triggers.append(f"RSI {rsi}")

    if price_change < -5:
        score += 20
        triggers.append(f"pricechange {price_change:.2f}")

    if price_change < -15:
        score += 40
        triggers.append(f"pricechange {price_change:.2f}")

    if price_change < -7 and volume > 1.5 * avg_volume:
        score += 35
        triggers.append(f"pricechange {price_change:.2f}")

    if volume > 1.5 * avg_volume:
        score += 15
        triggers.append(f"High volume spike!")

    if btccorr > 0.3:
        score += 15
        triggers.append("BTC correlation!")

    if feargreed is not None and feargreed < 35:
        score += 15
        triggers.append(f"Fear Greed Index {feargreed}")

    return score, triggers

def estimate_return_probability(analysis):
    # Примитивная логика — можно усложнить при необходимости
    price_change = analysis.get("pricechange", 0)
    rsi = analysis.get("rsi")
    volume = analysis.get("volume", 0)
    avg_volume = analysis.get("avgvolume", 0)

    growth_potential = 0
    if price_change > 0:
        growth_potential += 0.4
    if rsi and rsi > 60:
        growth_potential += 0.2
    if volume > 1.5 * avg_volume:
        growth_potential += 0.1
    return min(int(growth_potential * 100), 100)
