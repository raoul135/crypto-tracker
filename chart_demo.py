"""Reproduce the example chart from invented closes. No API or pickle reads."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from Source_Code.coin_insights.coin_dataframe_builder import CoinDataProcessor


def example():
    prices = [27, 29, 32, 31, 33, 36, 34, 31, 30, 32, 36, 40, 38, 35, 33, 37, 42, 45]
    frame = pd.DataFrame({"date": range(1, len(prices) + 1), "price": prices})
    return CoinDataProcessor().enrich_coin_dataframe(frame)


def draw(path):
    frame = example()
    fig, ax = plt.subplots(figsize=(11, 4.7), facecolor="#0b1828")
    fig.subplots_adjust(left=.07, bottom=.15, right=.95, top=.75)
    ax.set_facecolor("#0b1828")
    ax.grid(axis="y", color="#27394b")
    ax.spines[:].set_visible(False)
    ax.tick_params(colors="#b4c6d9", length=0, pad=10, labelsize=11)
    ax.set_xticks([1, 3, 6, 9, 12, 15, 18])
    ax.set_yticks([25, 30, 35, 40, 45])
    ax.set_xlim(1, 18.5)
    ax.set_ylim(25, 47)
    for col, label, colour in [("price", "Close", "#ecf4fd"), ("ma_3", "3 days", "#edbc81"),
                               ("ma_7", "7 days", "#bd9bfa")]:
        ax.plot(frame.date, frame[col], lw=2.5, label=label, color=colour)
        ax.scatter(18, frame[col].iloc[-1], color=colour, s=48, zorder=3)
    fig.text(.07, .87, "Closing price and moving averages", fontsize=20, color="white")
    fig.text(.07, .80, "18 fictional trading days   /   USD", fontsize=12, color="#b4c6d9")
    fig.legend(loc="upper right", ncol=3, bbox_to_anchor=(.96, .93), frameon=False,
               labelcolor="#ecf4fd", fontsize=12)
    fig.savefig(path, dpi=145, metadata={"Software": "Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    draw(Path(__file__).with_name("assets") / "chart.png")
