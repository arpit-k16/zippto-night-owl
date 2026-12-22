"""Synthetic checks for experiment denominators, timing and unit economics."""
import sqlite3
import unittest

import numpy as np

import analyze
from analysis.estimates import conversion, fade, ratios


class ExperimentTests(unittest.TestCase):
    def test_user_rollup(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript(analyze.sql('schema'))
        db.executescript("""
            CREATE TABLE customers(customer_id TEXT PRIMARY KEY, city TEXT, signup_date TEXT);
            INSERT INTO customers VALUES ('a','Mumbai','2026-01-01'),('b','Mumbai','2026-01-01');
            INSERT INTO assignments VALUES ('a','free_delivery','2026-09-28'),('b','control','2026-09-28');
            INSERT INTO stores VALUES ('s','Mumbai','True');
            INSERT INTO costs VALUES ('2026-09-28 00:00:00',.22,7,2300);
            INSERT INTO rider_hours VALUES (0,58),(4,42);
        """)
        db.executemany("""
            INSERT INTO raw_orders
            (order_id,customer_id,store_id,created_at,status,gmv,discount,delivery_fee,is_test)
            VALUES (?,'a','s',?,'DELIVERED',500,0,0,'False')
        """, list(enumerate(['2026-09-27 04:00:00', '2026-09-28 00:00:00',
                            '2026-09-28 00:59:00', '2026-09-28 04:00:00',
                            '2026-11-22 00:00:00'])))
        db.executescript(analyze.sql('clean'))
        db.executescript(analyze.sql('experiment'))
        a, b = db.execute(analyze.sql('customer_behavior')).fetchall()
        self.assertEqual((a['before_day'], a['after_day']), (1, 1))
        self.assertEqual((a['w1'], a['w8'], a['nights']), (2, 1, 3))
        self.assertEqual(a['variable_cm'], 3 * 45)
        # Each occupied store-night is allocated once. Idle costs stay at network level.
        self.assertEqual(a['allocated_cm'], 3 * 45 - 2 * 2300)
        self.assertEqual((b['nights'], b['after_day'], b['allocated_cm']), (0, 0, 0))

    def test_conversion_counts_users_once(self):
        effect = conversion(np.array([0, 0, 1, 9]), np.array([0, 0, 0, 1]))
        self.assertEqual((effect.treatment, effect.control, effect.delta), (50, 25, 25))

    def test_weekly_change_is_paired_within_user(self):
        data = {f'w{i}': np.array([1, 0]) if i <= 4 else np.array([0, 2]) for i in range(1, 9)}
        np.testing.assert_array_equal(fade(data), [-1, 2])

    def test_order_weighted_ratios_and_repeatable_intervals(self):
        fields = [('nights', int), ('gmv', float), ('allocated_cm', float)]
        a = np.array([(1, 100, 2), (3, 900, -6), (0, 0, 0)] * 10, dtype=fields)
        b = np.array([(1, 200, 0), (1, 200, 0)] * 10, dtype=fields)
        results = ratios(a, b, draws=100)
        self.assertEqual(results, ratios(a, b, draws=100))
        self.assertEqual(results[0].delta, 50)
        self.assertEqual(results[1].delta, -1)


if __name__ == '__main__':
    unittest.main()
