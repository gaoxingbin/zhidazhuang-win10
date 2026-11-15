"""74: pure stock formulas; never share a calculation path with money."""
import math
import unittest
from stock_kline_engine import StockKLine, MA_PERIODS


class StockKLineTests(unittest.TestCase):
    def test_candles_match_each_valid_hand(self):
        series = StockKLine()
        series.extend("BBPPBP")
        self.assertEqual(list(series.closes), [1, 2, 1, 0, 1, 0])
        self.assertEqual(series.candle(0), (0, 1, 0, 1))
        self.assertEqual(series.candle(2), (2, 2, 1, 1))
        self.assertEqual(series.latest_summary(),
                         {"hands": 6, "banker": 3, "player": 3, "difference": 0})
        with self.assertRaises(ValueError):
            series.append("T")

    def test_hourly_ma_requires_110_complete_hands(self):
        series = StockKLine()
        series.extend("B" * 110)
        self.assertEqual(MA_PERIODS[0], 110)
        self.assertTrue(math.isnan(series.ma[110][108]))
        self.assertAlmostEqual(series.ma[110][109], 55.5)
        self.assertTrue(math.isnan(series.ma[330][-1]))

    def test_stock_macd_ema_12_26_9(self):
        series = StockKLine()
        series.extend("BBB")
        # First close initializes both EMAs, consistent with the viewer policy.
        self.assertEqual(series.dif[0], 0)
        ema12, ema26 = 1.0, 1.0
        dea = 0.0
        for i, close in enumerate([1, 2, 3]):
            if i:
                ema12 += (close - ema12) * 2 / 13
                ema26 += (close - ema26) * 2 / 27
            dif = ema12 - ema26
            dea += (dif - dea) * 2 / 10
            self.assertAlmostEqual(series.dif[i], dif, places=6)
            self.assertAlmostEqual(series.dea[i], dea, places=6)
            self.assertAlmostEqual(series.hist[i], (dif - dea) * 2, places=6)

    def test_kdj_and_bollinger_are_aligned(self):
        series = StockKLine()
        series.extend("B" * 25)
        self.assertEqual(len(series.k), 25)
        self.assertEqual(len(series.j), 25)
        self.assertTrue(math.isnan(series.bb_mid[18]))
        self.assertAlmostEqual(series.bb_mid[19], 10.5, places=4)
        self.assertGreater(series.bb_upper[19], series.bb_mid[19])
        self.assertLess(series.bb_lower[19], series.bb_mid[19])
        self.assertGreater(series.k[-1], 80)
        self.assertGreater(series.rsi[-1], 99)

    def test_replayed_correction_has_no_stale_values(self):
        old = StockKLine()
        old.extend("BBBPPP")
        corrected = StockKLine()
        corrected.extend("BPPPPP")
        self.assertEqual(old.count, corrected.count)
        self.assertNotEqual(old.closes[-1], corrected.closes[-1])
        self.assertNotEqual(old.dif[-1], corrected.dif[-1])
        self.assertEqual(len(corrected.ma[110]), 6)

    def test_big_history_is_append_only_inside_chart(self):
        series = StockKLine()
        series.extend("BP" * 1000)
        n = series.count
        series.append("B")
        self.assertEqual(series.count, n + 1)
        self.assertEqual(series.closes[-1], 1)
        self.assertEqual(series.results[-1], ord("B"))


if __name__ == "__main__":
    unittest.main()
