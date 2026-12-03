import sys, json, random
import os; R=os.environ.get('DESKTOP') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=[R,os.path.join(R,'core')]
import code_hole_169 as ch
from asset_stats_148 import display
from decimal import Decimal
import types; sys.modules['dynamic_controls']=__import__('dynamic_controls')
from upgrade_ui_181 import current_code_hole_previews
rnd=random.Random(int(sys.argv[1])); out=[]
for i in range(4000):
    b,p=rnd.randint(0,60),rnd.randint(0,60); net=Decimal(rnd.randint(-300000,300000))/100
    v=dict(active=rnd.random()<0.9,net=str(net),banker=b,player=p,wins=rnd.randint(0,50),losses=rnd.randint(0,50),hands=b+p,initial=str(Decimal(rnd.randint(0,10**7))/100),account_assets=str(Decimal(rnd.randint(-10**6,10**7))/100))
    base=rnd.choice(['150','30','12.5','','0','abc','7.25']); stake=rnd.choice(['100','35','12.5','','0','x'])
    pv=current_code_hole_previews(dict(v,net=net),base,stake,'庄')
    out.append(dict(v=v,base=base,stake=stake,present=list(ch.present(v,base)),avg=list(ch.average_present(v,base)),pv=[list(x) for x in pv],
        disp=display(v),disp2=display(v,outcome_counts=True)))
json.dump(out,sys.stdout,ensure_ascii=False)
