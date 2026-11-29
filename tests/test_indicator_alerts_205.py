import unittest
from indicator_alerts_205 import TransitionTracker
class TestTransitionTracker(unittest.TestCase):
    def test_neutral_repeat_and_simultaneous(self):
        t=TransitionTracker()
        self.assertEqual(t.update(b'B','86',(1,1,-1,-1)),[])
        self.assertEqual(t.update(b'BP','86',(0,0,0,0)),[])
        self.assertEqual(t.update(b'BPB','86',(1,1,-1,-1)),[])
        events=t.update(b'BPBP','86',(-1,-1,1,1))
        self.assertEqual(len(events),4)
        self.assertEqual(t.update(b'BPBP','86',(-1,-1,1,1)),[])
        self.assertEqual(t.update(b'BPBPP','86',(-1,-1,1,1)),[])
    def test_edit_and_mode_baseline(self):
        t=TransitionTracker()
        t.update(b'BB','86',(1,1,1,1))
        self.assertEqual(t.update(b'PP','86',(-1,-1,-1,-1)),[])
        self.assertEqual(t.update(b'PP','85',(1,1,1,1)),[])
        self.assertEqual(len(t.update(b'PPB','85',(-1,1,1,1))),1)
