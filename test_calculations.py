"""Тесты формул: python -m unittest -v"""

import unittest

from calculations import calculate_equipment, max_daily_output


class TestCalculateEquipment(unittest.TestCase):
    def test_reference_case(self):
        """Кейс из методички: 2 т/сут, 8 ч, 60 % теста — по одной машине."""
        r = calculate_equipment(2.0, 8.0, 60.0, 0.5, 0.3, 0.4)
        self.assertAlmostEqual(r.P_tlp, 0.125)
        self.assertAlmostEqual(r.P_tlt, 0.075)
        self.assertAlmostEqual(r.P_tlf, 0.05)
        self.assertEqual((r.n_pa, r.n_tm, r.n_k), (1, 1, 1))

    def test_rounds_up_not_down(self):
        """0.26 автомата — это уже 1, а не 0. И 1.01 — это 2."""
        r = calculate_equipment(2.0, 8.0, 60.0, 0.48, 0.3, 0.4)
        self.assertEqual(r.n_pa, 1)
        r = calculate_equipment(2.0, 8.0, 60.0, 0.1249, 0.3, 0.4)
        self.assertEqual(r.n_pa, 2)

    def test_tons_of_the_same(self):
        """Ровно кратно — лишняя машина не появляется (0.25/0.5 = 0.5 -> 1)."""
        r = calculate_equipment(2.0, 8.0, 60.0, 0.125, 0.075, 0.05)
        self.assertEqual((r.n_pa, r.n_tm, r.n_k), (1, 1, 1))

    def test_big_output(self):
        """40 т/сут -> P_тлп = 2.5 т/ч: 5 автоматов, 5 тестомесилок, 3 куттера."""
        r = calculate_equipment(40.0, 8.0, 60.0, 0.5, 0.3, 0.4)
        self.assertEqual((r.n_pa, r.n_tm, r.n_k), (5, 5, 3))

    def test_dict_style_access_still_works(self):
        r = calculate_equipment(2.0, 8.0, 60.0, 0.5, 0.3, 0.4)
        self.assertEqual(r["n_pa"], 1)
        self.assertEqual(r.as_dict()["n_k"], 1)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            calculate_equipment(0, 8, 60, 0.5, 0.3, 0.4)          # ноль
        with self.assertRaises(ValueError):
            calculate_equipment(-2, 8, 60, 0.5, 0.3, 0.4)         # минус
        with self.assertRaises(ValueError):
            calculate_equipment(2, 8, 60, 0, 0.3, 0.4)            # деление на ноль
        with self.assertRaises(ValueError):
            calculate_equipment("два", 8, 60, 0.5, 0.3, 0.4)      # не число
        with self.assertRaises(ValueError):
            calculate_equipment(2, 8, 100, 0.5, 0.3, 0.4)         # тесто без фарша


class TestMaxDailyOutput(unittest.TestCase):
    def test_matches_reference(self):
        """3 машины каждого типа: автомат 1.5, тестомесилка 1.5, куттер 2 т/ч -> узкое место 1.5 т/ч -> 24 т/сут."""
        cap = max_daily_output(60.0, 0.5, 0.3, 0.4, t=8.0, limit=3)
        self.assertAlmostEqual(cap, 24.0)

    def test_limit_below_three(self):
        """По одной машине: 0.5 т/ч -> 8 т/сут."""
        cap = max_daily_output(60.0, 0.5, 0.3, 0.4, t=8.0, limit=1)
        self.assertAlmostEqual(cap, 8.0)


if __name__ == "__main__":
    unittest.main()
