"""Test build safety contracts, not Windows execution."""
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'build'))
from windows_acceptance import checked_report,assert_pe_x64,validate_retained
class Contracts(unittest.TestCase):
    def test_money_report_string(self):
        validate_retained({'count':3,'funds':'2140.00'})
        with self.assertRaises(RuntimeError):validate_retained({'count':3,'funds':'2140.01'})
        with self.assertRaises(RuntimeError):validate_retained({'count':2,'funds':'2140.00'})
    def test_failed_json_rejected_even_exit_zero(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'r.json'
            with self.assertRaises(RuntimeError):checked_report([sys.executable,'-c',"import pathlib;pathlib.Path(__import__('sys').argv[1]).write_text('{\"status\":\"failed\"}')",r],r)
    def test_stale_report_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'r.json';r.write_text('{}')
            with self.assertRaises(ValueError):checked_report(['must-not-run'],r)
    def test_wrong_pe_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'not-executable';r.write_bytes(b'not PE')
            with self.assertRaises(ValueError):assert_pe_x64(r)
    @unittest.skipIf(sys.platform=='win32','Linux fail-closed test')
    def test_no_install_on_linux(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)/'result'
            proc=subprocess.run([sys.executable,ROOT/'build/windows_acceptance.py','--installer','does-not-exist.exe','--output',r,'--isolated-windows-vm'])
            self.assertEqual(proc.returncode,2)
            self.assertEqual(json.loads((r/'installer-acceptance.json').read_text())['status'],'blocked')
if __name__=='__main__':unittest.main()
