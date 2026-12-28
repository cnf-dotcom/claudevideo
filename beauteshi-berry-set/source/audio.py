import numpy as np,subprocess,wave
SR=48000;T=8.0;n=int(SR*T);rng=np.random.default_rng(1)
subprocess.run("ffmpeg -v error -y -i g8.wav -af \"highpass=f=110,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=280:t=q:w=1:g=-2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2:LRA=7\" -ar 48000 -ac 1 -f f32le vo.raw",shell=True,check=True)
vo=np.fromfile('vo.raw',np.float32);D=int(.35*SR);V=np.zeros(n);V[D:D+len(vo)]=vo[:n-D]
f=lambda m:440*2**((m-69)/12)
mus=np.zeros(n+SR*3);beat=60/92
def note(t,m,d,a,kind):
    k=int(t*SR);L=int(d*SR);x=np.arange(L)/SR
    if kind=='pluck': y=sum(np.sin(2*np.pi*f(m)*h*x)*np.exp(-x*(3.2+2.2*h))/h**1.6 for h in(1,2,3,4))*np.minimum(1,x/.004)
    else:
        e=np.minimum(1,x/.7)*np.minimum(1,(d-x)/.9).clip(0);y=sum(np.sin(2*np.pi*f(m)*(1+c)*x+c*900) for c in(-.0025,0,.0025))/3*e
    e2=min(L,len(mus)-k);mus[k:k+e2]+=a*y[:e2]
ch=[(53,57,60,64),(50,57,60,65),(46,53,57,62),(48,55,58,64)]
for b in range(4):
    t=b*4*beat;c=ch[b]
    for m in c:note(t,m,4*beat+.9,.10,'pad')
    note(t,c[0]-12,4*beat+.5,.14,'pad')
    for i,s in enumerate([1,2,3,2,3,1,2,3]):note(t+i*beat/2,c[s]+12,1.6,.11 if i%2==0 else .075,'pluck')
note(16*beat*.93 if False else 0.35,84,2,.05,'pluck')
m=mus[:n];rv=m.copy()
for d,g in((.083,.32),(.127,.25),(.191,.18),(.287,.12)):
    k=int(d*SR);rv[k:]+=g*m[:-k]
rv/=np.abs(rv).max()
env=np.abs(V);w=int(.12*SR);env=np.convolve(env,np.ones(w)/w,'same');duck=1-.5*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(w)/w,'same')
t=np.arange(n)/SR;fade=np.minimum(1,t/.4)*np.minimum(1,(T-t)/.8)
k=int(.011*SR);Lc=rv*duck*fade*.24;Rc=np.roll(Lc,k)
o=np.stack([V*.9+Lc,V*.9+Rc],1);print('peak',np.abs(o).max(),'vo ends',(np.nonzero(np.abs(V)>.01)[0].max())/SR)
o=np.clip(o,-.97,.97)
with wave.open('mix.wav','wb') as W:W.setnchannels(2);W.setsampwidth(2);W.setframerate(SR);W.writeframes((o*32767).astype('<i2').tobytes())
