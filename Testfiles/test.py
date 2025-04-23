import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../Source-Code')))

from oopversion import CryptoCoin

# Just use a dummy config since we won’t use it
dummy_config = {}

# Create instance for the coin (e.g. 'bitcoin')
btc = CryptoCoin('bitcoin', dummy_config)

# Load from the pickle file
df = btc.load_from_pickle()

# Use it
print(df.head())