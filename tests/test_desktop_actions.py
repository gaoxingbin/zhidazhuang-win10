"""Actual Desktop handlers + real worker/SQLite; no native widget claims."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import patch
import hashlib,json,sys,tempfile,threading,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'core'))
from desktop_app import Desktop,boot
owner=threading.get_ident()
class Variable:
    def __init__(self,value=None):self.value=value
    def get(self):
        assert threading.get_ident()==owner,'界面变量被后台线程读取';return self.value
    def set(self,value):
        assert threading.get_ident()==owner,'界面变量被后台线程修改';self.value=value
class Widget:
    def configure(self,**values):self.state=values.get('state')
class Root:
    def __init__(self):self.queue=[];self.destroyed=False
    def after(self,delay,callback):self.queue.append(callback)
    def destroy(self):self.destroyed=True
class Tree:
    def __init__(self):self.rows=[]
    def get_children(self):return list(range(len(self.rows)))
    def delete(self,*args):self.rows=[]
    def insert(self,*args,**kwargs):self.rows.append(kwargs['values'])
    def see(self,*args):pass
def pump(app):
    deadline=time.monotonic()+30
    while app.root.queue or app.busy:
        if time.monotonic()>deadline:raise RuntimeError('desktop operation timeout')
        if app.root.queue:app.root.queue.pop(0)()
        time.sleep(.001)
app=Desktop.__new__(Desktop);app.root=Root();app.executor=ThreadPoolExecutor(max_workers=1);app.controller=None;app.busy=False;app.suppress_live=False
app.action_widgets=[Widget()];app.edit_widgets=[(Widget(),'normal'),(Widget(),'readonly')];app.record_buttons=[Widget(),Widget()]
app.notice=Variable();app.bet=Variable('30');app.direction=Variable('庄');app.manual=Variable(False);app.batch=Variable('1');app.fund_text=Variable();app.preview_text=Variable();app.tree=Tree()
app.tiers={side:[Variable(value) for value in ('30','100','200','300')] for side in ('current','history')}
app.sides={side:{key:Variable() for key in ('count','bp','rate','diff','profit','average','interval')} for side in ('current','history')}
errors=[];app.messagebox=SimpleNamespace(showerror=lambda title,text:errors.append(str(text)),askyesno=lambda *args:True)
directory=Path(tempfile.mkdtemp(prefix='zdb-desktop-actions-'));checks=[]
app.submit(lambda:boot(directory),app.started,'boot');pump(app)
app.bet.set('100');app.record('B');app.record('P')
assert app.record_buttons[0].state=='disabled';pump(app)
assert app.view['state']['S']==1 and app.view['funds']=='2095.00';checks.append('快速重复点击仅保存一次，操作期间锁住输入')
app.record('P');pump(app);assert app.view['funds']=='1995.00';checks.append('主界面调用正确线程录入并刷新资金')
app.tiers['current'][0].set('45');app.tiers['history'][0].set('77');app.bet.set('1000000');app.direction.set('闲');app.save_tiers();pump(app)
assert app.view['state']['S']==2 and app.view['tiers']['current'][0]=='45' and app.view['tiers']['history'][0]=='77';checks.append('保存左右设置和超区间预览不记账')
app.bet.set('100');app.manual.set(True);app.record('B');pump(app)
with patch('tkinter.simpledialog.askstring',return_value='50'):app.cash()
pump(app);assert app.view['funds']=='2140.00' and app.view['state']['R']==2;checks.append('手动回合、资金存取与界面刷新')
saved=[];app.submit(lambda:app.controller.backup_now(),saved.append,'backup');pump(app)
with patch('tkinter.simpledialog.askinteger',return_value=1),patch('tkinter.simpledialog.askstring',side_effect=['P','50']):app.correct_history()
pump(app);assert app.view['funds']=='1995.00' and app.view['state']['S']==3;checks.append('错口更正后替换控制器并刷新表格')
app.filedialog=SimpleNamespace(askopenfilename=lambda **kwargs:saved[0]['path']);app.restore_backup();pump(app)
assert app.view['funds']=='2140.00' and app.bet.get()=='1000000' and app.direction.get()=='闲';checks.append('恢复后加载历史、左右设置及预览偏好')
with patch.object(app.controller,'backup_now',side_effect=OSError('injected backup failure')):
    app.close();pump(app)
assert not app.root.destroyed and errors and app.record_buttons[0].state=='normal';checks.append('退出备份失败仍保持窗口和已保存记录')
app.tiers['current'][1].set('bad');app.close()
assert not app.root.destroyed and '第2档' in errors[-1];app.tiers['current'][1].set('100');checks.append('退出时无效设置明确指出位置并保留窗口')
app.bet.set('123');app.direction.set('闲');app.close();pump(app);assert app.root.destroyed;checks.append('正常退出完成验证备份并保存输入偏好')
replacement=app.executor=ThreadPoolExecutor(max_workers=1)
controller=replacement.submit(boot,directory).result()
assert {k:controller.desktop_preferences[k] for k in ('preview.amount','preview.direction')}=={'preview.amount':'123','preview.direction':'闲'}
replacement.submit(controller.close,False).result();replacement.shutdown();checks.append('重开加载上次预览金额和方向')
report={'status':'passed','checks':checks,'limits':['实际Desktop处理函数、工作线程与SQLite联动；使用模拟调度器和控件接口，不是Tk原生绘制验收'],
        'tested_source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('desktop_app.py','desktop_acceptance.py')}}
(ROOT/'桌面操作自动测试.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('desktop handler checks passed',len(checks))
