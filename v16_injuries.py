from datetime import datetime
def injury_flags(records,tipoff,minutes):
    flags=[]
    for r in records:
        try:
            captured=datetime.fromisoformat(r["captured_at"].replace("Z","+00:00"))
            if captured>=tipoff:continue
            pid=str(r["player_id"])
            mpg=float(minutes.get(pid,0))
            if mpg>15 and r["status"].lower() in ("out","inactive","ruled out"):
                flags.append(dict(player_id=pid,mpg=mpg,team_id=str(r["team_id"])))
        except (KeyError,ValueError,TypeError):continue
    return list({r["player_id"]:r for r in flags}.values())

def scenario_adjustment(score,flags,team_id,efficiency_penalty=0,pace_penalty=0):
    # Coefficients remain zero until validated on dated injury records.
    missing=sum(r["mpg"] for r in flags if r["team_id"]==str(team_id))/200
    return score*(1-efficiency_penalty*missing)*(1-pace_penalty*missing)

def adjust_matchup(sa,sb,pace,flags,a,b):
    na=sum(str(f["team_id"])==str(a) for f in flags)
    nb=sum(str(f["team_id"])==str(b) for f in flags)
    adjusted=max(1,pace-.8*(na+nb))
    return max(0,sa/pace-.015*na)*adjusted,max(0,sb/pace-.015*nb)*adjusted
