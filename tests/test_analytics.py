import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from campus_analytics import answer_analytics, chart_summaries


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame({
            "datetime": ["2011-01-03 08:00:00", "2011-01-03 17:00:00", "2011-01-08 17:00:00"],
            "workingday": [1, 1, 0], "weather": [1, 2, 1], "season": [1, 1, 1],
            "count": [10, 30, 20],
        })

    def test_charts_use_means_and_sample_sizes(self):
        result = chart_summaries(self.data)
        self.assertEqual(len(result["heatmap"]), 3)
        hour = next(row for row in result["day_types"] if row["hour"] == 17)
        self.assertEqual(hour["working"], 30)
        self.assertEqual(hour["non_working"], 20)
        self.assertEqual(result["weather_averages"][0]["hours"], 2)
        self.assertEqual(result["weather_averages"][0]["count"], 15)

    def test_numeric_answers_are_grounded(self):
        answer = answer_analytics("Which hours have the highest demand?", self.data)
        self.assertIn("17:00 (25.0 rentals/hour)", answer["answer"])
        self.assertIsNone(answer_analytics("Why does demand rise?", self.data))
        self.assertIn("60 total rentals", answer_analytics("What is the total rentals?", self.data)["answer"])


if __name__ == "__main__":
    unittest.main()
