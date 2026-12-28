import OpenEXR,numpy as np,cv2,subprocess,os,sys
W_,H_=1080,1920;NK=13;FPS=30;N=300;F=62/36*H_
def load(i):
    p={}
    for part in OpenEXR.File(f'kf/{i:04d}.exr').parts:
        for n,c in part.channels.items():p[n]=c.pixels
    rgb=np.clip(p['ViewLayer.Combined'][...,:3],0,None).astype(np.float32)
    pos=np.dstack([p['ViewLayer.Position.'+a] for a in 'XYZ']).astype(np.float32)
    return rgb,pos,np.load(f'kf/{i:04d}.npy')
def cammat(u):
    import math
    e=u*u*(3-2*u)*.35+u*.65;D=90-16*e;az=math.radians(-5+6.5*e);el=math.radians(17-2*e);T=np.array([.35,-2.,13.6-e])
    p=T+np.array([math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)])*D
    z=(p-T)/np.linalg.norm(p-T);x=np.cross([0,0,1],z);x/=np.linalg.norm(x);y=np.cross(z,x);M=np.eye(4);M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,y,z,p;return M
gx,gy=np.meshgrid(np.arange(W_,dtype=np.float32),np.arange(H_,dtype=np.float32))
def warp(k,M):
    rgb,pos,_=k;R=M[:3,:3].T.astype(np.float32);t=M[:3,3].astype(np.float32);qx,qy=gx.copy(),gy.copy()
    c=(pos-t)@R.T;d=-c[...,2];px=F*c[...,0]/d+W_/2-.5;py=-F*c[...,1]/d+H_/2-.5   # where each source pixel lands
    fx=(px-gx).astype(np.float32);fy=(py-gy).astype(np.float32)
    for _ in range(4):
        qx=gx-cv2.remap(fx,qx,qy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);qy=gy-cv2.remap(fy,qx,qy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(rgb,qx,qy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def tone(x):
    x=np.clip(x,0,None);s=np.where(x<=.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055)
    s=np.where(s>.8,.8+.2*(1-np.exp(-(s-.8)/.2)),s)          # soft highlight shoulder
    s=s+ .10*(s-.5)*(1-(2*s-1)**2)*1.0                          # gentle contrast
    return np.clip(s,0,1)
T=cv2.imread('title.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
ta=T[...,3:];tc=T[...,:3][...,::-1]
yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32);vig=(1-.05*np.clip((((xx-540)/760)**2+((yy-1020)/1250)**2),0,1.6)**1.5)[...,None]
rng=np.random.default_rng(0);grain=[rng.normal(0,.0045,(H_,W_,1)).astype(np.float32) for _ in range(6)]
def frame(n,ks):
    u=n/(N-1);s=u*(NK-1);a=min(int(s),NK-2);w=s-a;M=cammat(u)
    for i in(a,a+1):
        if i not in ks:ks[i]=load(i)
    for i in list(ks):
        if i<a:del ks[i]
    o=warp(ks[a],M)*(1-w)+warp(ks[a+1],M)*w
    o=tone(o)*vig+grain[n%6]
    t=n/FPS;p=np.clip((t-.35)/.7,0,1);p=1-(1-p)**3
    if p>0:
        A=ta;C=tc
        if p<1:
            m=np.float32([[1,0,0],[0,1,26*(1-p)]]);A=cv2.warpAffine(ta,m,(W_,H_))[...,None];C=cv2.warpAffine(tc,m,(W_,H_),borderMode=cv2.BORDER_REPLICATE)
        o=o*(1-A*p)+C*A*p
    o=o*np.clip((t+.12)/.45,0,1)+ (1-np.clip((t+.12)/.45,0,1))*np.float32([.98,.86,.89])
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    lo,hi,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}'.split(),stdin=subprocess.PIPE)
    ks={}
    for n in range(lo,hi):ff.stdin.write(frame(n,ks).tobytes())
    ff.stdin.close();ff.wait()
