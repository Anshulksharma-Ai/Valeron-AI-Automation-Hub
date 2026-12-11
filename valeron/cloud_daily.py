"""Credential-free daily media draft using a reviewed subset of the original n8n template."""
import argparse, json, re, subprocess, tempfile, textwrap
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFont
from valeron.hub import watermark, write_json

SOURCE = "AI_Research_RAG_and_Data_Analysis/Hacker News to Video Content.json"
SOURCE_URL = "https://github.com/enescingoz/awesome-n8n-templates/blob/main/" + SOURCE.replace(" ","%20")
SOURCE_SHA = "ef61f0f8d658136582097fa5a8be8bbb799774a6"
WORKFLOW_ID = "ValeronDailyHN01"

def prepare(root, destination):
    source = Path(root)/SOURCE
    original = json.loads(source.read_text(encoding="utf-8-sig"))
    names = ["When clicking ‘Test workflow’", "Hacker News", "Limit"]
    types = ["n8n-nodes-base.manualTrigger", "n8n-nodes-base.hackerNews", "n8n-nodes-base.limit"]
    nodes = []
    for name, kind in zip(names,types):
        n = next(n for n in original["nodes"] if n["name"] == name and n["type"] == kind)
        if n.get("credentials"): raise ValueError("Unexpected credentials in reviewed node")
        n = {k:n[k] for k in ("name","id","type","typeVersion","position","parameters")}
        nodes.append(n)
    # Restrict the selected public research step; all paid, write and publishing nodes excluded.
    nodes[1]["parameters"] = {"resource":"all","operation":"getAll","returnAll":False,"limit":50,"additionalFields":{"tags":["front_page"]}}
    nodes[2]["parameters"] = {"keep":"firstItems","maxItems":30}
    wf = {"id":WORKFLOW_ID,"name":"Valeron HN research (adapted from AlexK1919)",
          "active":False,"nodes":nodes,"settings":{"executionOrder":"v1"},
          "connections":{names[i]:{"main":[[{"node":names[i+1],"type":"main","index":0}]]} for i in range(2)}}
    write_json(destination,wf)

def extract(raw):
    text = Path(raw).read_text(encoding="utf-8",errors="replace")
    # CLI may emit startup notices before JSON. Decode the outermost valid JSON object.
    decoder = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = decoder.raw_decode(text[m.start():])
        except ValueError:
            continue
        if not isinstance(obj,dict): continue
        run = obj.get("data",obj)
        result = run.get("resultData",run) if isinstance(run,dict) else {}
        data = result.get("runData",{}) if isinstance(result,dict) else {}
        if not isinstance(data,dict) or "Limit" not in data: continue
        records=[]
        for attempt in data["Limit"]:
            for batch in (attempt.get("data",{}).get("main") or []):
                for item in batch or []:
                    j=item.get("json",{})
                    title=str(j.get("title") or j.get("story_title") or "").strip()
                    ident=str(j.get("objectID") or j.get("id") or "")
                    try:
                        created=datetime.fromtimestamp(float(j["created_at_i"]),tz=timezone.utc)
                    except (KeyError,ValueError,TypeError,OverflowError,OSError):
                        continue
                    age=(datetime.now(timezone.utc)-created).total_seconds()
                    if title and len(title)<=180 and ident.isdigit() and 0<=age<=172800:
                        records.append({"title":title,"source_url":"https://news.ycombinator.com/item?id="+ident,"source_created_at":created.isoformat()})
        if records: return records[:5]
    raise RuntimeError("No validated Hacker News records returned by n8n; no fabricated trend")

def render(records, output):
    out=Path(output); out.mkdir(parents=True,exist_ok=True)
    item=records[0]
    w,h=720,1280
    bg=Image.new("RGB",(w,h),"#101e30")
    d=ImageDraw.Draw(bg)
    font=lambda s: ImageFont.truetype("DejaVuSans-Bold.ttf",s)
    d.rectangle((58,260,662,264), fill="#d9ba77")
    d.text((58,288),"TECH BRIEF / 01",font=font(25),fill="#d9ba77")
    lines=textwrap.wrap(item["title"],width=23,break_long_words=True,break_on_hyphens=True)[:7]
    d.multiline_text((58,400),"\n".join(lines),font=font(39),fill="#ffffff",spacing=15)
    d.text((58,960),"Source: Hacker News",font=font(25),fill="#bfcad7")
    d.text((58,1005),"Draft • verify before publishing",font=font(21),fill="#bfcad7")
    with tempfile.TemporaryDirectory() as tmp:
        still=Path(tmp)/"source.png"; bg.save(still)
        raw=Path(tmp)/"source.mp4"
        subprocess.run(["ffmpeg","-loglevel","error","-loop","1","-i",str(still),"-t","8","-r","24","-c:v","libx264","-pix_fmt","yuv420p",str(raw)],check=True)
        watermark(raw,out/"valeron-draft.mp4")
    watermark_from=out/"preview.png"
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"preview.png"; bg.save(p); watermark(p,watermark_from)
    write_json(out/"report.json",{"generated_at":datetime.now(timezone.utc).isoformat(),"status":"draft_only","published":False,"source_template":SOURCE_URL,"source_blob":SOURCE_SHA,"research_method":"reviewed original n8n nodes, live Hacker News data","observations":records,"selected":item,"media":"valeron-draft.mp4","limitations":"Text-based reel; no AI cinematic footage, social upload or social trend feed."})
    print("Created watermarked draft; no social publication.")

if __name__=="__main__":
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("prepare"); a.add_argument("root"); a.add_argument("destination")
    a=sub.add_parser("render"); a.add_argument("raw"); a.add_argument("output")
    args=p.parse_args()
    if args.cmd=="prepare": prepare(args.root,args.destination)
    else: render(extract(args.raw),args.output)
