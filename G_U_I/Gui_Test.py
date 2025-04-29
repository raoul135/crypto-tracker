import requests
import pandas as pd
import psycopg2
from datetime import datetime, timezone
import matplotlib.pyplot as plt
import pickle
import os
import tkinter as tk
from tkinter import messagebox
from db_utils import load_db_config
from oopversion import CryptoCoin

class CryptoCoin:
    def __init__(self, coin_name, db_config):
        self.coin_name = coin_name
        self.db_config = db_config  # Database configuration
        self.df = None

        # Initialize Tkinter window
        self.root = tk.Tk()
        self.root.title(f"{self.coin_name} Crypto Info")

        # Setup GUI elements
        self.coin_label = tk.Label(self.root, text=f"Cryptocurrency: {self.coin_name}")
        self.coin_label.pack(pady=10)

        self.fetch_button = tk.Button(self.root, text="Fetch Data", command=self.fetch_data_gui)
        self.fetch_button.pack(pady=5)

        self.store_button = tk.Button(self.root, text="Store to DB", command=self.store_to_db_gui)
        self.store_button.pack(pady=5)

        self.plot_button = tk.Button(self.root, text="Plot Data", command=self.plot_data_gui)
        self.plot_button.pack(pady=5)

        self.save_button = tk.Button(self.root, text="Save Data to Pickle", command=self.save_to_pickle_gui)
        self.save_button.pack(pady=5)

    def fetch_data_gui(self):
        try:
            data = self.fetch_data()  # This will call the existing method
            messagebox.showinfo("Success", "Data fetched successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error fetching data: {e}")

    def store_to_db_gui(self):
        try:
            self.store_to_db()  # This will call the existing method
            messagebox.showinfo("Success", "Data stored to DB successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error storing data: {e}")

    def plot_data_gui(self):
        try:
            self.plot_data()  # This will call the existing method
            messagebox.showinfo("Success", "Data plotted successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error plotting data: {e}")

    def save_to_pickle_gui(self):
        try:
            self.save_to_pickle()  # This will call the existing method
            messagebox.showinfo("Success", "Data saved to pickle successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Error saving to pickle: {e}")

    def run_gui(self):
        self.root.mainloop()

    def connect_to_db(self):
        """
        Connect to PostgreSQL database using the configuration provided.
        :return: psycopg2 connection object
        """
        try:
            conn = psycopg2.connect(
                dbname=self.db_config['dbname'],
                user=self.db_config['user'],
                password=self.db_config['password'],
                host=self.db_config['host'],
                port=self.db_config['port']
            )
            return conn
        except Exception as e:
            print(f"⚠️ Error connecting to the database: {e}")
            raise

    import requests

    def fetch_data(self, days='max'):
        """
        Fetch historical market data for the given cryptocurrency.
        :param days: int, number of days to fetch data for
        :return: dict, response from the API
        """
        url = f"https://api.coingecko.com/api/v3/coins/{self.coin_name}/market_chart"
        params = {
            'vs_currency': 'usd',
            'days': str(days),
            'interval': 'daily'
        }
        headers = {
            'Authorization': 'Bearer CG-roRq87boS6VJYrDXJdcs4GMf'
        }

        try:
            response = requests.get(url, params=params, headers=headers)  # Pass the headers here
            response.raise_for_status()  # Raise an error if the request fails
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error fetching data for {self.coin_name}: {e}")
            raise

    def process_data(self, data):
        """
        Process fetched market data and prepare a pandas DataFrame with price, volume, market cap, etc.
        :param data: dict, data fetched from the API
        :return: pd.DataFrame, processed data
        """
        prices = data['prices']
        volumes = data['total_volumes']
        market_caps = data['market_caps']

        processed_data = []

        # Process data for each day
        for i in range(len(prices)):
            date = datetime.fromtimestamp(prices[i][0] / 1000, tz=timezone.utc).date()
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

        # Create DataFrame from processed data
        self.df = pd.DataFrame(processed_data)

        # Calculate pct_change (percentage change in price)
        self.df['pct_change'] = self.df['price'].pct_change() * 100

        # Calculate 3-day and 7-day moving averages
        self.df['ma_3'] = self.df['price'].rolling(window=3).mean()
        self.df['ma_7'] = self.df['price'].rolling(window=7).mean()
        print(self.df)
        return self.df

    def store_to_db(self):
        """
        Store the processed data into PostgreSQL database.
        """
        try:
            conn = self.connect_to_db()  # Establish a connection to the database
            with conn.cursor() as cur:
                # Prepare data for bulk insertion
                data_to_insert = [
                    (row['coin_name'], row['date'], row['price'], row['volume'], row['market_cap'], row['pct_change'],
                     row['ma_3'], row['ma_7'])
                    for _, row in self.df.iterrows()
                ]

                # Insert data into the database
                cur.executemany(""" 
                    INSERT INTO crypto_data.crypto_prices 
                    (coin_name, date, price_usd, volume, market_cap, pct_change, ma_3, ma_7) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s) 
                    ON CONFLICT (coin_name, date) DO NOTHING 
                """, data_to_insert)

                conn.commit()  # Commit the transaction
                print(f"✅ Data for {self.coin_name} updated successfully!")
        except Exception as e:
            print(f"⚠️ Error during data insert: {e}")
        finally:
            # Ensure that the connection is always closed
            conn.close()

    def plot_data(self):
        """
        Plot price, moving averages, and percentage change for the cryptocurrency.
        """
        if self.df is None:
            print("⚠️ No data to plot. Please fetch and process the data first.")
            return

        plt.figure(figsize=(10, 6))

        # Plot Price and Moving Averages
        plt.subplot(2, 1, 1)  # 2 rows, 1 column, first subplot
        plt.plot(self.df['date'], self.df['price'], label='Price (USD)', color='blue')
        plt.plot(self.df['date'], self.df['ma_3'], label='3-Day MA', color='orange')
        plt.plot(self.df['date'], self.df['ma_7'], label='7-Day MA', color='green')
        plt.xlabel('Date')
        plt.ylabel('Price (USD)')
        plt.title(f'{self.coin_name} Price and Moving Averages')
        plt.legend()

        # Plot Percentage Change
        plt.subplot(2, 1, 2)  # 2 rows, 1 column, second subplot
        plt.plot(self.df['date'], self.df['pct_change'], label='Percentage Change', color='red')
        plt.xlabel('Date')
        plt.ylabel('Percentage Change (%)')
        plt.title(f'{self.coin_name} Percentage Change')
        plt.legend()

        # Display the plots
        plt.tight_layout()
        plt.show()

    def save_to_pickle(self):
        """
        Save the processed data to a pickle file for later use.
        """
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Goes up from Testfiles to final-project
        pickle_dir = os.path.join(base_dir, 'Pickle Files')
        pickle_file = os.path.join(pickle_dir, f"{self.coin_name}_data.pkl")
        try:
            with open(pickle_file, 'wb') as f:
                pickle.dump(self.df, f)
            print(f"✅ Data for {self.coin_name} saved to {pickle_file}!")
        except Exception as e:
            print(f"⚠️ Error saving data to pickle file: {e}")

    def load_from_pickle(self):
        """
        Load the processed data from a pickle file.
        :return: pd.DataFrame, the loaded DataFrame
        """
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Goes up from Testfiles to final-project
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
        """
        A helper function to fetch, process, store, plot, and pickle the data.
        :param days: int, number of days to fetch data for
        """
        # Fetch and process the data
        data = self.fetch_data(days)
        self.process_data(data)

        # Store the data in the database
        self.store_to_db()

        # Plot the data
        self.plot_data()

        # Save the processed data to a pickle file for later use
        self.save_to_pickle()

        # Return the processed DataFrame
        return self.df


# Load DB config from the file
db_config = load_db_config('../pg_pass/pgpass.config')

# List of coins you want to fetch data for
coins_to_fetch = ['tron', 'ripple']

# Dictionary to store the instances of CryptoCoin for each coin
crypto_coin_instances = {}

# Iterate through each coin
for coin in coins_to_fetch:
    print(f"Fetching and processing data for {coin}...")

    # Create an instance of the CryptoCoin class for each coin
    crypto_coin = CryptoCoin(coin, db_config)  # Pass db_config to CryptoCoin instance

    # Store the instance in the dictionary using the coin name as the key
    crypto_coin_instances[coin] = crypto_coin

    # Call the process_and_store function to handle the entire process
    crypto_coin.process_and_store(days=365)  # Fetch, process, store, plot, and save pickle

    # Launch the GUI for the current coin
    crypto_coin.run_gui()  # This will launch the Tkinter GUI for this coin

# Now you can access and work with a specific coin's instance like this:
# For example, if you want to fetch the latest data for 'tron':
tron_instance = crypto_coin_instances['tron']
print(tron_instance.df)  # You can access the processed DataFrame

# Print out all the coins
for coin in crypto_coin_instances:
    print(coin)