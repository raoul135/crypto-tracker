import requests
import json

# Fetch all coin names and symbols from CoinGecko
coingecko_url = "https://api.coingecko.com/api/v3/coins/list"
response = requests.get(coingecko_url)
response.raise_for_status()
coingecko_data = response.json()
name_to_symbol = {item['id']: item['symbol'].upper() for item in coingecko_data}

# Fetch all Binance USDT pairs
binance_url = "https://api.binance.com/api/v3/exchangeInfo"
response = requests.get(binance_url)
response.raise_for_status()
binance_data = response.json()['symbols']
binance_symbol_map = {
    item['baseAsset'].upper(): item['symbol']
    for item in binance_data if item['quoteAsset'] == 'USDT'
}
print(binance_symbol_map)
# Combine into coin name -> Binance symbol
coin_name_to_binance_symbol = {}
for name, symbol in name_to_symbol.items():
    if symbol in binance_symbol_map:
        coin_name_to_binance_symbol[name] = binance_symbol_map[symbol]

# Save as binance_map.json
with open("../Json-Files/binance_map.json", "w") as f:
    json.dump(coin_name_to_binance_symbol, f, indent=2)

print(f"✅ Saved {len(coin_name_to_binance_symbol)} coin name mappings to 'binance_map.json'")

