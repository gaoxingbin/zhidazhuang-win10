"""217: 定盘令新增两条纪律 — appended after the original lines, once, saved text kept."""
from pathlib import Path
import sys,tempfile,unittest
sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'core')]
from modification_one import DEFAULT_DISCIPLINE,DISCIPLINE_ADDED_217,Rules
from desktop_app import boot

NEW=['胜进只在一倍注码内，超一倍即为负追。','加注看码洞与加权平均。']

class Discipline217(unittest.TestCase):
    def test_default_keeps_original_and_adds_two(self):
        self.assertEqual(len(DEFAULT_DISCIPLINE),5)
        self.assertTrue(DEFAULT_DISCIPLINE[0].startswith('利润来自于下风中的码洞'))
        self.assertTrue(DEFAULT_DISCIPLINE[2].startswith('以上两点是只打'))
        self.assertEqual(DEFAULT_DISCIPLINE[3:],NEW)
        self.assertEqual(DISCIPLINE_ADDED_217,NEW)

    def test_saved_text_gets_new_lines_once(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
            c=boot(root)
            c.modification.set('discipline','我的第一条\n我的第二条')
            db=c.modification.db
            with db:db.execute("DELETE FROM modification_settings WHERE key='discipline.added.217'")
            Rules(c)  # simulate upgrade start
            text=c.modification.settings()['discipline']
            self.assertEqual(text.split('\n'),['我的第一条','我的第二条']+NEW)
            # user deletes a line afterwards: it must not come back
            c.modification.set('discipline','我的第一条')
            Rules(c)
            self.assertEqual(c.modification.settings()['discipline'],'我的第一条')

if __name__=='__main__':unittest.main()
