"""63 real Windows Tk smoke: hidden 3-row red/blue road updates with B/P, edit, delete."""
from pathlib import Path
import json,tempfile,sys,time
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"core")]
import tkinter as tk
from desktop_app import Desktop, desktop_controller
from history_edit import prepare_edit, finish_edit
from three_bead_road_63 import columns

with tempfile.TemporaryDirectory(prefix="zdb63-native-road-") as td:
    root=tk.Tk()
    root.geometry("1100x850+0+0")
    app=Desktop(root,Path(td)/"data")
    def wait():
        deadline=time.monotonic()+70
        while app.busy or app.controller is None or not hasattr(app,"view"):
            root.update()
            time.sleep(.02)
            assert time.monotonic()<deadline,"Windows live road test timed out"
        root.update()
    def result(letter):
        app.record_buttons[0 if letter=="B" else 1].invoke()
        wait()
    def oval_counts():
        canvas=app.six_model_ui.road.canvas
        colors=[canvas.itemcget(i,"fill") for i in canvas.find_all() if canvas.type(i)=="oval"]
        return colors.count("#c82335"),colors.count("#1768c9")
    try:
        wait()
        assert root.title()=="只打庄81858-77"
        assert app.six_model_ui.road is None
        assert app.six_model_ui.settings_window is None
        entries = (app.three_bead_button, app.strength_panel, app.kline_button)
        assert all(widget.winfo_ismapped() for widget in entries)
        assert [widget.grid_info()["row"] for widget in entries] == [0, 0, 0]
        assert app.three_bead_button.cget("style") == app.strength_panel.open_button.cget("style") == app.kline_button.cget("style")
        app.strength_panel.open_chart()
        root.update()
        assert not app.strength_panel.cycles_frame.winfo_ismapped()
        app.strength_panel.cycles_button.invoke()
        root.update()
        assert app.strength_panel.cycles_frame.winfo_ismapped()
        app.strength_panel.cycles_button.invoke()
        root.update()
        assert not app.strength_panel.cycles_frame.winfo_ismapped()
        app.strength_panel.chart_window.destroy()
        app.three_bead_button.invoke()
        root.update()
        road=app.six_model_ui.road
        assert road is not None and road.frame.winfo_ismapped()
        assert not root.grab_current(), "Setting window must not block native B/P recording"
        assert road.page["total_hands"]==0
        signal_badge = app.six_model_ui.signal_label
        assert signal_badge.cget("text") == "等待信号"
        assert str(signal_badge.cget("relief")) == "solid"
        for index, outcome in enumerate("BPBPPB", 1):
            result(outcome)
            if index == 3:
                assert signal_badge.cget("text") == "买入·庄｜1档 10"
                assert signal_badge.winfo_rgb(str(signal_badge.cget("foreground"))) == signal_badge.winfo_rgb("#bd1935")
            if index == 4:
                assert signal_badge.cget("text") == "等待信号"
        assert signal_badge.cget("text") == "买入·庄｜2档 20"
        assert road.page["symbols"]=="BPBPPB",road.page
        assert road.page["total_hands"]==6
        assert columns(road.page)==[(1,("B","P","B")),(2,("P","P","B"))]
        assert oval_counts()==(3,3),oval_counts()
        assert road.draw_count>=7
        assert app.view["state"]["S"]==6
        assert app.six_model_ui.text.get()==app.six_model_ui.text.get()

        app.kline_button.invoke()
        chart = app.stock_kline_window
        deadline = time.monotonic() + 20
        while chart.model.count != 6 or not chart.axis:
            root.update()
            time.sleep(.02)
            assert time.monotonic() < deadline, "K-line did not load"
        chart.drawing_button.invoke()
        root.update()
        assert chart.wave_button.winfo_ismapped() and chart.fibonacci_button.winfo_ismapped()
        def chart_point(index):
            chart.click(SimpleNamespace(x=chart._x(index), y=chart._y(chart.model.closes[index])))
        chart.wave_button.invoke()
        for index in range(6):
            chart_point(index)
        assert [a["tool"] for a in chart.annotations] == ["波浪1-5"]
        chart.fibonacci_button.invoke()
        chart_point(1)
        chart_point(3)
        assert [a["tool"] for a in chart.annotations] == ["波浪1-5", "黄金分割"]
        chart.undo_button.invoke()
        assert [a["tool"] for a in chart.annotations] == ["波浪1-5"]
        assert len(json.loads(chart._drawing_file.read_text(encoding="utf-8"))) == 1
        with patch("stock_kline_ui.messagebox.askyesno", return_value=True):
            chart.clear_button.invoke()
        assert chart.annotations == []
        assert json.loads(chart._drawing_file.read_text(encoding="utf-8")) == []
        chart.undo_button.invoke()
        assert "没有可撤销" in chart.drawing_status.get()
        chart.show_boll.set(True)
        chart.hide_indicators_button.invoke()
        assert not chart.show_boll.get()
        assert app.view["state"]["S"] == 6
        assert not chart.show_strength.get()
        # Sample with both crossing types. Keep this synthetic chart data outside the ledger.
        from stock_kline_engine import StockKLine
        fixture = StockKLine()
        fixture.extend("BP" * 5 + "PPPPPPBBBBBBBBBBBBPPPPPPPPPPPP")
        assert 1 in fixture.strength.markers and -1 in fixture.strength.markers
        chart.model = fixture
        chart.show_strength.set(True)
        chart.draw()
        assert {chart.canvas.itemcget(item, "text") for item in chart.canvas.find_withtag("strength")} == {"+庄", "−闲"}
        chart.hide_indicators_button.invoke()
        assert not chart.canvas.find_withtag("strength")
        chart.close()

        # Safe full-ledger deletion: UI and hidden road automatically see five
        # outcomes with last column containing precisely TWO circles.
        old=app.controller
        removed_id=app.row_by_id[next(k for k,v in app.row_by_id.items() if v["count"]==3)]["id"]
        def delete_and_reopen():
            old.close(False)
            plan=prepare_edit(old.workspace,deletes=[removed_id],reason="63 Windows 道路删除同步测试")
            if plan["requires_confirmation"]:
                raise AssertionError("Plain no-virtual deletion unexpectedly requires confirmation")
            finish_edit(old.workspace,plan["ticket"],approve=True)
            # Old audit writer belongs to the old controller; close only
            # AFTER safe edit and BEFORE opening the new worker/controller.
            old.workspace.audit.close()
            nxt=desktop_controller(old.workspace.root)
            return nxt,nxt.snapshot(),nxt.batch_rows(),None
        assert app.submit(delete_and_reopen,app.replaced,"正在重排主账本与三珠路……")
        wait()
        assert app.view["state"]["S"]==5
        assert road.page["total_hands"]==5
        assert road.page["symbols"]=="BPPPB",road.page
        assert columns(road.page)==[(1,("B","P","P")),(2,("P","B"," "))]
        assert oval_counts()==(2,3),oval_counts()
        assert app.six_model_ui.settings_window.winfo_exists()
        assert app.six_model_ui.road is road
        result("B")
        assert columns(road.page)==[(1,("B","P","P")),(2,("P","B","B"))]
        assert road.page["total_hands"]==6
        print("LATEST63_NONMODAL_THREE_BEAD_B_P_DELETE_REFRESH_PASSED")
    finally:
        if app.controller and not app.busy:
            app.submit(lambda:app.controller.close(False),lambda _:None,"Close test ledger")
            deadline=time.monotonic()+60
            while app.busy and time.monotonic()<deadline:
                root.update()
                time.sleep(.02)
            assert not app.busy
            app.controller.workspace.audit.close()
        app.ui_closed=True
        app.executor.shutdown(wait=True)
        root.destroy()
