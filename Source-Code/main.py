from db_utils import load_db_config
from oopversion import CryptoCoin

# Load DB config from the file
db_config = load_db_config('../pg_pass/pgpass.config')

# List of coins you want to fetch data for
coins_to_fetch = ['bitcoin', 'ethereum', 'cardano', 'solana', 'litecoin']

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

# Now you can access and work with a specific coin's instance like this:
# For example, if you want to fetch the latest data for 'ethereum':
ethereum_instance = crypto_coin_instances['ethereum']
print(ethereum_instance.df)  # You can access the processed DataFrame







