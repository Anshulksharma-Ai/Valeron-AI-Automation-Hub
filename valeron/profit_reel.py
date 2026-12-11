"""Original AI tutorial: actual browser captures + purpose-built motion graphics."""
import json, math, subprocess as sp, sys, wave, array, os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=720,1280,24
INK="#101419"; WHITE="#f7f5ee"; LIME="#d7fa70"; BLUE="#b9caff"; MUTED="#9fa9b6"; ORANGE="#ff8969"
root=Path(__file__).resolve().parents[1]
brief=json.loads((root/"editorial/order-profit.json").read_text())
work=Path(sys.argv[1]).resolve();work.mkdir(parents=True,exist_ok=True)
out=Path(sys.argv[2]).resolve();out.parent.mkdir(parents=True,exist_ok=True)
model=Path(sys.argv[3]).resolve()
fontbase="/usr/share/fonts/truetype/dejavu/DejaVuSans"
from functools import lru_cache
@lru_cache(None)
def font(n,b=True):return ImageFont.truetype(fontbase+("-Bold" if b else "")+".ttf",n)
def run(*a):sp.run(a,check=True)
def dur(p):return float(sp.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(p)]))
def text(d,x,y,s,n=32,c=WHITE,b=True,anchor="lt"):d.text((x,y),s,font=font(n,b),fill=c,anchor=anchor)
def fit(d,x,y,s,n,c=WHITE,width=590,anchor="lt"):
    while n>15 and d.textlength(s,font=font(n))>width:n-=1
    text(d,x,y,s,n,c,True,anchor)
def box(d,coords,fill,rad=22,outline=None):d.rounded_rectangle(tuple(int(v) for v in coords),radius=rad,fill=fill,outline=outline,width=2)
def ease(x):return 1-(1-max(0,min(1,x)))**3
def lerp(a,b,t):return a+(b-a)*t
# Genuine browser images, captured by CI from the app with two real input states.
shots=[Image.open(work/"normal.png").convert("RGB"),Image.open(work/"higher.png").convert("RGB")]
def paste_shot(im,shot,t,y=330,scale=1):
    w=int(564*scale);h=int(w*shot.height/shot.width);img=shot.resize((w,h),Image.Resampling.LANCZOS);x=int((W-w)/2-18)
    d=ImageDraw.Draw(im);box(d,(x-8,y-8,x+w+8,y+h+8),"#303946",24)
    mask=Image.new("L",(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=18,fill=255)
    im.paste(img,(x,y),mask)
def frame(i,t,length):
    u=t/length; e=ease(t/.35)
    colors=[INK,"#121d2b",INK,"#d7fa70","#101419","#18243b",INK,"#d7fa70"]
    bg=colors[i];light=i in (3,7);fg=INK if light else WHITE;accent="#315c51" if light else LIME
    im=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(im)
    # moving accent grid, deliberately different compositions per beat
    for j in range(5):
        y=160+j*162;d.line((34,y,645,y),fill="#bfda62" if light else "#222a34",width=1)
    text(d,45,145,"VALERON  /  FIELD NOTES",17,fg);text(d,640,145,f"{i+1:02d}/08",17,fg,anchor="rt")
    d.rectangle((45,183,630,187),fill="#c1d85f" if light else "#334050");d.rectangle((45,183,45+585*(i+u)/8,187),fill=accent)
    if i==0:
        text(d,50,270,"ONE ORDER",34,MUTED)
        fit(d,42,347,"₹999",182,LIME,width=620)
        d.rectangle((50,540,50+580*ease(t/.7),546),fill=ORANGE)
        fit(d,50,587,"IS NOT YOUR",55,WHITE);fit(d,50,655,"PROFIT.",100,WHITE)
        text(d,54,814,"The number that matters is what remains.",24,MUTED,False)
    elif i==1:
        text(d,50,256,"01 / ASK AI",28,LIME)
        fit(d,48,318,"Build a tool.",77)
        box(d,(46,480,633,810),"#222f3c",25)
        text(d,70,511,"PROMPT / CHATGPT",19,BLUE)
        prompt=["Create a single HTML file.","Build an order profit calculator.","Use four number inputs.","Show profit and margin.","No external scripts."]
        n=int(ease(t/(length*.83))*sum(len(x)+1 for x in prompt));s="\n".join(prompt)[:n]
        for j,line in enumerate(s.split("\n")):fit(d,70,560+j*44,line,25,WHITE,530)
        if int(t*4)%2==0:box(d,(586,765,604,791),LIME,2)
    elif i==2:
        text(d,48,252,"02 / THE INPUTS",28,LIME)
        for j,(name,amt) in enumerate([("SALE PRICE","₹999"),("PRODUCT","−₹500"),("SHIPPING","−₹100"),("FEES","−₹200")]):
            z=ease((t-.21*j)/.35);y=int(335+118*j+55*(1-z));x=int(50+65*(1-z))
            box(d,(x,y,630,y+100),"#243142",18)
            text(d,x+20,y+19,name,21,MUTED);text(d,605,y+35,amt,39,LIME if j==0 else WHITE,anchor="ra")
    elif i==3:
        text(d,50,255,"03 / SAVE THE FILE",28,INK)
        box(d,(95,340,588,790),"#13242b",28)
        text(d,120,385,"HTML",25,BLUE)
        text(d,340,511,"</>",112,LIME,anchor="mm")
        text(d,340,654,"index.html",47,WHITE,anchor="mm")
        text(d,340,729,"OPEN LOCALLY  →",26,MUTED,anchor="mm")
        text(d,50,846,"No server required for this demo.",27,INK,False)
    elif i==4:
        text(d,50,248,"04 / REAL BROWSER DEMO",25,LIME)
        paste_shot(im,shots[0],t,310,.97);d=ImageDraw.Draw(im)
        box(d,(70,830,590,888),"#263649",12)
        text(d,330,859,"ACTUAL TESTED HTML  •  SAMPLE INPUTS",17,WHITE,anchor="mm")
    elif i==5:
        text(d,50,252,"THE BREAKDOWN",28,BLUE)
        fit(d,50,327,"₹999",106,WHITE)
        fit(d,50,458,"− ₹800",85,ORANGE)
        d.rectangle((50,581,50+580*ease(t/.5),587),fill=BLUE)
        value=round(199*ease(t/.75));fit(d,50,628,"₹"+str(value),150,LIME)
        text(d,52,798,"Before other expenses & taxes",24,MUTED)
        x=50;bar=580
        for portion,c in [(500,"#6d83a1"),(100,"#a1b4d4"),(200,ORANGE),(199,LIME)]:
            w=portion/999*bar;d.rectangle((x,858,x+w,883),fill=c);x+=w
    elif i==6:
        text(d,50,244,"05 / TEST A CHANGE",28,LIME)
        paste_shot(im,shots[0 if u<.42 else 1],t,310,.97);d=ImageDraw.Draw(im)
        box(d,(70,830,590,888),"#263649",12)
        text(d,330,858,"FEES ₹200 → ₹300   |   PROFIT ₹199 → ₹99",18,WHITE,anchor="mm")
    else:
        text(d,50,260,"YOUR NEXT ORDER",26,INK)
        fit(d,47,342,"KNOW THE",85,INK);fit(d,47,445,"REAL",134,INK);fit(d,47,586,"MARGIN.",105,INK)
        box(d,(50,766,630,849),"#13242b",20);text(d,340,807,"SAVE THIS CALCULATOR IDEA",25,LIME,anchor="mm")
    # Phrase highlighting based on actual per-beat narration length, not forced word alignment.
    d=ImageDraw.Draw(im);words=brief["beats"][i].split()
    groups=[" ".join(words[k:k+4]) for k in range(0,len(words),4)]
    g=groups[min(len(groups)-1,int(u*len(groups)))]
    box(d,(43,931,632,1013),"#131c24" if light else "#26313e",16)
    fit(d,337,972,g.upper(),29,LIME if light else WHITE,550,anchor="mm")
    text(d,45,1046,"@anshul.rare  /  AI-assisted tutorial",17,fg,False)
    return im
def main():
    up=root/"integrations/instagram-agent-skill/skills"
    def check(path,args,txt):
        p=sp.run([sys.executable,str(up/path),*args],input=txt,text=True,capture_output=True,timeout=20)
        return json.loads(p.stdout)
    hooks=check("ig-reel/hookscore.py",["--json"],"\n".join(brief["hooks"]))
    timing=check("ig-reel/beats.py",["--target","30","--json"],"\n".join(brief["beats"]))
    caption=check("ig-caption/caption.py",["--keywords",brief["keywords"],"--json"],brief["caption"])
    print("hook ranking",[(x["hook"],x["score"]) for x in hooks],"caption",caption["verdict"],"timing",timing["total_seconds"],flush=True)
    if caption["verdict"]=="FIX":raise ValueError("caption failed")
    parts=[];cuts=[];total=0
    for i,line in enumerate(brief["beats"]):
        au=work/f"voice{i}.wav"
        spoken=line.replace("999 rupees","Nine hundred ninety-nine rupees").replace("HTML","H T M L")
        sp.run([sys.executable,"-m","piper","-m",str(model),"-f",str(au)],input=spoken,text=True,check=True)
        n=math.ceil((dur(au)+.18)*FPS);length=n/FPS
        v=work/f"part{i}.mp4";cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(au),"-map","0:v","-map","1:a","-af","apad,highpass=f=70,acompressor=threshold=0.12:ratio=2.5","-t",str(length),"-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-ar","44100","-ac","2",str(v)]
        p=sp.Popen(cmd,stdin=sp.PIPE)
        try:
            for f in range(n):p.stdin.write(frame(i,f/FPS,length).tobytes())
        finally:p.stdin.close()
        if p.wait():raise RuntimeError("render failed")
        parts.append("file '"+v.name+"'");total+=length;cuts.append(total)
    (work/"concat.txt").write_text("\n".join(parts)+"\n")
    joined=work/"joined.mp4";run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(work/"concat.txt"),"-c","copy",str(joined))
    sr=44100;arr=array.array("h")
    for k in range(int(sr*total)):
        t=k/sr;b=t%.5
        v=.06*math.sin(2*math.pi*55*t)*math.exp(-b*8)+.025*math.sin(2*math.pi*110*t)
        for c in cuts:
            if 0<=t-c<.12:v+=.08*math.sin(2*math.pi*660*(t-c))*math.exp(-35*(t-c))
        arr.append(int(max(-1,min(1,v))*32767))
    score=work/"score.wav"
    with wave.open(str(score),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(arr.tobytes())
    run("ffmpeg","-v","error","-y","-i",str(joined),"-i",str(score),"-filter_complex","[0:a]volume=1[v];[1:a]volume=0.03[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.93[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out))
    info=json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out)]))
    assert 18<=float(info["format"]["duration"])<=55 and any(s["codec_type"]=="audio" for s in info["streams"])
    out.with_suffix(".json").write_text(json.dumps({"status":"preview_only","duration":dur(out),"brief":brief,"hook_results":hooks,"timing":timing,"caption_result":caption,"verified_demo":{"sale":999,"cost":500,"shipping":100,"fees":200,"profit":199,"higher_fees":300,"higher_profit":99},"voice":"Piper en_US john medium","score":"original, gain 0.03","video":"720x1280","actual_review_required":True},indent=2,ensure_ascii=False))
    # Contact sheet for quick inspection, plus actual MP4.
    sheet=Image.new("RGB",(4*180,2*320),"#222")
    for i in range(8):
        sheet.paste(frame(i,1.0,3.5).resize((180,320)),((i%4)*180,(i//4)*320))
    sheet.save(out.parent/"contact.jpg",quality=90)
if __name__=="__main__":main()
