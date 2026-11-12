"""v60 Windows Tk smoke test: main screen stake box is blank without signal."""
import sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
import tkinter as tk
from desktop_app import Desktop

with tempfile.TemporaryDirectory(prefix="zdb60-ui-") as td:
    root=tk.Tk()
    root.geometry("1100x850+0+0")
    app=Desktop(root,Path(td)/"data")
    def wait():
        deadline=time.monotonic()+45
        while app.busy or app.controller is None or not hasattr(app,"view"):
            root.update()
            time.sleep(.01)
            assert time.monotonic()<deadline,"controller start timeout"
        root.update()
    def hand(char):
        app.record_buttons[0 if char=="B" else 1].invoke()
        wait()
    try:
        wait()
        assert root.title()=="只打庄81858-60",root.title()
        assert app.six_model_ui.frame.winfo_ismapped()
        assert app.six_model_ui.text.get()==""
        assert app.bet.get()=="15"
        for char in "BPP":hand(char)
        assert app.six_model_ui.text.get()=="下庄  10",app.six_model_ui.text.get()
        assert app.bet.get()=="10"
        hand("P") # losing stage 1
        assert app.six_model_ui.text.get()==""
        assert app.bet.get()=="0" # no signal in the active one/two-bank mode
        hand("P");hand("P")
        assert app.six_model_ui.text.get()=="下庄  20"
        assert app.bet.get()=="20"
        hand("B") # winning stage 2 -> reset stage 1
        hand("B");hand("B") # 3 continuous bankers pause
        assert app.view["six_model"]["active"] is False
        assert app.six_model_ui.text.get()==""
        assert app.bet.get()=="15" # original 59 input restored
        for char in "P"*9:hand(char)
        assert app.six_model_ui.text.get()==""
        hand("B") # resumes on next single B, no premature signal
        assert app.view["six_model"]["active"] is True
        assert app.six_model_ui.text.get()==""
        # The model uses the EXACT same underlying original B/P ledger.
        n=app.view["state"]["S"]
        assert n==19,n
        # Tk-thread must not read SQLite directly; visible rows use the sole 59 ledger.
        assert len(app.tree.get_children())==n
        print("LATEST60_INLINE_SIGNAL_AND_59_LINKAGE_PASSED")
    finally:
        # All controller database operations, including close, must run on its
        # dedicated worker thread; never close SQLite directly from Tk thread.
        if app.controller:
            if not app.busy:
                app.submit(lambda:app.controller.close(False),lambda _ :None,
                           "正在安全关闭独立测试账本……")
            wait_deadline=time.monotonic()+45
            while app.busy and time.monotonic()<wait_deadline:
                root.update()
                time.sleep(.02)
            assert not app.busy, "controller close timed out"
            app.controller.workspace.audit.close()
        app.ui_closed=True
        app.executor.shutdown(wait=True)
        root.destroy()
