from pathlib import Path
import json
import sys
import tempfile
import time
sys.path[:0] = [str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parents[1]/'core')]
import tkinter as tk
from desktop_app import Desktop
from native_capture import capture

ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temporary:
    root=tk.Tk();app=Desktop(root,Path(temporary)/'profile');errors=[]
    app.messagebox.showerror=lambda title,message,**kw:errors.append(message)
    def pump():
        deadline=time.monotonic()+120
        while app.busy or app.controller is None:
            root.update();time.sleep(.01)
            assert time.monotonic()<deadline,'UI timed out'
        root.update();assert not errors,errors
    pump()
    assert not hasattr(app,'turnover_window'),'流水默认应整块隐藏'
    assert app.turnover_toggle.cget('text')=='记账流水 ▾'
    def seed():
        app.controller.record('P','100')
        app.controller.record('B','50')
        return app.controller.snapshot(),app.controller.batch_rows()
    app.submit(seed,lambda pair:(app.render(pair[0]),app.render_rows(pair[1])),'测试数据');pump()
    assert any(b.cget('text')=='流水统计' for b in app.tool_buttons)
    app.turnover_toggle.invoke();pump()
    assert len(app.turnover_tree.get_children())==2
    assert '150.00' in app.turnover_summary.get()
    assert app.turnover_tree.item(app.turnover_tree.get_children()[-1],'values')[-1]=='150.00'
    app.turnover_window.geometry('900x560+10+10');root.update();time.sleep(.2)
    evidence=ROOT/'统一整改界面证据';evidence.mkdir(exist_ok=True)
    capture(app.turnover_window,evidence/'81858_流水统计明细.png')
    # Hiding is visual only: saving B/P still advances both ledger and turnover.
    app.turnover_toggle.invoke();root.update()
    assert app.turnover_window.state()=='withdrawn'
    assert app.turnover_toggle.cget('text')=='记账流水 ▾'
    height=app.tree.winfo_height()
    app.bet.set('25');app.record('P');pump()
    assert app.view['state']['S']==3 and len(app.tree.get_children())==3
    assert app.turnover_window.state()=='withdrawn'
    assert app.tree.winfo_height()==height,'隐藏的流水不能占用BP区域'
    app.turnover_toggle.invoke();pump()
    assert '175.00' in app.turnover_summary.get(),'重新打开必须读取隐藏期间的新流水'
    app.turnover_window.event_generate('<<NoOp>>');root.update()
    app.turnover_hide();root.update()
    app.turnover();pump()
    assert app.turnover_window.state()=='normal'
    # Visible reports refresh after a completed B/P save.
    app.bet.set('10');app.record('B');pump()
    deadline=time.monotonic()+30
    while '185.00' not in app.turnover_summary.get():
        root.update();time.sleep(.01);assert time.monotonic()<deadline
    pump()
    baseline=app.executor.submit(lambda:app.controller.snapshot()).result(timeout=30)
    app.messagebox.askyesno=lambda *args,**kwargs:True
    app.turnover_period_name.set('自定义本周流水')
    app.turnover_finish();pump()
    assert '所选流水：0.00' in app.turnover_summary.get()
    assert len(app.turnover_period_tree.get_children())==2
    assert '自定义本周流水' in app.turnover_selector.get()
    assert app.executor.submit(lambda:app.controller.snapshot()).result(timeout=30)==baseline
    app.turnover_notebook.select(2);root.update()
    capture(app.turnover_window,evidence/'81858_流水历史分期.png')
    app.turnover_window.destroy()
    app.executor.submit(lambda:(app.controller.close(False),app.controller.workspace.audit.close())).result(timeout=30)
    app.executor.shutdown(wait=True);root.destroy()
(ROOT/'delivery_reports').mkdir(exist_ok=True)
(ROOT/'delivery_reports/81858-turnover-ui.json').write_text(json.dumps({'status':'passed','checks':['流水入口','本回合和历史累计','逐口明细','原生Windows截图']},ensure_ascii=False,indent=2),encoding='utf-8')
print('turnover native UI passed')

