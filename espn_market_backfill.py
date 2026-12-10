import csv,json,time,urllib.request,concurrent.futures
from pathlib import Path
import pandas as pd
root=Path("model")
games=pd.read_csv(root/"walk_forward.csv",dtype={"game":str})
def number(v):
    try:return float(str(v).replace("O","").replace("U","").strip())
    except (ValueError,TypeError):return None
def total(snapshot):
    for k in ("over","under","total"):
        x=snapshot.get(k,{})
        if isinstance(x,dict):
            for field in ("line","value","alternateDisplayValue"):
                v=number(x.get(field))
                if v is not None and 70<v<250:return v
    return None
def fetch(g):
    url=f"https://sports.core.api.espn.com/v2/sports/basketball/leagues/mens-college-basketball/events/{g}/competitions/{g}/odds"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"CBB research audit/1.0"}),timeout=20) as r: data=json.load(r)
            rows=[]
            for item in data.get("items",[]):
                provider=item.get("provider",{}).get("name","unknown")
                if "live" in provider.lower():continue
                rows.append(dict(game=g,provider=provider,opening_total=total(item.get("open") or {}),closing_total=total(item.get("close") or {}),reported_total=item.get("overUnder"),reported_spread=item.get("spread"),source=url))
            return rows, None
        except Exception as e:
            time.sleep(2**attempt)
    return [],g
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results=list(pool.map(fetch,games.game.unique()))
rows=[r for batch,_ in results for r in batch]
cols=["game","provider","opening_total","closing_total","reported_total","reported_spread","source"]
df=pd.DataFrame(rows,columns=cols)
df.to_csv(root/"espn_market_archive.csv",index=False)
report={"games_requested":len(games),"failed_requests":sum(e is not None for _,e in results),"provider_rows":len(df),"opening_games":int(df.dropna(subset=["opening_total"]).game.nunique()),"closing_games":int(df.dropna(subset=["closing_total"]).game.nunique())}
print(json.dumps(report))
(root/"espn_market_coverage.json").write_text(json.dumps(report,indent=2))
assert report["opening_games"] or report["closing_games"], "No explicit pregame snapshots recovered"
audit=pd.read_csv(root/"v16_experiment.csv",dtype={"game":str})
out=[]
for (provider),g in df.groupby("provider"):
    g=g.drop_duplicates("game").merge(audit,on="game")
    for field in ["opening_total","closing_total"]:
        h=g.dropna(subset=[field])
        if h.empty:continue
        for offset in [0,3]:
            line=h[field]-offset
            out.append(dict(provider=provider,snapshot=field,buydown=offset,n=len(h),wins=int((h.actual>line).sum()),pushes=int((h.actual==line).sum()),losses=int((h.actual<line).sum()),market_mae=float(abs(h.actual-h[field]).mean()),sos_mae=float(abs(h.actual-h.sos).mean()),v15_mae=float(abs(h.actual-h.v15).mean())))
pd.DataFrame(out).to_csv(root/"espn_market_validation.csv",index=False)
print(pd.DataFrame(out).to_string(index=False))
