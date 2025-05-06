import requests
import pandas as pd
import psycopg2
from datetime import datetime
import matplotlib.pyplot as plt
import pickle
import os
import json

class CryptoCoin:
    """
        Initialize a CryptoCoin object for fetching, processing, and storing cryptocurrency data.

        Parameters:
        -----------
        coin_name : str
            The name of the cryptocurrency (e.g., 'bitcoin', 'ethereum').
        db_config : dict, optional(db not needed when loading file from pickle file)
            A dictionary with PostgreSQL connection details. If not provided, defaults to an empty dict.
        """
    def __init__(self, coin_name, db_config=None):
        self.coin_name = coin_name
        self.db_config = db_config or {}
        self.df = None       #using df for for time series data
        self.details = {}    #using dict for non time serie data

    def connect_to_db(self):
        """
            Establish a connection to the PostgreSQL database using credentials stored in self.db_config.
            Raise Exception
                If the connection fails, the exception is printed and re-raised.

            Notes:
            ------
            The method uses the db_config dictionary passed to the CryptoCoin instance.
            This can be loaded from a pgpass.config file using a helper function like load_db_config(),
            or it can be constructed manually and passed directly.
            """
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
        """
        Retrieve the Binance trading symbol for the coin by looking it up in a local JSON file.

        Notes:
        ------
        - Binance uses trading symbols (e.g., 'BTCUSDT', 'ETHUSDT'), whereas CoinGecko uses coin names
          (e.g., 'bitcoin', 'ethereum').
        - This method translates a CoinGecko-style coin name into a Binance-compatible symbol.
        - I use both APIs because:
            * CoinGecko provides historical price, volume, market cap, and metadata like supply and developer score.
            * Binance provides OHLC (Open, High, Low, Close) trading data for more technical analysis.
        - ThIS method expects a JSON file at ../Json-Files/binance_map.json containing mappings.
        """
        try:
            with open("../Json-Files/binance_map.json", "r") as f:
                coin_map = json.load(f)
            return coin_map.get(self.coin_name.lower())
        except Exception as e:
            print(f"⚠️ Failed to load Binance symbol mapping: {e}")
            return None

    def fetch_data(self, days='max'):
        """
           Fetch daily historical price, volume, and market cap data for the coin from the CoinGecko API.

           Parameters:
           -----------
           days : str or int, optional
               The number of days to fetch data for. Can be a number (e.g., 365) or 'max' for full history.
               Default is 'max'.
           Returns: A JSON dictionary containing lists of prices, volumes, and market caps.
           Notes:
           - This method interacts with CoinGecko's /market_chart endpoint.
           - It retrieves time-series data for price, total volume, and market cap in USD.
           """
        print(f"🌐 Fetching price/volume/market cap for {self.coin_name}...")
        url = f"https://api.coingecko.com/api/v3/coins/{self.coin_name}/market_chart"
        params = {
            'vs_currency': 'usd',
            'days': str(days),
            'interval': 'daily'
        }
        try:
            response = requests.get(url, params=params,timeout=(5, 15))
            response.raise_for_status()
            print(f"✅ Fetched main chart data for {self.coin_name}")
            return response.json()
        except requests.exceptions.Timeout:
            print(f"⏳ Request timed out while fetching details for {self.coin_name}. Skipping...")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching data for {self.coin_name}: {e}")
            raise

    def fetch_coin_details(self):
        """
            Fetch metadata details for the coin from the CoinGecko API and store them in the coins self.details dictionary.
            Notes:
            ------
            - This method complements fetch_data() by retrieving non-time-series metadata.
        """
        print(f"🔎 Fetching coin details for {self.coin_name}...")
        url = f"https://api.coingecko.com/api/v3/coins/{self.coin_name}"
        try:
            response = requests.get(url,timeout=(5, 15))
            response.raise_for_status()
            data = response.json()
            self.details = {
                'circulating_supply': data.get('market_data', {}).get('circulating_supply'),
                'total_supply': data.get('market_data', {}).get('total_supply'),
                'developer_score': data.get('developer_score'),
                'social_score': data.get('community_data', {}).get('twitter_followers')
            }
            print(f"✅ Fetched coin details for {self.coin_name}")

            if self.details['developer_score'] is None:
                print("ℹ️ Developer score is missing (null in API).")
            if self.details['social_score'] is None:
                print("ℹ️ Social score is missing (null in API).")
        except requests.exceptions.Timeout:
            print(f"⏳ Request timed out while fetching details for {self.coin_name}. Skipping...")
            self.details = {}
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching coin details: {e}")
            self.details = {}

    def fetch_binance_ohlc(self, days=365):
        """
         Fetch daily OHLC (Open, High, Low, Close) trading data for the coin from the Binance API.
         Returns:pandas.DataFrame or None
             A DataFrame containing ['date', 'open', 'high', 'low', 'close'] columns,with all numeric fields converted to floats
         Notes:
         - Binance returns OHLC data as a list of 12 values per day. This method keeps only the
           first 5: timestamp (converted to date), open, high, low, and close.
         - The 'date' column is derived from the 'open_time' field (in milliseconds) and is
           used later for merging with CoinGecko data.
         - Requires a valid Binance symbol, loaded via the local symbol mapping file (see get_binance_symbol()).
         """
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
            response = requests.get(url, params=params,timeout=(5, 15))
            response.raise_for_status()
            data = response.json()    #binance return list of lists not dictionary
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'binance_volume',
                '_', '_', '_', '_', '_', '_'
            ])#reason for '_'  is response has 12 columns and i am only planning to use 6 of them
            df['date'] = pd.to_datetime(df['open_time'], unit='ms').dt.date    # Converts the 'open_time' column (which is in milliseconds since Unix epoch) and keeping date not time
            df = df[['date', 'open', 'high', 'low', 'close']].copy()           # makes copy and keeps only 6 neccesary columns
            df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float) # need to convert as api returns  values as strings
            print(f"✅ Binance OHLC data fetched for {symbol}")
            return df
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching Binance OHLC for {self.coin_name}: {e}")
            return None

    def process_data(self, data):
        def process_data(self, data):
            """
            Processes raw historical data from the CoinGecko API into a clean pandas DataFrame.

            Parameters:
            -----------
            data : dict  returned from the CoinGecko `/market_chart` endpoint.

            Returns:
            --------
            pandas.DataFrame
                A DataFrame stored in self.df, with the following columns:
                - date (converted from timestamp)
                - coin_name
                - price (USD)
                - volume (USD)
                - market_cap (USD)
                - pct_change (daily % change in price)
                - ma_3 (3-day moving average)
                - ma_7 (7-day moving average)

            Notes:
            - Percentage change and moving averages assume the data is in chronological order. It is recommended to sort by date beforehand if not already sorted.
            """

        print(f"🧮 Processing historical price data...")
        prices = data['prices']
        volumes = data['total_volumes']
        market_caps = data['market_caps']
        processed_data = []
        for i in range(len(prices)):
            date = datetime.utcfromtimestamp(prices[i][0] / 1000).date()
            price = prices[i][1]
            volume = volumes[i][1] if i < len(volumes) else None  # no need for i == len because highest valid index is len - 1(index 0)
            market_cap = market_caps[i][1] if i < len(market_caps) else None
            processed_data.append({
                'coin_name': self.coin_name,
                'price': price,
                'volume': volume,
                'market_cap': market_cap,
                'date': date
            })
        self.df = pd.DataFrame(processed_data)
        self.df['pct_change'] = self.df['price'].pct_change() * 100 # calculate daily % change in price based on previous row('.pct_change()' inbuild function)
        self.df['ma_3'] = self.df['price'].rolling(window=3).mean()
        self.df['ma_7'] = self.df['price'].rolling(window=7).mean()
        print("✅ Data processed.")
        return self.df

    def merge_on_date(self, base_df, extra_df, how='left'):
        def merge_on_date(self, base_df, extra_df, how='left'):
            """
            Merge two DataFrames on their 'date' column, aligning Binance OHLC data into CoinGecko's dataset.
            Returns:
            A new DataFrame with both datasets merged on the 'date' column.
            Notes:
            ------
            - This function safely handles missing data by returning base_df unchanged if extra_df is None.
            - For most use cases in this app, a left join ensures no loss of CoinGecko data if Binance data is partial.
            """

        print("🔗 Merging Binance OHLC into main dataset...")
        if base_df is None or extra_df is None:
            print("⚠️ Cannot merge: one of the DataFrames is None.")
            return base_df
        return pd.merge(base_df, extra_df, on='date', how=how)

    def store_to_db(self):
        try:
            conn = self.connect_to_db()
            with conn.cursor() as cur:# using 'with' — auto-closes after use, no cur.close() needed
                # Insert or get coin_id
                cur.execute("""
                    INSERT INTO crypto_data.coins (name, symbol)
                    VALUES (%s, %s)
                    ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name   --'EXCLUDED' is used to update(same name) so we can still RETURN the coin's id fr later use 
                    RETURNING id;
                """, (self.coin_name, self.get_binance_symbol() or None))
                coin_id = cur.fetchone()[0] # corresponds to id

                # Insert crypto_prices
                price_data = [                                          # Prepare all rows in self.df for bulk insert into crypto_prices (1 tuple per day)
                    (
                        coin_id, row['date'], row['price'], row['volume'], row['market_cap'],
                        row['pct_change'], row['ma_3'], row['ma_7'],
                        row.get('open'), row.get('high'), row.get('low'), row.get('close')
                    )
                    for _, row in self.df.iterrows()   # just the row, skip the index
                ]


                # Bulk insert all price rows; if a row already exists for this coin/date,
                # update only OHLC values — but only if the new values are not null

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
        # two levels up from this file: /Source_Code/process_coin/
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
        pickle_dir = os.path.join(base_dir, 'Pickle Files')

        # Ensure the directory exists
        os.makedirs(pickle_dir, exist_ok=True)

        # Build full file path
        pickle_file = os.path.join(pickle_dir, f"{self.coin_name}_data.pkl")

        try:
            with open(pickle_file, 'wb') as f:
                pickle.dump(self.df, f)
            print(f"✅ Data for {self.coin_name} saved to {pickle_file}!")
        except Exception as e:
            print(f"⚠️ Error saving data to pickle file: {e}")

    def load_from_pickle(self):
        # Get the base directory of the project (2 levels up from this file)
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

        # Build the path to the Pickle Files folder
        pickle_dir = os.path.join(base_dir, 'Pickle Files')

        # Construct the full path to the coin-specific pickle file
        pickle_file = os.path.join(pickle_dir, f"{self.coin_name}_data.pkl")

        try:
            # Open the pickle file in read-binary mode
            with open(pickle_file, 'rb') as f:
                # Load the DataFrame from the file and assign it to self.df
                # This recreates the coin's data inside the object
                self.df = pickle.load(f)

            # Confirmation message for successful load
            print(f"✅ Data for {self.coin_name} loaded from {pickle_file}!")

            # Return the DataFrame in case caller needs it
            return self.df

        except FileNotFoundError:
            print(f"⚠️ No pickle file found for {self.coin_name}.")
            return None

        except Exception as e:
            print(f"⚠️ Error loading data from pickle file: {e}")
            return None

    def process_and_store(self, days=365):
        print(f"Fetching and processing data for {self.coin_name}...")

        # Step 1: fetch historical price data
        raw_data = self.fetch_data(days)
        if raw_data is None:
            print(f"❌ No price data available for {self.coin_name}. Aborting.")
            return  # Stop further processing

        # Step 2: process price data
        self.process_data(raw_data)

        # Step 3: fetch metadata
        self.fetch_coin_details()

        # Step 4: fetch OHLC data from Binance
        ohlc_df = self.fetch_binance_ohlc(days)
        if ohlc_df is not None:
            self.df = self.merge_on_date(self.df, ohlc_df, how='left')
            self.df[['open', 'high', 'low', 'close']] = self.df[['open', 'high', 'low', 'close']].ffill()

        # Step 5: store, plot, save
        self.store_to_db()
        self.plot_data()
        self.save_to_pickle()
        return self.df

