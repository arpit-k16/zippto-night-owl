import unittest

from streamlit.testing.v1 import AppTest

from dashboard.metrics import FILTERS, read, summary


class DashboardTests(unittest.TestCase):
    def test_all_filter_combinations(self):
        facts, buyers = read("metrics"), read("buyers")
        self.assertEqual(len(buyers), 405)
        for scope in buyers[FILTERS].to_dict("records"):
            values = summary(facts, buyers, scope)
            self.assertGreater(values["Orders"], 0)
            self.assertTrue(0 <= values["Repeat rate"] <= 1)
        self.assertEqual(facts.orders.sum(), 173726)
        self.assertAlmostEqual(facts.fixed.sum(), 2060800)
        for name in ["buyers", "metrics", "audit", "daily"]:
            self.assertNotIn("customer_id", read(name).columns)

    def test_app_dashboard(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "29,343")
        self.assertEqual(app.metric[3].value, "−₹21.52")
        self.assertEqual(app.metric[4].value, "85.72%")
        app.selectbox(key="band").select("Day").run()
        self.assertEqual(app.metric[0].value, "144,383")
        self.assertEqual(app.metric[3].value, "₹97.17")
        app.selectbox(key="city").select("Mumbai")
        app.selectbox(key="week").select("W12")
        app.selectbox(key="arm").select("Control").run()
        self.assertFalse(app.exception)
        app.selectbox[-1].select("SMUM01").run()
        self.assertFalse(app.exception)
        for view in ["Fee experiment", "Data quality"]:
            app.radio[0].set_value(view).run()
            self.assertFalse(app.exception)
