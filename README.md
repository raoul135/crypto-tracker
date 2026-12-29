![A violet wave of glass bars represents a changing price series](assets/cover.jpg)

# Crypto-Tracker

**[Which days count in a moving average?](https://raoul.pages.dev/crypto-tracker#experiment)** On day 18, the last three closes average **41.33**. The last seven average **38.57**. Both use the same prices.

![Matplotlib chart of 18 fictional closes, with a three-day line ending above the seven-day line.](assets/chart.png)

The [chart script](chart_demo.py) uses the desktop app’s [pandas calculations](Source_Code/coin_insights/coin_dataframe_builder.py) on invented prices. The seven-day line starts on day seven because the window needs seven observations.

## Rebuild the chart

With Python 3.12 in a fresh virtual environment, run these commands from the repository root.

```sh
python -m pip install -r requirements-demo.txt
python chart_demo.py
python -m unittest discover -s tests -v
```

Open [assets/chart.png](assets/chart.png). This path needs no API, database or saved Python objects.

## How the desktop app combines two sources

1. **Identify the asset.** The [API client](Source_Code/process_coin/coin_api_handler.py) looks up a CoinGecko ID in the [saved Binance map](Source_Code/Json-Files/binance_map.json). Multiple IDs point to `BTCUSDT`. I’d verify the asset before relying on the pair.
2. **Align dates.** For the selected asset, a left join keeps CoinGecko days when a Binance candle is missing. The full processing path carries the previous candle forward across gaps. Those values are estimates. The join assumes the identity decision was correct.
3. **Store and display.** The [storage layer](Source_Code/process_coin/coin_class.py) updates PostgreSQL prices and metrics by coin ID and date. The [Tkinter interface](G_U_I/Crypto_Gui.py) uses [Matplotlib](Source_Code/coin_insights/coin_visuals.py) for price, volume and indicator charts.

[Tests for missing candles, short windows and ambiguous symbols](tests/test_prices.py) · [Desktop setup](DESKTOP.md)

I built Crypto-Tracker for the **SYNTRA Python Data Developer** programme in 2025.
