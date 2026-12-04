#!/usr/bin/env python3
"""Daily Quran Short. Ayah text comes straight from the AlQuran Cloud API and is never edited."""
import json, os, random, subprocess, sys, urllib.request, urllib.parse

TRANS = os.environ.get("TRANSLATION", "en.sahih")
AYAHS_PER_REEL = int(os.environ.get("AYAHS_PER_REEL", "3"))
STATE = "state.json"
OUT = "out"
os.makedirs(OUT, exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nabd-al-ayat/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def api(path):
    return json.loads(get("https://api.alquran.cloud/v1/" + path))["data"]

def run(cmd):
    subprocess.run(cmd, check=True)

def dur(path):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "default=nw=1:nk=1", path])
    return float(o)

# ---- 1. counter: surahs 78..114 (Juz Amma) then loop; state is committed back to the repo
state = json.load(open(STATE)) if os.path.exists(STATE) else {"surah": 78, "ayah": 1, "day": 0}
surah_info = api(f"surah/{state['surah']}")
total = surah_info["numberOfAyahs"]
start = state["ayah"]
end = min(start + AYAHS_PER_REEL - 1, total)
nums = list(range(start, end + 1))

# ---- 2. text (exact API output) + audio: Islam Sobhi surah file from mp3quran.net, cut per ayah by aligning a transcript to the API text
import re, difflib
ar = api(f"surah/{state['surah']}/quran-uthmani")["ayahs"]
tr = api(f"surah/{state['surah']}/{TRANS}")["ayahs"]
RECITER_NAME = "Islam Sobhi"
SURAH_URL = f"https://cdn.mp3quran.net/audio/islam-sobhi/r1/{state['surah']:03d}.mp3"
full = f"{OUT}/surah.mp3"
open(full, "wb").write(get(SURAH_URL))
full_d = dur(full)

_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه"})
def norm(t):
    t = t.translate(_MAP)
    return "".join(c for c in t if "\u0621" <= c <= "\u064a" and c != "\u0621")

from faster_whisper import WhisperModel
wm = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
wsegs, _ = wm.transcribe(full, language="ar", word_timestamps=True, condition_on_previous_text=False, beam_size=5)
wchars, wtimes = [], []
for sg in wsegs:
    for w in sg.words or []:
        cs = norm(w.word)
        for i, c in enumerate(cs):
            wchars.append(c)
            wtimes.append(w.start + (w.end - w.start) * i / max(len(cs), 1))
W = "".join(wchars)
C, cstart = "", []
for a_ in ar:
    cstart.append(len(C))
    C += norm(a_["text"])
sm = difflib.SequenceMatcher(None, W, C, autojunk=False)
c2w = {}
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        c2w[blk.b + k] = blk.a + k
print("alignment ratio", round(sm.ratio(), 3))
def t_of(ai):
    for off in range(0, 12):
        if cstart[ai] + off in c2w:
            return max(wtimes[c2w[cstart[ai] + off]], 0.0)
    raise SystemExit(f"cannot align ayah {ai + 1}")
PRE = 0.12
def bound(ai):
    if ai >= len(ar):
        return full_d
    return max(t_of(ai) - PRE, 0.0)
segs = []
for n in nums:
    ai = n - 1
    t0 = 0.0 if ai == 0 else bound(ai)
    t1 = bound(ai + 1)
    if t1 - t0 < 0.8:
        raise SystemExit(f"bad cut for ayah {n}: {t0}-{t1}")
    p = f"{OUT}/a{n}.mp3"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", full, "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-c:a", "libmp3lame", "-q:a", "2", p])
    segs.append({"n": n, "ar": ar[ai]["text"], "en": tr[ai]["text"], "mp3": p, "d": dur(p)})
    print("ayah", n, round(t0, 2), round(t1, 2))

with open(f"{OUT}/list.txt", "w") as f:
    for s in segs:
        f.write(f"file '{os.path.abspath(s['mp3'])}'\n")
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt",
     "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", f"{OUT}/audio.m4a"])
total_d = sum(s["d"] for s in segs) + 1.2

# ---- 3. background: Pixabay nature video if PIXABAY_KEY set, else generated cinematic gradient
bg = f"{OUT}/bg.mp4"
key = os.environ.get("PIXABAY_KEY")
got = False
if key:
    try:
        q = random.choice(["clouds sky", "ocean waves", "forest light", "mountains mist", "desert dunes", "stars night sky"])
        j = json.loads(get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
            {"key": key, "q": q, "video_type": "film", "per_page": 30, "safesearch": "true"})))
        hits = [h for h in j["hits"] if h["duration"] >= 8]
        v = random.choice(hits)["videos"]
        url = (v.get("large") or v["medium"])["url"]
        open(f"{OUT}/raw.mp4", "wb").write(get(url))
        run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", f"{OUT}/raw.mp4",
             "-t", f"{total_d:.2f}", "-vf",
             "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.12:saturation=0.9",
             "-an", "-r", "30", "-pix_fmt", "yuv420p", bg])
        got = True
    except Exception as e:
        print("pixabay failed, using generated background:", e)
if not got:
    c0, c1 = random.choice([("0x123a6b", "0x2f8f9d"), ("0x3a1f6b", "0xb35a9c"), ("0x0f4a4a", "0x4caf8a"), ("0x5a2e12", "0xe0a050")])
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
         f"gradients=s=1080x1920:c0={c0}:c1={c1}:x0=0:y0=0:x1=1080:y1=1920:d={total_d:.2f}:speed=0.02:r=30",
         "-pix_fmt", "yuv420p", bg])

# ---- 4. ASS subtitles: big Uthmani Arabic + small English line + surah badge
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Ar,Noto Naskh Arabic,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,5,70,70,0,1
Style: En,Noto Sans,40,&H00E6E6E6,&H00E6E6E6,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,3,1,5,90,90,0,1
Style: Badge,Noto Sans,46,&H0066D9FF,&H0066D9FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,8,40,40,150,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
t = 0.4
ass += f"Dialogue: 0,{ts(0)},{ts(total_d)},Badge,,0,0,0,,{surah_info['englishName']}  {start}-{end}\n"
for s in segs:
    a, b = t, t + s["d"]
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},Ar,,0,0,0,,{{\\fad(250,250)\\pos(540,820)}}{s['ar']}\n"
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},En,,0,0,0,,{{\\fad(250,250)\\pos(540,1180)}}{s['en']}\n"
    t = b
open(f"{OUT}/subs.ass", "w", encoding="utf-8").write(ass)

# ---- 5. render: dark vignette overlay, slow zoom, fades
vf = (f"zoompan=z='min(zoom+0.0004,1.12)':d=1:s=1080x1920:fps=30,"
      f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.18:t=fill,vignette=PI/5,"
      f"fade=t=in:st=0:d=0.8,fade=t=out:st={total_d-0.8:.2f}:d=0.8,"
      f"subtitles={OUT}/subs.ass")
run(["ffmpeg", "-y", "-loglevel", "error", "-i", bg, "-i", f"{OUT}/audio.m4a", "-vf", vf,
     "-af", "adelay=400|400,apad", "-t", f"{total_d:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{OUT}/reel.mp4"])

# ---- 6. thumbnail: frame at 1.5s + title card
run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", f"{OUT}/reel.mp4", "-frames:v", "1", f"{OUT}/thumb.jpg"])

# ---- 7. metadata via Gemini (title/description/tags only; ayah text is never sent for rewriting)
name_en = surah_info["englishName"]
meta = {
    "title": f"Surah {name_en} ({start}-{end}) | Islam Sobhi | سورة {surah_info['name']} #Shorts",
    "description": (f"Surah {name_en}, verses {start} to {end}. Recitation: Islam Sobhi. "
                    f"Quran text: alquran.cloud. Audio: mp3quran.net. Translation: Sahih International.\n\n"
                    f"Subscribe for a daily verse. #Quran #Shorts #القرآن_الكريم"),
    "tags": ["Quran", "Quran recitation", "القرآن الكريم", "تلاوة", "Shorts", name_en],
}
gk = os.environ.get("GEMINI_KEY")
if gk:
    try:
        prompt = (f"Write a short YouTube Shorts title (max 70 chars, Arabic and English), a 3 line description and 8 tags "
                  f"for a Quran recitation Short of Surah {name_en} verses {start}-{end} by Islam Sobhi. "
                  f"Do not quote or rewrite any verse. Reply as JSON with keys title, description, tags.")
        body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                           "generationConfig": {"responseMimeType": "application/json"}}).encode()
        import time
        g = None
        for model in ("gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"):
            for attempt in range(2):
                try:
                    req = urllib.request.Request(
                        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key=" + gk,
                        body, {"Content-Type": "application/json"})
                    g = json.loads(json.load(urllib.request.urlopen(req, timeout=60))["candidates"][0]["content"]["parts"][0]["text"])
                    break
                except Exception as e2:
                    print("gemini", model, "failed:", e2)
                    time.sleep(3)
            if g:
                break
        if not g:
            raise RuntimeError("no gemini model answered")
        if "#Shorts" not in g["title"]:
            g["title"] = g["title"][:90] + " #Shorts"
        meta.update({k: g[k] for k in ("title", "description", "tags") if k in g})
        meta["description"] += "\n\nQuran text: alquran.cloud. Recitation: Islam Sobhi (audio via mp3quran.net)."
    except Exception as e:
        print("gemini failed, default metadata:", e)
json.dump(meta, open(f"{OUT}/meta.json", "w"), ensure_ascii=False, indent=1)

# ---- 8. advance counter
nxt = end + 1
if nxt > total:
    state["surah"] = state["surah"] + 1 if state["surah"] < 114 else 78
    state["ayah"] = 1
else:
    state["ayah"] = nxt
state["day"] += 1
json.dump(state, open(STATE, "w"))
print("rendered", OUT + "/reel.mp4", "->", meta["title"])
