import cv2,numpy as np
rng=np.random.default_rng(5)
CW,CH=1300,1900
def build(name,flip,seed):
    src=cv2.imread('tex/src_hand%s.png'%name,-1).astype(np.float32)
    if flip: src=src[:,::-1]           # work with right-hand layout
    H=np.zeros((CH,CW,4),np.float32); h,w=src.shape[:2]; H[:h,:w]=src
    # sleeve axis in right-half px
    p=np.float32([470,752]); a=np.deg2rad(24); d=np.float32([np.sin(a),np.cos(a)]); n=np.float32([d[1],-d[0]])
    yy,xx=np.mgrid[:CH,:CW].astype(np.float32)
    u=(xx-p[0])*d[0]+(yy-p[1])*d[1]; v=(xx-p[0])*n[0]+(yy-p[1])*n[1]
    r=np.random.default_rng(seed)
    N=lambda sx,sy:(lambda z:z/z.std())(cv2.GaussianBlur(r.normal(size=(CH,CW)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy))
    wob=N(40,40)*4
    cuff=1/(1+np.exp(-(58-u)/2.5))
    hw=np.where(u<58,74+u*.02,82+np.clip(u-58,0,900)*.05+np.minimum((u-58)*.35,12))+wob*(1-cuff)*.8
    t=v/hw; ue=u-10*(1-np.clip(t,-1,1)**2)*-1    # curved cuff opening
    al=np.clip((1-np.abs(t))*hw/1.6,0,1)*np.clip((ue)/1.6,0,1)
    ang=np.arcsin(np.clip(t,-1,1))
    lam=np.clip(np.cos(ang+.55),0,1)
    sh=.50+.50*lam**.8
    # knit: ribs on cuff, V-stitches on body
    rib=np.cos(ang*26)*.5+.5
    row=6.5; col=9.0; c=ang*hw/col; vv=np.abs((c%1)-.5)*2
    st=np.cos(2*np.pi*(u/row+vv*.9))*.5+.5
    knit=np.where(u<58,.80+.20*rib,.90+.06*st+.05*vv)
    folds=1+.05*N(60,14)+.03*N(14,30)
    sh=sh*knit*np.where(u<58,1,folds)*(1-.22*np.exp(-((u-62)/7)**2))
    c0=np.float32([196,214,226])
    sl=np.clip(sh[...,None]*c0*1.05,0,255)
    # shade skin just inside cuff
    H[...,:3]*=(1-.45*np.exp(-np.clip(-ue,0,200)/14)*(np.abs(t)<1.1))[...,None]
    A=al[...,None]; oa=al+(H[...,3]/255)*(1-al)
    # drop original arm below cuff
    keep=(u<8).astype(np.float32); ha=H[...,3]/255*keep
    oa=al+ha*(1-al)
    rgb=np.where(A>0,sl*A+H[...,:3]*(1-A),H[...,:3])
    out=np.dstack([np.clip(rgb,0,255),oa*255]).astype(np.uint8)
    if flip: out=out[:,::-1]
    cv2.imwrite(f'tex/hand{name}.png',out)
import os
for n in 'LR':
    if not os.path.exists(f'tex/src_hand{n}.png'): os.rename(f'tex/hand{n}.png',f'tex/src_hand{n}.png')
build('R',False,1); build('L',True,2)
o=cv2.imread('tex/handR.png',-1).astype(float);a=o[...,3:]/255
cv2.imwrite('v.png',(o[...,:3]*a+np.array([140,165,185])*(1-a))[380:1400])
# second pass: even out remaining cover shadow in pink petal/border
