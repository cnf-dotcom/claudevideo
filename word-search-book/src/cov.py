import cv2,numpy as np
C=cv2.imread('tex/C_raw.png').astype(np.float32); h,w=C.shape[:2]
sm=cv2.resize(C,(692,865),interpolation=cv2.INTER_AREA)
P=lambda x,y:np.median(sm[y-4:y+5,x-4:x+5].reshape(-1,3),0)
magL=P(330,410); print('mag',magL,P(60,300),P(520,600))
yy,xx=np.mgrid[:h,:w].astype(np.float32); xx/=3;yy/=3
sig=lambda t:1/(1+np.exp(-np.clip(t,-30,30)))
best=None
bL=np.float32([135,140,166]);bS=np.float32([86,102,147])
# fit shadow mask on bottom border strip and left border strip
def fit(prof,pos):
    v=((prof-bS)/(bL-bS)).mean(1); r=None
    for c in np.arange(300,700,3):
        for s in np.arange(3,30,1.5):
            e=np.abs(sig((pos-c)/s)-v).mean()
            if r is None or e<r[0]: r=(e,c,s)
    return r
bx=fit(np.median(sm[815:850,30:680],0),np.arange(30,680)); 
ly=sm[380:700,22:32].mean(1); v=((ly-bS)/(bL-bS)).mean(1)
by=min(((np.abs(sig(-(np.arange(380,700)-c)/s)-v).mean(),c,s) for c in range(500,640,2) for s in np.arange(3,30,1.5)))
print(bx,by)
m=1-(1-sig((xx-bx[1])/bx[2]))*(1-sig(-(yy-by[1])/by[2]))  # 1=lit
L=np.float32([bL,magL,[130,115,168],[64,99,168],[90,90,100],P(120,460)*0+[105,165,170]])
Sd=np.float32([bS,[40,22,98],[62,59,135],[27,58,129],[48,55,80],[60,125,140]])
d=[];D=[]
for k in range(len(L)):
    pr=Sd[k]+(L[k]-Sd[k])*m[...,None]; d.append(((C-pr)**2).sum(2)); D.append(L[k]-pr)
d=np.stack(d)
art=(xx>40)&(xx<647)&(yy>41)&(yy<673); B=1e6
d[0]+=B*art; 
for k in (2,3,5): d[k]+=B*(~art)
low=(xx>140)&(xx<425)&(yy>440)
d[3]+=B*(low&((xx-290)**2+(yy-642)**2>69**2)); d[5]+=B*low; d[4]+=B*(yy<770)
d[2]+=B*(art&~(((xx-290)**2+(yy-535)**2<103**2)|((yy>560)&(xx>120)&(xx<490))|((xx-272)**2+(yy-172)**2<82**2)))
wt=np.exp(-(d-d.min(0))/250); wt/=wt.sum(0)
o=C+sum(wt[k][...,None]*D[k] for k in range(len(L)))
ds=lambda a:cv2.resize(a.astype(np.float32),(692,865),interpolation=cv2.INTER_AREA)
ws=[ds(wt[k]) for k in range(len(L))]; os_=ds(o); R=np.zeros_like(os_)
for k in range(5):
    W=(ws[k]>.9).astype(np.float32); W[:, :12]=0
    g=lambda z:cv2.GaussianBlur(z,(0,0),6)
    R+=ws[k][...,None]*(g((L[k]-os_)*W[...,None])/np.maximum(g(W),.02)[...,None])*(1 if k in(0,2) else .5)
f=1/(1+np.exp(-(np.mgrid[:865,:692][0]-430)/25.)); 
o=o+cv2.resize((R*f[...,None]).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
pm=(((xx-290)**2+(yy-535)**2<93**2)&(yy>490)&((xx-290)**2+(yy-642)**2>73**2)&(yy<590)).astype(np.float32)
pm=cv2.GaussianBlur(pm,(0,0),4)[...,None]; o=o*(1-pm)+L[2]*pm
# dehaze + warm grade
o=(o-np.float32([38,30,14]))*np.float32([2.06,1.80,1.52])
o=np.clip(o,0,255)
rng=np.random.default_rng(3); o+=cv2.GaussianBlur(rng.normal(size=(h,w)).astype(np.float32),(0,0),1.3)[...,None]*3
cv2.imwrite('tex/C.png',np.clip(o,0,250).astype(np.uint8))
