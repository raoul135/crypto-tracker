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

def plot_crossover(df):
    plt.figure(figsize=(12, 6))
    plt.plot(df['date'], df['price'], label='Price')
    plt.plot(df['date'], df['ma_3'], label='3-day MA')
    plt.plot(df['date'], df['ma_7'], label='7-day MA')
    result = check_crossover(df)
    signal = result['signal']
    plt.title(f"Price with Moving Average Crossover---{signal}")
    plt.xlabel("Date")
    plt.ylabel("Price (USD)")
    plt.legend()
    plt.tight_layout()
    plt.show()


def describe_price_stats(df):
    """
    Prints descriptive statistics for the 'price' column.

    Output includes count, mean, std, min, max, and percentiles.
    """
    print("📊 Descriptive statistics for price:\n")
    print(df['price'].describe())