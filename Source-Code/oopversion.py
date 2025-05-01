import requests
import pandas as pd
import psycopg2
from datetime import datetime
import matplotlib.pyplot as plt
import pickle
import os
import json

class CryptoCoin:
    def __init__(self, coin_name, db_config):
        self.coin_name = coin_name
        self.db_config = db_config
        self.df = None
        self.details = {}

    def connect_to_db(self):
        print("🔌 Connecting to database...")
        try:
            conn = psycopg2.connect(
                dbname=self.db_config['dbname'],
                user=self.db_config['user'],
                password=self.db_config['password'],
                host=self.db_config['host'],
                port=self.db_config['port']
            )
            print("✅ Connected to database.")
            return conn
        except Exception as e:
            print(f"⚠️ Error connecting to the database: {e}")
            raise

    def get_binance_symbol(self):
        try:
            with open("binance_map.json", "r") as f:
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
            response = requests.get(url, params=params)
            response.raise_for_status()
            print(f"✅ Fetched main chart data for {self.coin_name}")
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching data for {self.coin_name}: {e}")
            raise

    def fetch_coin_details(self):
        print(f"🔎 Fetching coin details for {self.coin_name}...")
        url = f"https://api.coingecko.com/api/v3/coins/{self.coin_name}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.details = {
                'circulating_supply': data.get('market_data', {}).get('circulating_supply'),
                'total_supply': data.get('market_data', {}).get('total_supply'),
                'developer_score': data.get('developer_score'),
                'social_score': data.get('community_data', {}).get('twitter_followers')
            }
            print(f"✅ Fetched coin details for {self.coin_name}")
            print(f"Circulating Supply: {self.details['circulating_supply']}")
            print(f"Total Supply: {self.details['total_supply']}")
            print(f"Developer Score: {self.details['developer_score']}")
            print(f"Social Score (Twitter Followers): {self.details['social_score']}")
            if self.details['developer_score'] is None:
                print("ℹ️ Developer score is missing (null in API).")
            if self.details['social_score'] is None:
                print("ℹ️ Social score is missing (null in API).")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching coin details: {e}")
            self.details = {}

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
            response = requests.get(url, params=params)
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
            print(f"⚠️ Error fetching Binance OHLC for {self.coin_name}: {e}")
            return None

    def process_data(self, data):
        print(f"🧮 Processing historical price data...")
        prices = data['prices']
        volumes = data['total_volumes']
        market_caps = data['market_caps']
        processed_data = []
        for i in range(len(prices)):
            date = datetime.utcfromtimestamp(prices[i][0] / 1000).date()
            price = prices[i][1]
            volume = volumes[i][1] if i < len(volumes) else None
            market_cap = market_caps[i][1] if i < len(market_caps) else None
            processed_data.append({
                'coin_name': self.coin_name,
                'price': price,
                'volume': volume,
                'market_cap': market_cap,
                'date': date
            })
        self.df = pd.DataFrame(processed_data)
        self.df['pct_change'] = self.df['price'].pct_change() * 100
        self.df['ma_3'] = self.df['price'].rolling(window=3).mean()
        self.df['ma_7'] = self.df['price'].rolling(window=7).mean()
        print("✅ Data processed.")
        return self.df

    def merge_on_date(self, base_df, extra_df, how='left'):
        print("🔗 Merging Binance OHLC into main dataset...")
        if base_df is None or extra_df is None:
            print("⚠️ Cannot merge: one of the DataFrames is None.")
            return base_df
        return pd.merge(base_df, extra_df, on='date', how=how)

    def store_to_db(self):
        print(self.df[['date', 'open', 'high', 'low', 'close']].tail(10))
        try:
            print("🔌 Connecting to database...")
            conn = self.connect_to_db()
            print("✅ Connected to database.")
            with conn.cursor() as cur:
                # Insert or get coin_id
                cur.execute("""
                    INSERT INTO crypto_data.coins (name, symbol)
                    VALUES (%s, %s)
                    ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id;
                """, (self.coin_name, self.get_binance_symbol() or None))
                coin_id = cur.fetchone()[0]

                # Insert crypto_prices
                price_data = [
                    (
                        coin_id, row['date'], row['price'], row['volume'], row['market_cap'],
                        row['pct_change'], row['ma_3'], row['ma_7'],
                        row.get('open'), row.get('high'), row.get('low'), row.get('close')
                    )
                    for _, row in self.df.iterrows()
                ]

                cur.executemany("""
                    INSERT INTO crypto_data.crypto_prices
                    (coin_id, date, price_usd, volume, market_cap, pct_change, ma_3, ma_7,
                     open_price, high_price, low_price, close_price)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (coin_id, date) DO UPDATE SET
                        open_price = COALESCE(EXCLUDED.open_price, crypto_data.crypto_prices.open_price),
                        high_price = COALESCE(EXCLUDED.high_price, crypto_data.crypto_prices.high_price),
                        low_price  = COALESCE(EXCLUDED.low_price,  crypto_data.crypto_prices.low_price),
                        close_price= COALESCE(EXCLUDED.close_price,crypto_data.crypto_prices.close_price)
                """, price_data)

                # Insert coin_metrics (if any values exist)
                if any(self.details.values()):
                    cur.execute("""
                        INSERT INTO crypto_data.coin_metrics
                        (coin_id, date, circulating_supply, total_supply, developer_score, social_score)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (coin_id, date) DO UPDATE SET
                            circulating_supply = COALESCE(EXCLUDED.circulating_supply, crypto_data.coin_metrics.circulating_supply),
                            total_supply       = COALESCE(EXCLUDED.total_supply, crypto_data.coin_metrics.total_supply),
                            developer_score    = COALESCE(EXCLUDED.developer_score, crypto_data.coin_metrics.developer_score),
                            social_score       = COALESCE(EXCLUDED.social_score, crypto_data.coin_metrics.social_score)
                    """, (
                        coin_id,
                        self.df['date'].max(),
                        self.details.get('circulating_supply'),
                        self.details.get('total_supply'),
                        self.details.get('developer_score'),
                        self.details.get('social_score')
                    ))

                conn.commit()
                print(f"✅ Data for {self.coin_name} inserted into database.")

        except Exception as e:
            print(f"⚠️ Error during data insert: {e}")
        finally:
            conn.close()

    def plot_data(self):
        print("📊 Plotting charts...")
        if self.df is None:
            print("⚠️ No data to plot. Please fetch and process the data first.")
            return
        plt.figure(figsize=(12, 8))
        plt.subplot(2, 1, 1)
        plt.plot(self.df['date'], self.df['price'], label='Price (Close)', color='blue')
        if 'open' in self.df: plt.plot(self.df['date'], self.df['open'], label='Open', linestyle='--', alpha=0.6)
        if 'high' in self.df: plt.plot(self.df['date'], self.df['high'], label='High', linestyle=':', alpha=0.6)
        if 'low' in self.df: plt.plot(self.df['date'], self.df['low'], label='Low', linestyle=':', alpha=0.6)
        plt.plot(self.df['date'], self.df['ma_3'], label='3-Day MA', color='orange')
        plt.plot(self.df['date'], self.df['ma_7'], label='7-Day MA', color='purple')
        plt.xlabel('Date')
        plt.ylabel('Price (USD)')
        plt.title(f'{self.coin_name} OHLC + Moving Averages')
        plt.legend()
        plt.subplot(2, 1, 2)
        plt.plot(self.df['date'], self.df['pct_change'], label='Percentage Change', color='red')
        plt.xlabel('Date')
        plt.ylabel('Percentage Change (%)')
        plt.title(f'{self.coin_name} Daily % Change')
        plt.legend()
        plt.tight_layout()
        plt.show()
        print("✅ Plot displayed.")

    def save_to_pickle(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pickle_dir = os.path.join(base_dir, 'Pickle Files')
        pickle_file = os.path.join(pickle_dir, f"{self.coin_name}_data.pkl")
        try:
            with open(pickle_file, 'wb') as f:
                pickle.dump(self.df, f)
            print(f"✅ Data for {self.coin_name} saved to {pickle_file}!")
        except Exception as e:
            print(f"⚠️ Error saving data to pickle file: {e}")

    def load_from_pickle(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pickle_dir = os.path.join(base_dir, 'Pickle Files')
        pickle_file = os.path.join(pickle_dir, f"{self.coin_name}_data.pkl")
        try:
            with open(pickle_file, 'rb') as f:
                df = pickle.load(f)
            print(f"✅ Data for {self.coin_name} loaded from {pickle_file}!")
            return df
        except FileNotFoundError:
            print(f"⚠️ No pickle file found for {self.coin_name}.")
            return None
        except Exception as e:
            print(f"⚠️ Error loading data from pickle file: {e}")
            return None

    def process_and_store(self, days=365):
        print(f"Fetching and processing data for {self.coin_name}...")
        raw_data = self.fetch_data(days)
        self.process_data(raw_data)
        self.fetch_coin_details()
        ohlc_df = self.fetch_binance_ohlc(days)
        if ohlc_df is not None:
            self.df = self.merge_on_date(self.df, ohlc_df, how='left')
            self.df[['open', 'high', 'low', 'close']] = self.df[['open', 'high', 'low', 'close']].ffill()
        self.store_to_db()
        self.plot_data()
        self.save_to_pickle()
        return self.df

