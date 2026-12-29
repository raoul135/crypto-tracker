"""Reproduce the gap in pandas and illustrate the unique key in SQLite."""
import sqlite3
from contextlib import closing
from unittest import TestCase
import pandas as pd


def series(missing):
    base = pd.DataFrame({"day": range(1, 19)})
    candles = base.assign(close=range(31, 49))
    joined = base.merge(candles[candles.day != missing], how="left", on="day")
    joined["estimated"] = joined.close.isna()
    joined["close"] = joined.close.ffill()
    return joined


class ImportReplay(TestCase):
    def test_preserve_the_missing_date_and_mark_the_estimate(self):
        rows = series(6)
        self.assertEqual(len(rows), 18)
        self.assertEqual(rows.loc[5, "close"], 35)
        self.assertEqual(rows[rows.estimated].day.tolist(), [6])

    def test_no_previous_observation(self):
        self.assertTrue(pd.isna(series(1).loc[0, "close"]))

    def test_repeated_import_and_late_correction(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE prices(asset TEXT, day INTEGER, close REAL, PRIMARY KEY(asset,day))")
            for missing, expected in ((6, 35), (6, 35), (None, 36)):
                rows = series(missing)
                db.executemany(
                    "INSERT INTO prices VALUES ('A', ?, ?) "
                    "ON CONFLICT(asset,day) DO UPDATE SET close=excluded.close",
                    [(int(row.day), float(row.close)) for row in rows.itertuples()],
                )
                self.assertEqual(db.execute("SELECT COUNT(*) FROM prices").fetchone(), (18,))
                self.assertEqual(db.execute("SELECT close FROM prices WHERE day=6").fetchone(),
                                 (expected,))
