# scripts/test_portfolio_manager.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.portfolio_manager import PortfolioManager

pm = PortfolioManager()

print("="*60)
print("🧪 ТЕСТ PORTFOLIO MANAGER")
print("="*60)

# Показать сводку
summary = pm.get_summary()
print(f"\n📊 Сводка портфеля:")
print(f"  Монет: {summary['total_coins']}")
print(f"  Стоимость: ${summary['total_value_usd']:,.2f}")
print(f"  PnL: ${summary['total_profit_loss_usd']:,.2f} ({summary['total_profit_loss_percent']:.2f}%)")

# Показать средние цены нескольких монет
print(f"\n💰 Средние цены закупа:")
for ticker in ['BTC', 'ETH', 'ATOM', 'ARB']:
    avg_price = pm.get_avg_buy_price(ticker)
    if avg_price:
        print(f"  {ticker}: ${avg_price:,.2f}")

# Тест добавления покупки (закомментируйте после теста!)
# print(f"\n🛒 Тест: докупка 0.1 ETH по $3500")
# pm.add_purchase('ETH', 0.1, 3500.0)

print("\n" + "="*60)
