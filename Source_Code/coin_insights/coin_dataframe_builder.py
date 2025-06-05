import pandas as pd
from datetime import datetime
from Source_Code.coin_insights.coin_visuals import calculate_strength_score

class CoinDataProcessor:
    def enrich_coin_dataframe(self, df):
        df['pct_change'] = df['price'].pct_change() * 100
        df['ma_3'] = df['price'].rolling(window=3).mean()
        df['ma_7'] = df['price'].rolling(window=7).mean()
        df['volatility'] = df['pct_change'].rolling(window=7).std()

        diff = df['ma_3'] - df['ma_7']
        df['bullish_cross'] = (diff.shift(1) < 0) & (diff > 0)
        df['bearish_cross'] = (diff.shift(1) > 0) & (diff < 0)
        return df

    def calculate_rsi(self, df, window=14):
        delta = df['price'].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(window=window).mean()
        avg_loss = loss.rolling(window=window).mean()
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        df['rsi'] = rsi
        return df

    def detect_volume_spike(self, df, window=7, threshold=1.3):
        if 'volume' not in df.columns:
            raise ValueError("DataFrame must contain a 'volume' column")
        rolling_avg = df['volume'].rolling(window=window).mean()
        df['volume_spike'] = df['volume'] > (threshold * rolling_avg)
        return df

    def price_percentile(self, df):
        price = df['price'].iloc[-1]
        percentile = (df['price'] < price).mean() * 100
        print(f"📈 Current price is at the {percentile:.1f}th percentile of all prices.")

        # Add percentile value to the last row (NaN elsewhere)
        df['price_percentile'] = None
        df.at[df.index[-1], 'price_percentile'] = round(percentile, 1)

        return df

    def apply_strength_scores(self, df, window=7):

        scores = []
        labels = []

        for i in range(len(df)):
            if i < window - 1:
                scores.append(None)
                labels.append(None)
                continue

            chunk = df.iloc[i - window + 1:i + 1]
            score, label, _ = calculate_strength_score(chunk)
            scores.append(score)
            labels.append(label)

        df['strength_score'] = scores
        df['strength_label'] = labels
        return df
    def process_data(self, data):
        """
        Processes raw historical data from the CoinGecko API into a clean pandas DataFrame.

        Parameters:
        -----------
        data : dict  returned from the CoinGecko `/market_chart` endpoint.

        Returns:
        --------
        pandas.DataFrame
            A DataFrame stored in self.df, with the following columns:
            - date (converted from timestamp)
            - coin_name
            - price (USD)
            - volume (USD)
            - market_cap (USD)
            - pct_change (daily % change in price)
            - ma_3 (3-day moving average)
            - ma_7 (7-day moving average)
        """
        print(f"🧮 Processing historical price data...")
        prices = data['prices']
        volumes = data['total_volumes']
        market_caps = data['market_caps']
        processed_data = []
        for i in range(len(prices)):
            date = datetime.utcfromtimestamp(prices[i][0] / 1000).date()
            price = prices[i][1]
            volume = volumes[i][1] if i < len(volumes) else None  # no need for i == len because highest valid index is len - 1(index 0)
            market_cap = market_caps[i][1] if i < len(market_caps) else None
            processed_data.append({
                'coin_name': self.coin_name,
                'price': price,
                'volume': volume,
                'market_cap': market_cap,
                'date': date
            })
        self.df = pd.DataFrame(processed_data)
        print("✅ Data processed.")
        return self.df

    def merge_on_date(self, base_df, extra_df, how='left'):
        """
        Merge two DataFrames on their 'date' column, aligning Binance OHLC data into CoinGecko's dataset.
        Returns:
            A new DataFrame with both datasets merged on the 'date' column.
        Notes:
        ------
        - This function safely handles missing data by returning base_df unchanged if extra_df is None.
        - For most use cases in this app, a left join ensures no loss of CoinGecko data if Binance data is partial.
        """
        print("🔗 Merging Binance OHLC into main dataset...")
        if base_df is None or extra_df is None:
            print("⚠️ Cannot merge: one of the DataFrames is None.")
            return base_df
        return pd.merge(base_df, extra_df, on='date', how=how)
