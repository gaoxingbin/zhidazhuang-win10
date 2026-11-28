import unittest,sys,tempfile,json,sqlite3
from pathlib import Path
from datetime import datetime,timezone,timedelta
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'core')]
from commission_stats_164 import CommissionStats,charge,session_display,STAMP
from auto_close_164 import AutoClose164
from daily_close_log_102 import DailyCloseLog
from app_controller import Controller

class Commission164Tests(unittest.TestCase):
    def test_readonly_history_precision_sessions_and_corrections(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE events(global_count,request_id,payload,state,valid,id)')
        start=datetime(2026,11,24,10,tzinfo=timezone.utc)
        def add(n,result,stake,profit,at=None,direction='B'):
            event=dict(a=result,b=stake,_direction=direction)
            if at:event[STAMP]=at.isoformat()
            db.execute('INSERT INTO events VALUES(?,?,?,?,?,?)',(n,str(n),json.dumps(event),json.dumps(dict(D=profit)),1,n))
        add(1,'B',100,'95')
        add(2,'B',100,'95',start)
        add(3,'P',100,'-100',start+timedelta(minutes=5))
        add(4,'B',0,'0',start+timedelta(minutes=6))
        add(5,'B',0.1,'0.10',start+timedelta(minutes=7))
        add(6,'B',200,'190',start+timedelta(minutes=8))
        add(7,'P',100,'100',start+timedelta(minutes=9),'P')
        stats=CommissionStats()
        now=start+timedelta(minutes=10)
        v=stats.view(db,7,['one'],now)
        self.assertEqual(v['total'],dict(count=3,amount='20.00',average='6.67'))
        self.assertEqual(v['undated']['amount'],'5.00')
        self.assertEqual(v['session'],dict(count=2,amount='15.00',average='7.50'))
        self.assertEqual(session_display(v,start+timedelta(hours=2,minutes=9))['count'],0)
        add(8,'B',20,'19',start+timedelta(hours=3))
        v=stats.view(db,8,['one'],start+timedelta(hours=3))
        self.assertEqual(v['session']['amount'],'1.00')
        self.assertEqual(v['days']['2026-11-24']['amount'],'16.00')
        self.assertEqual(v['total']['amount'],'21.00')
        self.assertEqual(CommissionStats().view(db,8,['one'],start+timedelta(hours=3)),v)
        db.execute("UPDATE events SET valid=0 WHERE id=6")
        v=stats.view(db,8,['edited'],start+timedelta(hours=3))
        self.assertEqual(v['total']['amount'],'11.00')

    def test_auto_close_restart_idempotence_and_same_day_note(self):
        with tempfile.TemporaryDirectory() as root:
            log=DailyCloseLog(root)
            auto=AutoClose164(root,log)
            t=datetime(2026,11,24,10,tzinfo=timezone.utc)
            def v(at,request,balance):
                return dict(funds=str(balance),modification=dict(current=dict(diff=1,average=5,money_number=1)),
                            commission=dict(last_at=at.isoformat(),last_request=request))
            a=v(t,'first',1000)
            self.assertFalse(auto.observe(a,t))
            self.assertFalse(auto.observe(a,t+timedelta(hours=1,minutes=59)))
            auto=AutoClose164(root,DailyCloseLog(root))
            self.assertTrue(auto.observe(a,t+timedelta(hours=2)))
            self.assertFalse(auto.observe(a,t+timedelta(hours=3)))
            auto.log.save_note('2026-11-24','keep')
            b=v(t+timedelta(hours=4),'second',1050)
            self.assertFalse(auto.observe(b,t+timedelta(hours=4)))
            self.assertTrue(auto.observe(b,t+timedelta(hours=6)))
            self.assertEqual(len(auto.log.rows),1)
            self.assertEqual(auto.log.rows[0]['balance'],'1050')
            self.assertEqual(auto.log.rows[0]['note'],'keep')
            self.assertEqual(DailyCloseLog(root).rows,auto.log.rows)

    def test_203_manual_close_immediate_latest_and_stale_auto_ignored(self):
        with tempfile.TemporaryDirectory() as root:
            log=DailyCloseLog(root)
            auto=AutoClose164(root,log)
            t=datetime(2026,11,24,10,tzinfo=timezone.utc)
            def v(at,request,balance):
                return dict(funds=str(balance),modification=dict(current=dict(diff=1,average=5,money_number=1)),
                            commission=dict(last_at=at.isoformat(),last_request=request))
            first=v(t,'first',1000)
            self.assertFalse(auto.observe(first,t))
            log.close(v(t,'first',1100),t+timedelta(minutes=10))
            log.save_note('2026-11-24','keep')
            log.close(v(t,'first',1150),t+timedelta(minutes=20))
            self.assertEqual(len(log.rows),1)
            self.assertEqual(log.history()[0]['balance'],'1150')
            auto=AutoClose164(root,DailyCloseLog(root))
            self.assertFalse(auto.observe(first,t+timedelta(hours=2)))
            self.assertEqual(auto.log.rows[0]['balance'],'1150')
            self.assertEqual(auto.log.rows[0]['note'],'keep')
            later=t+timedelta(hours=4)
            second=v(later,'second',1200)
            self.assertFalse(auto.observe(second,later))
            self.assertTrue(auto.observe(second,later+timedelta(hours=2)))
            self.assertEqual(auto.log.rows[0]['balance'],'1200')
            auto.log.close(v(later,'second',1250),later+timedelta(hours=3))
            self.assertFalse(auto.observe(second,later+timedelta(hours=4)))
            self.assertEqual(len(auto.log.rows),1)
            self.assertEqual(DailyCloseLog(root).rows[0]['balance'],'1250')
            self.assertEqual(auto.log.rows[0]['note'],'keep')

    def test_controller_restarts_and_duplicate_request(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c=Controller(root)
            try:
                t=datetime.now(timezone.utc)
                with patch('commission_stats_164.now_local',return_value=t):
                    before=c.record('B',100,request_id='unique-first')
                    self.assertEqual(before['commission']['session']['amount'],'5.00')
                    c.restart_small_round()
                    self.assertEqual(c.snapshot()['commission']['session']['amount'],'5.00')
                    again=c.record('B',100,request_id='unique-first')
                    self.assertEqual(again['state'],before['state'])
                    self.assertEqual(again['commission']['total']['amount'],'5.00')
                    c.record('T',100)
                    self.assertEqual(c.snapshot()['commission']['total']['amount'],'5.00')
                    c.record('P',100)
                    self.assertEqual(c.snapshot()['commission']['total']['amount'],'5.00')
                    c.record('B',200)
                    self.assertEqual(c.snapshot()['commission']['session']['amount'],'15.00')
                c.close(False);c=Controller(root)
                self.assertEqual(c.snapshot()['commission']['total']['amount'],'15.00')
            finally:
                c.close(False)
