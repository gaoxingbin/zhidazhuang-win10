"""Independent generated-data comparison. Never opens real user profiles."""
import hashlib,json,random,sys,tempfile
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
def stable(v):
    if isinstance(v,dict):
        return {k:stable(x) for k,x in v.items() if k not in ("ended_at","started_at","last_at","created_ns","session","request_id","path")}
    if isinstance(v,(list,tuple)):return [stable(x) for x in v]
    if isinstance(v,set):return sorted(v)
    return v
def encoded(v):
    return json.dumps(stable(v),ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode("utf-8")
def digest(v):return hashlib.sha256(encoded(v)).hexdigest()
def run(root,output):
    sys.path[:0]=[str(root),str(root/"core")]
    from app_controller import Controller
    rng=random.Random(81858129)
    seq=[("B" if rng.randrange(2)==0 else "P",rng.choice(["0","0.1","15","22","40","80","160","200"])) for _ in range(10000)]
    keys=("state","funds","modification","virtual","strategy_state","display","tiers","strength","three_bead_road","asset_usage_history","input_batch")
    checkpoints=[]
    counts={"B":0,"P":0}
    net=Decimal(0)
    model_counts={}
    with tempfile.TemporaryDirectory(prefix="isolated-81858-audit-") as tmp:
        c=Controller(Path(tmp)/"profile")
        try:
            c.set_initial("45000")
            with output.open("w",encoding="utf-8") as stream:
                for n,(side,stake) in enumerate(seq,1):
                    counts[side]+=1
                    net += (Decimal(stake)*Decimal("0.95")).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP) if side=="B" else -Decimal(stake)
                    v=c.record(side,stake,request_id="audit-"+str(n))
                    assert v["state"]["S"]==n,(n,v["state"]["S"])
                    assert Decimal(v["funds"])==Decimal("45000")+net,(n,v["funds"],net)
                    assert not v["backup_blocked"],n
                    if n in (1500,4500):v=c.append_virtual("100",request_id="virtual-"+str(n))
                    if n==6000:v=c.reset_virtual()
                    if n in (3333,6666,9999) and v["modification"]["current"]["money_hands"]>0:v=c.finish_money_round()
                    if n%997==0:
                        before=v["state"]
                        v=c.record("T")
                        assert v["state"]==before
                    d={k:digest(v[k]) for k in keys}
                    stream.write(json.dumps(d,sort_keys=True)+"\n")
                    modes=tuple(v["six_model"].get("models",[]))+tuple(v["pattern_entry"])
                    for m in modes:model_counts[m]=model_counts.get(m,0)+1
                    if n%2500==0:
                        checkpoints.append({"count":n,"funds":v["funds"],"profit":str(net),"B":counts["B"],"P":counts["P"],"backup":v.get("backup",{}).get("status")})
                        print(root.name,"CHECKPOINT",checkpoints[-1],flush=True)
            v=c.snapshot()
            health=c.self_check(True)
            assert health["status"]=="passed",health
            assert c.ledger.store.db.execute("SELECT COUNT(*) FROM events WHERE valid=1").fetchone()[0]==10000
            curves={k:digest(c.chart(k)) for k in ("current_diff","history_diff","round_profit","history_profit","manual_diff","settled_profit","settled_funds","funds")}
            cur=v["modification"]["current"];hist=v["modification"]["history"]
            final={"count":10000,"B":counts["B"],"P":counts["P"],"funds":v["funds"],"profit":str(net),"current_average":cur["average"],"history_average":hist["average"],"current_virtual":cur["target"],"history_virtual":hist["target"],"current_money_rounds":len(cur["money_rounds"]),"history_money_rounds":len(hist["money_rounds"]),"max_assets":cur["max_assets"],"health":health["status"],"curves":curves,"checkpoints":checkpoints,"model_counts":model_counts,"inputs_sha256":digest(seq)}
            output.with_suffix(".json").write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding="utf-8")
            print("AUDIT_VERSION",json.dumps(final,ensure_ascii=False),flush=True)
        finally:c.close(False)
def compare(a,b):
    from collections import Counter
    diffs=Counter();first={}
    with a.open(encoding="utf-8") as x,b.open(encoding="utf-8") as y:
        left=list(x);right=list(y)
        assert len(left)==len(right)==10000
        for n,(s,t) in enumerate(zip(left,right),1):
            s,t=json.loads(s),json.loads(t)
            for k in s:
                if s[k]!=t[k]:diffs[k]+=1;first.setdefault(k,n)
    x=json.loads(a.with_suffix(".json").read_text(encoding="utf-8"))
    y=json.loads(b.with_suffix(".json").read_text(encoding="utf-8"))
    assert x["inputs_sha256"]==y["inputs_sha256"]
    result={"hands_per_version":10000,"matched_per_hand_fields":len(json.loads(left[0])),"checks":10000*len(json.loads(left[0])),"differences":dict(diffs),"first_difference":first,"curve_match":x["curves"]==y["curves"],"baseline":x,"latest":y}
    Path("audit-result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print("AUDIT_RESULT",json.dumps(result,ensure_ascii=False),flush=True)
    assert not diffs and result["curve_match"],result
if __name__=="__main__":
    if sys.argv[1]=="run":run(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    else:compare(Path(sys.argv[2]),Path(sys.argv[3]))
