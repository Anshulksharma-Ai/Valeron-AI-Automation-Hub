import json, pathlib, sys, subprocess, math
from playwright.sync_api import sync_playwright
from PIL import Image
out=pathlib.Path(sys.argv[1]);data=json.loads((out/"voice.json").read_text());beats=data["beats"];words=data["words"];duration=data["duration"];fps=24
frames=out/"frames";frames.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=["--no-sandbox"])
 page=b.new_page(viewport={"width":720,"height":1280},device_scale_factor=1.5)
 page.goto((pathlib.Path(__file__).resolve().parents[1]/"examples/logo-motion.html").as_uri())
 for k in range(math.ceil(duration*fps)):
  page.evaluate("([t,b,w,d])=>seek(t,b,w,d)",[k/fps,beats,words,duration])
  page.screenshot(path=str(frames/f"{k:05d}.jpg"),quality=86,type="jpeg")
 assert page.locator("body").get_attribute("data-replays")=="1"
 b.close()
subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-i",str(frames/"%05d.jpg"),"-i",str(out/"voice.wav"),"-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-af","loudnorm=I=-16:TP=-1.5:LRA=7","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(out/"reel.mp4")],check=True)
sheet=Image.new("RGB",(900,320))
for i,b in enumerate(beats):
 im=Image.open(frames/f"{int((b['start']+(b['end']-b['start'])*.65)*fps):05d}.jpg").resize((180,320));sheet.paste(im,(180*i,0))
sheet.save(out/"contact.jpg")
print("Replay interaction verified; render complete",flush=True)
