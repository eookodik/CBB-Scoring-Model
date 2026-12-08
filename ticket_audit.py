import json,pathlib
from collections import Counter
P=pathlib.Path("model")
# Only ticket legs visible in supplied screenshots; not a complete historical archive.
legs={"FGCU":(144.5,142),"TAMCC":(144.5,163),"WM":(154.5,165),"ASU":(137.5,131),"ETAM":(149.5,164),"AAM":(142.5,146),"HC":(135.5,161),"PENN":(149.5,157),"IND":(136.5,162)}
tickets=[["FGCU","TAMCC","WM","ASU","ETAM","AAM","HC","PENN"],["FGCU","TAMCC","AAM","PENN","IND"],["FGCU","TAMCC","PENN","IND"]]
exposure=Counter(g for t in tickets for g in t)
report={"date":"2026-12-07","source":"user screenshots and previously reported final totals","complete_ticket_archive":False,"unique_legs":len(legs),"winning_legs":sum(a<b for a,b in legs.values()),"exposure":dict(exposure),"tickets":[{"visible_legs":t,"losing_legs":[g for g in t if legs[g][1]<legs[g][0]],"outcome":"loss" if any(legs[g][1]<legs[g][0] for g in t) else "unverified"} for t in tickets],"limitations":"Retrospective audit only; no historical ticket archive or verified odds series."}
(P/"historical_ticket_report.json").write_text(json.dumps(report,indent=2))
print(report)
