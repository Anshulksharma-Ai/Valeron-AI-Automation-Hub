import json, pathlib, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[1]
up=root/"integrations/instagram-agent-skill/skills"
batch=json.loads((root/"editorial/batch-2026-12-12.json").read_text())
def check(tool, args, text):
    p=subprocess.run([sys.executable,str(up/tool),*args],input=text,text=True,capture_output=True,timeout=20)
    if not p.stdout.strip(): raise RuntimeError(p.stderr[:500])
    return json.loads(p.stdout)
report=[]
for item in batch:
    hooks=check("ig-reel/hookscore.py",["--json"],"\n".join(item["hooks"]))
    # Select only candidates; real editorial review remains mandatory.
    top=max(hooks,key=lambda x:x["score"])
    # Time the selected opening with the remainder of the planned narration.
    script="\n".join([top["hook"],*item["beats"][1:]])
    timing=check("ig-reel/beats.py",["--target","30","--json"],script)
    caption=check("ig-caption/caption.py",["--keywords",item["keywords"],"--json"],item["caption"])
    report.append({"id":item["id"],"source":item["source"],"hook":top,"timing":timing,"caption":caption,"release_status":"HOLD: factual demo, audio/video review and approval required","heuristics_only":True})
out=root/"output/editorial";out.mkdir(parents=True,exist_ok=True)
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
for x in report:print(x["id"],"hook:",x["hook"]["score"],"seconds:",x["timing"]["total_seconds"],"caption:",x["caption"]["verdict"],"HOLD")
