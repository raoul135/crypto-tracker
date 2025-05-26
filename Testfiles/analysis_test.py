from Source_Code.process_coin.coin_class import CryptoCoin
from Source_Code.data_analysis.data_analysis import *


bitcoin = CryptoCoin("bitcoin")
bitcoin_df =bitcoin.load_from_pickle()

#basic statistics
bitcoin_stats = describe_price_stats(bitcoin_df)
#getting crossover result
result = check_crossover(bitcoin.df)
#plotting result
bitcoin_crossover_plot =plot_crossover(bitcoin_df,bitcoin.coin_name)
print(bitcoin_stats)
bitcoin_volatility = plot_volatility(bitcoin_df,bitcoin.coin_name)
