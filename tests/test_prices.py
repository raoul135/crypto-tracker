import json
from pathlib import Path
from unittest import TestCase

from chart_demo import example
from Source_Code.coin_insights.coin_dataframe_builder import CoinDataProcessor
from Source_Code.coin_insights.coin_visuals import check_crossover
import pandas as pd


class PriceTests(TestCase):
    def test_windows(self):
        frame = example()
        self.assertAlmostEqual(frame.ma_3.iloc[-1], 124 / 3)
        self.assertAlmostEqual(frame.ma_7.iloc[-1], 270 / 7)
        self.assertEqual(frame.ma_7.isna().sum(), 6)

    def test_short_series_cannot_compare_averages(self):
        self.assertEqual(check_crossover(example().head(5))["signal"], "Insufficient MA data")

    def test_missing_candle_keeps_base_date(self):
        other = pd.DataFrame({"date": [3, 1], "open": [103, 101]})
        result = CoinDataProcessor().merge_on_date(example().head(3), other)
        self.assertEqual(result.date.tolist(), [1, 2, 3])
        self.assertEqual(result.open.iloc[0], 101)
        self.assertTrue(pd.isna(result.open.iloc[1]))
        self.assertEqual(result.open.iloc[2], 103)

    def test_no_second_series(self):
        frame = example()
        self.assertIs(CoinDataProcessor().merge_on_date(frame, None), frame)

    def test_symbol_alone_is_ambiguous_in_saved_snapshot(self):
        path = Path(__file__).resolve().parents[1] / "Source_Code/Json-Files/binance_map.json"
        mapping = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(mapping["bitcoin"], "BTCUSDT")
        self.assertGreater(sum(symbol == "BTCUSDT" for symbol in mapping.values()), 1)

    def test_volume_indicator_needs_volume(self):
        with self.assertRaisesRegex(ValueError, "volume"):
            CoinDataProcessor().detect_volume_spike(example())
