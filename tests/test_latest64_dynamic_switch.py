"""Verify zero default and real signal amounts in the live 63 desktop app."""
import sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
import tkinter as tk
from desktop_app import Desktop

def exercise(path, scenario):
    root=tk.Tk()
    app=Desktop(root,path)
    def wait():
        deadline=time.monotonic()+60
        while app.busy or app.controller is None or not hasattr(app,"view"):
            root.update()
            time.sleep(.02)
            assert time.monotonic()<deadline,"63 startup or recording exceeded deadline"
        root.update()
    def hand(c):
        stake=app.bet.get()
        app.record_buttons[0 if c=="B" else 1].invoke()
        wait()
        return stake
    try:
        wait()
        assert root.title() == "只打庄81858-76"
        assert app.bet.get() == "0"
        if scenario == "ppp_miss":
            assert hand("B") == "0"
            assert hand("P") == "0"
            assert hand("P") == "0"
            assert app.six_model_ui.text.get() == "下庄  10"
            assert hand("P") == "10"
            assert hand("P") == "0"
            assert hand("P") == "0"
            assert app.six_model_ui.text.get() == "下庄  20"
            assert hand("P") == "20"
            six = app.view["six_model"]
            assert six["pause_reason"] == "ppp_missed"
            assert not six["active"] and six["tier_index"] == 2
        else:
            app.bet.set("150")
            assert hand("P") == "150"
            assert app.view["modification"]["current"]["average_exact"] is not None
            assert app.bet.get() == "0"
            assert hand("B") == "0"
            assert hand("B") == "0"
            assert hand("B") == "0"
            assert app.view["six_model"]["pause_reason"] == "three_bankers"
        assert app.six_model_ui.text.get() == ""
        assert app.bet.get() == "0"
        before = app.view["funds"]
        count = app.view["state"]["S"]
        assert hand("P") == "0"
        assert app.view["funds"] == before
        assert app.view["state"]["S"] == count + 1
        assert app.bet.get() == "0"
    finally:
        if app.controller and not app.busy:
            app.submit(lambda:app.controller.close(False),lambda _:None,"Closing v63 fixture")
            deadline=time.monotonic()+50
            while app.busy and time.monotonic()<deadline:
                root.update()
                time.sleep(.02)
            assert not app.busy
            app.controller.workspace.audit.close()
        app.ui_closed=True
        app.executor.shutdown(wait=True)
        root.destroy()

with tempfile.TemporaryDirectory(prefix="zdb63-dynamic-") as folder:
    exercise(Path(folder)/"ppp","ppp_miss")
    exercise(Path(folder)/"3bankers","three_bankers")
