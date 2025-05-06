import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../Source_Code')))

from Source_Code.process_coin.oopversion import CryptoCoin

dummy_config = {}
eos = CryptoCoin('eos', dummy_config)
df_eos = eos.load_from_pickle()
print(df_eos.head())

