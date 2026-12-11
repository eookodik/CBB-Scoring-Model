import pandas as pd,numpy as np,duckdb,json,datetime,urllib.request
from pathlib import Path
from v16_fallback import SOS,select_scores
import os
from v16_integrated import evaluate,tickets
from zoneinfo import ZoneInfo
from v16_live_odds import fetch,match

def process_slate(rows,train,residuals,inputs):
    out=[]
    for row in rows:
        x=inputs.get(str(row["game"]),{})
        out.append(evaluate(row,train,residuals,x.get("injuries",[]),x.get("minutes",{}),datetime.datetime.fromisoformat(row["start"]),x.get("odds")))
    return out,tickets(out)

def main():
    p=Path(os.getenv("V16_OUTPUT_DIR","v16_shadow_predictions"));p.mkdir(parents=True,exist_ok=True)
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
    audit=pd.DataFrame(columns=["date","actual","torvik","sos"])
    try:
        audit=pd.read_csv("model/torvik_validation.csv")
        audit=audit[pd.to_datetime(audit.date)<pd.Timestamp(today)]
    except (OSError,ValueError,KeyError) as exc:
        print("WARNING: historical diagnostics unavailable:",type(exc).__name__)
        audit=pd.DataFrame(columns=["date","actual","torvik","sos"])
    errors=(audit.actual-audit.torvik).dropna().to_numpy()
    url="https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=1000&dates="+today.strftime("%Y%m%d")
    with urllib.request.urlopen(url,timeout=60) as f:events=json.load(f)["events"]
    errors=(audit.actual-audit.torvik).dropna().to_numpy()
    q25=r.adj_oe.quantile(.25)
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
        pace=teams[ids[0]]["adj_tempo"]*teams[ids[1]]["adj_tempo"]/l.adj_tempo if version=="V16-Torvik" else sos.team(ids[0])[2]*sos.team(ids[1])[2]/sos.tempo
        total=sa+sb
        rows.append(dict(weak_pair=bool(version=="V16-Torvik" and all(teams[i]["adj_oe"]<=q25 for i in ids)),team_ids=ids,pace=pace,game=e["id"],date=str(today),issued=now.isoformat(),start=start.isoformat(),team_a=cs[0]["team"]["displayName"],team_b=cs[1]["team"]["displayName"],score_a=sa,score_b=sb,total=total,model_minus3=total-3,model_version=version,rating_date=str(r.date.max()),margin_proxy=abs(sa-sb),diagnostic_over_probability=float(np.mean(np.rint(total+errors)>total-3)) if len(errors)>=100 else None,market_status="FANDUEL_MATCH_REQUIRED",decision="PASS_PENDING_MARKET"))
    cols=["game","date","issued","start","team_a","team_b","score_a","score_b","total","model_minus3","model_version","rating_date","margin_proxy","diagnostic_over_probability","market_status","decision"]
    inputs=json.loads(Path("production/v16_inputs.json").read_text()) if Path("production/v16_inputs.json").exists() else {}
    for row in rows:
        for i,label in enumerate(("a","b")):
            t=teams.get(row["team_ids"][i],{})
            row["aliases_"+label]=[str(t["team"])] if t.get("team") else []
    live,usage=fetch()
    matched,match_audit=match(rows,live)
    for row in rows:
        gid=str(row["game"])
        inputs.setdefault(gid,{}).pop("odds",None)
        if gid in matched:inputs[gid]["odds"]=matched[gid]
    (p/"odds_audit.json").write_text(json.dumps(dict(usage=usage,matches=match_audit),indent=2))
    train=pd.DataFrame(columns=["edge","win","date","side"])
    try:
        train=pd.read_csv("model/v16_calibrated_over.csv")
        train=train[train.date.astype(str)<str(today)]
        if not {"edge","win","side"}.issubset(train.columns):raise ValueError("invalid calibration schema")
    except (OSError,ValueError,KeyError):
        train=pd.DataFrame(columns=["edge","win","date","side"])
    rows,parlays=process_slate(rows,train,errors,inputs)
    (p/"v16_parlays.json").write_text(json.dumps(parlays,default=str))
    d=pd.DataFrame(rows) if rows else pd.DataFrame(columns=cols)
    d.to_csv(p/"v16_today.csv",index=False)
    archive=p/"v16_forecasts.csv"
    old=pd.read_csv(archive,dtype={"game":str}) if archive.exists() else pd.DataFrame(columns=cols)
    d=pd.concat([old,d]).drop_duplicates("game",keep="first")
    if not os.getenv("V16_DRY_RUN"):d.to_csv(archive,index=False)
    print(json.dumps({"model":"V16-Torvik","new_slate":len(rows),"archived":len(d),"residuals":len(errors),"rating_date":str(r.date.max()),"market_matches":len(matched),"odds_usage":usage}))

if __name__=="__main__":main()
