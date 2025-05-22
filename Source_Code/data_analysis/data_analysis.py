import matplotlib.pyplot as plt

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
    volatility_df = df.copy()  # create new df to add column, not modifying original
    volatility_df['volatility'] = volatility_df['pct_change'].rolling(window).std()
    return volatility_df

def plot_volatility(df, coin_name='', return_figure=False):
    volatility_df = calculate_volatility(df, window=7)
    fig, ax1 = plt.subplots(figsize=(12, 6))

    # Plot price on the left y-axis
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Price (USD)", color="tab:blue")
    ax1.plot(volatility_df['date'], volatility_df['price'], label='Price', color='tab:blue')
    ax1.tick_params(axis='y', labelcolor="tab:blue")

    # Create right y-axis for volatility
    ax2 = ax1.twinx()
    ax2.set_ylabel("Volatility", color="tab:red")
    ax2.plot(volatility_df['date'], volatility_df['volatility'], label='Volatility', color='tab:red')
    ax2.tick_params(axis='y', labelcolor="tab:red")

    # Final touches
    plt.title(f"{coin_name} - Price and Volatility (Rolling 7-Day Std Dev)")
    fig.tight_layout()

    if return_figure:
        return fig
    else:
        plt.show()
