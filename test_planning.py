from pathlib import Path
import unittest

import numpy as np
from streamlit.testing.v1 import AppTest

from analysis.break_even import economics
from analysis.forecast import forecast, predict, report
from dashboard.ask import answer, HELP
from dashboard.metrics import read


class PlanningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = {name: read(name) for name in ("buyers", "metrics", "daily")}
        cls.night = cls.tables["metrics"].query("band == 'Night'")

    def test_predict_uses_same_weekday(self):
        series = np.arange(21).reshape(3, 7, 1)
        np.testing.assert_equal(predict(series, 1), series[-1])
        np.testing.assert_equal(predict(series, .5), .25 * series[0] + .25 * series[1] + .5 * series[2])

    def test_forecast_reconciliation_and_report(self):
        scores, f = forecast(self.tables["daily"], self.night)
        self.assertEqual(len(f), 20)
        self.assertEqual(f["Week starting"].min(), "2026-11-23")
        self.assertEqual(f["Week starting"].max(), "2026-12-14")
        self.assertTrue(((f.Low <= f.Orders) & (f.Orders <= f.High)).all())
        for _, week in f.groupby("Week starting"):
            for col in ["Orders", "Margin"]:
                self.assertAlmostEqual(week[week.City != "All"][col].sum(),
                                       week[week.City == "All"][col].iloc[0])
        self.assertEqual(report(scores, f), Path("reports/forecast_results.md").read_text(encoding="utf8"))

    def test_missing_dates_rejected(self):
        with self.assertRaises(ValueError):
            forecast(self.tables["daily"].iloc[1:], self.night)

    def test_break_even(self):
        result = economics(self.night)
        self.assertAlmostEqual(result["cm"], self.night.cm.sum())
        self.assertGreaterEqual(result["unit"] * result["threshold"], result["fixed"])
        self.assertLess(result["unit"] * (result["threshold"] - 1), result["fixed"])
        self.assertIsNone(economics(self.night, rider=100)["threshold"])
        self.assertAlmostEqual(economics(self.night, fee=10)["cm"] - result["cm"], 293430)

    def test_questions(self):
        result, ctx = answer("Why is Hyderabad losing money?", self.tables)
        self.assertIn("-52.14", result)
        self.assertIn("-9.41", answer("And Mumbai?", self.tables, ctx)[0])
        self.assertIn("85.72%", answer("repeat rate", self.tables)[0])
        self.assertIn("144,383", answer("day orders", self.tables)[0])
        self.assertIn("14,269", answer("forecast", self.tables)[0])
        self.assertEqual(answer("DROP TABLE launched", self.tables)[0], HELP)

    def test_ui(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        for page in ["Demand forecast", "Break-even", "Ask the data"]:
            app.radio[0].set_value(page).run()
            self.assertFalse(app.exception)
            if page == "Demand forecast":
                self.assertEqual(app.metric[0].value, "14,269")
                app.selectbox[0].select("Mumbai").run()
                self.assertFalse(app.exception)
            if page == "Break-even":
                self.assertEqual(app.selectbox[0].value, "Mumbai")
                app.selectbox[0].select("All").run()
                app.slider[0].set_value(50).run()
                self.assertEqual(app.metric[1].value, "44,014")
                self.assertIn("0 more orders", app.markdown[-1].value)
        app.chat_input[0].set_value("How many night orders?").run()
        self.assertFalse(app.exception)
        self.assertIn("29,343", app.session_state.history[-1][1])
