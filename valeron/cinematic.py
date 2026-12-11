"""Original scripted edit: licensed stock footage, neural narration, original score.
No automatic publication. Fails closed on missing audio, footage or render errors.
"""
import argparse, math, random, subprocess, wave, json, array, sys
from pathlib import Path
from datetime import datetime, timezone
SCENES=[
 ("9847365","CityXcape","The world sees the outcome.","THE OUTCOME"),
 ("36178907","Reynaldo Yodia","It rarely sees the hours nobody applauds.","THE HOURS"),
 ("5483203","cottonbro studio","While everyone is chasing attention, build something worth noticing.","BUILD IN SILENCE"),
 ("36178907","Reynaldo Yodia","Learn faster. Execute better. Keep your promises to yourself.","EXECUTE BETTER"),
 ("9847365","CityXcape","Let your results introduce you.","LET RESULTS SPEAK"),
]
def run(*args): subprocess.run(args,check=True)
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(path)]))
def score(path,duration,beats):
    sr=44100;r=random.Random(81);out=array.array("h")
    for i in range(int(sr*duration)):
        t=i/sr;beat=t%0.625
        pad=sum(math.sin(2*math.pi*f*t+0.35*math.sin(t*.4)) for f in (55,82.4069,110,164.8138))/4
        pulse=math.sin(2*math.pi*(48*beat+18*(1-math.exp(-beat*18))))*math.exp(-beat*15)
        tick=(r.random()*2-1)*math.exp(-((t+.3125)%.625)*65)
        hit=sum(math.exp(-(t-b)*12)*math.sin(2*math.pi*42*(t-b)) for b in beats if 0<=t-b<.4)
        fade=min(1,t/.6,max(0,(duration-t)/1.1))
        v=(pad*.075+pulse*.11+tick*.016+hit*.07)*fade
        out.append(int(max(-1,min(1,v))*32767))
    with wave.open(str(path),"wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(out.tobytes())
def ass_time(t):
    cs=round(t*100);return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"
def load_editorial(path):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data,dict) or not isinstance(data.get("scenes"),list) or not 4<=len(data["scenes"])<=6:
        raise ValueError("Editorial requires 4–6 scenes")
    allowed={item[0]:item[1] for item in SCENES}
    scenes=[]
    for item in data["scenes"]:
        clip=str(item["clip_id"]);line=str(item["voice"]).strip();hook=str(item["hook"]).strip()
        if clip not in allowed or not 10<=len(line)<=125 or not 2<=len(hook)<=32:
            raise ValueError("Invalid scene")
        if any(c in line+hook for c in "{}\\\n\r"):
            raise ValueError("Unsafe subtitle text")
        scenes.append((clip,allowed[clip],line,hook))
    if len({s[2] for s in scenes})!=len(scenes) or len({s[0] for s in scenes})<3:
        raise ValueError("Repeated narration or insufficient visual variety")
    if not isinstance(data.get("caption"),str) or not 30<=len(data["caption"])<=1200:
        raise ValueError("Caption missing")
    if not isinstance(data.get("hashtags"),list) or not 1<=len(data["hashtags"])<=5 or any(not isinstance(h,str) or not h.startswith("#") or not h[1:].isalnum() for h in data["hashtags"]):
        raise ValueError("1–5 relevant hashtags required")
    if len(set(data["hashtags"]))!=len(data["hashtags"]):raise ValueError("Duplicate tags")
    return scenes,data

def render(work,out,model,editorial=None):
    scenes,meta=load_editorial(editorial) if editorial else (SCENES,{})
    work=Path(work).resolve();out=Path(out).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    durations=[];concat=[];captions=[];elapsed=0
    for i,(id,credit,line,hook) in enumerate(scenes):
        source=work/(id+".mp4"); voice=work/f"voice{i}.wav"
        if not source.exists():raise RuntimeError("Missing licensed footage "+id)
        # Neural voice; no external inference API.
        subprocess.run([sys.executable,"-m","piper","-m",str(model),"-f",str(voice)],input=line,text=True,check=True)
        length=float(probe(voice)["format"]["duration"])
        if length<.8:raise RuntimeError("Missing narration")
        dur=max(3.0,math.ceil((length+.7)*30)/30);durations.append(dur)
        source_len=float(probe(source)["format"]["duration"])
        offset=min(1.2+i*.25,max(0,source_len-dur-0.2))
        clip=work/f"scene{i}.mp4";speed=1.06 if i in (1,3) else .97
        # Actual moving footage, center vertical crop, subtle grade and vignette.
        vf=f"setpts=PTS/{speed},scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=30,eq=contrast=1.10:saturation=0.77:brightness=-0.035,vignette=PI/5,tpad=stop_mode=clone:stop_duration=1"
        run("ffmpeg","-v","error","-y","-ss",str(offset),"-i",str(source),"-i",str(voice),"-map","0:v","-map","1:a","-vf",vf,"-af","apad,highpass=f=75,lowpass=f=9500,acompressor=threshold=0.12:ratio=3:attack=10:release=120","-t",str(dur),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-ar","44100","-ac","2",str(clip))
        concat.append("file '"+clip.name+"'")
        # Show readable word groups in sync with each phrase; separate short hook.
        words=line.split();groups=[" ".join(words[j:j+4]) for j in range(0,len(words),4)]
        for j,group in enumerate(groups):
            start=elapsed+length*j/len(groups);end=elapsed+length*(j+1)/len(groups)
            captions.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Caption,,0,0,0,,{{\\fad(70,70)}}{group}")
        captions.append(f"Dialogue: 0,{ass_time(elapsed)},{ass_time(elapsed+dur)},Hook,,0,0,0,,{{\\fad(140,140)}}{hook}")
        elapsed+=dur
    (work/"concat.txt").write_text("\n".join(concat)+"\n")
    joined=work/"joined.mp4";run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(work/"concat.txt"),"-c","copy",str(joined))
    subtitle=work/"edit.ass"
    subtitle.write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,DejaVu Sans,45,&H00FFFFFF,&H00FFFFFF,&H00111111,&H55000000,-1,0,0,0,100,100,0,0,1,3,1,2,50,75,265,1
Style: Hook,DejaVu Sans,39,&H0075C0E7,&H00FFFFFF,&H00111111,&H55000000,-1,0,0,0,100,100,2,0,1,2,1,8,50,75,200,1
Style: Brand,DejaVu Sans,20,&H5075C0E7,&H00FFFFFF,&H66000000,&H55000000,0,0,0,0,100,100,3,0,1,1,0,7,45,50,95,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+ "\n".join(captions)+f"\nDialogue: 1,0:00:00.00,{ass_time(elapsed)},Brand,,0,0,0,,VALERON GROUP\n")
    music=work/"score.wav";cuts=[sum(durations[:i]) for i in range(1,len(durations))]
    score(music,elapsed,cuts)
    # Narration remains prominent, original synthetic pulse underneath.
    run("ffmpeg","-v","error","-y","-i",str(joined),"-i",str(music),"-vf","ass="+str(subtitle),"-filter_complex","[0:a]volume=1.4[vo];[1:a]volume=0.55[m];[vo][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]","-map","0:v","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out))
    p=probe(out);v=next(s for s in p["streams"] if s["codec_type"]=="video");a=next(s for s in p["streams"] if s["codec_type"]=="audio")
    duration=float(p["format"]["duration"]);assert 15<=duration<=40 and v["width"]==720 and v["height"]==1280 and a["codec_name"]=="aac"
    report={"created_at":datetime.now(timezone.utc).isoformat(),"duration":duration,"size":out.stat().st_size,"voice":"Piper en_US-john-medium (public-domain dataset)","score":"original procedural score","sources":[{"url":"https://www.pexels.com/video/"+id+"/","credit":credit} for id,credit in dict((s[0],s[1]) for s in scenes).items()],"script":[s[2] for s in scenes],"status":"preview_only","audio_verified":True,"editorial":meta,"publication":"not authorized for automatic publication until creative review"}
    out.with_suffix(".json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("work");p.add_argument("output");p.add_argument("model");p.add_argument("--editorial");a=p.parse_args();render(a.work,a.output,a.model,a.editorial)
