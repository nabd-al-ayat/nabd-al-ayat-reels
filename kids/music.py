import numpy as np, math
NOTE={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def hz(n,o=4): return 261.63*2**((NOTE[n]+12*(o-4))/12)
CH=[("C",["C","E","G"]),("A",["A","C","E"]),("F",["F","A","C"]),("G",["G","B","D"])]
MEL=[["E","G","A","G","E","D","E","G"],["A","C5","B","A","G","E","G","A"],["A","G","E","D","E","G","E","D"],["D","E","G","A","G","E","D","C"]]
def pluck(f,dur,sr,amp=1.0,bright=1.0):
    n=int(dur*sr);x=np.arange(n)/sr
    w=np.sin(2*np.pi*f*x)+0.35*bright*np.sin(4*np.pi*f*x)*np.exp(-x*6)+0.15*np.sin(6*np.pi*f*x)*np.exp(-x*9)
    return w*np.exp(-x*4.2)*amp*np.minimum(1,x*400)
def compose(T,sr,intro_end=0,outro_start=1e9,seed=0,loud_ranges=(),phase=None):
    rng=np.random.default_rng(seed);L=int(T*sr);m=np.zeros(L)
    bpm=104+ (seed%3)*4;beat=60/bpm;eighth=beat/2
    def add(arr,t0):
        i0=int(t0*sr)
        if i0<0 or i0>=L:return
        e=min(L,i0+len(arr));m[i0:e]+=arr[:e-i0]
    bar=0;t=0.0
    if phase is not None: t=(phase%(beat*4))-beat*4
    shift=[0,0,0,0]
    while t<T-beat*4:
        root,tri=CH[bar%4]
        song=any(a<=t+0.01<b for a,b in loud_ranges)
        loud=1.0 if (t<intro_end or t>=outro_start or song) else 0.62
        # pad
        for nme in tri:
            f=hz(nme,3 if nme in("A","C","E","G","B","D","F") else 3)
            n=int(beat*4*sr);x=np.arange(n)/sr
            env=np.minimum(1,x*3)*np.minimum(1,(beat*4-x)*3)
            add(np.sin(2*np.pi*f*x)*env*0.05*loud,t)
        # bass
        for b in(0,2):
            add(pluck(hz(root,2),beat*1.8,sr,0.32*loud,0.3),t+b*beat)
        # arp chords
        for k in range(8):
            nme=tri[[0,1,2,1][k%4]]
            add(pluck(hz(nme,4),eighth*1.4,sr,0.10*loud,0.5),t+k*eighth)
        # melody
        for k,nme in enumerate(MEL[(bar+seed)%4]):
            if (k%2==1 and (bar%2==0) and rng.random()<0.25): continue
            o=5 if nme.endswith("5") else 4
            f=hz(nme[0],o+1) if k%8>3 else hz(nme[0],o)
            add(pluck(f,eighth*1.8,sr,0.17*loud*(1.25 if t<intro_end or t>=outro_start else 1),1.0),t+k*eighth)
        # percussion
        for b in range(4):
            if b%2==0:
                n=int(0.15*sr);x=np.arange(n)/sr;add(np.sin(2*np.pi*(120*np.exp(-x*25)+45)*x)*np.exp(-x*22)*0.35*loud,t+b*beat)
            n=int(0.05*sr);add(rng.standard_normal(n)*np.exp(-np.arange(n)/sr*90)*0.05*loud,t+b*beat+eighth)
        if song:
            for k in range(8):
                n=int(0.04*sr);add(rng.standard_normal(n)*np.exp(-np.arange(n)/sr*140)*0.09,t+k*eighth)
            for b in (1,3):
                n=int(0.12*sr);add(rng.standard_normal(n)*np.exp(-np.arange(n)/sr*30)*0.2,t+b*beat)
        t+=beat*4;bar+=1
    m=m/max(1e-6,np.max(np.abs(m)))*0.55
    return m
