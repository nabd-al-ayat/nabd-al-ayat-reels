import numpy as np
SR=44100
def _t(d): return np.arange(int(d*SR))/SR
def pop(): x=_t(.12);return np.sin(2*np.pi*(900*np.exp(-x*30)+200)*x)*np.exp(-x*35)*.9
def boing(): x=_t(.45);f=330+120*np.sin(2*np.pi*14*x)*np.exp(-x*6)-250*x;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*7)*.8
def whoosh():
    x=_t(.5);n=np.random.default_rng(1).standard_normal(len(x));k=np.ones(40)/40;y=np.convolve(n,k,"same")
    return y*np.sin(np.pi*np.minimum(1,x/.5))**2*.9
def chime():
    x=_t(1.0);o=np.zeros(len(x))
    for i,f in enumerate((1046,1318,1568,2093)):
        d=int(i*.07*SR);y=np.sin(2*np.pi*f*x)*np.exp(-x*5);o[d:]+=y[:len(x)-d]
    return o*.35
def tada():
    o=np.zeros(int(1.4*SR))
    for i,fs in enumerate(((523,659,784),(659,784,1047))):
        x=_t(.7 if i else .3);y=sum(np.sin(2*np.pi*f*x) for f in fs)*np.exp(-x*(3 if i else 8))/3
        d=int((.25 if i else 0)*SR);o[d:d+len(y)]+=y
    return o*.6
def step(): x=_t(.08);return np.random.default_rng(2).standard_normal(len(x))*np.exp(-x*60)*.5
def giggle():
    x=_t(.7);f=700+200*np.sin(2*np.pi*9*x);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.abs(np.sin(2*np.pi*7*x))*np.exp(-x*3)*.4
def slide(): x=_t(.5);f=400+900*x*2;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*3)*.4
LIB=dict(pop=pop,boing=boing,whoosh=whoosh,chime=chime,tada=tada,step=step,giggle=giggle,slide=slide)
def render(events,T):
    m=np.zeros(int(T*SR)+SR)
    cache={}
    for t,name,g in events:
        a=cache.setdefault(name,LIB[name]())*g;i=int(t*SR)
        if i<0 or i>=len(m): continue
        e=min(len(m),i+len(a));m[i:e]+=a[:e-i]
    return m
