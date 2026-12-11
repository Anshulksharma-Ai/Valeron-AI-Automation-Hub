"""Original motion-graphics educational reel; no reference footage or copied audio."""
import argparse, math, subprocess, sys, wave, array, random, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=720,1280,24
BG="#0a101b"; PANEL="#152236"; MINT="#57e5c0"; WHITE="#f4f7fb"; MUTED="#97a6bd"; GOLD="#f8c46b"
SCENES=[
("HOOK","What if your next useful app costs zero to host?","APNA APP. ZERO HOSTING.", "NO SERVER REQUIRED"),
("PROMPT","Ask your AI coding assistant for a single HTML expense tracker. Include local storage and a clear button.","AI KO YE PROMPT DO", "ONE FILE / HTML"),
("CODE","Save the generated code as index dot HTML. Open it in your browser. No backend needed.","SAVE AS INDEX.HTML", "OPEN IN BROWSER"),
("DEMO","Add coffee for eighty rupees and travel for two hundred. Watch the total update to two hundred eighty.","DEMO: ADD TWO EXPENSES", "TOTAL UPDATES LIVE"),
("TEST","Reload the page to check the data stays. Test the clear button before using it.","RELOAD. TEST. VERIFY.", "LOCAL STORAGE"),
("CTA","The starter file is ready in the Valeron repository. Save this tutorial and build your own version.","BUILD YOUR FIRST APP", "SAVE THIS TUTORIAL"),
]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans"
def font(n,b=True):return ImageFont.truetype(FONT+("-Bold" if b else "")+".ttf",n)
def ease(x):x=max(0,min(1,x));return 1-(1-x)**3
def text(d,xy,s,size=30,color=WHITE,b=True,anchor=None):d.text(xy,s,font=font(size,b),fill=color,anchor=anchor)
def card(d,xy,fill=PANEL,outline="#26364c",r=20):d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=2)
def frame(idx,t,dur):
    im=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(im);u=t/dur
    # editorial frame, progress and subtly animated grid
    for x in range(30,W,48):d.line((x,180,x,1030),fill="#101b29")
    for y in range(180,1030,48):d.line((30,y,W-30,y),fill="#101b29")
    d.rectangle((36,72,684,76),fill="#26364c");d.rectangle((36,72,36+648*(idx+u)/len(SCENES),76),fill=MINT)
    text(d,(40,95),"VALERON / LAB",18,MUTED);text(d,(680,95),f"{idx+1:02d} / 06",18,MUTED,anchor="ra")
    _,line,hook,sub=SCENES[idx]
    yy=168+int(24*(1-ease(t/.35)))
    text(d,(40,yy),hook,35,MINT);text(d,(40,yy+58),sub,21,MUTED)
    if idx==0:
        y=340+int(50*(1-ease(t/.6)))
        card(d,(65,y,655,y+490));text(d,(360,y+70),"BUILD YOUR OWN",32,WHITE,anchor="mm");text(d,(360,y+190),"APP",115,MINT,anchor="mm")
        card(d,(135,y+275,585,y+354),"#223950");text(d,(360,y+315),"₹ 0  HOSTING",36,GOLD,anchor="mm")
        text(d,(360,y+420),"HTML + CSS + JavaScript",23,MUTED,anchor="mm")
    elif idx==1:
        card(d,(42,330,678,842));text(d,(74,362),"AI CODING ASSISTANT",22,MINT);d.line((74,413,646,413),fill="#364961",width=2)
        prompt=["Create a single HTML file.","Build an expense tracker.","Add name and amount inputs.","Update total instantly.","Save with localStorage.","Include a clear button."]
        count=int(ease(t/(dur*.72))*sum(len(x)+1 for x in prompt));s="\n".join(prompt)[:count]
        for j,l in enumerate(s.split("\n")):text(d,(74,455+j*54),l,26,WHITE,False)
        if int(t*3)%2==0:text(d,(620,790),"▌",30,MINT)
        card(d,(485,868,678,936),"#135c51",r=14);text(d,(580,902),"GENERATE →",21,MINT,anchor="mm")
    elif idx==2:
        card(d,(42,330,678,850));text(d,(72,357),"index.html",26,MINT);text(d,(645,360),"HTML",20,MUTED,anchor="ra")
        code=["<form id='form'>","  <input id='name'>","  <input id='amount'>","  <button>Add expense</button>","</form>","<script>","  // update total + localStorage","</script>"]
        for j,l in enumerate(code[:int(ease(t/(dur*.6))*len(code))]):text(d,(72,420+j*48),l,22,GOLD if j in (0,4,5,7) else WHITE,False)
        card(d,(130,875,590,945),"#135c51");text(d,(360,910),"OPEN IN BROWSER  →",25,MINT,anchor="mm")
    elif idx in (3,4):
        card(d,(50,315,670,950));text(d,(80,345),"Expense tracker",34,WHITE);text(d,(80,407),"TOTAL SPENT",19,MUTED)
        amount=0 if idx==3 and u<.22 else 80 if idx==3 and u<.55 else 280
        if idx==4 and u>.76:amount=0
        text(d,(80,450),"₹"+str(amount),75,MINT)
        card(d,(82,570,638,631),"#0c1423");text(d,(102,590),"Coffee / Travel",23,MUTED,False)
        card(d,(82,645,638,706),"#0c1423");text(d,(102,665),"Amount (₹)",23,MUTED,False)
        card(d,(82,720,638,780),"#136a59");text(d,(360,750),"ADD EXPENSE",24,WHITE,anchor="mm")
        if amount>=80:text(d,(100,815),"Coffee",25,WHITE);text(d,(615,815),"₹80",25,WHITE,anchor="ra")
        if amount>=280:text(d,(100,865),"Travel",25,WHITE);text(d,(615,865),"₹200",25,WHITE,anchor="ra")
        if idx==4:card(d,(140,970,580,1030),"#20384b");text(d,(360,1000),"RELOAD ✓" if u<.76 else "CLEAR ✓",26,MINT,anchor="mm")
    else:
        card(d,(58,320,662,895));text(d,(360,390),"YOUR STARTER KIT",32,MINT,anchor="mm")
        for j,(a,b) in enumerate([("01","HTML file"),("02","AI prompt"),("03","Test checklist")]):
            if u>.12*j:
                card(d,(90,465+j*108,630,550+j*108),"#21364b",r=14);text(d,(116,490+j*108),a,26,MINT);text(d,(192,490+j*108),b,28,WHITE)
        text(d,(360,858),"GITHUB / VALERON HUB",21,MUTED,anchor="mm")
    # phrase captions; not falsely described as word-perfect alignment.
    words=line.split();groups=[" ".join(words[j:j+5]) for j in range(0,len(words),5)]
    group=groups[min(len(groups)-1,int(u*len(groups)))]
    card(d,(42,1053,678,1160),"#101e30",r=16);text(d,(360,1104),group,25,WHITE,anchor="mm")
    text(d,(40,1190),"@anshul.rare",19,MUTED);text(d,(680,1190),"DEMO / ILLUSTRATIVE UI",15,MUTED,anchor="ra")
    return im
def run(*a):subprocess.run(a,check=True)
def dur(p):return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(p)]))
def render(work,out,model):
    work=Path(work).resolve();work.mkdir(parents=True,exist_ok=True);out=Path(out).resolve();out.parent.mkdir(parents=True,exist_ok=True)
    cuts=[];parts=[];elapsed=0
    for i,(_,line,_,_) in enumerate(SCENES):
        audio=work/f"voice{i}.wav";subprocess.run([sys.executable,"-m","piper","-m",str(model),"-f",str(audio)],input=line,text=True,check=True)
        n=math.ceil((dur(audio)+.35)*FPS);duration=n/FPS
        video=work/f"part{i}.mp4"
        cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(audio),"-map","0:v","-map","1:a","-af","apad,highpass=f=70,acompressor=threshold=0.12:ratio=2.5","-t",str(duration),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-ar","44100","-ac","2",str(video)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for f in range(n):p.stdin.write(frame(i,f/FPS,duration).tobytes())
        finally:p.stdin.close()
        if p.wait():raise RuntimeError("Render failed")
        parts.append("file '"+video.name+"'");elapsed+=duration;cuts.append(elapsed)
    (work/"concat.txt").write_text("\n".join(parts)+"\n")
    joined=work/"joined.mp4";run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(work/"concat.txt"),"-c","copy",str(joined))
    # Original electronic tick/pulse and cut accents; no sampled music.
    sr=44100;arr=array.array("h")
    for k in range(int(sr*elapsed)):
        t=k/sr;b=t%.5;v=.055*math.sin(2*math.pi*55*t)*math.exp(-b*6)+.025*math.sin(2*math.pi*110*t)
        for c in cuts:
            if 0<=t-c<.15:v+=.07*math.sin(2*math.pi*440*(t-c))*math.exp(-30*(t-c))
        arr.append(int(max(-1,min(1,v))*32767))
    score=work/"score.wav"
    with wave.open(str(score),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(arr.tobytes())
    run("ffmpeg","-v","error","-y","-i",str(joined),"-i",str(score),"-filter_complex","[0:a]volume=1.2[v];[1:a]volume=0.4[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out))
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out)]))
    assert 20<=float(info["format"]["duration"])<=60 and any(s["codec_type"]=="audio" for s in info["streams"])
    out.with_suffix(".json").write_text(json.dumps({"status":"preview_only","duration":dur(out),"voice":"Piper English john medium","original_score":True,"demo":"examples/expense-tracker.html","visuals":"original animated illustrative UI","caption":"Build a simple expense tracker with AI and one HTML file. No backend or paid hosting needed for a local demo. Test your code before using it. Save this tutorial. Starter file: Valeron AI Automation Hub.","hashtags":["#AITools","#HTML","#NoCode","#ExpenseTracker","#ValeronGroup"],"script":[s[1] for s in SCENES]},indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("work");p.add_argument("output");p.add_argument("model");a=p.parse_args();render(a.work,a.output,a.model)
