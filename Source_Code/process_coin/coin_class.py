import os
import pickle
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import psycopg2
from Source_Code.process_coin.coin_api_handler import CoinAPIHandler
from Source_Code.data_analysis.coin_processor import CoinDataProcessor
class CryptoCoin(CoinAPIHandler,CoinDataProcessor):
    """
        Initialize a CryptoCoin object for fetching, processing, and storing cryptocurrency data.

        Parameters:
        -----------
        coin_name : str
            The name of the cryptocurrency (e.g., 'bitcoin', 'ethereum').
        db_config :  optional(db not needed when loading file from pickle file)
            A dictionary with PostgreSQL connection details. If not provided, defaults to an empty dict but the 'process_coin' wont work .
        """
    def __init__(self, coin_name, db_config=None):
        super().__init__(coin_name)  # initializes CoinAPIHandler,CoinDataProcessor does not have a an __init__it only contains functions so no need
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
        print("✅ Data processed.")
        return self.df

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
                price_data = [
                    (
                        coin_id, row['date'], row['price'], row['volume'], row['market_cap'],
                        row['pct_change'], row['ma_3'], row['ma_7'],
                        row.get('open'), row.get('high'), row.get('low'), row.get('close'),
                        row.get('volatility'), row.get('bullish_cross'), row.get('bearish_cross'), row.get('rsi')
                    )
                    for _, row in self.df.iterrows()
                ]

                # Bulk insert all price rows; if a row already exists for this coin/date,
                # update only OHLC values — but only if the new values are not null

                cur.executemany("""
                    INSERT INTO crypto_data.crypto_prices
                    (coin_id, date, price_usd, volume, market_cap, pct_change, ma_3, ma_7,
                     open_price, high_price, low_price, close_price,
                     volatility, bullish_cross, bearish_cross,rsi)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (coin_id, date) DO UPDATE SET
                        open_price = COALESCE(EXCLUDED.open_price, crypto_data.crypto_prices.open_price),
                        high_price = COALESCE(EXCLUDED.high_price, crypto_data.crypto_prices.high_price),
                        low_price  = COALESCE(EXCLUDED.low_price,  crypto_data.crypto_prices.low_price),
                        close_price= COALESCE(EXCLUDED.close_price,crypto_data.crypto_prices.close_price),
                        rsi = COALESCE(EXCLUDED.rsi, crypto_data.crypto_prices.rsi)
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



    def plot_data(self, return_figure=False):
        print("📊 Plotting charts...")
        if self.df is None:
            print("⚠️ No data to plot. Please fetch and process the data first.")
            return None

        fig = plt.figure(figsize=(12, 8))

        plt.subplot(2, 1, 1)
        plt.plot(self.df['date'], self.df['price'], label='Price (Close)', color='blue')
        if 'open' in self.df:
            plt.plot(self.df['date'], self.df['open'], label='Open', linestyle='--', alpha=0.6)
        if 'high' in self.df:
            plt.plot(self.df['date'], self.df['high'], label='High', linestyle=':', alpha=0.6)
        if 'low' in self.df:
            plt.plot(self.df['date'], self.df['low'], label='Low', linestyle=':', alpha=0.6)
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

        if return_figure:
            return fig
        else:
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

        # Step 1: Fetch historical price data from CoinGecko
        raw_data = self.fetch_data(days)
        if raw_data is None:
            print(f"❌ No price data available for {self.coin_name}. Aborting.")
            return

        # Step 2: Process and convert to DataFrame
        self.process_data(raw_data)

        # Step 3: Fetch metadata (not stored in df but useful later)
        self.fetch_coin_details()

        # Step 4: fetch OHLC data from Binance
        ohlc_df = self.fetch_binance_ohlc(days)
        if ohlc_df is not None:
            # ✅ FIX: Normalize date formats before merging
            self.df['date'] = pd.to_datetime(self.df['date']).dt.date
            ohlc_df['date'] = pd.to_datetime(ohlc_df['date']).dt.date

            self.df = self.merge_on_date(self.df, ohlc_df, how='left')
            self.df[['open', 'high', 'low', 'close']] = self.df[['open', 'high', 'low', 'close']].ffill()
            self.df = self.df.drop_duplicates(subset='date', keep='last')

        # Step 5: Enrich DataFrame using inherited methods
        self.df = self.enrich_coin_dataframe(self.df)
        self.df = self.calculate_rsi(self.df)
        self.df = self.detect_volume_spike(self.df)
        self.df = self.apply_strength_scores(self.df)

        # Step 6: Store to database and save to pickle
        self.store_to_db()
        self.save_to_pickle()

        return self.df



