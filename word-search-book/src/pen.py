import cv2,numpy as np
src=cv2.imread('tex/src_handR.png',-1).astype(np.float32); h,w=src.shape[:2]
K=3; big=cv2.resize(src,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); big=np.clip(big,0,255); H,W=big.shape[:2]
yy,xx=np.mgrid[:H,:W].astype(np.float32); xx/=K; yy/=K
def poly(p,b=1.5):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(np.float32(p)*K)],255); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),b)
thumb=poly([[0,430],[330,430],[352,476],[371,506],[389,537],[400,556],[412,568],[450,598],[576,640],[576,864],[0,864]])
al=big[...,3]/255*(1-poly([[340,697],[386,690],[389,712],[397,745],[414,778],[340,790]]))
over=lambda b,ba,f,fa:((f*fa[...,None]+b*(ba*(1-fa))[...,None])/np.maximum(fa+ba*(1-fa),1e-4)[...,None],fa+ba*(1-fa))
A=np.float32([350,290]);B=np.float32([383,575]); L=np.linalg.norm(B-A); d=(B-A)/L; n=np.float32([-d[1],d[0]])
u=(xx-A[0])*d[0]+(yy-A[1])*d[1]; v=(xx-A[0])*n[0]+(yy-A[1])*n[1]
hw=np.interp(u,[0,3,17,18,24,26,52,60,64,400],[4,5.5,6.5,10,11,13,19,21,23.5,24])
chis=u-(-v*.35)      # chisel slant
pa=np.clip((hw-np.abs(v))*K/1.5,0,1)*np.clip(chis*K/1.5,0,1)*np.clip((L-u)*K,0,1)
t=np.clip(v/hw,-1,1); shade=.70+.36*np.sqrt(1-t**2)*np.clip(.75-.45*(-t)*-1,0,1.2)
shade=np.clip(.66+.42*np.cos(np.arcsin(t)-.45),0,1.12)   # placeholder for light side
col=np.zeros((H,W,3),np.float32); col[:]=[205,176,250]
col[u<18]=[170,120,250]; col[(u>=18)&(u<60)]=[238,232,246]; col[(u>=60)&(u<66)]=[190,150,240]
hl=np.exp(-((t-.45)/.10)**2)*.35*(u>60)+np.exp(-((t+.62)/.07)**2)*.12*(u>60)
pc=col*shade[...,None]; pc=pc+(255-pc)*hl[...,None]
# fingers -> pen -> thumb, with contact shadows
sh=cv2.GaussianBlur(np.roll(pa,(6*K//3,5*K),(0,1)),(0,0),6*K)
f=big[...,:3]*(1-.55*sh)[...,None]
c,a=f,al
c,a=over(c,a,pc*(1-.5*cv2.GaussianBlur(np.roll(al*thumb,(-4*K,4*K),(0,1)),(0,0),4*K))[...,None],pa)
c,a=over(c,a,big[...,:3],al*thumb)
o=np.dstack([c,a*255]); o=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)
cv2.imwrite('tex/src_handP.png',np.clip(o,0,255).astype(np.uint8))
