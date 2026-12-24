# python3 sfx.py out.wav : synthesised sound effects aligned to the animation
import numpy as np,wave,sys
R=48000;o=np.zeros(int(R*6.6667));g=np.random.default_rng(1)
def add(t,x,v):
    i=int(t*R);x=x[:len(o)-i];o[i:i+len(x)]+=x*v
T=lambda d:np.arange(int(d*R))/R
def pop(t,f,v=.16):
    x=T(.12);add(t,np.sin(2*np.pi*(f*x+f*3*x*x))*np.exp(-x*38),v)
def whoosh(t,d,v):
    x=T(d);n=g.standard_normal(len(x));y=np.zeros(len(x));s=0
    k=.02+.22*(x/d)**2
    for i in range(len(x)): s+=k[i]*(n[i]-s);y[i]=s
    add(t,y*np.sin(np.pi*(x/d)**1.6),v)
def bell(t,f,v):
    x=T(1);add(t,sum(np.sin(2*np.pi*f*m*x)*np.exp(-x*(5+3*m))/m for m in(1,2,3)),v)
pop(.06,420);bell(.1,1047,.05)
pop(.98,380);pop(1.2,460);pop(1.36,560)
whoosh(3.2,.52,.55)
x=T(.7);add(3.68,np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*14))))*np.exp(-x*6),.5)
add(3.68,g.standard_normal(len(x))*np.exp(-x*45),.12)
for i in range(7): pop(4.02+i*.03,600+i*55,.05)
bell(4.5,1568,.05);bell(4.58,2093,.04)
w=wave.open(sys.argv[1],'wb');w.setparams((1,2,R,0,'NONE',''));w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
