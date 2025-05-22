from db_utils import load_db_config
from oopversion import CryptoCoin
from Source_Code.data_analysis.data_analysis import plot_volatility, plot_crossover,calculate_crossover_points
# Load DB config from the file
db_config = load_db_config('../../pg_pass/pgpass.config')

def process_single_coin(coin_name, db_config):
    crypto_coin = CryptoCoin(coin_name, db_config)
    crypto_coin.process_and_store(days=365)
    return crypto_coin

aave = process_single_coin('aave', db_config)
print(aave.df.tail())
df =aave.df
df = calculate_crossover_points(df)
plot_crossover(aave.df, aave.coin_name)











