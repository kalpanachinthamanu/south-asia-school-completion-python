from pathlib import Path
import tempfile
import unittest

import pandas as pd

from analysis import ROOT, compare_year, load_snapshot, scorecard


class CompletionChecks(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / "data/completion_snapshot.csv"
        self.sources = pd.read_csv(ROOT / "data/sources.csv")
        self.long = load_snapshot(self.path, self.sources)
        self.wide = scorecard(self.long)

    def test_same_year_order_and_gap(self):
        year = compare_year(self.wide, 2024)
        self.assertEqual(year["iso3"].tolist(), ["BGD", "IND", "PAK"])
        self.assertEqual(year["female_minus_male_pp"].tolist(), [20.8, 2.0, -2.5])

    def test_source_values_above_100_retained(self):
        self.assertEqual(self.wide.query("iso3 == 'NPL'").iloc[0]["female_pct"], 101.0)

    def test_no_cross_year_pairing(self):
        tiny = self.long.query("iso3 == 'IND'").copy()
        tiny.loc[tiny["sex"].eq("male"), "year"] = 2023
        self.assertTrue(scorecard(tiny).empty)

    def test_duplicates_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.csv"
            pd.concat([self.long, self.long.iloc[[0]]]).to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_snapshot(path, self.sources)


if __name__ == "__main__":
    unittest.main()
