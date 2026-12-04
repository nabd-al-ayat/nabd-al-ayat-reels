import sys, os, json, importlib, subprocess, datetime, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont
here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,here);os.chdir(here)
from engine import FP
name=os.environ.get("STORY") or json.load(open("../out/meta.json"))["story"]
m=importlib.import_module("stories."+name)
tl=json.load(open("w/timeline.json"))
st=json.load(open("state.json")) if os.path.exists("state.json") else {"next":0}
slot=datetime.datetime.fromisoformat(st["slot"]) if st.get("slot") else None
now=datetime.datetime.now(datetime.timezone.utc)
if slot is None or slot<now+datetime.timedelta(hours=2):
    slot=(now+datetime.timedelta(days=1)).replace(hour=7,minute=0,second=0,microsecond=0)
def nxt(s):
    return s.replace(hour=15) if s.hour<15 else (s+datetime.timedelta(days=1)).replace(hour=7)
def txt(t,size,fill,stroke,sw,w=1080,h=220):
    im=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    f=ImageFont.truetype(FP,size,layout_engine=ImageFont.Layout.RAQM)
    d.text((w/2,h/2),t,font=f,fill=fill,anchor="mm",direction="rtl",language="ar",stroke_width=sw,stroke_fill=stroke);return im
def tok():
    d=urllib.parse.urlencode({"client_id":os.environ["YT_CLIENT_ID"],"client_secret":os.environ["YT_CLIENT_SECRET"],"refresh_token":os.environ["YT_REFRESH_TOKEN"],"grant_type":"refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token",d))["access_token"]
upload=os.environ.get("UPLOAD","true")!="false"
t=tok() if upload else None
for k,(a,b,hook) in enumerate(m.SHORTS):
    t0=tl[a][0];t1=tl[b][0]+tl[b][1]-0.3
    t1=min(t1,t0+58)
    ov=Image.new("RGBA",(1080,1920),(0,0,0,0))
    ov.alpha_composite(txt(hook.replace("!","").replace("؟","?").replace("?","؟"),84,(255,225,80,255),(120,50,0,255),7,h=260),(0,150))
    ov.alpha_composite(txt("أطفال الفردوس",70,(255,255,255,255),(20,60,140,255),6,h=200),(0,1450))
    ov.alpha_composite(txt("القصة كاملة على القناة",54,(255,255,255,255),(150,0,0,255),4,h=160),(0,1600))
    ov.save(f"w/ov{k}.png")
    out=f"../out/short{k}.mp4"
    fc=("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:6,eq=brightness=-0.08[bg];"
        "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[x];[x][1:v]overlay=0:0[v]")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{t0:.2f}","-to",f"{t1:.2f}","-i","../out/episode.mp4","-i",f"w/ov{k}.png",
        "-filter_complex",fc,"-map","[v]","-map","0:a","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",out],check=True)
    print("short",k,round(t1-t0,1),"s")
    if not upload: continue
    body={"snippet":{"title":(hook+" #Shorts | أطفال الفردوس")[:100],"description":hook+"\n\nالقصة كاملة على قناة أطفال الفردوس: "+m.META["title"]+"\n\n#Shorts #أطفال #قصص_أطفال #كرتون",
          "tags":m.META["tags"]+["Shorts"],"categoryId":"1","defaultLanguage":"ar","defaultAudioLanguage":"ar"},
          "status":{"privacyStatus":"private","publishAt":slot.strftime("%Y-%m-%dT%H:%M:%S.000Z"),"selfDeclaredMadeForKids":True}}
    req=urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",json.dumps(body).encode(),
        {"Authorization":"Bearer "+t,"Content-Type":"application/json; charset=UTF-8","X-Upload-Content-Type":"video/mp4"})
    try: up=urllib.request.urlopen(req).headers["Location"]
    except urllib.error.HTTPError as e:
        import re; print("UPLOAD ERROR",e.code,re.findall(r'"reason": "(\w+)"',e.read().decode())); raise
    r=urllib.request.Request(up,open(out,"rb").read(),{"Content-Type":"video/mp4"},method="PUT")
    vid=json.load(urllib.request.urlopen(r))["id"]
    print("short uploaded",vid,"publishAt",slot.isoformat())
    slot=nxt(slot)
st["slot"]=slot.isoformat();json.dump(st,open("state.json","w"))
