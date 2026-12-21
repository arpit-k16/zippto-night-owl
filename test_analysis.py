"""Exercise the boundaries that can change the business answers."""
import sqlite3
import unittest

from analyze import LAUNCH, questions, sql


class NightOwlTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(sql("schema"))
        self.db.execute("INSERT INTO costs VALUES (?, 0.22, 7, 2300)", (LAUNCH,))
        self.db.executescript("""
            INSERT INTO stores VALUES ('A','Mumbai','True'), ('B','Mumbai','True');
            INSERT INTO rider_hours VALUES (0,58), (3,58), (4,42);
            INSERT INTO assignments VALUES
                ('u','free_delivery','2026-09-28'), ('v','control','2026-09-28'),
                ('w','control','2026-09-28');
        """)
        self.db.executemany("""
            INSERT INTO raw_orders
            (order_id, customer_id, store_id, city, created_at, status, gmv,
             is_test, discount, delivery_fee, delivered_minutes, promised_minutes)
            VALUES (?, ?, 'A', ?, ?, ?, ?, 'False', 0, 0, 10, 10)
        """, [
            ('pre','w','Mumbai','2026-09-27T18:29:59Z','DELIVERED',100),
            ('a','u','Bombay','2026-09-27T18:30:00Z','DELIVERED',100),
            ('a','u','Mumbai','2026-09-28 00:00:00','DELIVERED',100),
            ('b','v','Mumbai','2026-09-28 03:59:59','DELIVERED',100),
            ('c','u','Mumbai','2026-09-28 04:00:00','DELIVERED',100),
            ('a-R','u','Mumbai','2026-09-29 09:00:00','REFUNDED',-25),
        ])
        self.db.executescript(sql("clean"))
        self.answers = {num: rows for num, _, _, rows in questions(self.db)}

    def test_midnight_launch_and_four_am(self):
        self.assertEqual(self.answers["01"], [(4,)])
        self.assertEqual(self.answers["03"], [(66.67,)])
        self.assertEqual(self.answers["05"], [('Night', 100), ('Day', 100)])
        self.assertEqual(self.answers["10"], [(1,)])

    def test_refund_follows_parent(self):
        self.assertEqual(self.answers["02"], [(1, 'Mumbai', 275)])
        self.assertEqual(self.answers["09"], [('Night', 12.5), ('Day', 0)])

    def test_empty_store_is_charged_and_refund_date_does_not_extend_calendar(self):
        # 22 - 58 - 7 - (2 stores * 2300 / 2 orders) = -2343.
        self.assertEqual(self.answers["06"], [('Night', -2343), ('Day', -27)])

    def test_zero_order_assignee_is_included(self):
        self.assertEqual(self.answers["12"], [(1, 0.5, 100)])


if __name__ == "__main__":
    unittest.main()
