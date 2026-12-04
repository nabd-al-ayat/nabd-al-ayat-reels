import cairo, math, random, subprocess, os, glob, re, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1280,720,24
GROUND=600
def ell(c,x,y,rx,ry,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(rx,ry);c.new_sub_path();c.arc(0,0,1,0,6.2832);c.restore()
def circ(c,x,y,r): c.new_sub_path();c.arc(x,y,r,0,6.2832)
def rgb(c,col,a=1): c.set_source_rgba(col[0],col[1],col[2],a)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def limb(c,x1,y1,x2,y2,w,col):
    rgb(c,col);c.set_line_width(w);c.set_line_cap(1);c.move_to(x1,y1);c.line_to(x2,y2);c.stroke()
# ---------- faces
def eyes(c,x,y,sp,t,emo="happy",look=0,size=1.0,seed=0):
    blink=0.08 if ((t+seed)%3.4)<0.13 else 1
    for d in(-1,1):
        ex=x+d*sp
        rgb(c,(1,1,1));ell(c,ex,y,13*size,15*size*blink);c.fill()
        rgb(c,(0.12,0.1,0.14));ell(c,ex+look*4,y+1,7.5*size,9*size*blink);c.fill()
        rgb(c,(1,1,1));circ(c,ex+look*4+2.5,y-3,2.6*size);c.fill()
        if emo!="happy":
            rgb(c,(0.2,0.12,0.08));c.set_line_width(4);c.set_line_cap(1)
            if emo=="sad":
                c.move_to(ex-d*12,y-24);c.line_to(ex+d*12,y-17)
            elif emo=="surprised":
                c.move_to(ex-12,y-27);c.line_to(ex+12,y-27)
            elif emo=="determined":
                c.move_to(ex-d*12,y-17);c.line_to(ex+d*12,y-25)
            c.stroke()
def mouth(c,x,y,open_,emo="happy",w=15):
    open_=min(1,open_*1.3)**0.75
    if open_>0.06:
        w=w*(1.05-0.4*open_)
        rgb(c,(0.45,0.07,0.1));ell(c,x,y,w*0.75,3+open_*13);c.fill()
        rgb(c,(0.95,0.45,0.5));ell(c,x,y+4+open_*6,w*0.4,2+open_*4);c.fill()
    else:
        rgb(c,(0.25,0.1,0.1));c.set_line_width(4);c.set_line_cap(1)
        if emo=="sad": c.new_sub_path();c.arc(x,y+14,w*0.7,math.pi+0.5,2*math.pi-0.5)
        else: c.new_sub_path();c.arc(x,y-w*0.55,w,0.35,math.pi-0.35)
        c.stroke()
def shadow(c,x,y,w):
    rgb(c,(0,0,0),0.22);ell(c,x,y,w,w*0.18);c.fill()
# ---------- characters: origin at feet, up is negative
def fox(c,st,t):
    ph=st["ph"];sw=math.sin(ph)*st["move"]
    bob=-abs(math.sin(ph))*6*st["move"]+math.sin(t*3)*2*(1-st["move"])-st["jump"]
    O=(1,0.55,0.12);D=(0.32,0.17,0.08);L=(1,0.95,0.84)
    shadow(c,0,0,70*(1-st["jump"]/300))
    c.save();c.translate(0,bob)
    # tail
    c.save();c.translate(-45,-60);c.rotate(-0.6+math.sin(t*5+st["seed"])*0.25+sw*0.15)
    rgb(c,O);ell(c,-45,-10,62,26);c.fill();rgb(c,(1,1,1));ell(c,-95,-10,24,20);c.fill();c.restore()
    # back legs
    for k in(1,-1):
        pk=ph+(0 if k==1 else math.pi);a=math.sin(pk)*st["move"];lift=max(0,math.cos(pk))*14*st["move"]
        limb(c,-18*k+10,-38,-18*k+10+a*26,-4-lift,18,D)
    # body
    rgb(c,O);ell(c,0,-70,50,58);c.fill();rgb(c,L);ell(c,6,-60,32,42);c.fill()
    # front arms
    a1=math.sin(t*9)*0.5 if st["wave"] else sw*0.7
    limb(c,22,-85,22+math.sin(a1)*24+(18 if st["wave"] else 0),-85+(30 if not st["wave"] else -30)*math.cos(a1*0.4),16,O)
    limb(c,-6,-80,-6-sw*18,-45,16,O)
    # head
    c.save();c.translate(10,-148);c.rotate(math.sin(t*2)*0.04+st["tilt"])
    rgb(c,O)
    for s in(-1,1):
        c.move_to(s*34,-42);c.line_to(s*66+math.sin(t*6+s)*3,-118);c.line_to(s*80,-30);c.close_path();c.fill()
    rgb(c,D)
    for s in(-1,1):
        c.move_to(s*46,-52);c.line_to(s*64,-98);c.line_to(s*70,-46);c.close_path();c.fill()
    rgb(c,O);ell(c,0,0,72,60);c.fill()
    rgb(c,L);ell(c,-34,14,36,28);c.fill();ell(c,34,14,36,28);c.fill()
    rgb(c,(1,0.6,0.62),0.55);ell(c,-52,6,12,8);c.fill();ell(c,52,6,12,8);c.fill()
    eyes(c,0,-14,28,t,st["emo"],st["look"],1.0,st["seed"])
    rgb(c,(0.12,0.07,0.07));ell(c,0,8,10,7);c.fill()
    mouth(c,0,26,st["mouth"],st["emo"],14)
    c.restore();c.restore()
def rabbit(c,st,t):
    ph=st["ph"];sw=math.sin(ph)*st["move"]
    hop=abs(math.sin(ph*0.8))*34*st["move"]+st["jump"]
    sq=1+0.08*math.sin(t*3)
    W_=(0.97,0.97,1);P=(1,0.72,0.82)
    shadow(c,0,0,60*(1-hop/250))
    c.save();c.translate(0,-hop)
    for k in(1,-1):
        pk=ph+(0 if k==1 else math.pi);a=math.sin(pk)*st["move"]
        limb(c,-14*k,-34,-14*k+a*14*(1 if st["move"]<.5 else 0.3),-3-(hop*0.7),20,(0.88,0.88,0.95))
    rgb(c,(1,1,1));circ(c,-48,-52,16);c.fill()
    rgb(c,W_);ell(c,0,-66,44,56*sq);c.fill();rgb(c,(1,0.93,0.95));ell(c,5,-58,28,38);c.fill()
    a1=math.sin(t*9)*0.5 if st["wave"] else sw*0.6
    limb(c,22,-80,28+math.sin(a1)*16+(14 if st["wave"] else 0),-80+(26 if not st["wave"] else -30),14,W_)
    c.save();c.translate(6,-142);c.rotate(math.sin(t*2.3)*0.04+st["tilt"])
    for s in(-1,1):
        c.save();c.translate(s*20,-48);c.rotate(s*0.22+math.sin(t*3+s)*0.07-hop*0.004*s);
        rgb(c,W_);ell(c,0,-34,17,50);c.fill();rgb(c,P);ell(c,0,-32,8,38);c.fill();c.restore()
    rgb(c,W_);ell(c,0,0,56,50);c.fill()
    rgb(c,(1,0.6,0.7),0.5);ell(c,-36,10,10,7);c.fill();ell(c,36,10,10,7);c.fill()
    eyes(c,0,-8,22,t,st["emo"],st["look"],0.95,st["seed"]+1)
    rgb(c,(1,0.55,0.68));ell(c,0,8,7,5);c.fill()
    mouth(c,0,22,st["mouth"],st["emo"],11)
    rgb(c,(1,1,1));rgb(c,(0.99,0.99,1));ell(c,-9,22,7,6);c.fill()
    c.restore();c.restore()
def turtle(c,st,t):
    ph=st["ph"];sw=math.sin(ph)*st["move"]
    bob=math.sin(ph*2)*2*st["move"]
    G=(0.42,0.78,0.38);S=(0.16,0.55,0.28)
    shadow(c,0,0,95)
    c.save();c.translate(0,bob)
    for k,x in enumerate((-52,-14,28,62)):
        pk=ph+(k%2)*math.pi;limb(c,x,-28,x+math.sin(pk)*st["move"]*16,-4-max(0,math.cos(pk))*9*st["move"],22,G)
    rgb(c,G);ell(c,-92,-30,18,10,0.2);c.fill()
    # head
    hx=88+math.sin(t*2)*3
    c.save();c.translate(hx,-52+st["tilt"]*20)
    rgb(c,G);limb(c,-30,22,0,0,30,G);ell(c,10,-2,36,32);c.fill()
    rgb(c,(1,0.65,0.6),0.5);ell(c,0,12,9,6);c.fill()
    eyes(c,14,-10,16,t,st["emo"],st["look"],0.8,st["seed"]+2)
    mouth(c,24,14,st["mouth"],st["emo"],9)
    c.restore()
    # shell
    rgb(c,S);ell(c,0,-62,92,64);c.fill()
    rgb(c,(0.1,0.4,0.2));c.set_line_width(4)
    for x,y in((0,-86),(-44,-70),(44,-70),(-22,-44),(22,-44)):
        ell(c,x,y,22,17);c.stroke()
    rgb(c,(0.55,0.9,0.5),0.35);ell(c,-30,-92,40,12,-0.2);c.fill()
    c.restore()
def starc(c,st,t):
    c.save();c.translate(0,-st["jump"]+math.sin(t*3)*7)
    c.rotate(math.sin(t*2)*0.12)
    g=cairo.RadialGradient(0,0,10,0,0,110);g.add_color_stop_rgba(0,1,0.95,0.5,0.55);g.add_color_stop_rgba(1,1,0.95,0.5,0);c.set_source(g);circ(c,0,0,110);c.fill()
    rgb(c,(1,0.82,0.1))
    for i in range(10):
        a=-math.pi/2+i*math.pi/5;r=62 if i%2==0 else 30
        (c.move_to if i==0 else c.line_to)(r*math.cos(a),r*math.sin(a))
    c.close_path();c.fill_preserve();rgb(c,(1,0.65,0.05));c.set_line_width(4);c.set_line_join(1);c.stroke()
    rgb(c,(1,0.6,0.62),0.6);ell(c,-26,12,8,5);c.fill();ell(c,26,12,8,5);c.fill()
    eyes(c,0,-4,15,t,st["emo"],st["look"],0.8,st["seed"]+3)
    mouth(c,0,16,st["mouth"],st["emo"],10)
    c.restore()
def carrot(c,st,t):
    shadow(c,0,0,70)
    c.save();c.translate(0,0)
    rgb(c,(0.2,0.65,0.25))
    for k,a in enumerate((-0.5,-0.2,0.15,0.5)):
        c.save();c.translate(0,-175);c.rotate(a+math.sin(t*2+k)*0.04);ell(c,0,-40,13,48);c.fill();c.restore()
    rgb(c,(1,0.55,0.1));c.move_to(-48,-175);c.curve_to(-52,-120,-18,-40,0,0);c.curve_to(18,-40,52,-120,48,-175);c.close_path();c.fill()
    rgb(c,(0.9,0.42,0.05));c.set_line_width(5)
    for y,w in((-140,30),(-100,22),(-62,14)):
        c.move_to(-w,y);c.line_to(w*0.2,y+6);c.stroke()
    rgb(c,(1,0.75,0.4),0.5);ell(c,-22,-140,10,34,0.1);c.fill()
    c.restore()
CHARS={"fox":fox,"rabbit":rabbit,"turtle":turtle,"star":starc,"carrot":carrot}
# ---------- backgrounds
PAL={
 "day":dict(sky=((0.38,0.74,1),(0.82,0.95,1)),h=[(0.62,0.85,0.7),(0.4,0.78,0.45),(0.2,0.62,0.3)],gr=(0.3,0.72,0.3),tr=(0.15,0.55,0.25)),
 "night":dict(sky=((0.04,0.05,0.22),(0.22,0.18,0.5)),h=[(0.12,0.16,0.4),(0.08,0.25,0.3),(0.06,0.3,0.25)],gr=(0.08,0.32,0.22),tr=(0.05,0.27,0.2)),
 "dawn":dict(sky=((0.95,0.55,0.55),(1,0.88,0.55)),h=[(0.85,0.55,0.6),(0.45,0.6,0.45),(0.25,0.55,0.3)],gr=(0.28,0.6,0.28),tr=(0.15,0.48,0.22)),
}
random.seed(7)
STARS=[(random.random(),random.random()*0.55,random.random()*6,random.random()*2+1) for _ in range(90)]
TREES=[(random.randint(-500,2800),random.uniform(0.7,1.2),random.random()*6) for _ in range(34)]
FLOW=[(random.randint(-500,3200),random.randint(0,3),random.random()*6) for _ in range(110)]
FIREFLY=[(random.random()*W,random.random()*300+300,random.random()*6) for _ in range(18)]
def contour(c,x0,x1,base,amp,fr,ph,col,off):
    c.move_to(x0,H+300)
    x=x0
    while x<=x1:
        c.line_to(x,base+amp*math.sin((x+off)*fr+ph)+amp*0.5*math.sin((x+off)*fr*2.3+ph*2));x+=24
    c.line_to(x1,H+300);c.close_path();rgb(c,col);c.fill()
def background(c,kind,t,cx,hill_boost=0):
    P=PAL[kind]
    g=cairo.LinearGradient(0,-200,0,GROUND);g.add_color_stop_rgb(0,*P["sky"][0]);g.add_color_stop_rgb(1,*P["sky"][1])
    c.set_source(g);c.rectangle(cx-1400,-900,2800,H+1800);c.fill()
    dx=lambda p: (1-p)*(cx-W/2)
    if kind=="night":
        for x,y,ph,r in STARS:
            a=0.4+0.6*abs(math.sin(t*1.5+ph));rgb(c,(1,1,0.9),a);circ(c,x*W+dx(0.02)-20,y*H*0.9-100,r);c.fill()
        SX=dx(0.02);c.save();c.translate(SX,0);gg=cairo.RadialGradient(1050,120,10,1050,120,180);gg.add_color_stop_rgba(0,1,1,0.8,0.5);gg.add_color_stop_rgba(1,1,1,0.8,0);c.set_source(gg);circ(c,1050,120,180);c.fill()
        rgb(c,(1,0.98,0.85));circ(c,1050,120,48);c.fill();rgb(c,(0.93,0.9,0.75));circ(c,1032,108,9);c.fill();circ(c,1064,134,6);c.fill();c.restore()
    else:
        c.save();c.translate(dx(0.02),0);gg=cairo.RadialGradient(1060,130,10,1060,130,230);gg.add_color_stop_rgba(0,1,0.95,0.5,0.7);gg.add_color_stop_rgba(1,1,0.95,0.5,0);c.set_source(gg);circ(c,1060,130,230);c.fill()
        rgb(c,(1,0.9,0.3));circ(c,1060,130,56);c.fill();c.restore()
        rgb(c,(1,1,1),0.93)
        for bx,by,sc in((150,110,1),(620,70,1.3),(900,190,0.8)):
            x=((bx+t*12*sc)%1700)-250+dx(0.1)
            for ox,oy,r in((0,0,38),(36,-14,48),(84,0,40),(42,12,36)): circ(c,x+ox*sc,by+oy*sc,r*sc);c.fill()
    for i,(p,base,amp,fr) in enumerate(((0.2,430,36,0.004),(0.5,490,30,0.006),(0.8,545,18,0.009))):
        contour(c,cx-1400,cx+1400,base-hill_boost*(i==0),amp,fr,i*2,P["h"][i],-(1-p)*(cx-W/2))
        if i==1 and kind=="night":
            pass
    # trees (mid)
    for x,s,ph in TREES:
        xx=x+0.2*(cx-W/2)-100
        if True: tree(c,xx,GROUND-40+int(25*(s-1)),s*0.8,t,ph,P["tr"])
    rgb(c,P["gr"]);c.rectangle(-600,GROUND-55,W+1200,H+400);c.fill()
    for x,k,ph in FLOW:
        xx=x-100
        if abs(xx-cx)<1100: flower(c,xx,GROUND-20+(k*18),k,t,ph,kind)
def tree(c,x,y,s,t,ph,col):
    rgb(c,(0.42,0.26,0.12));c.rectangle(x-14*s,y-110*s,28*s,110*s);c.fill()
    sw=math.sin(t*1.3+ph)*5*s
    rgb(c,col)
    for dx,dy,r in((0,-130,62),(-38,-100,46),(40,-102,48),(sw,-180,46)): circ(c,x+dx+sw*0.3,y+dy*s,r*s);c.fill()
    rgb(c,(1,1,1),0.08);circ(c,x-20*s,y-150*s,28*s);c.fill()
def flower(c,x,y,k,t,ph,kind):
    cols=[(1,0.4,0.55),(1,0.85,0.2),(0.7,0.5,1),(1,1,1)]
    s=math.sin(t*2+ph)*3
    rgb(c,(0.15,0.5,0.2));c.set_line_width(3);c.move_to(x,y);c.line_to(x+s,y-22);c.stroke()
    rgb(c,cols[k])
    for a in range(5): circ(c,x+s+9*math.cos(a*1.2566),y-24+9*math.sin(a*1.2566),6);c.fill()
    rgb(c,(1,0.85,0.2));circ(c,x+s,y-24,5);c.fill()
def fireflies(c,t):
    for x,y,ph in FIREFLY:
        px=(x+math.sin(t*0.7+ph)*60)%W;py=y+math.cos(t*0.9+ph)*40
        a=0.4+0.6*abs(math.sin(t*2+ph))
        g=cairo.RadialGradient(px,py,0,px,py,14);g.add_color_stop_rgba(0,1,1,0.5,a);g.add_color_stop_rgba(1,1,1,0.5,0);c.set_source(g);circ(c,px,py,14);c.fill()
def sparkles(c,x,y,t,n=14,spread=160):
    for i in range(n):
        ph=i*1.7;a=(t*1.2+i/n)%1
        ang=ph;r=spread*a
        px=x+math.cos(ang)*r;py=y+math.sin(ang)*r-20*a
        rgb(c,(1,0.95,0.5),1-a);c.save();c.translate(px,py);c.rotate(a*6)
        for k in range(4):
            c.rotate(math.pi/2);c.move_to(0,0);c.line_to(2,-10*(1-a)-3);c.line_to(-2,-10*(1-a)-3);c.close_path();c.fill()
        c.restore()
# ---------- subtitle / text
FP=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts","NotoKufiArabic-SemiBold.ttf")
def _bgra(im): r,g,b,a=im.split();return Image.merge("RGBA",(b,g,r,a))
def surf_from(im):
    im=_bgra(im);return cairo.ImageSurface.create_for_data(bytearray(im.tobytes()),cairo.FORMAT_ARGB32,im.width,im.height)
def mk_sub(text,speaker=None,size=40,maxw=1080):
    font=ImageFont.truetype(FP,size,layout_engine=ImageFont.Layout.RAQM)
    d=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    words=text.split(" ");lines=[];cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font,direction="rtl",language="ar")>maxw and cur: lines.append(cur);cur=w
        else: cur=t
    lines.append(cur);lh=int(size*1.7)
    im=Image.new("RGBA",(W-160,lh*len(lines)+26),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,im.width-1,im.height-1),radius=26,fill=(10,12,40,165))
    for i,l in enumerate(lines):
        d.text((im.width/2,13+i*lh+lh/2),l,font=font,fill=(255,255,255,255),anchor="mm",direction="rtl",language="ar",stroke_width=1,stroke_fill=(0,0,0,255))
    return surf_from(im)
def mk_text(text,size,fill=(255,225,80,255),stroke=(120,50,0,255),sw=6,w=W,h=None):
    font=ImageFont.truetype(FP,size,layout_engine=ImageFont.Layout.RAQM)
    h=h or int(size*1.9)
    im=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((w/2,h/2),text,font=font,fill=fill,anchor="mm",direction="rtl",language="ar",stroke_width=sw,stroke_fill=stroke)
    return surf_from(im)

def flyers(c,t,kind="day"):
    if kind=="night": return
    for i in range(3):
        bx=(160+i*430+math.sin(t*0.8+i)*90)%W;by=105+i*38+math.sin(t*1.7+i*2)*22
        fl=abs(math.sin(t*14+i))
        col=[(1,0.5,0.7),(0.6,0.5,1),(1,0.8,0.2)][i]
        c.save();c.translate(bx,by);rgb(c,col)
        for sd in(-1,1):
            c.save();c.scale(sd*(0.3+0.7*fl),1);ell(c,12,-4,13,9,0.4);c.fill();ell(c,9,8,9,6,-0.3);c.fill();c.restore()
        rgb(c,(0.2,0.1,0.2));ell(c,0,2,2.2,8);c.fill();c.restore()
    for i in range(2):
        bx=((t*70+i*600)%(W+200))-100;by=90+i*60+math.sin(t*3+i)*12
        c.save();c.translate(bx,by);rgb(c,(0.2,0.25,0.4));c.set_line_width(3.5)
        w=math.sin(t*9+i)*10;c.move_to(-16,w);c.curve_to(-8,-8-w*0.4,-3,-4,0,0);c.curve_to(3,-4,8,-8-w*0.4,16,w);c.stroke();c.restore()
def confetti(c,t,n=40):
    for i in range(n):
        x=(i*97+math.sin(t+i)*40)%W;y=((t*180+i*53)%(H+40))-20
        col=[(1,0.3,0.4),(1,0.8,0.2),(0.3,0.8,1),(0.5,1,0.5)][i%4]
        c.save();c.translate(x,y);c.rotate(t*3+i);rgb(c,col);c.rectangle(-5,-3,10,6);c.fill();c.restore()
