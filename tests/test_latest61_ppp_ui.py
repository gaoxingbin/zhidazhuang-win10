"""61 Windows smoke: losing first PPP ends chase prompts until new banker."""
from pathlib import Path
import sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
import tkinter as tk
from desktop_app import Desktop

with tempfile.TemporaryDirectory(prefix="zdb61-ppp-native-") as td:
    root=tk.Tk()
    app=Desktop(root,Path(td)/"data")
    def wait():
        deadline=time.monotonic()+60
        while (app.busy or app.controller is None
               or not hasattr(app,"view")):
            root.update()
            time.sleep(.02)
            assert time.monotonic()<deadline,"UI timed out"
        root.update()
    def add(char):
        app.record_buttons[0 if char=="B" else 1].invoke()
        wait()
    try:
        wait()
        for char in "BPP":add(char)
        assert app.six_model_ui.text.get()=="下庄  10"
        add("P")                   # unsuccessful BPP wager
        assert app.six_model_ui.text.get()==""
        add("P");add("P")
        assert app.six_model_ui.text.get()=="下庄  20"  # first PPP
        add("P")                   # first PPP wager also loses -> suspend
        state=app.view["six_model"]
        assert not state["active"],state
        assert state["pause_reason"]=="ppp_missed"
        assert state["tier_index"]==2
        assert app.six_model_ui.text.get()==""
        assert app.bet.get()=="0",app.bet.get()
        for _ in range(12):add("P")
        state=app.view["six_model"]
        assert not state["active"]
        assert state["bets"]==2
        assert state["tier_index"]==2
        assert app.six_model_ui.text.get()==""
        assert app.bet.get()=="0"
        add("B")                   # first B reactivates, preserves tier
        state=app.view["six_model"]
        assert state["active"]
        assert state["tier_index"]==2
        assert app.six_model_ui.text.get()==""
        print("LATEST61_PPP_MISSED_HIDDEN_ZERO_AND_NEW_BANKER_RESUME_PASSED")
    finally:
        if app.controller and not app.busy:
            app.submit(lambda:app.controller.close(False),lambda _:None,"Closing v61 test data")
            deadline=time.monotonic()+50
            while app.busy and time.monotonic()<deadline:
                root.update()
                time.sleep(.02)
            assert not app.busy
            app.controller.workspace.audit.close()
        app.ui_closed=True
        app.executor.shutdown(wait=True)
        root.destroy()
