from Source_Code.process_coin.oopversion import CryptoCoin
from data_analysis import *


bitcoin = CryptoCoin("bitcoin")
bitcoin_df =bitcoin.load_from_pickle()

#basic statistics
bitcoin_stats = describe_price_stats(bitcoin_df)
#getting crossover result
result = check_crossover(bitcoin.df)
#plotting result
bitcoin_plot =plot_crossover(bitcoin_df)
print(bitcoin_stats)

