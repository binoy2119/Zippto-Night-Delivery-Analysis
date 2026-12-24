import re
import unittest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


class CityNightContributionTest(unittest.TestCase):
    def test_tower_readouts_match_refund_adjusted_contribution(self):
        order_metrics = pd.read_csv(ROOT / "streamlit_data" / "order_metrics.csv")
        night_rows = order_metrics[
            order_metrics["hour_band"].isin(["00-02", "02-04"])
        ]
        expected = night_rows.groupby("city").agg(
            orders=("orders", "sum"),
            cm_sum=("cm_sum", "sum"),
        )
        expected_labels = {
            city: f"{'−' if row.cm_sum < 0 else '+'}₹{abs(row.cm_sum / row.orders):,.2f}"
            for city, row in expected.iterrows()
        }

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
        self.assertFalse(app.exception, [str(item.value) for item in app.exception])

        rendered = "\n".join(item.value for item in app.markdown)
        readouts = re.findall(
            r'<div class="tower-readout"><strong>([^<]+)</strong>'
            r"<span>[^<]*? · ([^<]+) / order</span></div>",
            rendered,
        )
        actual_labels = dict(readouts)
        self.assertEqual(actual_labels, expected_labels)


if __name__ == "__main__":
    unittest.main()
