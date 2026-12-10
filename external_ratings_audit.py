import duckdb,pandas as pd,json,urllib.request
from pathlib import Path
from datetime import datetime,timezone
root=Path("model")
con=duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs")
con.execute("ATTACH 'https://basketball-data.billmill.org/ncaam/ncaam.duckdb' AS ext (READ_ONLY)")
ratings=con.execute("SELECT d.*, t.team_id FROM ext.torvik_ratings_daily d JOIN ext.team_seasons t ON d.season=t.season AND d.team=t.torvik_team WHERE d.season=2027").df()
ratings.to_csv(root/"external_daily_ratings.csv",index=False)
print("External ratings",len(ratings),list(ratings.columns))
box=pd.read_csv(root/"team_box.csv",dtype={"team":str,"game":str})
ratings["team_id"]=ratings.team_id.astype(str)
ratings["date"]=pd.to_datetime(ratings.date)
box["rating_date"]=pd.to_datetime(box.date)-pd.Timedelta(days=1)
joined=box.merge(ratings,left_on=["team","rating_date"],right_on=["team_id","date"],suffixes=("","_rating"),how="left",validate="many_to_one")
joined.to_csv(root/"external_rating_matches.csv",index=False)
print("Matched team sides",int(joined.team_id.notna().sum()),"of",len(box))
base="https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/"
stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
dest=root/"availability"/stamp
dest.mkdir(parents=True,exist_ok=True)
for endpoint in ["injuries","scoreboard?groups=50&limit=1000"]:
    try:
        with urllib.request.urlopen(base+endpoint,timeout=30) as r: payload=json.load(r)
        (dest/(endpoint.split("?")[0]+".json")).write_text(json.dumps(payload))
    except Exception as e: print(endpoint,type(e).__name__,str(e))
