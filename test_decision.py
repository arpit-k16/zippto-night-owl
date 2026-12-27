import unittest

from analysis.decision import ASSIGNED, cities, scenarios


class DecisionTests(unittest.TestCase):
    def test_assignments_reconcile(self):
        self.assertEqual(sum(c for c, _ in ASSIGNED.values()), 20902)
        self.assertEqual(sum(f for _, f in ASSIGNED.values()), 21098)

    def test_memo_figures(self):
        data = cities()
        rounded = {k: round(v) for k, v in scenarios(data).items()}
        self.assertEqual(rounded, {"Continue as today": -631513,
                                   "Standard fee for everyone": -368029,
                                   "Pause Gurugram and Hyderabad nights": -102237,
                                   "Both actions": 69344})


if __name__ == "__main__":
    unittest.main()
