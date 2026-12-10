import urllib.request,json,hashlib
from pathlib import Path
import duckdb
p=Path("model"); base="https://github.com/WalrusQuant/sportsleader-data/releases/download/"
url=base+"cbb_injuries/2027.parquet"
with urllib.request.urlopen(url,timeout=90) as r: data=r.read()
f=p/"injuries_2027.parquet";f.write_bytes(data)
c=duckdb.connect()
d=c.execute("SELECT * FROM read_parquet(?)",[str(f)]).df()
report={"source":url,"rows":len(d),"columns":list(d.columns),"sha256":hashlib.sha256(data).hexdigest()}
for k in ["valid_from","valid_to","date","captured_at"]:
    if k in d and d[k].notna().any():report[k]=[str(d[k].min()),str(d[k].max())]
(p/"injury_archive_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
