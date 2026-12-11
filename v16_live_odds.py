import os,json,re,urllib.request,urllib.parse,urllib.error
from datetime import datetime,timezone
from difflib import SequenceMatcher

ALIASES={"uconn":"connecticut","unc":"north carolina","nc state":"north carolina state","unc greensboro":"north carolina greensboro","nc central":"north carolina central","unc asheville":"north carolina asheville","st thomas":"saint thomas","st marys":"saint marys","cal state":"california state","ole miss":"mississippi","lsu":"louisiana state","smu":"southern methodist","tcu":"texas christian","usc":"southern california"}
def norm(s):
    s=re.sub(r"[^a-z0-9 ]","",s.lower().replace("&"," and ").replace("-"," "))
    s=" ".join(s.split())
    for a,b in sorted(ALIASES.items(),key=lambda x:-len(x[0])):
        if s==a or s.startswith(a+" "):return b+s[len(a):]
    return s
def score(a,b):
    a,b=norm(a),norm(b)
    if not a or not b:return 0
    if a==b:return 1
    # Full school/mascot names and school aliases may differ.
    if a.startswith(b+" ") or b.startswith(a+" "):return .96
    return SequenceMatcher(None,a,b).ratio()
def dt(s):return datetime.fromisoformat(s.replace("Z","+00:00"))
def fetch():
    key=os.getenv("ODDS_API_KEY")
    if not key:return [],{"status":"MISSING_SECRET"}
    params=dict(apiKey=key,regions="us",bookmakers="fanduel,draftkings",markets="spreads,totals",oddsFormat="american")
    url="https://api.the-odds-api.com/v4/sports/basketball_ncaab/odds?"+urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url,timeout=40) as f:
            data=json.load(f)
            return data,{"status":"OK","events":len(data),"credits_remaining":f.headers.get("x-requests-remaining"),"credits_used":f.headers.get("x-requests-used"),"credits_last":f.headers.get("x-requests-last"),"captured_at":datetime.now(timezone.utc).isoformat()}
    except urllib.error.HTTPError as e:return [],{"status":"HTTP_ERROR","code":e.code}
    except Exception as e:return [],{"status":"FETCH_ERROR","type":type(e).__name__}
def market(event):
    for provider in ("fanduel","draftkings"):
        for book in event.get("bookmakers",[]):
            if book.get("key")!=provider:continue
            m={x["key"]:x for x in book.get("markets",[])}
            try:
                t={x["name"]:float(x["point"]) for x in m["totals"]["outcomes"]}
                s={x["name"]:float(x["point"]) for x in m["spreads"]["outcomes"]}
                if t["Over"]!=t["Under"] or len(s)!=2 or abs(sum(s.values()))>1e-6:continue
                return dict(main_total=t["Over"],spread=abs(next(iter(s.values()))),provider=provider,event_id=event["id"],market_updated=m["totals"].get("last_update"),spread_updated=m["spreads"].get("last_update"))
            except (KeyError,ValueError,TypeError):continue
    return None
def match(rows,events):
    result={};audit=[];used=set()
    for row in rows:
        candidates=[]
        for e in events:
            if abs((dt(e["commence_time"])-dt(row["start"])).total_seconds())>5400:continue
            a=[row["team_a"]]+row.get("aliases_a",[])
            b=[row["team_b"]]+row.get("aliases_b",[])
            h,v=e["home_team"],e["away_team"]
            x=max(score(n,h) for n in a);y=max(score(n,v) for n in b)
            z=max(score(n,v) for n in a);w=max(score(n,h) for n in b)
            quality=max(min(x,y),min(z,w))
            if quality>=.88:candidates.append((quality,e))
        candidates.sort(key=lambda x:x[0],reverse=True)
        status="UNMATCHED"
        if candidates:
            q,e=candidates[0]
            if (len(candidates)>1 and q-candidates[1][0]<.035) or e["id"] in used:status="AMBIGUOUS"
            else:
                odds=market(e)
                if odds:
                    result[str(row["game"])]=odds;used.add(e["id"]);status="MATCHED"
                else:status="NO_COMPLETE_MARKET"
        audit.append(dict(game=row["game"],team_a=row["team_a"],team_b=row["team_b"],status=status))
    return result,audit
