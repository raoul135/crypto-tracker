import pandas as pd
from db_utils import load_db_config
from coin_class import CryptoCoin
from Source_Code.coin_insights.coin_visuals import *

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)       # Don't wrap columns
pd.set_option('display.max_colwidth', None)  # Show full content in wide columns


# Load DB config from the file
db_config = load_db_config('../../pg_pass/pgpass.config')

def process_single_coin(coin_name, db_config):
    crypto_coin = CryptoCoin(coin_name, db_config)
    crypto_coin.process_and_store(days=365)
    return crypto_coin

vechain = process_single_coin('vechain', db_config)

print('-'*150)
print(vechain.df.tail())



