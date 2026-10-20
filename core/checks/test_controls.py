from pathlib import Path
import importlib.util,json,tempfile
from decimal import Decimal
from dynamic_controls import Controls,preview,interval,average,rounded
from application_core import Ledger
from ledger_engine import zero
from backup_core import backup,restore

ROOT=Path(__file__).resolve().parent

def eq(a,b):
    if a==b:return True
    try:return abs(Decimal(str(a))-Decimal(str(b)))<Decimal('.00001')
    except Exception:return False

def run():
    oracle=json.loads((ROOT/'native_display_oracle.json').read_text(encoding='utf-8'))
    checks=0
    for case in oracle:
        state=case['state'];left=case['current_tiers'];right=case['history_tiers']
        actual={'Sheet1':preview(state,12500000,'庄'),'动态下注区间':{}}
        actual['Sheet1'].update(D7=average(state,True),F7=average(state,False))
        for row,current,tiers in [(9,True,left),(10,False,right)]:
            v=interval(state,tiers,current)
            for col,key in [('B','average'),('C','lower'),('D','upper'),('E','text')]:actual['动态下注区间'][col+str(row)]=v[key]
        for sheet,cells in actual.items():
            for cell,value in cells.items():
                checks+=1
                assert eq(value,case['expected'][sheet][cell]),(case['case'],sheet,cell,value,case['expected'][sheet][cell])
    passed=['三组原生重算显示值共'+str(checks)+'项一致']
    with tempfile.TemporaryDirectory() as temporary:
        root=Path(temporary);ledger=Ledger(root/'账本.sqlite');control=Controls(ledger)
        ledger.record('one',{'a':'B','b':100})
        state=ledger.store.status()['state'];before=ledger.store.status()
        control.set_tier('current',3,260)
        assert control.view(state)['current']['upper']==220
        assert control.view(state)['history']['upper']==170
        control.set_tier('history',3,150)
        assert control.view(state)['current']['upper']==220
        assert control.view(state)['history']['upper']==130
        control.set_tier('current',4,1)
        p=control.view(state,12500000,'庄')['preview']
        assert p['I7']==Decimal('11875095.00')
        assert ledger.store.status()==before
        passed.extend(['左右第三档独立更新','第四档不封顶预览','预览和修改注码均不改变真实账本'])
        archive=root/'备份.zip';backup(root/'账本.sqlite',archive)
        restore(archive,root/'恢复.sqlite')
        restored=Ledger(root/'恢复.sqlite');c2=Controls(restored)
        assert c2.tiers('current')==control.tiers('current')
        assert c2.tiers('history')==control.tiers('history')
        restored.close();ledger.close()
        passed.append('左右配置随备份恢复保留')
    state=zero();state.update(F=-1,I='-10',K=-1,L='-10',S=1)
    assert preview(state,100,'庄')['B5']=='自动归零'
    assert preview(state,100,'庄')['I9']==''
    assert preview(state,100,'闲')['B6']=='自动归零'
    assert all(v=='' for v in preview(state,0,'庄').values())
    assert all(v=='' for v in preview(state,'100','庄').values())
    assert average(zero(),False)=='—'
    assert rounded(Decimal('-1.005'))==Decimal('-1.01')
    passed.extend(['归零预览及零分母保持原表文案','空白无效预览不产生数字','十进制正负舍入边界'])
    result={'status':'passed','native_oracle_checks':checks,'tests':passed,
            'limitations':['原生重算引擎为LibreOffice，不是Windows WPS','尚未做全部组合穷举','显示模块已接配置，无正式GUI或EXE']}
    (ROOT/'测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
