import pandas as pd,numpy as np,duckdb,json,datetime,urllib.request
from pathlib import Path
from v16_fallback import SOS,select_scores
import os
from zoneinfo import ZoneInfo
p=Path("production");p.mkdir(exist_ok=True)
today=datetime.datetime.now(ZoneInfo("America/New_York")).date()
now=datetime.datetime.now(datetime.timezone.utc)
con=duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs")
con.execute("ATTACH 'https://basketball-data.billmill.org/ncaam/ncaam.duckdb' AS ext (READ_ONLY)")
r=con.execute("SELECT d.*, t.team_id FROM ext.torvik_ratings_daily d JOIN ext.team_seasons t ON d.season=t.season AND d.team=t.torvik_team WHERE d.season=2027").df()
r["date"]=pd.to_datetime(r.date)
r=r[r.date<pd.Timestamp(today)]
r=r[r.date==r.date.max()]
if len(r)<300 or not r.team_id.is_unique or (pd.Timestamp(today)-r.date.max()).days>3:
    r=r.iloc[0:0]
l=r[["adj_oe","adj_de","adj_tempo"]].mean()
teams=r.set_index(r.team_id.astype(str)).to_dict("index")
box=pd.read_csv("model/team_box.csv",dtype={"team":str,"game":str,"opponent":str})
sos=SOS(box,today)
audit=pd.read_csv("model/torvik_validation.csv")
audit=audit[pd.to_datetime(audit.date)<pd.Timestamp(today)]
errors=(audit.actual-audit.torvik).dropna().to_numpy()
assert len(errors)>=100
url="https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=1000&dates="+today.strftime("%Y%m%d")
with urllib.request.urlopen(url,timeout=60) as f:events=json.load(f)["events"]
rows=[]
for e in events:
    c=e["competitions"][0]
    start=datetime.datetime.fromisoformat(e["date"].replace("Z","+00:00"))
    if start<=now:continue
    cs=c["competitors"]
    ids=[str(t["team"]["id"]) for t in cs]
    if not all(i in set(box.team) for i in ids):continue
    sa,sb,version=select_scores(ids,teams,l,sos)
    errors=(audit.actual-audit["torvik" if version=="V16-Torvik" else "sos"]).dropna().to_numpy()
    total=sa+sb
    rows.append(dict(game=e["id"],date=str(today),issued=now.isoformat(),start=start.isoformat(),team_a=cs[0]["team"]["displayName"],team_b=cs[1]["team"]["displayName"],score_a=sa,score_b=sb,total=total,model_minus3=total-3,model_version=version,rating_date=str(r.date.max()),margin_proxy=abs(sa-sb),diagnostic_over_probability=float(np.mean(np.rint(total+errors)>total-3)),market_status="FANDUEL_MATCH_REQUIRED",decision="PASS_PENDING_MARKET"))
cols=["game","date","issued","start","team_a","team_b","score_a","score_b","total","model_minus3","model_version","rating_date","margin_proxy","diagnostic_over_probability","market_status","decision"]
d=pd.DataFrame(rows,columns=cols)
d.to_csv(p/"v16_today.csv",index=False)
archive=p/"v16_forecasts.csv"
old=pd.read_csv(archive,dtype={"game":str}) if archive.exists() else pd.DataFrame(columns=cols)
d=pd.concat([old,d]).drop_duplicates("game",keep="first")
if not os.getenv("V16_DRY_RUN"):d.to_csv(archive,index=False)
print(json.dumps({"model":"V16-Torvik","new_slate":len(rows),"archived":len(d),"residuals":len(errors),"rating_date":str(r.date.max()),"market_decisions":"pending verified FanDuel match"}))
