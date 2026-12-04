import sys,math,cairo
import engine as E
from engine import *
from PIL import Image
st=lambda **k: dict(dict(ph=0,move=0,jump=0,wave=False,emo="happy",look=0,tilt=0,mouth=0.0,seed=0),**k)
def surf_png(s,path): s.write_to_png(path)
# banner
BW,BH=2048,1152;k=BW/1280
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,BW,BH);c=cairo.Context(s);c.scale(k,k)
c.save();c.translate(0,-70);background(c,"day",1.0,640)
for x,kind,sc,f,a in((170,"fox",0.9,1,"wave"),(290,"rabbit",0.85,1,"idle"),(1010,"turtle",0.85,-1,"idle"),(1120,"star",0.9,-1,"idle")):
    c.save();c.translate(x,GROUND-5);c.scale(f*sc,sc);CHARS[kind](c,st(wave=(a=="wave")),1.0);c.restore()
c.restore()
t1=mk_text("أطفال الفردوس",84,fill=(255,225,80,255),stroke=(120,50,0,255),sw=9,w=900,h=150)
t2=mk_text("قصص وكرتون للأطفال",44,fill=(255,255,255,255),stroke=(20,60,140,255),sw=4,w=900,h=80)
c.set_source_surface(t1,190,265);c.paint();c.set_source_surface(t2,190,375);c.paint()
s.write_to_png("/tmp/banner.png")
# avatar
AW=800;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,AW,AW);c=cairo.Context(s)
g=cairo.LinearGradient(0,0,0,AW);g.add_color_stop_rgb(0,0.45,0.78,1);g.add_color_stop_rgb(1,0.75,0.93,1);c.set_source(g);c.paint()
rgb(c,(0.35,0.75,0.35));c.arc(400,1000,520,0,6.3);c.fill()
c.save();c.translate(400,690);c.scale(2.35,2.35);CHARS["fox"](c,st(),1.0);c.restore()
s.write_to_png("/tmp/avatar.png")
