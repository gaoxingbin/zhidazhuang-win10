import unittest

from flip_rate_160 import flip_rate


class FlipRateTest(unittest.TestCase):
    def test_every_possible_flip_count_and_color(self):
        for flips in range(21):
            with self.subTest(flips=flips):
                results = (b"BP" * 11)[:flips + 1]
                results += results[-1:] * (20 - flips)
                shape, color = (("短路", "#16803c") if flips >= 12 else
                                ("混合", "#946200") if flips >= 9 else
                                ("长路", "#b3233c"))
                self.assertEqual(flip_rate(results), (flips, flips * 5, shape, color))

    def test_warmup_ties_and_rolling_window(self):
        results = "B" * 11 + "P" * 10
        self.assertIsNone(flip_rate(results[:-1] + "TT"))
        self.assertEqual(flip_rate(results), flip_rate("T".join(results)))
        self.assertEqual(flip_rate(results)[0], 1)
        self.assertEqual(flip_rate(results + "B")[0], 2)
        self.assertEqual(flip_rate(results + "P" * 11)[0], 0)
