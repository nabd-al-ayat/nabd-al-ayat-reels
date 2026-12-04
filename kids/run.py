import sys, os, json, importlib, subprocess
from PIL import Image, ImageDraw, ImageFont
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,here);os.chdir(here)
ORDER=[f[:-3] for f in sorted(os.listdir("stories")) if f.startswith("s") and f.endswith(".py")]
st=json.load(open("state.json")) if os.path.exists("state.json") else {"next":0}
name=os.environ.get("STORY") or ORDER[st["next"]%len(ORDER)]
print("story",name)
os.makedirs("../out",exist_ok=True)
subprocess.run([sys.executable,"episode.py","stories."+name,"../out/episode.mp4"],check=True)
m=importlib.import_module("stories."+name)
json.dump(dict(m.META,story=name),open("../out/meta.json","w"),ensure_ascii=False)
subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(m.THUMB_T),"-i","../out/episode.mp4","-frames:v","1","../out/frame.png"],check=True)
im=Image.open("../out/frame.png").convert("RGB")
from engine import FP
f=ImageFont.truetype(FP,86,layout_engine=ImageFont.Layout.RAQM)
d=ImageDraw.Draw(im)
d.rounded_rectangle((60,40,1220,170),radius=30,fill=(10,20,70))
d.text((640,105),m.TITLE,font=f,fill=(255,225,80),anchor="mm",direction="rtl",language="ar",stroke_width=5,stroke_fill=(120,50,0))
im.save("../out/thumb.jpg",quality=88)
print("ok")
