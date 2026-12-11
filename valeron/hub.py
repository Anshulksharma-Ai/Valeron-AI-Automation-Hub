from __future__ import annotations
import argparse, json, math, os, shutil, subprocess, tempfile
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BRAND = 'Valeron Group'
DOMAIN = 'valerongroup.in'
FONT = os.environ.get('VALERON_FONT', 'DejaVuSans.ttf')
BOLD = os.environ.get('VALERON_FONT_BOLD', 'DejaVuSans-Bold.ttf')

def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout

def mark(width, height):
    """Generate a transparent, proportionally scaled wordmark in a social-safe area."""
    unit = max(0.45, min(width,height)/1080)
    px = lambda n: max(1,round(n*unit))
    layer = Image.new('RGBA',(width,height))
    brand = ImageFont.truetype(BOLD,px(26)); site = ImageFont.truetype(FONT,px(17))
    d = ImageDraw.Draw(layer)
    bw = round(max(d.textlength(BRAND,font=brand),d.textlength(DOMAIN,font=site)))
    w=px(36+20+22)+bw; h=px(76)
    # Right-side platform icons and bottom captions are avoided in portrait media.
    x=px(40); y=px(100) if height>width else height-h-px(36)
    if w+x>width or y+h>height: raise ValueError('Media too small for watermark')
    d.rounded_rectangle((x,y,x+w,y+h),radius=px(15),fill=(13,22,35,145),outline=(255,255,255,60),width=px(1))
    a=x+px(14); b=y+px(17)
    # Original geometric V monogram, not a third-party logo.
    d.line([(a,b),(a+px(15),b+px(35)),(a+px(34),b)],fill=(226,195,125,235),width=px(4),joint='curve')
    tx=a+px(48)
    d.text((tx,y+px(11)),BRAND,font=brand,fill=(255,255,255,232))
    d.text((tx,y+px(43)),DOMAIN,font=site,fill=(230,235,241,207))
    return layer

def watermark(source, dest):
    source=Path(source); dest=Path(dest)
    if not source.is_file() or source.resolve()==dest.resolve(): raise ValueError('Use an existing input and a separate output file')
    if dest.exists(): raise FileExistsError(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if source.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}:
        with Image.open(source) as im:
            base=ImageOps.exif_transpose(im).convert('RGBA')
            out=Image.alpha_composite(base,mark(*base.size)).convert('RGB')
            if dest.suffix.lower() not in {'.png','.jpg','.jpeg','.webp'}: raise ValueError('Image output must be PNG/JPEG/WebP')
            out.save(dest,quality=95)
        return dest
    if source.suffix.lower() not in {'.mp4','.mov','.mkv','.webm'} or dest.suffix.lower()!='.mp4': raise ValueError('Video input MP4/MOV/MKV/WebM; output MP4')
    meta=json.loads(run(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(source)]))['streams'][0]
    w,h=meta['width'],meta['height']
    for item in meta.get('side_data_list',[]):
        if abs(item.get('rotation',0))%180==90: w,h=h,w
    with tempfile.TemporaryDirectory() as tmp:
        overlay=Path(tmp)/'mark.png'; mark(w,h).save(overlay)
        # No network or shell execution. Preserve audio when present; force widely supported MP4.
        run(['ffmpeg','-hide_banner','-loglevel','error','-n','-i',str(source),'-i',str(overlay),'-filter_complex','[0:v:0][1:v:0]overlay=0:0:format=auto,pad=ceil(iw/2)*2:ceil(ih/2)*2[v]','-map','[v]','-map','0:a:0?','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-movflags','+faststart',str(dest)])
    return dest

def inspect_templates(directory):
    directory=Path(directory).resolve()
    if not directory.is_dir(): raise ValueError('Template checkout directory missing')
    rows=[]
    for p in sorted(directory.rglob('*.json')):
        if p.is_symlink() or not p.resolve().is_relative_to(directory) or '.git' in p.parts: continue
        if p.stat().st_size>10_000_000: continue
        try: data=json.loads(p.read_text(encoding='utf-8-sig'))
        except (ValueError,UnicodeError): continue
        if not isinstance(data,dict) or not isinstance(data.get('nodes'),list): continue
        nodes=[n for n in data['nodes'] if isinstance(n,dict)]
        types=sorted({str(n.get('type','')) for n in nodes})
        flags=[]
        if any(n.get('credentials') for n in nodes): flags.append('credential references')
        if any(any(s in t.lower() for s in ('code','function','executecommand','http','webhook','ssh')) for t in types): flags.append('external I/O or executable logic: manual review')
        rows.append({'path':str(p.relative_to(directory)),'name':str(data.get('name',p.stem)),'node_count':len(nodes),'node_types':types,'review_flags':flags,'status':'not executed; review required'})
    return rows

def rank_trends(data):
    if not isinstance(data,list): raise ValueError('Expected a list of trend records')
    rows=[]; seen=set()
    for item in data:
        title=str(item['title']).strip(); url=str(item['source_url']); parsed=urlparse(url)
        if parsed.scheme!='https' or not parsed.netloc: raise ValueError('Provide HTTPS source URL')
        timestamp=datetime.fromisoformat(item['observed_at'].replace('Z','+00:00'))
        if timestamp.tzinfo is None: raise ValueError('Timestamp must include timezone')
        key=title.casefold()
        if key in seen: continue
        seen.add(key)
        relevance=float(item.get('relevance',0)); evidence=float(item.get('evidence',0))
        if not all(math.isfinite(v) and 0<=v<=5 for v in (relevance,evidence)): raise ValueError('Scores must be 0–5')
        age=(datetime.now(timezone.utc)-timestamp).total_seconds()/86400
        if age < -0.05: raise ValueError('Future observation date')
        recency=max(0,5-max(age,0)/2)
        rows.append({**item,'score':round(.5*relevance+.3*evidence+.2*recency,2),'verification':'user/provider supplied; independently verify before publication'})
    return sorted(rows,key=lambda x:x['score'],reverse=True)

def make_draft(media, caption, channel, output_dir):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    media=Path(media); suffix='.mp4' if media.suffix.lower() in {'.mp4','.mov','.mkv','.webm'} else '.png'
    out=watermark(media,output_dir/('branded'+suffix))
    record={'brand':BRAND,'channel':channel,'caption':caption,'media':out.name,'watermark':'Valeron Group / valerongroup.in','status':'draft_only','publication_approved':False,'created_at':datetime.now(timezone.utc).isoformat()}
    write_json(output_dir/'draft.json',record)
    return record

def main():
    parser=argparse.ArgumentParser(prog='valeron',description='Valeron AI Automation Hub — local tools')
    sub=parser.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('watermark'); p.add_argument('source'); p.add_argument('output')
    p=sub.add_parser('inventory'); p.add_argument('directory'); p.add_argument('output')
    p=sub.add_parser('rank-trends'); p.add_argument('input'); p.add_argument('output')
    p=sub.add_parser('draft'); p.add_argument('media'); p.add_argument('output_dir'); p.add_argument('--caption',required=True); p.add_argument('--channel',required=True)
    p=sub.add_parser('status')
    a=parser.parse_args()
    if a.cmd=='watermark': print(watermark(a.source,a.output))
    elif a.cmd=='inventory': write_json(a.output,inspect_templates(a.directory))
    elif a.cmd=='rank-trends': write_json(a.output,rank_trends(json.loads(Path(a.input).read_text())))
    elif a.cmd=='draft': print(json.dumps(make_draft(a.media,a.caption,a.channel,a.output_dir),indent=2))
    else: print(json.dumps({'ffmpeg':bool(shutil.which('ffmpeg')),'ffprobe':bool(shutil.which('ffprobe')),'services':'not tested or connected','publication':'disabled by design'},indent=2))
if __name__=='__main__': main()
