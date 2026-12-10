import urllib.request,json,hashlib
from pathlib import Path
base="https://huggingface.co/datasets/mvpeav/cbb-sim-data-public"
api="https://huggingface.co/api/datasets/mvpeav/cbb-sim-data-public/tree/main/raw/injuries/espn?recursive=true&expand=false"
with urllib.request.urlopen(api,timeout=60) as r: entries=json.load(r)
p=Path("model/injury_snapshots");p.mkdir(parents=True,exist_ok=True)
report=[]
for e in entries:
    if e["type"]!="file":continue
    path=e["path"]
    with urllib.request.urlopen(base+"/resolve/main/"+urllib.parse.quote(path),timeout=60) as r:data=r.read()
    target=p/path.removeprefix("raw/injuries/espn/")
    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    report.append({"path":path,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()})
assert report,"No injury files"
Path("model/injury_archive_report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
