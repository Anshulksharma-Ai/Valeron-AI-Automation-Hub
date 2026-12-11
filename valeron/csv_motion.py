import math, os, sys, subprocess, wave, array, json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
frames=out/"frames";frames.mkdir(exist_ok=True)
fps=24;duration=19
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
    page=browser.new_page(viewport={"width":720,"height":1280},device_scale_factor=1.5)
    page.goto((root/"examples/csv-chart-motion.html").as_uri())
    page.evaluate("seek(8.6)")
    page.locator("#csv").fill("month,sales\nJan,120\nFeb,180\nMar,260")
    page.locator("#draw").click()
    assert page.locator("body").get_attribute("data-values")=="120,180,260"
    assert page.locator(".bar").count()==3
    page.locator("#csv").fill("month,sales\nJan,invalid")
    page.locator("#draw").click()
    assert page.locator("body").get_attribute("data-values")=="invalid"
    page.reload()
    for k in range(duration*fps):
        page.evaluate("t=>seek(t)",k/fps)
        page.screenshot(path=str(frames/f"{k:04d}.jpg"),type="jpeg",quality=88)
    page.evaluate("seek(11.8)")
    assert page.locator("body").get_attribute("data-values")=="120,180,260"
    browser.close()
print("Actual chart DOM tested: 120,180,260 and invalid input rejected",flush=True)
sr=44100;cuts=[0,2.6,5,8.5,10.65,13.2,16.2];pcm=array.array("h")
for n in range(sr*duration):
    t=n/sr
    beat=t%.5
    v=.075*math.sin(2*math.pi*(52*t+1.9*math.exp(-beat*12)))*math.exp(-beat*13)
    v+=.022*math.sin(2*math.pi*130.81*t)*(.6+.4*math.sin(2*math.pi*.35*t))
    for c in cuts:
        d=t-c
        if 0<=d<.14:v+=.10*math.sin(2*math.pi*(440*d+360*d*d))*math.exp(-29*d)
    v*=min(1,t/.12,(duration-t)/.28)
    pcm.append(int(max(-1,min(1,v))*32767))
with wave.open(str(out/"score.wav"),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(fps),"-i",str(frames/"%04d.jpg"),"-i",str(out/"score.wav"),"-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-af","loudnorm=I=-20:TP=-2:LRA=7","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",str(out/"reel.mp4")],check=True)
info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out/"reel.mp4")]))
v=next(s for s in info["streams"] if s["codec_type"]=="video")
assert (v["width"],v["height"])==(1080,1920) and 18.8<=float(info["format"]["duration"])<=19.2 and any(s["codec_type"]=="audio" for s in info["streams"])
from PIL import Image
sheet=Image.new("RGB",(900,640))
for j,k in enumerate([25,90,160,280,344,420]):
    im=Image.open(frames/f"{k:04d}.jpg").resize((180,320));sheet.paste(im,((j%5)*180,(j//5)*320))
sheet=sheet.crop((0,0,900,640));sheet.save(out/"contact.jpg",quality=92)
(out/"report.json").write_text(json.dumps({"test":"actual DOM calculation and invalid input passed","resolution":"1080x1920","duration":19,"audio":"original synthesized effects; no narration","source":"original local demo","release":"visual review required"}))
