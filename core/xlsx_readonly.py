"""Read-only XLSX audit and carry preparation. Python 3.8+, standard library only.
Never edits XLSX or enables a second-batch workbook. Creates a new output folder.
"""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import posixpath
import shutil
import xml.etree.ElementTree as ET
import zipfile

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
D = Decimal

def number(v):
    return isinstance(v, (int, float, Decimal)) and not isinstance(v, bool)

def amount(v):
    return D(str(v)) if number(v) else D(0)

def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError('XLSX压缩校验失败')
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            shared = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        rels = {e.get('Id'): e.get('Target') for e in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        result = {}
        for sheet in wb.find('s:sheets', NS):
            target = rels[sheet.get(REL)]
            target = target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/' + target)
            tree = ET.fromstring(z.read(target))
            cells = {}
            for c in tree.findall('.//s:sheetData/s:row/s:c', NS):
                v, f = c.find('s:v', NS), c.find('s:f', NS)
                text = v.text if v is not None else None
                typ = c.get('t')
                if typ == 's' and text is not None:
                    value = shared[int(text)]
                elif typ == 'inlineStr':
                    value = ''.join(c.find('s:is', NS).itertext())
                elif typ in ('str', 'e'):
                    value = text or ''
                elif typ == 'b':
                    value = text == '1'
                elif text is None:
                    value = None
                else:
                    value = D(text)
                cells[c.get('r')] = {'value': value, 'formula': f.text if f is not None else None,
                                      'formula_attributes': dict(f.attrib) if f is not None else {}}
            result[sheet.get('name')] = cells
        return result

def calculate(inputs, initial):
    keys = 'F G H I J K L M N R S T V AA'.split()
    st = {k: D(0) for k in keys}
    history, closed = [], []
    for rec in inputs:
        old = st.copy()
        cash = amount(rec.get('cash'))
        st['V'] += cash
        result = str(rec.get('result') or '').strip().upper()
        bet = rec.get('amount')
        valid = result in ('B','P') and number(bet) and amount(bet) > 0
        event = {'row':rec['row'], 'valid':valid, 'cash':cash}
        if valid:
            manual = number(rec.get('manual')) and rec['manual'] == 1
            delta = 1 if result == 'B' else -1
            profit = (amount(bet)*D('.95')).quantize(D('.01'), rounding=ROUND_HALF_UP) if result == 'B' else -amount(bet)
            restart = manual or old['F'] == 0
            st['F'] = (0 if restart else old['F']) + delta
            st['G'] = 0 if st['F']==0 else (1 if restart else old['G']+1)
            st['H'] = 0 if st['F']==0 else ((1 if delta==1 else 0) if restart else old['H']+(1 if delta==1 else 0))
            st['I'] = 0 if st['F']==0 else (profit if restart else old['I']+profit)
            st['J'] += int(delta==1)
            st['K'] += delta
            st['L'] += profit
            st['M'] += int(st['K']==0 and old['K']!=0)
            st['N'] = (0 if manual else old['N']) + delta
            st['R'] = 1 if old['S']==0 else old['R'] + int(restart)
            st['S'] += 1
            st['T'] = profit if old['S']==0 or restart else old['T']+profit
            st['AA'] = 1 if old['S']==0 or restart else old['AA']+1
            if (manual and old['S']>0 and old['F']!=0) or st['F']==0:
                end = old if manual else st
                closed.append({'row':rec['row'],'round':end['R'],'profit':end['T'],
                               'type':'手动提前结算' if manual else '庄闲相等归零',
                               'count':end['S'],'round_count':end['AA'],
                               'history_profit':end['L'],'cash':end['V'],
                               'funds':initial+end['L']+end['V']})
            event.update({'result':result,'amount':bet,'manual':manual,'profit':profit})
        event.update(st)
        event['funds'] = initial+st['L']+st['V']
        history.append(event)
    return st, history, closed

def serial(v):
    if isinstance(v, Decimal):
        return int(v) if v == v.to_integral_value() else float(v)
    raise TypeError(type(v).__name__)

def prepare(source, destination):
    source = Path(source).resolve()
    destination = Path(destination).resolve()
    if destination.exists():
        raise ValueError('输出目录已存在。请选一个新目录，避免覆盖任何备份。')
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    data = read_xlsx(source)
    s = data.get('Sheet1')
    if not s:
        raise ValueError('没有Sheet1，拒绝按未知布局读取')
    val = lambda a: s.get(a,{}).get('value')
    if val('A10')!='开奖B/P' or val('B10')!='押庄金额' or val('C1')!='当前回合':
        raise ValueError('表头与只打庄16不一致，拒绝提取')
    if '历史结转' in data:
        raise ValueError('本工具只用于第一批现用原表；不把第二批重新当成第一批。')
    inputs = [{'row':r,'result':val('A'+str(r)),'amount':val('B'+str(r)),
               'manual':val('C'+str(r)),'cash':val('U'+str(r))} for r in range(11,2511)]
    if not number(val('B2')):
        raise ValueError('最初本金不是有效数字')
    initial = amount(val('B2'))
    st, history, closed = calculate(inputs, initial)
    compare = {'F2':st['S'],'F3':st['J'],'F5':st['K'],'F6':st['L'],
               'B3':initial+st['L']+st['V'],'F2510':st['F'],'G2510':st['G'],
               'H2510':st['H'],'I2510':st['I'],'M2510':st['M'],'R2510':st['R'],
               'T2510':st['T'],'V2510':st['V'],'AA2510':st['AA']}
    mismatches = []
    for cell, expected in compare.items():
        actual = val(cell)
        if not number(actual) or abs(amount(actual)-amount(expected))>D('.000001'):
            mismatches.append({'cell':cell,'cached':actual,'recomputed':expected})
    # Classifications are retained as evidence; no source record is rewritten.
    settlement_differences = []
    closures = {e['row']:e for e in closed}
    for row in range(11,2511):
        e = closures.get(row)
        for col,key in [('W','round'),('X','profit'),('Y','type'),('Z','count')]:
            actual = val(col+str(row))
            expected = e[key] if e else ''
            if (actual if actual is not None else '') != expected:
                settlement_differences.append({'cell':col+str(row),'cached':actual,'recomputed':expected})
    ready = st['S']==2500 and not mismatches and not settlement_differences
    destination.mkdir(parents=True)
    snapshot = destination/source.name
    # Exact byte copy, no workbook authoring or recalculation.
    with snapshot.open('xb') as f:
        f.write(raw)
    if hashlib.sha256(snapshot.read_bytes()).hexdigest()!=digest:
        raise ValueError('备份校验失败')
    last = closed[-1] if closed else dict(round=0,profit=0,count=0,history_profit=0,funds=initial)
    values = [st['S'],st['J'],st['L'],initial,st['V'],st['F'],st['G'],st['H'],st['I'],
              st['R'],st['K'],st['M'],st['N'],st['T'],st['AA'],last['round'],last['profit'],
              last['count'],last['history_profit'],initial+st['L']+st['V']]
    report = {'source':source.name,'sha256':digest,'valid_count':st['S'],
              'status':'候选结转已准备，仍需人工与WPS核对' if ready else '未达到正式结转条件',
              'ready_for_review':ready,'source_unchanged':source.read_bytes()==raw,
              'summary_mismatches':mismatches,'settlement_cache_differences':settlement_differences,
              'carry_B2_B21':values if ready else None,
              'last30_closed_rounds':closed[-30:], 'all_closed_rounds':closed,
              'inputs':inputs,'calculated_history':history,
              'warning':'此工具不会修改或启用第二批表。小于2500有效口时不生成正式结转数值。'}
    (destination/'只读核对结果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=serial),encoding='utf-8')
    if ready:
        with (destination/'候选结转_B2至B21.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(['目标单元格','候选值'])
            w.writerows([['B'+str(i+2),serial(v) if isinstance(v,Decimal) else v] for i,v in enumerate(values)])
    return {k:report[k] for k in ['source','sha256','valid_count','status','ready_for_review','source_unchanged','summary_mismatches','settlement_cache_differences']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description='只读检查和备份第一批只打庄16，不修改Excel')
    p.add_argument('source',help='当前第一批xlsx路径')
    p.add_argument('destination',help='尚不存在的备份目录')
    args=p.parse_args()
    try:
        print(json.dumps(prepare(args.source,args.destination),ensure_ascii=False,indent=2,default=serial))
    except Exception as exc:
        p.exit(1,'检查停止：'+str(exc)+'\n')
