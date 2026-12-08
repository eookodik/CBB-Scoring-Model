import csv,json,statistics as st,pathlib
from collections import defaultdict,Counter
P=pathlib.Path("model")
def read(p):
    with open(p) as f:return list(csv.DictReader(f))
def write(p,rows):
    if rows:
        with open(p,"w") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
sides=read(P/"team_box.csv"); forecasts=read(P/"walk_forward.csv")
pairs=defaultdict(list)
for r in sides:pairs[r["game"]].append(r)
byday=defaultdict(list)
for r in forecasts:byday[r["date"]].append(r)
hist=defaultdict(list); prior=[]; errors=defaultdict(list); rows=[]
def mean(h,k,d):return st.mean(float(x[k]) for x in h) if h else d
for date,gs in sorted(byday.items()):
    league=mean(prior,"off",105);tempo=mean(prior,"pace",69)
    batch=[]
    for g in gs:
        a,b=pairs[g["game"]]
        def rating(t):
            h=hist[t["team"]];n=len(h)
            return [(n*mean(h,k,d)+5*d)/(n+5) for k,d in [("off",league),("deff",league),("pace",tempo)]]
        u,v=rating(a),rating(b);pace=(u[2]+v[2])/2
        sa=pace*u[0]*v[1]/(100*league);sb=pace*v[0]*u[1]/(100*league)
        gap=abs(sa-sb); bucket="20+" if gap>=20 else "10-20" if gap>=10 else "0-10"
        base=float(g["baseline"]); actual=float(g["actual"])
        e=errors[bucket]; correction=sum(e)/(len(e)+30)
        volatility=st.pstdev([float(x["points"]) for x in hist[a["team"]][-5:]]) if len(hist[a["team"]])>=3 else None
        rows.append(dict(date=date,game=g["game"],predicted_gap=gap,bucket=bucket,baseline=base,adjusted=base+correction,actual=actual,baseline_error=base-actual,adjusted_error=base+correction-actual,prior_bucket_games=len(e),team_a_recent_volatility=volatility))
        batch.append((a,b,bucket,actual-base))
    for a,b,k,e in batch:
        errors[k].append(e)
        for t in (a,b):hist[t["team"]].append(t);prior.append(t)
write(P/"mismatch_audit.csv",rows)
report={}
for k in ["all","0-10","10-20","20+"]:
    rr=[r for r in rows if k=="all" or r["bucket"]==k]
    if rr:report[k]=dict(n=len(rr),baseline_mae=st.mean(abs(r["baseline_error"]) for r in rr),adjusted_mae=st.mean(abs(r["adjusted_error"]) for r in rr),bias=st.mean(r["baseline_error"] for r in rr))
(P/"mismatch_report.json").write_text(json.dumps(report,indent=2))
print(report)
# Audit existing tickets only; do not generate wagering recommendations.
def ticket_audit(tickets):
    exposure=Counter(g for t in tickets for g in set(t))
    return dict(ticket_count=len(tickets),exposure=dict(exposure),shared_all=[g for g,n in exposure.items() if n==len(tickets)],pairwise=[dict(a=i,b=j,shared=len(set(tickets[i])&set(tickets[j]))) for i in range(len(tickets)) for j in range(i+1,len(tickets))])
tickets=[["FGCU","TAMCC","WM","ASU","ETAM","AAM","HC","PENN"],["FGCU","TAMCC","AAM","PENN","IND"],["FGCU","TAMCC","PENN","IND"]]
(P/"ticket_overlap_example.json").write_text(json.dumps(ticket_audit(tickets),indent=2))
