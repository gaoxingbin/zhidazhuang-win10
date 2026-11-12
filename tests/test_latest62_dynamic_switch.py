"""62 Windows live integration: special six-pattern stakes vs weighted-average normal stakes."""
from decimal import Decimal, ROUND_HALF_UP
import sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
import tkinter as tk
from desktop_app import Desktop

def rounded_average(view):
    avg=view["modification"]["current"]["average_exact"]
    if avg is None:
        return None
    return str(max(1,int(Decimal(str(avg)).quantize(Decimal("1"),rounding=ROUND_HALF_UP))))

def exercise(path, scenario):
    root=tk.Tk()
    app=Desktop(root,path)
    def wait():
        deadline=time.monotonic()+60
        while app.busy or app.controller is None or not hasattr(app,"view"):
            root.update()
            time.sleep(.02)
            assert time.monotonic()<deadline,"62 startup or recording exceeded deadline"
        root.update()
    def hand(c):
        stake=app.bet.get()
        app.record_buttons[0 if c=="B" else 1].invoke()
        wait()
        return stake
    try:
        wait()
        assert root.title()=="只打庄81858-62"
        assert app.six_model_ui.text.get()==""
        if scenario=="ppp_miss":
            # Start from normal 15; B activates the optional six-pattern mode.
            assert hand("B")=="15"
            hand("P");hand("P")
            assert app.six_model_ui.text.get()=="下庄  10"
            assert hand("P")=="10"
            hand("P");hand("P")
            assert app.six_model_ui.text.get()=="下庄  20"
            assert hand("P")=="20"         # the first PPP bet fails
            six=app.view["six_model"]
            assert six["pause_reason"]=="ppp_missed"
            assert not six["active"] and six["tier_index"]==2
            assert app.six_model_ui.text.get()==""   # no stale six-model signal
            average=rounded_average(app.view)
            assert average is not None,app.view["modification"]["current"]
            assert app.bet.get()==average, (app.bet.get(),average)
            # After PPP-missed the VERY NEXT player outcome is a normal 59 bet
            # and is accounted for exactly once, not lost as a zero stake.
            before=Decimal(str(app.view["funds"]))
            placed=hand("P")
            after=Decimal(str(app.view["funds"]))
            assert placed==average
            assert before-after==Decimal(placed)
            assert app.six_model_ui.text.get()==""
            assert app.bet.get()==rounded_average(app.view)
            assert app.view["six_model"]["tier_index"]==2
            hand("B")                # first banker returns to model mode
            assert app.view["six_model"]["active"] is True
            assert app.view["six_model"]["tier_index"]==2
        else:
            # Begin with 150 as the user's comparison setting. Under 59-style
            # normal mode the stake moves WITH the weighted average.
            app.bet.set("150")
            assert hand("P")=="150"
            assert app.bet.get()==rounded_average(app.view)=="150"
            for _ in range(4):
                hand("P")
            avg=rounded_average(app.view)
            assert avg is not None and int(avg)>=150,avg
            assert app.bet.get()==avg
            hand("B")                # first banker activates six-pattern mode
            assert app.view["six_model"]["active"]
            hand("B")
            hand("B")                # third banker exits model mode
            six=app.view["six_model"]
            assert not six["active"] and six["pause_reason"]=="three_bankers"
            assert app.six_model_ui.text.get()==""
            latest=rounded_average(app.view)
            assert latest is not None
            assert app.bet.get()==latest,(app.bet.get(),latest)
            assert latest!="15"
            placed=hand("P")         # normal amount, not stale 15 or 0
            assert placed==latest
            assert app.bet.get()==rounded_average(app.view)
            assert app.six_model_ui.text.get()==""
            assert not app.view["six_model"]["active"]
        print("LATEST62_DYNAMIC_FALLBACK_"+scenario.upper()+"_PASSED")
    finally:
        if app.controller and not app.busy:
            app.submit(lambda:app.controller.close(False),lambda _:None,"Closing v62 fixture")
            deadline=time.monotonic()+50
            while app.busy and time.monotonic()<deadline:
                root.update()
                time.sleep(.02)
            assert not app.busy
            app.controller.workspace.audit.close()
        app.ui_closed=True
        app.executor.shutdown(wait=True)
        root.destroy()

with tempfile.TemporaryDirectory(prefix="zdb62-dynamic-") as folder:
    exercise(Path(folder)/"ppp","ppp_miss")
    exercise(Path(folder)/"3bankers","three_bankers")
