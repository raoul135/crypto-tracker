import matplotlib.pyplot as plt
import pandas as pd

def plot_volume_bar(df, coin_name='', return_figure=False):
    if 'volume' not in df.columns:
        print("⚠️ 'volume' column not found in DataFrame.")
        return None

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.bar(df['date'], df['volume'], color='steelblue', width=1.0, edgecolor='black')

    ax.set_title(f"{coin_name.upper()} - Daily Trading Volume")
    ax.set_xlabel("Date")
    ax.set_ylabel("Volume (USD)")
    ax.grid(True, axis='y', linestyle='--', alpha=0.6)

    if return_figure:
        return fig
    else:
        plt.tight_layout()
        plt.show()



def check_crossover(df):
    """
    Returns a basic crossover signal dictionary based on the latest ma_3 and ma_7 values.
    Used for display in crossover plot titles.
    """
    if df.empty or 'ma_3' not in df.columns or 'ma_7' not in df.columns:
        return {"date": None, "signal": "No data", "ma_3": None, "ma_7": None}

    latest = df.iloc[-1]

    if pd.isna(latest['ma_3']) or pd.isna(latest['ma_7']):
        return {"date": latest.get('date', None), "signal": "Insufficient MA data", "ma_3": None, "ma_7": None}

    if latest['ma_3'] > latest['ma_7']:
        return {
            "date": latest['date'],
            "signal": "Bullish crossover",
            "ma_3": latest['ma_3'],
            "ma_7": latest['ma_7']
        }
    else:
        return {
            "date": latest['date'],
            "signal": "Bearish or neutral",
            "ma_3": latest['ma_3'],
            "ma_7": latest['ma_7']
        }


def plot_crossover(df, coin_name='', return_figure=False):
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df['date'], df['price'], label='Price')
    ax.plot(df['date'], df['ma_3'], label='3-day MA')
    ax.plot(df['date'], df['ma_7'], label='7-day MA')

    if 'bullish_cross' in df.columns and 'bearish_cross' in df.columns:
        bullish = df[df['bullish_cross'] == True]
        ax.scatter(bullish['date'], bullish['ma_3'], color='green', marker='^', label='Bullish Cross')

        bearish = df[df['bearish_cross'] == True]
        ax.scatter(bearish['date'], bearish['ma_3'], color='red', marker='v', label='Bearish Cross')

    result = check_crossover(df)
    signal = result['signal']
    ax.set_title(f"{coin_name} - Price with Moving Average Crossover --- {signal}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend()
    fig.tight_layout()

    if return_figure:
        return fig
    else:
        plt.show()

def plot_data(df, coin_name='', return_figure=False):
    if df is None or df.empty:
        print("⚠️ No data to plot.")
        return None

    fig = plt.figure(figsize=(12, 8))

    # Price and OHLC
    plt.subplot(2, 1, 1)
    plt.plot(df['date'], df['price'], label='Price (Close)', color='blue')
    if 'open' in df:
        plt.plot(df['date'], df['open'], label='Open', linestyle='--', alpha=0.6)
    if 'high' in df:
        plt.plot(df['date'], df['high'], label='High', linestyle=':', alpha=0.6)
    if 'low' in df:
        plt.plot(df['date'], df['low'], label='Low', linestyle=':', alpha=0.6)
    if 'ma_3' in df:
        plt.plot(df['date'], df['ma_3'], label='3-Day MA', color='orange')
    if 'ma_7' in df:
        plt.plot(df['date'], df['ma_7'], label='7-Day MA', color='purple')
    plt.xlabel('Date')
    plt.ylabel('Price (USD)')
    plt.title(f'{coin_name.upper()} - OHLC + Moving Averages')
    plt.legend()

    # Percentage Change
    plt.subplot(2, 1, 2)
    if 'pct_change' in df:
        plt.plot(df['date'], df['pct_change'], label='Percentage Change', color='red')
        plt.xlabel('Date')
        plt.ylabel('Percentage Change (%)')
        plt.title(f'{coin_name.upper()} - Daily % Change')
        plt.legend()

    plt.tight_layout()

    if return_figure:
        return fig
    else:
        plt.show()
        print("✅ Plot displayed.")

def plot_rsi(df, coin_name='', return_figure=False):
    if 'rsi' not in df.columns:
        print("⚠️ No RSI data available in DataFrame.")
        return None

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(df['date'], df['rsi'], label='RSI', color='darkorange')
    ax.axhline(70, color='red', linestyle='--', label='Overbought (70)')
    ax.axhline(30, color='green', linestyle='--', label='Oversold (30)')
    ax.set_title(f"{coin_name.upper()} - Relative Strength Index (RSI)")
    ax.set_xlabel("Date")
    ax.set_ylabel("RSI Value")
    ax.legend()
    ax.grid(True)

    if return_figure:
        return fig
    else:
        plt.show()


def plot_volatility(df, coin_name='', return_figure=False):
    if 'volatility' not in df.columns:
        print("⚠️ Missing volatility column. Did you forget to enrich the DataFrame?")
        return None

    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Price (USD)", color="tab:blue")
    line1, = ax1.plot(df['date'], df['price'], label='Price (USD)', color='tab:blue')
    ax1.tick_params(axis='y', labelcolor="tab:blue")

    ax2 = ax1.twinx()
    ax2.set_ylabel("Volatility", color="tab:red")
    line2, = ax2.plot(df['date'], df['volatility'], label='Volatility (7-Day Std Dev)', color='tab:red')
    ax2.tick_params(axis='y', labelcolor="tab:red")

    lines = [line1, line2]
    labels = [line.get_label() for line in lines]
    ax1.legend(lines, labels, loc='upper left')

    plt.title(f"{coin_name} - Price and Volatility (Rolling 7-Day Std Dev)")
    fig.tight_layout()

    if return_figure:
        return fig
    else:
        plt.show()


def plot_volume_spikes(df, coin_name='', return_figure=False):
    if 'volume' not in df.columns or 'volume_spike' not in df.columns:
        print("⚠️ Missing 'volume' or 'volume_spike' columns.")
        return None

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(df['date'], df['volume'], label='Volume', color='blue', linewidth=1)

    spikes = df[df['volume_spike']]
    ax.scatter(spikes['date'], spikes['volume'], color='red', label='Spike', zorder=5)

    ax.set_title(f"{coin_name.upper()} - Volume & Spikes")
    ax.set_xlabel("Date")
    ax.set_ylabel("Volume")
    ax.legend()
    ax.grid(True)

    if return_figure:
        return fig
    else:
        plt.show()


def calculate_strength_score(df_chunk):
    if df_chunk.empty or len(df_chunk) < 7 or any(pd.isna(df_chunk.iloc[-1][col]) for col in ['ma_3', 'ma_7', 'price']):
        return 0, "Insufficient Data", {}

    score = 0
    breakdown = {}

    # Average percent change
    avg_pct_change = df_chunk['pct_change'].mean()
    breakdown['avg_pct_change'] = round(avg_pct_change, 2)
    if avg_pct_change > 0:
        score += 1
        breakdown['pct_change_contrib'] = "+1 (positive trend)"
    else:
        breakdown['pct_change_contrib'] = "+0 (no trend)"

    # Latest values
    ma_3 = df_chunk['ma_3'].iloc[-1]
    ma_7 = df_chunk['ma_7'].iloc[-1]
    price = df_chunk['price'].iloc[-1]

    breakdown['last_price'] = round(price, 2)
    breakdown['ma_3'] = round(ma_3, 2)
    breakdown['ma_7'] = round(ma_7, 2)

    if price > ma_7:
        score += 1
        breakdown['ma_7_contrib'] = "+1 (above MA7)"
    else:
        breakdown['ma_7_contrib'] = "+0 (below MA7)"

    if price > ma_3:
        score += 0.5
        breakdown['ma_3_contrib'] = "+0.5 (above MA3)"
    else:
        breakdown['ma_3_contrib'] = "+0 (below MA3)"

    # Volatility
    avg_volatility = df_chunk['volatility'].mean()
    breakdown['avg_volatility'] = round(avg_volatility, 2)
    if avg_volatility < 5:
        score += 1
        breakdown['volatility_contrib'] = "+1 (low volatility)"
    else:
        breakdown['volatility_contrib'] = "+0"

    # Crossovers
    bullish = df_chunk['bullish_cross'].sum()
    bearish = df_chunk['bearish_cross'].sum()
    score += 0.5 * bullish
    score -= 0.5 * bearish
    breakdown['bullish_crosses'] = int(bullish)
    breakdown['bearish_crosses'] = int(bearish)
    breakdown['bullish_contrib'] = f"+{0.5 * bullish:.1f}"
    breakdown['bearish_contrib'] = f"-{0.5 * bearish:.1f}"

    # RSI
    rsi = df_chunk['rsi'].iloc[-1]
    breakdown['rsi'] = round(rsi, 2)
    if rsi > 70:
        score -= 0.5
        breakdown['rsi_contrib'] = "-0.5 (overbought)"
    elif rsi < 30:
        score += 1
        breakdown['rsi_contrib'] = "+1 (oversold)"
    else:
        score += 0.5
        breakdown['rsi_contrib'] = "+0.5 (neutral)"

    # Volume Spike
    if 'volume_spike' in df_chunk.columns:
        spikes = df_chunk['volume_spike'].sum()
        breakdown['volume_spike_days'] = int(spikes)
        if spikes >= 2:
            score += 1
            breakdown['volume_spike_contrib'] = "+1 (spikes detected)"
        elif spikes == 1:
            score += 0.5
            breakdown['volume_spike_contrib'] = "+0.5 (1 spike)"
        else:
            breakdown['volume_spike_contrib'] = "+0 (no spike)"

    # 🔥 Price Percentile (latest price vs all previous in chunk)
    percentile = (df_chunk['price'] < price).mean() * 100
    breakdown['price_percentile'] = round(percentile, 1)

    if percentile < 25:
        score += 1
        breakdown['percentile_contrib'] = "+1 (low percentile - possibly undervalued)"
    elif percentile > 75:
        score -= 0.5
        breakdown['percentile_contrib'] = "-0.5 (high percentile - possibly overbought)"
    else:
        breakdown['percentile_contrib'] = "+0 (neutral range)"

    # Final label
    score = round(score, 2)
    if score >= 3.5:
        label = "🔥 Strong / Bullish"
    elif score >= 2.0:
        label = "👍 Moderate"
    elif score >= 0.5:
        label = "😐 Neutral"
    else:
        label = "🔻 Weak / Bearish"

    return score, label, breakdown


def describe_price_stats(df):
    print("📊 Descriptive statistics for price:\n")
    print(df['price'].describe())

    print("\n💡 Extra Metrics:")
    print(f"Price Range: {df['price'].max() - df['price'].min():.2f}")
    print(f"Mean % Change: {df['pct_change'].mean():.2f}%")
    print(f"Max % Change: {df['pct_change'].max():.2f}%")
    print(f"Min % Change: {df['pct_change'].min():.2f}%")
    print(f"Standard Deviation: {df['price'].std():.2f}")
    print(f"Rolling Volatility (last 7d): {df['volatility'].tail(7).mean():.2f}")
    print(f"Latest RSI: {df['rsi'].iloc[-1]:.2f}")
    print(f"Bullish Crosses: {df['bullish_cross'].sum()}")
    print(f"Bearish Crosses: {df['bearish_cross'].sum()}")

