# 电脑版 stock_kline_engine 其余指标：小浪/大浪、支撑压力、买卖信号、CHOP/LSI、双六强弱标记、拍拍连
import sys,os,json,random
R=os.environ.get('DESKTOP');sys.path[:0]=[R,os.path.join(R,'core')]
from stock_kline_engine import StockKLine
from wave_explanations_99 import wave_detail
from auto_wave_fib_96 import nearby_levels
from boll_mid_frame_137 import position_hint
rnd=random.Random(int(sys.argv[1]));n=int(sys.argv[2])
bias=rnd.choice(['BBBBBBBPPPPPP','BBBPPP','BBBBBPPPP','BBPPPP'])
sym=[];
while len(sym)<n:
    run=rnd.choice([1,1,1,2,2,3,4,6]);s=rnd.choice(bias);sym+= [s]*run
sym=sym[:n]
k=StockKLine();k.extend(sym)
f=lambda a:[None if x!=x else round(x,6) for x in a]
li=k.long_indicators
pts=sorted(set([n-1]+[rnd.randrange(n) for _ in range(60)]))
seg=lambda z,i:(lambda s:None if s is None else [[p.index,p.price,p.confirmed_at,p.kind] for p in s])(z.segment_at(i))
out={'symbols':''.join(sym),'chop':f(li.chop),'lsi':f(li.lsi),'lsiS':list(li.lsi_states),'lsi60':f(li.lsi60),'lsi60S':list(li.lsi60_states),
 'pat':list(k.pat_markers),'conf':list(k.confluence_markers),'dmark':list(k.strength.double_markers),
 'pts':[{'i':i,'minor':seg(k.minor_wave,i),'major':seg(k.major_wave,i),'reb':k.rebound_channel.levels_at(i),
   'd3':wave_detail(k,3,i),'d5':wave_detail(k,5,i),
   'near':[nearby_levels(s,k.closes[i],show_all=False) if s else None for s in (k.minor_wave.segment_at(i),k.major_wave.segment_at(i))],
   'hint':position_hint(k.boll_percent_b[i], k.boll_percent_b[i-1] if i else float('nan'))} for i in pts]}
json.dump(out,sys.stdout,ensure_ascii=False)
