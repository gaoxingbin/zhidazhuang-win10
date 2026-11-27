import tempfile
import unittest
from datetime import datetime
from decimal import Decimal
from daily_capital_curves_119 import CurveRounds

def row(day,balance):
    return {"closed_at":f"2026-11-{day:02}T20:00:00-05:00","balance":str(balance)}

class CapitalCurveTest(unittest.TestCase):
    def test_archive_and_continuity(self):
        with tempfile.TemporaryDirectory() as d:
            r=CurveRounds(d); rows=[row(1,1000),row(2,1100),row(3,1050)]
            self.assertEqual([v for _,v in r.series(rows)[0]],[0,100,50])
            r.finish(rows,1075,datetime.fromisoformat("2026-11-03T21:00:00-05:00"))
            r=CurveRounds(d)
            cur,hist,archives=r.series(rows+[row(4,1200)])
            self.assertEqual([v for _,v in cur],[0,125])
            self.assertEqual([v for _,v in hist],[0,100,50,75,200])
            self.assertEqual([v for _,v in archives[0][2]],[0,100,50,75])
            self.assertEqual(len(archives),1)
    def test_live_endpoint_preserves_saved_points(self):
        from daily_capital_curves_119 import with_live_balance
        stamp = datetime.fromisoformat("2026-11-26T19:48:00-05:00")
        points = [("2026-11-26T18:00:00-05:00", Decimal("3749.75"))]
        view = {"funds": "3711.50", "virtual": {"initial": "13000"}}
        live = with_live_balance(points, view, stamp)
        self.assertEqual(live[-1], (stamp.isoformat(), Decimal("3711.50")))
        self.assertEqual(points, live[:-1])
        self.assertEqual(with_live_balance([], view, stamp)[-1][1], Decimal("3711.50"))

    def test_no_data_or_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            r=CurveRounds(d)
            self.assertEqual(r.series([]),([],[],[]))
            with self.assertRaises(ValueError):r.finish([],100)
            rows=[row(1,100),row(2,105)]
            r.finish(rows,105,datetime.fromisoformat("2026-11-02T21:00:00-05:00"))
            with self.assertRaises(ValueError):r.finish(rows,105,datetime.fromisoformat("2026-11-02T22:00:00-05:00"))
