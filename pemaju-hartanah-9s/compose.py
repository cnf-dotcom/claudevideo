"""Composite Blender frames over the glowing turquoise background and mux the audio.
usage: python compose.py SCENE FRAMES_DIR OUT.mp4 [single_frame_out.png frame_no]
Only rebuild the sound of a finished video: python compose.py SCENE --audio IN.mp4 OUT.mp4
SCENE is 1, 2, 3 or 4, or several joined with + (for example 1+2+3+4); then give FRAMES_DIR as DIR1,DIR2,..."""
import sys,os,re,subprocess,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
CFG={'1':dict(dur=9,vo=[('voiceover_osman_timed.wav',0)],music='music.wav',logo=.95,whoosh=[3.0],ding=[6.06],shadow=(45,735,495,865),
         pops=[.12,.8,1.0,1.2,2.4,2.7,3.4,3.7,4.0,6.0,6.2,6.35,6.5]),
     '2':dict(dur=7,vo=[('voiceover_osman_s2.mp3',.69)],music='music_s2.wav',logo=.1,whoosh=[.35],ding=[3.55],shadow=(45,745,495,875),
         pops=[.12,.5,.65,.95,1.5,2.3,4.08]),
     '3':dict(dur=8.5,vo=[('voiceover_osman_s3.mp3',.8)],music='music_s3.wav',logo=.1,whoosh=[3.72,5.5],ding=[3.42,6.05],shadow=(45,735,495,865),
         pops=[.12,.55,.75,1.6,2.55,4.0,4.5,5.85]),
     '4':dict(dur=8,vo=[('voiceover_osman_s4.mp3',.79)],music='music_s4.wav',logo=.1,whoosh=[3.25],ding=[1.35,5.05],shadow=(45,735,495,865),
         pops=[.12,.45,.6,.85,1.92,3.36,4.05,4.72,5.6])}
KEYS=('1+2' if sys.argv[1]=='join' else sys.argv[1]).split('+'); PARTS=[CFG[k] for k in KEYS]; JOIN=len(PARTS)>1
ST=[sum(p['dur'] for p in PARTS[:i]) for i in range(len(PARTS)+1)]   # start time of each scene, then the end
CFG=PARTS[0] if not JOIN else dict(dur=ST[-1],logo=PARTS[0]['logo'],music={2:'music_join.wav'}.get(len(PARTS),'music_join4.wav'),   # background, logo and music run through
    vo=[(f,s+a) for s,p in zip(ST,PARTS) for f,a in p['vo']],pops=[s+x for s,p in zip(ST,PARTS) for x in p['pops'] if not s or x>.2],
    whoosh=[s+x for s,p in zip(ST,PARTS) for x in p['whoosh'] if not s or x>.5]+[s-.5 for s in ST[1:-1]],ding=[s+x for s,p in zip(ST,PARTS) for x in p['ding']])
def part(t): return max(i for i in range(len(PARTS)) if t>=ST[i]-1e-6)
D,OUT=sys.argv[2:4]; AUDIO_ONLY=D=='--audio'
if AUDIO_ONLY: D,OUT=sys.argv[3:5]
W,H,FPS=1080,1920,30; T=CFG['dur']; N=int(T*FPS); HERE=os.path.dirname(os.path.abspath(__file__)); random.seed(7)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(xx-W/2,(yy-H*.52)*.8)/1000
stops=[(0,(150,246,246)),(.38,(60,216,228)),(.75,(16,178,200)),(1.15,(6,138,168))]
base=np.stack([np.interp(r,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],-1).astype(np.float32)
def layer(draw,blur):   # soft additive layer, drawn at half size
    im=Image.new('L',(W//2,H//2)); draw(ImageDraw.Draw(im)); return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)).resize((W,H),Image.BICUBIC),np.float32)[...,None]/255
def shadow(box):
    im=Image.new('L',(W//2,H//2)); ImageDraw.Draw(im).ellipse(box,fill=150); return np.asarray(im.filter(ImageFilter.GaussianBlur(26)).resize((W,H),Image.BICUBIC),np.float32)[...,None]/255
SH=[shadow(p['shadow']) for p in PARTS]
BK=[(random.random(),random.random(),random.uniform(12,52),random.uniform(.2,.6),random.random()*6.3) for _ in range(20)]
def bg(t):
    def rings(d):
        for i in range(5):
            q=(i+t*.16)%5; R=110+q*125; a=int(80*math.sin(math.pi*min(1,q/5)))
            d.ellipse((W/4-R,H*.26-R,W/4+R,H*.26+R),outline=a,width=5)
    def bok(d):
        for x,y,R,s,p in BK:
            cx=x*W/2+8*math.sin(t*s*2+p); cy=((y-t*.012*s*3)%1.1)*H/2; a=int(34+18*math.sin(t*1.6+p))
            d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=a)
    k=part(t); v=min(1,(t-ST[k])/.6)
    if k<len(PARTS)-1: v=min(v,(ST[k+1]-t)/.4)      # shadow leaves with its scene
    im=base*(1-.42*SH[k]*max(0,v)); L=np.clip(layer(rings,3)+layer(bok,2.5),0,1)
    return im+(255-im)*L*.75
LOGO=Image.open(os.path.join(HERE,'../kos-rumah-283k/assets/jubimas_logo.png')).convert('RGBA')
def back(t,k=1.9): t=max(0.,min(1.,t))-1; return t*t*((k+1)*t+k)+1
def add_logo(im,t):
    """small company logo at top centre: pops in and stays"""
    w=184*back((t-CFG['logo'])/.5)
    if t<=CFG['logo'] or w<8: return im
    w=int(round(w)); h=int(round(w*LOGO.height/LOGO.width)); cx=W//2; cy=112
    pic=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).convert('RGBA'); lg=LOGO.resize((w,h),Image.LANCZOS)
    sh=Image.new('L',(w+80,h+80)); sh.paste(lg.getchannel('A').point(lambda v:v*.38),(40,40)); sh=sh.filter(ImageFilter.GaussianBlur(9))
    pic.paste((0,50,70,255),(cx-w//2-40,cy-h//2-26),sh); pic.alpha_composite(lg,(cx-w//2,cy-h//2))
    return np.asarray(pic.convert('RGB'),np.float32)
def load(i):
    k=part(i/FPS); f=Image.open(os.path.join(D.split(',')[k],f"{i-round(ST[k]*FPS):04d}.png")).convert('RGBA')
    q=(i/FPS-(ST[k+1]-.45))/.45 if k<len(PARTS)-1 else 0
    if q<=0: return f
    s=max(0.,1+.35*q-1.35*q**2.2)          # tiny swell, then shrink away
    if s<.02: return Image.new('RGBA',(W,H))
    cx,cy=W/2,H*.56
    p=f.convert('RGBa').transform((W,H),Image.AFFINE,(1/s,0,cx-cx/s,0,1/s,cy-cy/s),Image.BICUBIC).convert('RGBA')   # premultiplied: clean edges
    return p
def frame(i):
    f=np.asarray(load(i).resize((W,H),Image.LANCZOS),np.float32)
    a=f[...,3:]/255; im=bg(i/FPS)*(1-a)+f[...,:3]*a; im=add_logo(im,i/FPS)
    return np.clip(im+np.random.default_rng(i).uniform(-.5,.5,im.shape),0,255).round().astype(np.uint8)  # dither against banding
if len(sys.argv)>4 and not AUDIO_ONLY: Image.fromarray(frame(int(sys.argv[5]))).save(sys.argv[4]); sys.exit()
A=os.path.join(HERE,'audio'); pops=CFG['pops']
nv=len(CFG['vo']); st="aresample=48000,aformat=channel_layouts=stereo"
inp=[]
for f in [v[0] for v in CFG['vo']]+[CFG['music'],'pop.mp3','whoosh.mp3','airpop.mp3']: inp+=['-i',os.path.join(A,f)]
fc=[]; lab=''; cnt=[0]
def gain(f):   # dB to reach -15 LUFS; plain gain, because the loudnorm filter leaves timestamp gaps
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',os.path.join(A,f),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return -15-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
for i,(f,at) in enumerate(CFG['vo']): fc.append(f"[{1+i}:a]{st},volume={gain(f):.2f}dB,alimiter=limit=0.84:level=0,adelay={int(at*1000)}:all=1,apad,atrim=0:{T}[v{i}]")
fc.append(''.join(f'[v{i}]' for i in range(nv))+f"amix=inputs={nv}:normalize=0,asplit[vo][key]")
fc+=[f"[{nv+1}:a]aresample=48000,atrim=0:{T},afade=t=in:d=0.15,afade=t=out:st={T-.9}:d=0.9,volume=0.62[m0]","[m0][key]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[m]"]
for src,times,vol in ((nv+2,[max(0,p-.05) for p in pops],.16),(nv+3,CFG['whoosh'],.3),(nv+4,CFG['ding'],.4)):
    tag=f"s{src}_{int(vol*100)}_"
    ts=times+([0] if src==nv+3 else []); n=len(ts)   # plus a soft opening whoosh
    fc.append(f"[{src}:a]{st},asplit={n}"+''.join(f'[{tag}q{i}]' for i in range(n)))
    for i,x in enumerate(ts): fc.append(f"[{tag}q{i}]adelay={int(x*1000)}:all=1,volume={vol if x or src!=nv+3 else .22}[{tag}p{i}]"); lab+=f'[{tag}p{i}]'; cnt[0]+=1
fc.append(f"[vo][m]{lab}amix=inputs={2+cnt[0]}:normalize=0:duration=longest,alimiter=limit=0.89:level=0,apad,atrim=0:{T},asetpts=N/SR/TB[a]")
if AUDIO_ONLY:
    sys.exit(subprocess.call(['ffmpeg','-v','error','-y','-i',D,*inp,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),'-movflags','+faststart',OUT]))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*inp,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]',
 '-c:v','libx264','-crf','16','-preset','medium','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'-movflags','+faststart',OUT],stdin=subprocess.PIPE)
from multiprocessing import Pool
with Pool(4) as pool:
    for f in pool.imap(frame,range(N),4): p.stdin.write(f.tobytes())
p.stdin.close(); sys.exit(p.wait())
