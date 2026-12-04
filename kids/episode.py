import asyncio, edge_tts, sys, importlib
from engine import *
story=importlib.import_module(sys.argv[1] if len(sys.argv)>1 else "story1")
OUT=sys.argv[2] if len(sys.argv)>2 else "episode.mp4"

VOICES={"narr":("ar-SA-ZariyahNeural","+0Hz","-6%"),"zeeno":("ar-SA-HamedNeural","+28Hz","+4%"),"lulu":("ar-EG-SalmaNeural","+30Hz","+6%"),
        "salma":("ar-QA-AmalNeural","-8Hz","-10%"),"star":("ar-BH-LailaNeural","+40Hz","+0%"),"chorus":("ar-EG-SalmaNeural","+55Hz","-8%")}
BPM=104+(story.MUSIC_SEED%3)*4;BAR=240/BPM
os.makedirs("w",exist_ok=True)
lines=[s for s in story.SCENES]
async def tts():
    for i,s in enumerate(lines):
        if s.get("text") and s.get("speaker") and s.get("speaker")!="chorus" and not os.path.exists(f"w/a{i}.mp3"):
            v=VOICES[s["speaker"]]
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(s["text"],v[0],pitch=v[1],rate=v[2]).save(f"w/a{i}.mp3");break
                except Exception as e: print("tts retry",e);await asyncio.sleep(2)
asyncio.run(tts())
MEL_ST=[0,2,4,2,4,7,4,2,0,-1]
def sing(i,text,seed):
    v=VOICES["chorus"];beat=60/BPM
    async def get():
        com=edge_tts.Communicate(text,v[0],pitch=v[1],rate="-5%",boundary="WordBoundary")
        au=b"";wb=[]
        async for ch in com.stream():
            if ch["type"]=="audio": au+=ch["data"]
            elif ch["type"]=="WordBoundary": wb.append((ch["offset"]/1e7,ch["duration"]/1e7))
        return au,wb
    for attempt in range(3):
        try: au,wb=asyncio.run(get());break
        except Exception as e: print("sing retry",e)
    open(f"w/raw{i}.mp3","wb").write(au)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"w/raw{i}.mp3","-ac","1","-ar","44100",f"w/raw{i}.wav"],check=True)
    with wave.open(f"w/raw{i}.wav") as wf: x=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(float)/32768
    sr=44100;total=8*beat;n=len(wb);out=np.zeros(int(total*sr)+sr)
    for k,(o,d) in enumerate(wb):
        seg=x[int(o*sr):int((o+d+0.06)*sr)]
        if len(seg)<200: continue
        slot=total/n; st=MEL_ST[(k+seed)%len(MEL_ST)]
        r=2**(st/12);stretch=min(1.9,max(1.0,(slot*0.92)/(len(seg)/sr)))
        tmp=f"w/seg{i}_{k}.wav"
        with wave.open(tmp,"w") as wf: wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes((np.clip(seg,-1,1)*32767).astype(np.int16).tobytes())
        tempo=1/(r*stretch)
        filt=f"asetrate={int(sr*r)},aresample={sr}"
        t_=tempo
        while t_<0.5: filt+=",atempo=0.5";t_/=0.5
        while t_>2: filt+=",atempo=2.0";t_/=2
        filt+=f",atempo={t_:.4f}"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp,"-af",filt,f"w/segp{i}_{k}.wav"],check=True)
        with wave.open(f"w/segp{i}_{k}.wav") as wf: y=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(float)/32768
        y=y*np.minimum(1,np.arange(len(y))/300)*np.minimum(1,(len(y)-np.arange(len(y)))/600)
        a=int(k*slot*sr);out[a:a+len(y)]+=y[:max(0,len(out)-a)]
    out=out[:int((total-0.1)*sr)];out=out*np.minimum(1,(len(out)-np.arange(len(out)))/2000);out=out/max(1e-6,np.max(np.abs(out)))*0.95
    with wave.open(f"w/sung{i}.wav","w") as wf: wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes((out*32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"w/sung{i}.wav","-c:a","libmp3lame",f"w/a{i}.mp3"],check=True)
for i,s_ in enumerate(lines):
    if s_.get("speaker")=="chorus" and not os.path.exists(f"w/a{i}.mp3"): sing(i,s_["text"],i)
def adur(f):return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).decode())
for i,s in enumerate(lines):
    s["dur"]=s.get("fixed") or (adur(f"w/a{i}.mp3")+s.get("pad",0.55))
    s["t0"]=sum(l["dur"] for l in lines[:i])
T=sum(s["dur"] for s in lines);print("total",T)
json.dump([[l["t0"],l["dur"]] for l in lines],open("w/timeline.json","w"))
# envelopes
def envelope(i):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"w/a{i}.mp3","-ac","1","-ar","16000",f"w/a{i}.wav"],check=True)
    with wave.open(f"w/a{i}.wav") as wf: x=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(float)
    n=int(len(x)/16000*FPS)+1;env=[]
    for f in range(n):
        seg=x[int(f/FPS*16000):int((f+1)/FPS*16000)]
        env.append(np.sqrt(np.mean(seg**2)) if len(seg) else 0)
    env=np.array(env);m=np.percentile(env,92)+1e-6
    return np.clip(env/m,0,1)
ENV={i:envelope(i) for i,s in enumerate(lines) if s.get("speaker")}
# ---- static overlays
SUBS={i:mk_sub(re.sub(r"[.:!؟?]","",s["text"])) for i,s in enumerate(lines) if s.get("text") and s.get("speaker")}
TITLE=mk_text("أطفال الفردوس",96,w=W)
EPT=mk_text(story.TITLE,70,fill=(255,255,255,255),stroke=(20,60,140,255),sw=7)
SUB_T=mk_text("اشترك في القناة",46,fill=(255,255,255,255),stroke=(150,0,0,255),sw=3,w=420,h=100)
BYE=mk_text("أراكم في الحلقة القادمة",64,fill=(255,255,255,255),stroke=(20,60,140,255),sw=6)
vg=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);vc=cairo.Context(vg)
gr=cairo.RadialGradient(W/2,H/2,H*0.45,W/2,H/2,H*0.95);gr.add_color_stop_rgba(0,0,0,0,0);gr.add_color_stop_rgba(1,0,0,0.05,0.45);vc.set_source(gr);vc.paint()
# ---- render
cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","w/silent.mp4"]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(surf)
phase={};prevpos={}
def sc_val(v,p):
    if isinstance(v,(tuple,list)): return lerp(v[0],v[1],ease(p))
    return v
prev_bg=None
for si,s in enumerate(lines):
    n=int(round(s["dur"]*FPS))
    bgkind=s["bg"]
    for f in range(n):
        t=f/FPS;tt=s["t0"]+t;p=f/max(1,n-1)
        song=s.get("song",False)
        z=sc_val(s.get("zoom",1.0),p)*(1+0.025*math.sin(s["t0"]*0+t*2*math.pi*BPM/60/2) if song else 1);cx=sc_val(s.get("cx",640),p);cy=sc_val(s.get("cy",360),p)+85
        c.identity_matrix();c.set_source_rgb(0,0,0);c.paint()
        c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-cx,-cy)
        background(c,bgkind,tt,cx)
        items=[];act_of={}
        for name,d in s["chars"].items():
            kind=d.get("kind",name if name in CHARS else "fox")
            x=sc_val(d.get("x",640),p);y=sc_val(d.get("y",GROUND),p)
            pr=prevpos.get(name,(x,y));v=abs(x-pr[0])*FPS/(1) if f>0 else 0
            prevpos[name]=(x,y)
            mv_t=1.0 if (v>25) else 0.0
            dist=abs(x-pr[0]) if f>0 else 0
            stride={"fox":24,"rabbit":26,"turtle":15}.get(kind,24)
            ph=phase.get(name,0)+dist/stride; phase[name]=ph
            act=d.get("act","idle")
            if song and act in("idle","wave"): act="dance"
            jump=0
            if act=="jump": jump=abs(math.sin(tt*6+d.get("seed",0)))*d.get("jh",60)
            if act=="hop": jump=abs(math.sin(tt*3))*d.get("jh",40)
            if act=="dance": jump=abs(math.sin(tt*math.pi*BPM/60))*38
            mouthv=0
            if (s.get("speaker")==name or song) and (i:=si) in ENV:
                e=ENV[si];idx=int(t*FPS);mouthv=float(e[idx]) if idx<len(e) else 0
            st=dict(ph=ph,move=mv_t,jump=jump,wave=(act=="wave"),emo=d.get("emo","happy"),look=d.get("look",0),tilt=d.get("tilt",0)+(math.sin(tt*math.pi*BPM/60)*0.12 if act=="dance" else 0),mouth=mouthv,seed=d.get("seed",0))
            act_of[name]=act
            items.append((y,name,kind,x,y,d.get("face",1),sc_val(d.get("s",1.0),p),st,d))
        items.sort(key=lambda a:(a[2]=="star",a[0]))
        for _,name,kind,x,y,face,sc,st,d in items:
            jj=st["jump"];c.save();c.translate(x,y);c.scale(face*sc*(1-jj/1100),sc*(1+jj/650))
            if act_of.get(name)=="dance": c.rotate(math.sin(tt*math.pi*BPM/60)*0.07)
            if kind=="star" and d.get("trail"):
                for k in range(1,10):
                    rgb(c,(1,0.9,0.4),0.4*(1-k/10));circ(c,k*16,-k*24,max(3,34-k*3.4));c.fill()
            CHARS[kind](c,st,tt)
            c.restore()
        if s.get("sparkle"):
            sx,sy=s["sparkle"];sparkles(c,sx,sy,tt)
        if bgkind=="night" and s.get("fireflies",True): fireflies(c,tt)
        c.restore()
        flyers(c,tt,bgkind)
        if song: confetti(c,tt)
        c.set_source_surface(vg,0,0);c.paint()
        # overlays
        if s.get("kind")=="intro":
            bounce=abs(math.sin(min(t,1.2)*5))*0.0
            a=min(1,t/0.5)
            c.save();c.translate(0,-30+(1-ease(min(1,t/0.8)))*-200)
            c.set_source_surface(TITLE,0,70);c.paint();c.restore()
            if t>1.2:
                al=ease((t-1.2)/0.6);c.set_source_surface(EPT,0,200+(1-al)*30);c.paint_with_alpha(al)
        if s.get("kind")=="outro":
            ov=min(1,t/0.8)*0.55;c.set_source_rgba(0.04,0.06,0.25,ov);c.paint()
            c.save();c.translate(0,-10+ -(1-ease(min(1,t/0.8)))*200);c.set_source_surface(TITLE,0,60);c.paint();c.restore()
            if t>0.8: c.set_source_surface(BYE,0,170);c.paint_with_alpha(ease((t-0.8)/0.5))
            bx,by=W/2-215,300+math.sin(t*5)*5*(t>1.2)
            if t>1.2:
                c.save();c.translate(bx,by)
                c.new_sub_path();c.arc(30,50,30,math.pi/2,3*math.pi/2);c.arc(390,50,30,-math.pi/2,math.pi/2);c.close_path();rgb(c,(0.9,0.05,0.05));c.fill()
                c.set_source_surface(SUB_T,0,0);c.paint();c.restore()
        if si in SUBS: 
            sf=SUBS[si];al=ease(t/0.2)
            c.set_source_surface(sf,80,H-sf.get_height()-26);c.paint_with_alpha(al)
        # fade from black on bg change / start / end
        fade=0
        if si==0: fade=max(fade,1-t/0.5)
        elif lines[si-1]["bg"]!=bgkind: fade=max(fade,1-t/0.35)
        if si==len(lines)-1: fade=max(fade,(t-(s["dur"]-1.0))/1.0)
        if fade>0: c.set_source_rgba(0,0,0,min(1,fade));c.paint()
        proc.stdin.write(bytes(surf.get_data()))
proc.stdin.close();proc.wait()
# ---- audio
sr=44100;L=int(T*sr)+sr
voice=np.zeros(L)
for i,s in enumerate(lines):
    if s.get("speaker"):
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"w/a{i}.mp3","-ac","1","-ar",str(sr),f"w/v{i}.wav"],check=True)
        with wave.open(f"w/v{i}.wav") as wf: x=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(float)/32768
        i0=int((s["t0"]+0.15)*sr);voice[i0:i0+len(x)]+=x[:max(0,L-i0)]
def wr(name,a):
    a=np.clip(a,-1,1);
    with wave.open(name,"w") as wf: wf.setnchannels(1);wf.setsampwidth(2);wf.setframerate(sr);wf.writeframes((a*32767).astype(np.int16).tobytes())
wr("w/voice.wav",voice)
import sfx
ev=[]
for i,l in enumerate(lines):
    if i>0 and l["bg"]!=lines[i-1]["bg"]: ev.append((l["t0"],"whoosh",0.5))
    if l.get("kind")=="intro": ev+= [(l["t0"]+0.3,"whoosh",0.6),(l["t0"]+1.2,"pop",0.5),(l["t0"]+1.5,"chime",0.6)]
    if l.get("kind")=="outro": ev+= [(l["t0"]+0.1,"tada",0.7),(l["t0"]+1.3,"pop",0.7)]
    if l.get("sparkle"): ev+=[(l["t0"]+0.2,"chime",0.6)]
    for nm,d in l["chars"].items():
        a=d.get("act","idle")
        if a in("hop","jump") or (l.get("song") and a in("idle","wave")):
            per=(math.pi/3) if a=="hop" else (math.pi/6 if a=="jump" else 60/BPM)
            k=0
            while k*per<l["dur"]-0.2:
                ev.append((l["t0"]+k*per,"boing" if a!="jump" and not l.get("song") else "pop",0.28));k+=1
                if l.get("song"): break
        if a=="wave" and not l.get("song"): ev.append((l["t0"]+0.5,"giggle",0.25))
        if isinstance(d.get("x"),(tuple,list)) and abs(d["x"][1]-d["x"][0])>200 and l.get("speaker"):
            for k in range(int(l["dur"]*3)): ev.append((l["t0"]+k/3,"step",0.18))
    for t0,nm in l.get("sfx",[]): ev.append((l["t0"]+t0,nm,0.6))
fx=sfx.render(ev,T+1);wr("w/fx.wav",fx[:int(T*sr)+sr] if len(fx)>=int(T*sr)+sr else np.pad(fx,(0,int(T*sr)+sr-len(fx))))
songs=[(l["t0"],l["t0"]+l["dur"]) for l in lines if l.get("song")]
from music import compose
intro=[s for s in lines if s.get("kind")=="intro"];outro=[s for s in lines if s.get("kind")=="outro"]
mus=compose(T+1,sr,intro_end=intro[0]["dur"] if intro else 0,outro_start=outro[0]["t0"] if outro else T+9,seed=story.MUSIC_SEED,loud_ranges=songs,phase=(songs[0][0] if songs else None))
wr("w/music.wav",mus)
fc=("[0:a]asplit[vo][sc];[1:a][sc]sidechaincompress=threshold=0.015:ratio=7:attack=15:release=350:makeup=1[md];"
    "[2:a]volume=0.8[fx];[vo][md][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,afade=t=out:st=%f:d=1.2[a]")%(T-1.2)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","w/voice.wav","-i","w/music.wav","-i","w/fx.wav","-filter_complex",fc,"-map","[a]","w/mix.wav"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","w/silent.mp4","-i","w/mix.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT],check=True)
print("done",OUT,T)
