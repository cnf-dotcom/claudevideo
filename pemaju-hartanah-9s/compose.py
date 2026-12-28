"""Composite Blender frames over the glowing turquoise background and mux the audio.
usage: python compose.py FRAMES_DIR OUT.mp4 [single_frame_out.png frame_no]"""
import sys,os,subprocess,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D,OUT=sys.argv[1:3]; W,H,FPS,N=1080,1920,30,270; HERE=os.path.dirname(os.path.abspath(__file__)); random.seed(7)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(xx-W/2,(yy-H*.52)*.8)/1000
stops=[(0,(150,246,246)),(.38,(60,216,228)),(.75,(16,178,200)),(1.15,(6,138,168))]
base=np.stack([np.interp(r,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],-1).astype(np.float32)
def layer(draw,blur):   # soft additive layer, drawn at half size
    im=Image.new('L',(W//2,H//2)); draw(ImageDraw.Draw(im)); return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)).resize((W,H),Image.BICUBIC),np.float32)[...,None]/255
def shadow():
    im=Image.new('L',(W//2,H//2)); ImageDraw.Draw(im).ellipse((45,735,W//2-45,865),fill=150); return np.asarray(im.filter(ImageFilter.GaussianBlur(26)).resize((W,H),Image.BICUBIC),np.float32)[...,None]/255
SH=shadow()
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
    im=base*(1-.42*SH*min(1,t/.6)); L=np.clip(layer(rings,3)+layer(bok,2.5),0,1)
    return im+(255-im)*L*.75
LOGO=Image.open(os.path.join(HERE,'../kos-rumah-283k/assets/jubimas_logo.png')).convert('RGBA')
def back(t,k=1.9): t=max(0.,min(1.,t))-1; return t*t*((k+1)*t+k)+1
def add_logo(im,t):
    """company logo under the platform: pops in at 0.95 s, grows on "pemaju hartanah" (6.8 s)"""
    w=300*back((t-.95)/.5)+(170*back((t-6.8)/.55) if t>6.8 else 0)
    if t<=.95 or w<8: return im
    w=int(round(w)); h=int(round(w*LOGO.height/LOGO.width)); cx=W//2; cy=int(round(1600+.2*max(0,w-300)+6*math.sin(t*1.9)))
    pic=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).convert('RGBA'); lg=LOGO.resize((w,h),Image.LANCZOS)
    sh=Image.new('L',(w+80,h+80)); sh.paste(lg.getchannel('A').point(lambda v:v*.38),(40,40)); sh=sh.filter(ImageFilter.GaussianBlur(14))
    pic.paste((0,50,70,255),(cx-w//2-40,cy-h//2-26),sh); pic.alpha_composite(lg,(cx-w//2,cy-h//2))
    return np.asarray(pic.convert('RGB'),np.float32)
def frame(i):
    f=np.asarray(Image.open(os.path.join(D,f"{i:04d}.png")).convert('RGBA').resize((W,H),Image.LANCZOS),np.float32)
    a=f[...,3:]/255; im=bg(i/FPS)*(1-a)+f[...,:3]*a; im=add_logo(im,i/FPS)
    return np.clip(im+np.random.default_rng(i).uniform(-.5,.5,im.shape),0,255).round().astype(np.uint8)  # dither against banding
if len(sys.argv)>3: Image.fromarray(frame(int(sys.argv[4]))).save(sys.argv[3]); sys.exit()
A=os.path.join(HERE,'audio'); pops=[.12,.8,1.0,1.2,2.4,2.7,3.4,3.7,4.0,6.0,6.2,6.35,6.5,6.85]
inp=['-i',f'{A}/voiceover_yasmin.mp3','-i',f'{A}/music.wav','-i',f'{A}/pop.mp3','-i',f'{A}/whoosh.mp3','-i',f'{A}/airpop.mp3']
fc=["[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5,aresample=48000,apad,atrim=0:9,asplit[vo][key]",
    "[2:a]aresample=48000,atrim=0:9,afade=t=in:d=0.15,afade=t=out:st=8.1:d=0.9,volume=0.62[m0]","[m0][key]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[m]",
    f"[3:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(pops)}"+''.join(f'[q{i}]' for i in range(len(pops)))]
lab=''
for i,p in enumerate(pops): ms=int(max(0,p-.05)*1000); fc.append(f"[q{i}]adelay={ms}:all=1,volume=0.16[p{i}]"); lab+=f'[p{i}]'
fc+=["[4:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22[w]","[5:a]aresample=48000,aformat=channel_layouts=stereo,asplit[x0][x1]","[x0]adelay=3000:all=1,volume=0.3[a0]","[x1]adelay=6060:all=1,volume=0.4[a1]"]
fc.append(f"[vo][m]{lab}[w][a0][a1]amix=inputs={5+len(pops)}:normalize=0:duration=longest,alimiter=limit=0.89:level=0,apad,atrim=0:9[a]")
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*inp,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]',
 '-c:v','libx264','-crf','16','-preset','medium','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t','9','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
from multiprocessing import Pool
with Pool(4) as pool:
    for f in pool.imap(frame,range(N),4): p.stdin.write(f.tobytes())
p.stdin.close(); sys.exit(p.wait())
