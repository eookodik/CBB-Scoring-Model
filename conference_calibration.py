"""Chronological conference/mismatch residual calibration; no market data assumed."""
import csv,json,math,statistics as s
from collections import defaultdict
from pathlib import Path
def read(p):
    with open(p) as f:return list(csv.DictReader(f))
def write(p,rows):
    with open(p,'w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
POWER={'big-east-conference','big-ten-conference','big-12-conference','atlantic-coast-conference','southeastern-conference'}
def group(a,b):
    n=int(a in POWER)+int(b in POWER)
    return ['mid-mid','cross','power-power'][n]
def bucket(m):return '20+' if m>=20 else '10-20' if m>=10 else '0-10'
def calibrate(history,g,m):
    allr=[x[2] for x in history]
    gr=[x[2] for x in history if x[0]==g]
    cell=[x[2] for x in history if x[:2]==(g,m)]
    mu=s.mean(allr) if allr else 0
    gm=(sum(gr)+50*mu)/(len(gr)+50)
    cm=(sum(cell)+50*gm)/(len(cell)+50)
    return cm,cell,gr,allr
def probability(history,g,m,projection,line):
    bias,cell,gr,allr=calibrate(history,g,m)
    def rate(rs,prior,k):
        return (sum(projection+r>line for r in rs)+k*prior)/(len(rs)+k)
    p=rate(allr,.5,20)
    p=rate(gr,p,50)
    return rate(cell,p,50)
def main():
    sides=defaultdict(list)
    for r in read('model/team_box.csv'):sides[r['game']].append(r)
    hist=defaultdict(list); residuals=[]; rows=[]; days=defaultdict(list)
    for r in read('model/walk_forward.csv'):days[r['date']].append(r)
    for day,rs in sorted(days.items()):
        pending=[]
        for r in rs:
            pair=sides[r['game']]
            if len(pair)!=2:continue
            a,b=pair
            def rating(t):
                h=hist[t['team']]
                return (sum(h)+5*0)/(len(h)+5)
            margin=abs(rating(a)-rating(b))
            g=group(a['conference'],b['conference']); m=bucket(margin)
            p=float(r['baseline']); y=float(r['actual'])
            bias,cell,gr,allr=calibrate(residuals,g,m)
            q=p+bias
            rows.append(dict(date=day,game=r['game'],group=g,margin_bucket=m,prior_group_games=len(gr),prior_cell_games=len(cell),baseline=p,candidate=q,actual=y,baseline_error=abs(p-y),candidate_error=abs(q-y),prior_residual_probability_at_baseline_minus3=probability(residuals,g,m,p,p-3),actual_over_baseline_minus3=int(y>p-3)))
            pending.append((g,m,y-p,a,b))
        for g,m,e,a,b in pending:
            residuals.append((g,m,e))
            for t in (a,b):hist[t['team']].append(float(t['points'])-float(t['allowed']))
    write('model/conference_calibration.csv',rows)
    def metrics(rr):
        return dict(n=len(rr),baseline_mae=s.mean(x['baseline_error'] for x in rr),candidate_mae=s.mean(x['candidate_error'] for x in rr),brier=s.mean((x['prior_residual_probability_at_baseline_minus3']-x['actual_over_baseline_minus3'])**2 for x in rr))
    eligible=[r for r in rows if r['prior_group_games']>=50]
    report={'all':metrics(rows),'mature':metrics(eligible) if eligible else None,'groups':{g:metrics([r for r in rows if r['group']==g]) for g in sorted({r['group'] for r in rows})},'limitations':['Margin proxy uses lagged raw scoring margins, not market spreads','No historical FanDuel lines: probability diagnostic uses baseline minus 3, not market','Candidate not promoted automatically']}
    Path('model/conference_calibration_report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
if __name__=='__main__':main()
