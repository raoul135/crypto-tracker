import matplotlib.pyplot as plt



def enrich_coin_dataframe(df):
    """
    Enriches the coin DataFrame with financial indicators:
    - Percentage price change
    - Moving averages (3-day and 7-day)
    - 7-day rolling volatility (std of pct_change)
    - Bullish and bearish crossover signals

    Parameters:
    df (pd.DataFrame): The original coin price DataFrame with at least 'price' column.

    Returns:
    pd.DataFrame: Enriched DataFrame with new analytical columns added.
    """

    df['pct_change'] = df['price'].pct_change() * 100
    df['ma_3'] = df['price'].rolling(window=3).mean()
    df['ma_7'] = df['price'].rolling(window=7).mean()
    df['volatility'] = df['pct_change'].rolling(window=7).std()

    df['bullish_cross'] = ((df['ma_3'] - df['ma_7']).shift(1) < 0) & ((df['ma_3'] - df['ma_7']) > 0)
    df['bearish_cross'] = ((df['ma_3'] - df['ma_7']).shift(1) > 0) & ((df['ma_3'] - df['ma_7']) < 0)
    print("✅ Data enrichment completed: added pct_change, ma_3, ma_7, volatility, bullish/bearish cross.")
    return df

def check_crossover(df):
    '''
    Returns a basic crossover signal based on the latest ma_3 and ma_7 values.
    '''

    latest = df.iloc[-1]  # Get the most recent row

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


def plot_rsi(df, coin_name='', return_figure=False):
    """
    Plots the RSI (Relative Strength Index) for a coin.

    Parameters:
        df (DataFrame): Must include 'date' and 'rsi' columns.
        coin_name (str): Used for the chart title.
        return_figure (bool): If True, return the figure object for GUI embedding.

    Returns:
        Figure or None
    """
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
def plot_crossover(df, coin_name='', return_figure=False):
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df['date'], df['price'], label='Price')
    ax.plot(df['date'], df['ma_3'], label='3-day MA')
    ax.plot(df['date'], df['ma_7'], label='7-day MA')

    # Plot crossover points if columns exist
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


def describe_price_stats(df):
    """
    Prints descriptive statistics for the 'price' column.

    Output includes count, mean, std, min, max, and percentiles.
    """
    print("📊 Descriptive statistics for price:\n")
    print(df['price'].describe())

def calculate_crossover_points(df):
    diff = df['ma_3'] - df['ma_7']
    df['bullish_cross'] = ((diff.shift(1) < 0) & (diff > 0))
    df['bearish_cross'] = ((diff.shift(1) > 0) & (diff < 0))
    return df

def calculate_volatility(df, window=7):
    df['volatility'] = df['pct_change'].rolling(window=window).std()
    return df

import matplotlib.pyplot as plt


def detect_volume_spike(df, window=7, threshold=1.3):
    """
    Adds a 'volume_spike' column that flags when today's volume is significantly
    above the rolling average.

    Parameters:
        df (DataFrame): Must include a 'volume' column.
        window (int): Number of days for rolling average (default: 7).
        threshold (float): Multiplier above average to be considered a spike (default: 1.5).

    Returns:
        DataFrame: with new boolean column 'volume_spike'.
    """
    if 'volume' not in df.columns:
        raise ValueError("DataFrame must contain a 'volume' column")

    rolling_avg = df['volume'].rolling(window=window).mean()
    df['volume_spike'] = df['volume'] > (threshold * rolling_avg)

    return df
import matplotlib.pyplot as plt

def plot_volume_spikes(df, coin_name='', return_figure=False):
    """
    Plots volume over time and highlights spike days with red dots.

    Parameters:
        df (DataFrame): Must include 'volume' and 'volume_spike'
        coin_name (str): Optional title
        return_figure (bool): If True, returns the matplotlib figure

    Returns:
        fig or None
    """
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


def plot_volatility(df, coin_name='', return_figure=False):
    volatility_df = calculate_volatility(df, window=7)
    fig, ax1 = plt.subplots(figsize=(12, 6))

    # Plot price on the left y-axis
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Price (USD)", color="tab:blue")
    line1, = ax1.plot(volatility_df['date'], volatility_df['price'], label='Price (USD)', color='tab:blue')
    ax1.tick_params(axis='y', labelcolor="tab:blue")

    # Create right y-axis for volatility
    ax2 = ax1.twinx()
    ax2.set_ylabel("Volatility", color="tab:red")
    line2, = ax2.plot(volatility_df['date'], volatility_df['volatility'], label='Volatility (7-Day Std Dev)', color='tab:red')
    ax2.tick_params(axis='y', labelcolor="tab:red")

    # Add a legend for both lines on ax1
    lines = [line1, line2]
    labels = [line.get_label() for line in lines]
    ax1.legend(lines, labels, loc='upper left')  # Adjust location as needed

    # Final touches
    plt.title(f"{coin_name} - Price and Volatility (Rolling 7-Day Std Dev)")
    fig.tight_layout()

    if return_figure:
        return fig
    else:
        plt.show()


def calculate_strength_score(df_chunk):
    score = 0
    breakdown = {}

    # % Change
    avg_pct_change = df_chunk['pct_change'].mean()
    breakdown['avg_pct_change'] = round(avg_pct_change, 2)
    if avg_pct_change > 0:
        score += 1
        breakdown['pct_change_contrib'] = "+1 (positive trend)"
    else:
        breakdown['pct_change_contrib'] = "+0 (no trend)"

    # Price vs MA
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

    # Volume spikes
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

    # Final score and label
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

def apply_strength_scores(df, window=7):
    """
    Applies strength score calculation over the full DataFrame using a rolling window.
    Adds 'strength_score' and 'strength_label' columns to the DataFrame.
    """
    scores = []
    labels = []

    for i in range(len(df)):
        if i < window - 1:
            scores.append(None)
            labels.append(None)
            continue

        chunk = df.iloc[i - window + 1:i + 1]
        score, label,_ = calculate_strength_score(chunk)
        scores.append(score)
        labels.append(label)

    df['strength_score'] = scores
    df['strength_label'] = labels
    return df



def calculate_rsi(df, window=14):
    """
    Adds a 'rsi' column to the DataFrame using the Relative Strength Index formula.

    Parameters:
        df (DataFrame): Must contain a 'price' column.
        window (int): The period over which to calculate RSI (default is 14).

    Returns:
        DataFrame: Original DataFrame with a new 'rsi' column.
    """
    delta = df['price'].diff()

    # Separate gains and losses
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # Calculate the average gain and average loss
    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()

    # Relative Strength (RS)
    rs = avg_gain / avg_loss

    # RSI calculation
    rsi = 100 - (100 / (1 + rs))

    # Assign RSI column to DataFrame
    df['rsi'] = rsi

    return df

