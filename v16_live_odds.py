import os,json,re,math,urllib.request,urllib.parse,urllib.error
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
            if not isinstance(data,list):raise ValueError("Invalid odds response")
            return data,{"status":"OK","events":len(data),"credits_remaining":f.headers.get("x-requests-remaining"),"credits_used":f.headers.get("x-requests-used"),"credits_last":f.headers.get("x-requests-last"),"captured_at":datetime.now(timezone.utc).isoformat()}
    except urllib.error.HTTPError as e:return [],{"status":"HTTP_ERROR","code":e.code}
    except (OSError,ValueError,TypeError,KeyError) as e:return [],{"status":"FETCH_ERROR","type":type(e).__name__}

def alternate_offer(event, main_total):
    """Choose an available over within half a point of the requested buy-down."""
    target=float(main_total)-3
    books=[book for book in (event.get("bookmakers") or [])
           if isinstance(book,dict) and book.get("key")=="fanduel"]
    for book in books:
        offers=[]
        for market in (book.get("markets") or []):
            if not isinstance(market,dict):continue
            if market.get("key")!="alternate_totals":continue
            for outcome in (market.get("outcomes") or []):
                if not isinstance(outcome,dict):continue
                if outcome.get("name")!="Over":continue
                try:
                    point=float(outcome["point"]);price=float(outcome["price"])
                except (KeyError,ValueError,TypeError):
                    continue
                if (math.isfinite(point) and math.isfinite(price) and
                    abs(point-target)<=.5 and (price>=100 or -165<=price<=-100)):
                    offers.append((abs(point-target),-price,point,price,market.get("last_update")))
        if offers:
            _,_,point,price,updated=min(offers)
            return dict(line=point,price=price,provider=book["key"],updated=updated)
    return None

def verified_alternate(odds):
    try:
        line=float(odds["alternate_line"]);price=float(odds["alternate_price"])
        main=float(odds["main_total"])
        return (odds.get("alternate_verified") is True and odds.get("alternate_provider")=="fanduel"
                and math.isfinite(main) and math.isfinite(line) and math.isfinite(price)
                and abs(line-(main-3))<=.5 and (price>=100 or -165<=price<=-100))
    except (KeyError,ValueError,TypeError):
        return False

def fetch_alternates(matched):
    """Check each matched event once; failures leave every affected game unverified."""
    key=os.getenv("ODDS_API_KEY")
    audit=[]
    for game,odds in matched.items():
        odds["alternate_verified"]=False
        for field in ("alternate_line","alternate_price","alternate_provider","alternate_updated"):
            odds.pop(field,None)
        if not key:
            audit.append(dict(game=game,status="MISSING_SECRET"))
            continue
        event_id=odds.get("event_id")
        if not isinstance(event_id,str) or not event_id.strip():
            audit.append(dict(game=game,status="INVALID_EVENT_ID"))
            continue
        params=urllib.parse.urlencode(dict(apiKey=key,regions="us",bookmakers="fanduel,draftkings",markets="alternate_totals",oddsFormat="american"))
        url=f"https://api.the-odds-api.com/v4/sports/basketball_ncaab/events/{urllib.parse.quote(str(event_id),safe='')}/odds?{params}"
        try:
            with urllib.request.urlopen(url,timeout=40) as response:
                payload=json.load(response)
                credits=response.headers.get("x-requests-remaining")
            if not isinstance(payload,dict) or payload.get("id")!=event_id:
                raise ValueError("event response does not match request")
            offer=alternate_offer(payload,odds["main_total"])
            if offer:
                odds.update(alternate_verified=True,alternate_line=offer["line"],
                            alternate_price=offer["price"],alternate_provider=offer["provider"],
                            alternate_updated=offer["updated"])
            audit.append(dict(game=game,status="OFFERED" if offer else "NO_ALT_LINE",
                              event_id=event_id,offer=offer,credits_remaining=credits))
        except urllib.error.HTTPError as error:
            audit.append(dict(game=game,status="HTTP_ERROR",code=error.code))
        except (OSError,ValueError,TypeError,KeyError) as error:
            audit.append(dict(game=game,status="FETCH_ERROR",type=type(error).__name__))
    return audit

def fetch_exact_alternates(matched):
    """Fetch exact main-minus-three Over quotes from the two supported books."""
    key=os.getenv("ODDS_API_KEY")
    audit=[]
    for game,odds in matched.items():
        odds.pop("exact_alternate",None)
        if not key:
            audit.append(dict(game=game,status="MISSING_SECRET"))
            continue
        event_id=odds.get("event_id")
        if not isinstance(event_id,str) or not event_id.strip():
            audit.append(dict(game=game,status="INVALID_EVENT_ID"))
            continue
        params=urllib.parse.urlencode(dict(apiKey=key,regions="us",bookmakers="fanduel,draftkings",markets="alternate_totals",oddsFormat="american"))
        url=f"https://api.the-odds-api.com/v4/sports/basketball_ncaab/events/{urllib.parse.quote(event_id,safe='')}/odds?{params}"
        try:
            with urllib.request.urlopen(url,timeout=40) as response:
                payload=json.load(response)
            if not isinstance(payload,dict) or payload.get("id")!=event_id:
                raise ValueError("event response does not match request")
            offers=[]
            for book in payload.get("bookmakers",[]):
                if not isinstance(book,dict) or book.get("key") not in ("fanduel","draftkings"):continue
                for market in book.get("markets",[]):
                    if not isinstance(market,dict) or market.get("key")!="alternate_totals":continue
                    for outcome in market.get("outcomes",[]):
                        if not isinstance(outcome,dict) or outcome.get("name")!="Over":continue
                        try:
                            line=float(outcome["point"]);price=float(outcome["price"])
                        except (KeyError,ValueError,TypeError):
                            continue
                        if line==float(odds["main_total"])-3 and math.isfinite(price) and (price>=100 or price<=-100):
                            offers.append(dict(line=line,price=price,provider=book["key"],updated=market.get("last_update")))
            if offers:
                odds["exact_alternate"]=max(offers,key=lambda x:x["price"])
            audit.append(dict(game=game,status="OFFERED" if offers else "NO_EXACT_ALT"))
        except urllib.error.HTTPError as error:
            audit.append(dict(game=game,status="HTTP_ERROR",code=error.code))
        except (OSError,ValueError,TypeError,KeyError) as error:
            audit.append(dict(game=game,status="FETCH_ERROR",type=type(error).__name__))
    return audit

def fetch_play_alternates(matched):
    """Fetch qualifying offered Over quotes for the published continuous model."""
    key=os.getenv("ODDS_API_KEY")
    audit=[]
    for game,odds in matched.items():
        odds.pop("offered_alternate",None)
        if not key:
            audit.append(dict(game=game,status="MISSING_SECRET"))
            continue
        event_id=odds.get("event_id")
        if not isinstance(event_id,str) or not event_id.strip():
            audit.append(dict(game=game,status="INVALID_EVENT_ID"))
            continue
        params=urllib.parse.urlencode(dict(apiKey=key,regions="us",bookmakers="fanduel,draftkings",markets="alternate_totals",oddsFormat="american"))
        url=f"https://api.the-odds-api.com/v4/sports/basketball_ncaab/events/{urllib.parse.quote(event_id,safe='')}/odds?{params}"
        try:
            with urllib.request.urlopen(url,timeout=40) as response:
                payload=json.load(response)
                credits=response.headers.get("x-requests-remaining")
            if not isinstance(payload,dict) or payload.get("id")!=event_id:
                raise ValueError("event response does not match request")
            offers=[]
            main=float(odds["main_total"])
            for book in payload.get("bookmakers") or []:
                if not isinstance(book,dict) or book.get("key") not in ("fanduel","draftkings"):continue
                for market in book.get("markets") or []:
                    if not isinstance(market,dict) or market.get("key")!="alternate_totals":continue
                    for outcome in market.get("outcomes") or []:
                        if not isinstance(outcome,dict) or outcome.get("name")!="Over":continue
                        try:
                            line=float(outcome["point"]);price=float(outcome["price"])
                        except (KeyError,ValueError,TypeError):
                            continue
                        if (math.isfinite(main) and math.isfinite(line) and math.isfinite(price)
                                and 2.5<=main-line<=3.5 and (price>=100 or price<=-100)):
                            offers.append(dict(line=line,price=price,provider=book["key"],updated=market.get("last_update")))
            if offers:
                odds["offered_alternate"]=max(offers,key=lambda x:(
                    x["provider"]=="draftkings", x["line"]==main-3, x["price"],-x["line"]))
            audit.append(dict(game=game,status="OFFERED" if offers else "NO_ALT_LINE",
                              event_id=event_id,credits_remaining=credits))
        except urllib.error.HTTPError as error:
            audit.append(dict(game=game,status="HTTP_ERROR",code=error.code))
        except (OSError,ValueError,TypeError,KeyError) as error:
            audit.append(dict(game=game,status="FETCH_ERROR",type=type(error).__name__))
    return audit

def market(event):
    for provider in ("draftkings","fanduel"):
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
