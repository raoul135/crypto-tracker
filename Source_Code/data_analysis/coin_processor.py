import pandas as pd
import numpy as np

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

    def apply_strength_scores(self, df, window=7):
        from Source_Code.data_analysis.data_analysis import calculate_strength_score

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
