import os
import json
import requests
import pandas as pd
from datetime import datetime

class CoinAPIHandler:
    def __init__(self, coin_name):
        self.coin_name = coin_name

    def get_binance_symbol(self):
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            json_path = os.path.join(base_dir, "..", "Json-Files", "binance_map.json")
            json_path = os.path.normpath(json_path)
            print(f"🔃 Loading Binance map")

            with open(json_path, "r") as f:
                coin_map = json.load(f)
            return coin_map.get(self.coin_name.lower())
        except Exception as e:
            print(f"⚠️ Failed to load Binance symbol mapping: {e}")
            return None

    def fetch_data(self, days='max'):
        print(f"🌐 Fetching price/volume/market cap for {self.coin_name}...")
        url = f"https://api.coingecko.com/api/v3/coins/{self.coin_name}/market_chart"
        params = {
            'vs_currency': 'usd',
            'days': str(days),
            'interval': 'daily'
        }
        try:
            response = requests.get(url, params=params, timeout=(5, 15))
            response.raise_for_status()
            print(f"✅ Fetched main chart data for {self.coin_name}")
            return response.json()
        except requests.exceptions.Timeout:
            print(f"⏳ Request timed out while fetching data for {self.coin_name}.")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching data: {e}")
            raise

    def fetch_coin_details(self):
        print(f"🔎 Fetching coin details for {self.coin_name}...")
        url = f"https://api.coingecko.com/api/v3/coins/{self.coin_name}"
        try:
            response = requests.get(url, timeout=(5, 15))
            response.raise_for_status()
            data = response.json()
            return {
                'circulating_supply': data.get('market_data', {}).get('circulating_supply'),
                'total_supply': data.get('market_data', {}).get('total_supply'),
                'developer_score': data.get('developer_data', {}).get('developer_score'),
                'social_score': data.get('community_data', {}).get('twitter_followers')
            }
        except requests.exceptions.Timeout:
            print(f"⏳ Request timed out for {self.coin_name}.")
            return {}
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching coin details: {e}")
            return {}

    def fetch_binance_ohlc(self, days=365):
        symbol = self.get_binance_symbol()
        if not symbol:
            print(f"⚠️ No Binance symbol mapping for '{self.coin_name}'")
            return None

        print(f"📈 Fetching OHLC data from Binance for {symbol}...")
        url = "https://api.binance.com/api/v3/klines"
        params = {
            'symbol': symbol,
            'interval': '1d',
            'limit': days
        }
        try:
            response = requests.get(url, params=params, timeout=(5, 15))
            response.raise_for_status()
            data = response.json()
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'binance_volume',
                '_', '_', '_', '_', '_', '_'
            ])
            df['date'] = pd.to_datetime(df['open_time'], unit='ms').dt.date
            df = df[['date', 'open', 'high', 'low', 'close']].copy()
            df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
            print(f"✅ Binance OHLC data fetched for {symbol}")
            return df
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching Binance OHLC: {e}")
            return None
