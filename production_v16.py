import pandas as pd,numpy as np,duckdb,json,datetime,urllib.request
from pathlib import Path
from v16_fallback import SOS,project_scores,blend_recent_form
import os
from v16_integrated import evaluate,tickets
from zoneinfo import ZoneInfo
from v16_live_odds import fetch,match,fetch_alternates
from v16_rules import offense_ranks,defense_ranks,rating_ranks

def suppression_factors(factors):
    """Validate fractional Torvik inputs and compute full-population defensive ranks."""
    factors=factors.copy()
    for column,upper in (("fg3a_rate",1),("opp_fg3_pct",1),("opp_tov_pct",1),("ft_rate",3)):
        if column not in factors:
            raise ValueError("Missing Torvik suppression column: "+column)
        values=pd.to_numeric(factors[column],errors="coerce")
        if not (np.isfinite(values)&(values>0)&(values<upper)).all():
            raise ValueError("Invalid Torvik suppression rates: "+column)
        factors[column]=values
    factors["def_three_rank"]=factors.team_id.astype(str).map(rating_ranks(factors,"opp_fg3_pct",True))
    factors["def_to_rank"]=factors.team_id.astype(str).map(rating_ranks(factors,"opp_tov_pct",False))
    return factors

def di_games(t):
    """Division I games played from Torvik ratings; None when unreported."""
    for k in ("games","g"):
        if t.get(k) is not None and pd.notna(t[k]):return float(t[k])
    w,l=t.get("wins"),t.get("losses")
    return float(w+l) if w is not None and l is not None and pd.notna(w) and pd.notna(l) else None

def process_slate(rows,train,residuals,inputs,engine=None):
    out=[]
    for row in rows:
        x=inputs.get(str(row["game"]),{})
        tip=datetime.datetime.fromisoformat(row["start"])
        if engine is None:
            out.append(evaluate(row,train,residuals,x.get("injuries",[]),x.get("minutes",{}),tip,x.get("odds")))
        elif row.get("v17_unavailable"):
            out.append(row)
        else:
            out.append(engine.evaluate(row,train,x.get("injuries",[]),x.get("minutes",{}),tip,x.get("odds")))
    return out,(tickets(out) if engine is None else engine.tickets(out))

def main(engine=None):
    version="v16" if engine is None else "v17"
    p=Path(os.getenv(version.upper()+"_OUTPUT_DIR",version+"_shadow_predictions"));p.mkdir(parents=True,exist_ok=True)
    today=datetime.datetime.now(ZoneInfo("America/New_York")).date()
    now=datetime.datetime.now(datetime.timezone.utc)
    season=2027 if engine is None else today.year+(today.month>=7)
    con=duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs")
    con.execute("ATTACH 'https://basketball-data.billmill.org/ncaam/ncaam.duckdb' AS ext (READ_ONLY)")
    r=con.execute("SELECT d.*, t.team_id FROM ext.torvik_ratings_daily d JOIN ext.team_seasons t ON d.season=t.season AND d.team=t.torvik_team WHERE d.season=?", [season]).df()
    r["date"]=pd.to_datetime(r.date)
    r=r[r.date<pd.Timestamp(today)]
    r=r[r.date==r.date.max()]
    if len(r)<300 or not r.team_id.is_unique or (pd.Timestamp(today)-r.date.max()).days>3:
        r=r.iloc[0:0]
    ranks={}
    if not r.empty:
        try:
            ranks=offense_ranks(r)
        except ValueError as exc:
            print("WARNING: Torvik ranks unavailable:",str(exc))
    defensive_ranks={}
    if engine is None and not r.empty:
        try:
            defensive_ranks=defense_ranks(r)
        except (ValueError,KeyError) as exc:
            print("WARNING: Torvik defensive ranks unavailable:",str(exc))
    if engine is not None:
        if r.empty:
            raise ValueError("Current Torvik ratings unavailable for V17")
        if not ranks:
            raise ValueError("Complete Torvik ranks unavailable for V17")
    factors=con.execute("""SELECT f.*, t.team_id
            FROM ext.torvik_four_factors f JOIN ext.team_seasons t
              ON f.season=t.season AND f.team=t.torvik_team
            WHERE f.season=?""", [season]).df()
    factors["as_of_date"]=pd.to_datetime(factors["as_of_date"])
    if factors.empty or factors.as_of_date.isna().any():
        raise ValueError("Torvik four-factor snapshot missing or undated")
    factor_date=factors.as_of_date.max()
    if factor_date > pd.Timestamp(today) or (pd.Timestamp(today)-factor_date).days>3:
        raise ValueError("Torvik four-factor snapshot is stale or future-dated")
    factors=factors[factors.as_of_date==factor_date]
    if len(factors)<350 or factors.team_id.isna().any() or not factors.team_id.is_unique:
        raise ValueError("Torvik four-factor snapshot is incomplete or has duplicate teams")
    if engine is None:
        factors=suppression_factors(factors)
    factors=factors.set_index(factors.team_id.astype(str)).to_dict("index")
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
        if engine is None and not all(i in set(box.team) for i in ids):continue
        sa,sb,pace,model_version=project_scores(ids,teams,l,sos)
        if engine is None:
            baseline_total=sa+sb
            sa,sb,form_adjustment,form_status=blend_recent_form(ids,(sa,sb),sos)
        errors=(audit.actual-audit["torvik" if model_version=="V16-Torvik" else "sos"]).dropna().to_numpy()
        total=sa+sb
        row=dict(weak_pair=bool(model_version=="V16-Torvik" and all(teams[i]["adj_oe"]<=q25 for i in ids)),team_ids=ids,pace=pace,game=e["id"],date=str(today),issued=now.isoformat(),start=start.isoformat(),team_a=cs[0]["team"]["displayName"],team_b=cs[1]["team"]["displayName"],score_a=sa,score_b=sb,total=total,model_minus3=total-3,model_version=model_version,rating_date=str(r.date.max()),margin_proxy=abs(sa-sb),diagnostic_over_probability=float(np.mean(np.rint(total+errors)>total-3)) if len(errors)>=100 else None,market_status="FANDUEL_MATCH_REQUIRED",decision="PASS_PENDING_MARKET",alt_offered="no",alternate_verified=False)
        row.update(adj_offenses=[teams.get(i,{}).get("adj_oe") for i in ids],
                   offense_ranks=[ranks.get(i) for i in ids])
        if engine is None:
            row.update(venues=[t.get("homeAway") for t in cs],
                       neutral_site=bool(c.get("neutralSite",False)),
                       factor_date=str(factor_date.date()))
            for output,column in (("three_point_rates","fg3a_rate"),("def_three_pct","opp_fg3_pct"),
                                  ("def_to_rates","opp_tov_pct"),("free_throw_rates","ft_rate"),
                                  ("def_three_ranks","def_three_rank"),("def_to_ranks","def_to_rank")):
                multiplier=1 if output.endswith("ranks") else 100
                row[output]=[factors[i][column]*multiplier if i in factors else None for i in ids]
            row["conferences"]=[teams.get(i,{}).get("conf") for i in ids]
            row["adj_tempos"]=[teams.get(i,{}).get("adj_tempo") for i in ids]
            row["di_games"]=[di_games(teams.get(i,{})) for i in ids]
            row["adj_defenses"]=[teams.get(i,{}).get("adj_de") for i in ids]
            row["defense_ranks"]=[defensive_ranks.get(i) for i in ids]
            row.update(baseline_model_total=baseline_total,form_adjustment=form_adjustment,
                       form_status=form_status,form_source="ESPN_BOX_SCORE")
        if engine is not None:
            row.update(model_version="V17-UNAVAILABLE", factor_date=str(factor_date.date()))
            if any(i not in teams or i not in ranks or i not in factors or len(sos.hist[i])<3 for i in ids) or model_version!="V16-Torvik":
                row.update(v17_unavailable=True,decision="PASS_MISSING_V17_INPUTS",score_a=None,score_b=None,
                           total=None,model_minus3=None,margin_proxy=None,diagnostic_over_probability=None)
            else:
                # Invalid data raises instead of publishing a fabricated fallback.
                sa,sb,pace,model_version=engine.matchup_projection(ids,teams,l,sos,factors)
                row.update(score_a=sa,score_b=sb,total=sa+sb,model_minus3=sa+sb-3,pace=pace,
                           model_version=model_version,margin_proxy=abs(sa-sb),
                           adj_offenses=[teams[i]["adj_oe"] for i in ids],
                           offense_ranks=[ranks[i] for i in ids],diagnostic_over_probability=None)
        rows.append(row)
    cols=["game","date","issued","start","team_a","team_b","score_a","score_b","total","model_minus3","model_version","rating_date","margin_proxy","diagnostic_over_probability","market_status","decision"]
    inputs=json.loads(Path("production/v16_inputs.json").read_text()) if Path("production/v16_inputs.json").exists() else {}
    for row in rows:
        for i,label in enumerate(("a","b")):
            t=teams.get(row["team_ids"][i],{})
            row["aliases_"+label]=[str(t["team"])] if t.get("team") else []
    live,usage=fetch()
    matched,match_audit=match(rows,live)
    alternate_audit=fetch_alternates(matched)
    for entry in alternate_audit:
        if entry["status"] in {"HTTP_ERROR","FETCH_ERROR","MISSING_SECRET","INVALID_EVENT_ID"}:
            print("WARNING: alternate odds unavailable:",entry)
    for row in rows:
        gid=str(row["game"])
        inputs.setdefault(gid,{}).pop("odds",None)
        if gid in matched:inputs[gid]["odds"]=matched[gid]
    (p/"odds_audit.json").write_text(json.dumps(dict(usage=usage,matches=match_audit,alternates=alternate_audit),indent=2))
    train=pd.DataFrame(columns=["edge","win","date","side"])
    try:
        train=pd.read_csv("model/v16_calibrated_over.csv")
        train=train[train.date.astype(str)<str(today)]
        if not {"edge","win","side"}.issubset(train.columns):raise ValueError("invalid calibration schema")
    except (OSError,ValueError,KeyError):
        train=pd.DataFrame(columns=["edge","win","date","side"])
    rows,parlays=process_slate(rows,train,errors,inputs,engine)
    (p/(version+"_parlays.json")).write_text(json.dumps(parlays,default=str))
    d=pd.DataFrame(rows) if rows else pd.DataFrame(columns=cols)
    d.to_csv(p/(version+"_today.csv"),index=False)
    archive=p/(version+"_forecasts.csv")
    old=pd.read_csv(archive,dtype={"game":str}) if archive.exists() else pd.DataFrame(columns=cols)
    d=pd.concat([old,d]).drop_duplicates("game",keep="first")
    if not os.getenv(version.upper()+"_DRY_RUN"):d.to_csv(archive,index=False)
    print(json.dumps({"model":version.upper()+"-Torvik","new_slate":len(rows),"archived":len(d),"residuals":len(errors),"rating_date":str(r.date.max()),"market_matches":len(matched),"odds_usage":usage}))

if __name__=="__main__":main()
