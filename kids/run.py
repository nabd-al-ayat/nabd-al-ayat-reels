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
im.save("../out/thumb.jpg",quality=88)
print("ok")
