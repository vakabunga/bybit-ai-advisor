"""
Универсальный анализатор пивотов с автоматическим парсингом крипто-новостей.
Использование: python scripts/universal_pivot_analyzer.py data/*.csv
"""
 
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
 
import pandas as pd
from datetime import datetime, timedelta
import requests
from typing import List, Dict, Tuple
import json, time, glob
from dataclasses import dataclass, asdict
from collections import defaultdict
 
@dataclass
class PivotEvent:
    date: str
    coin: str
    price: float
    change_percent: float
    pivot_type: str
    volume: float
    news: Dict = None
    def __post_init__(self):
        if self.news is None:
            self.news = {'coin_specific': [], 'btc_market': []}
 
class NewsParser:
    def __init__(self):
        self.cryptopanic_base = "https://cryptopanic.com/api/v1"
        self.session = requests.Session()
        self.cache = {}
    
    def get_cryptopanic_news(self, coin_symbol: str, start_date: datetime, end_date: datetime) -> List[Dict]:
        cache_key = f"cp_{coin_symbol}_{start_date.date()}_{end_date.date()}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        news_items = []
        try:
            url = f"{self.cryptopanic_base}/posts/"
            params = {'currencies': coin_symbol.upper(), 'filter': 'important', 'public': 'true'}
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for post in data.get('results', [])[:20]:
                    try:
                        published_at = datetime.fromisoformat(post['published_at'].replace('Z', '+00:00'))
                        if start_date <= published_at <= end_date:
                            news_items.append({
                                'date': published_at.strftime('%Y-%m-%d %H:%M'),
                                'title': post.get('title', ''),
                                'url': post.get('url', ''),
                                'source': post.get('source', {}).get('title', 'Unknown'),
                                'votes': post.get('votes', {}).get('positive', 0)
                            })
                    except: continue
            time.sleep(1)
        except Exception as e:
            print(f"API error for {coin_symbol}: {e}")
        self.cache[cache_key] = news_items
        return news_items
    
    def get_bitcoin_news(self, target_date: datetime, window_days: int = 3) -> List[Dict]:
        return self.get_cryptopanic_news('BTC', target_date - timedelta(days=window_days), target_date + timedelta(days=window_days))
 
class PivotDetector:
    @staticmethod
    def detect_pivots(df: pd.DataFrame, window: int = 5, threshold_percent: float = 5.0) -> List[PivotEvent]:
        pivots = []
        df = df.sort_values('timestamp').reset_index(drop=True)
        for i in range(window, len(df) - window):
            current_price = df.iloc[i]['close']
            is_peak = all(current_price >= df.iloc[j]['close'] for j in range(i - window, i + window + 1) if j != i)
            is_bottom = all(current_price <= df.iloc[j]['close'] for j in range(i - window, i + window + 1) if j != i)
            if is_peak or is_bottom:
                prev_price = df.iloc[i - 1]['close']
                change_percent = ((current_price - prev_price) / prev_price) * 100
                if abs(change_percent) >= threshold_percent:
                    pivot = PivotEvent(
                        date=df.iloc[i]['timestamp'].strftime('%Y-%m-%d'),
                        coin=df.iloc[i].get('symbol', 'UNKNOWN'),
                        price=float(current_price),
                        change_percent=float(change_percent),
                        pivot_type='peak' if is_peak else 'bottom',
                        volume=float(df.iloc[i].get('volume', 0))
                    )
                    pivots.append(pivot)
        return pivots
    
    @staticmethod
    def detect_extreme_pivots(df: pd.DataFrame, top_n: int = 10) -> Tuple[List[PivotEvent], List[PivotEvent]]:
        df = df.sort_values('timestamp').reset_index(drop=True)
        df['daily_change'] = df['close'].pct_change() * 100
        top_gains = df.nlargest(top_n, 'daily_change')
        gain_pivots = [PivotEvent(row['timestamp'].strftime('%Y-%m-%d'), row.get('symbol', 'UNKNOWN'), float(row['close']), float(row['daily_change']), 'peak', float(row.get('volume', 0))) for _, row in top_gains.iterrows() if not pd.isna(row['daily_change'])]
        top_drops = df.nsmallest(top_n, 'daily_change')
        drop_pivots = [PivotEvent(row['timestamp'].strftime('%Y-%m-%d'), row.get('symbol', 'UNKNOWN'), float(row['close']), float(row['daily_change']), 'bottom', float(row.get('volume', 0))) for _, row in top_drops.iterrows() if not pd.isna(row['daily_change'])]
        return gain_pivots, drop_pivots
 
class UniversalPivotAnalyzer:
    def __init__(self):
        self.news_parser = NewsParser()
        self.pivot_detector = PivotDetector()
        self.results = defaultdict(list)
    
    def load_csv(self, csv_path: str) -> pd.DataFrame:
        """Загружает CSV файл с историческими данными"""
        df = pd.read_csv(csv_path)
        df.columns = df.columns.str.lower()
        
        # Используем строковую колонку date (она всегда есть и надёжнее)
        if 'date' in df.columns:
            df['timestamp'] = pd.to_datetime(df['date'])
        elif 'timestamp' in df.columns and pd.api.types.is_numeric_dtype(df['timestamp']):
            # Fallback для числового timestamp
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        else:
            raise ValueError("CSV must contain 'date' or numeric 'timestamp' column")
        
        # Извлекаем символ монеты из имени файла
        filename = os.path.basename(csv_path)
        symbol = filename.split('_')[0].upper()
        df['symbol'] = symbol
        
        return df
    
    def analyze_file(self, csv_path: str, pivot_window: int = 5, pivot_threshold: float = 5.0, fetch_news: bool = True, news_window_days: int = 2) -> Dict:
        print(f"\\n{'='*60}\\nAnalyzing: {csv_path}\\n{'='*60}")
        df = self.load_csv(csv_path)
        symbol = df['symbol'].iloc[0]
        print(f"Loaded {len(df)} rows for {symbol}\\nPeriod: {df['timestamp'].min()} to {df['timestamp'].max()}")
        pivots = self.pivot_detector.detect_pivots(df, pivot_window, pivot_threshold)
        print(f"Detected {len(pivots)} pivots")
        top_gains, top_drops = self.pivot_detector.detect_extreme_pivots(df, top_n=10)
        print(f"Top 10 gains: {len(top_gains)} | Top 10 drops: {len(top_drops)}")
        if fetch_news:
            print("Fetching news...")
            significant_pivots = top_gains + top_drops
            for idx, pivot in enumerate(significant_pivots):
                try:
                    pivot_date = datetime.strptime(pivot.date, '%Y-%m-%d')
                    coin_news = self.news_parser.get_cryptopanic_news(symbol.replace('USDT', '').replace('USD', ''), pivot_date - timedelta(days=news_window_days), pivot_date + timedelta(days=news_window_days))
                    btc_news = self.news_parser.get_bitcoin_news(pivot_date, news_window_days)
                    pivot.news = {'coin_specific': coin_news, 'btc_market': btc_news}
                    print(f"  [{idx+1}/{len(significant_pivots)}] {pivot.date}: {len(coin_news)} coin news, {len(btc_news)} BTC news")
                except Exception as e:
                    print(f"  Error: {e}")
                    continue
        result = {
            'symbol': symbol,
            'period': {'start': df['timestamp'].min().strftime('%Y-%m-%d'), 'end': df['timestamp'].max().strftime('%Y-%m-%d'), 'days': int(len(df))},
            'statistics': {'total_pivots': len(pivots), 'peaks': len([p for p in pivots if p.pivot_type == 'peak']), 'bottoms': len([p for p in pivots if p.pivot_type == 'bottom']), 'avg_price': float(df['close'].mean()), 'max_price': float(df['close'].max()), 'min_price': float(df['close'].min()), 'volatility': float(df['close'].pct_change().std() * 100)},
            'pivots': {'all': [asdict(p) for p in pivots], 'top_gains': [asdict(p) for p in top_gains], 'top_drops': [asdict(p) for p in top_drops]}
        }
        self.results[symbol] = result
        return result
    
    def analyze_multiple_files(self, csv_paths: List[str], **kwargs) -> Dict:
        all_results = {}
        for csv_path in csv_paths:
            try:
                result = self.analyze_file(csv_path, **kwargs)
                all_results[result['symbol']] = result
            except Exception as e:
                print(f"Error analyzing {csv_path}: {e}")
        return all_results
    
    def export_results(self, output_path: str = 'data/pivot_analysis_results.json'):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(dict(self.results), f, indent=2, ensure_ascii=False)
        print(f"\\nResults exported to: {output_path}")
    
    def generate_report(self, output_path: str = 'data/pivot_report.txt'):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\\nUNIVERSAL PIVOT ANALYSIS REPORT\\n" + f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n" + "="*80 + "\\n\\n")
            for symbol, result in self.results.items():
                f.write(f"\\n{'='*60}\\nCOIN: {symbol}\\n{'='*60}\\n\\n")
                f.write(f"Period: {result['period']['start']} to {result['period']['end']}\\nDays: {result['period']['days']}\\n\\n")
                stats = result['statistics']
                f.write(f"Statistics:\\n  Avg price: ${stats['avg_price']:.4f}\\n  Max: ${stats['max_price']:.4f}\\n  Min: ${stats['min_price']:.4f}\\n  Volatility: {stats['volatility']:.2f}%\\n  Total pivots: {stats['total_pivots']}\\n\\n")
                f.write("Top 10 Gains:\\n")
                for i, pivot in enumerate(result['pivots']['top_gains'][:10], 1):
                    f.write(f"  {i}. {pivot['date']}: +{pivot['change_percent']:.2f}% (${pivot['price']:.4f})\\n")
                    if pivot['news']['coin_specific']:
                        for news in pivot['news']['coin_specific'][:2]:
                            f.write(f"      • {news['title']}\\n")
                f.write("\\nTop 10 Drops:\\n")
                for i, pivot in enumerate(result['pivots']['top_drops'][:10], 1):
                    f.write(f"  {i}. {pivot['date']}: {pivot['change_percent']:.2f}% (${pivot['price']:.4f})\\n")
                    if pivot['news']['coin_specific']:
                        for news in pivot['news']['coin_specific'][:2]:
                            f.write(f"      • {news['title']}\\n")
        print(f"\\nReport generated: {output_path}")
 
if __name__ == "__main__":
    analyzer = UniversalPivotAnalyzer()
    if len(sys.argv) > 1:
        csv_files = []
        for arg in sys.argv[1:]:
            csv_files.extend(glob.glob(arg))
        if not csv_files:
            print("No CSV files found")
            sys.exit(1)
        print(f"\\nAnalyzing {len(csv_files)} files...")
        analyzer.analyze_multiple_files(csv_files, pivot_window=10, pivot_threshold=5.0, fetch_news=True, news_window_days=5)
        analyzer.export_results()
        analyzer.generate_report()
        print("\\n✅ Analysis complete!")
    else:
        print("Usage: python universal_pivot_analyzer.py data/*.csv")
