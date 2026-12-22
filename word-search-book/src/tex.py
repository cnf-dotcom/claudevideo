import cv2,numpy as np
D='/tmp/claude-0/-home-user-claudevideo/ab285465-529f-564b-9416-708ae1088e83/images/'
rng=np.random.default_rng(1)
def load(i): 
    a=cv2.imread(D+f'{i}.png')[:,:,:3]
    return cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4)
S=3; W,H=692*S,865*S; GW,GH=477,461
def grain(h,w):
    n=cv2.GaussianBlur(rng.normal(size=(h,w)).astype(np.float32),(0,0),1.2)*2.2+cv2.GaussianBlur(rng.normal(size=(h,w)).astype(np.float32),(0,0),5)*5
    return n*0.012
im=load(1).astype(np.float32)
def page(quad,gx,gy,valid,name):
    dst=np.float32([[gx,gy],[gx+GW,gy],[gx+GW,gy+GH],[gx,gy+GH]])*S
    M=cv2.getPerspectiveTransform(np.float32(quad),dst)
    p=cv2.warpPerspective(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(valid)],255)
    m=cv2.warpPerspective(m,M,(W,H))
    m=(m>250).astype(np.uint8)
    # illumination = local paper brightness (closing removes ink)
    sm=cv2.resize(p,(W//6,H//6),interpolation=cv2.INTER_AREA); ms=cv2.resize(m,(W//6,H//6),interpolation=cv2.INTER_NEAREST)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))
    ill=np.dstack([cv2.morphologyEx(np.where(ms>0,sm[:,:,c],0),cv2.MORPH_CLOSE,k) for c in range(3)])
    w=ms.astype(np.float32); num=cv2.GaussianBlur(ill*w[...,None],(0,0),7); den=cv2.GaussianBlur(w,(0,0),7)
    ill=num/np.maximum(den,1e-3)[...,None]
    ill=cv2.resize(ill,(W,H),interpolation=cv2.INTER_CUBIC)
    r=np.clip(p/np.maximum(ill,20),0,1.08)
    r=r+0.9*(r-cv2.GaussianBlur(r,(0,0),7))        # recover local contrast only
    r=np.clip(r,0,1.0)
    a=cv2.GaussianBlur(cv2.erode(m,np.ones((9,9))).astype(np.float32),(0,0),5)[...,None]
    yy,xx=np.mgrid[:H,:W]/S
    ins=((xx>gx-4)&(xx<gx+GW+6)&(yy>gy-4)&(yy<gy+GH+6)).astype(np.float32)
    ins=cv2.GaussianBlur(ins,(0,0),4)[...,None]
    q=1-np.clip((1-r)-0.075,0,1)*1.1
    r=r*ins+q*(1-ins)
    r=r*a+0.99*(1-a)
    r=r*np.float32([0.90,0.955,0.985])+grain(H,W)[...,None]
    cv2.imwrite(f'tex/{name}.png',np.clip(r*255,0,255).astype(np.uint8))
page([[72,226],[551,253],[536,722],[27,710]],692-52-GW,112,[[12,112],[450,128],[588,158],[580,1010],[12,1008]],'L')
page([[660,268],[1120,266],[1155,730],[661,726]],60,113,[[608,165],[1172,160],[1172,245],[1127,262],[1140,400],[1160,734],[1172,745],[1172,1010],[600,1012]],'R')
c=load(2).astype(np.float32)
yy,xx=np.mgrid[:c.shape[0],:c.shape[1]].astype(np.float32)
np.save('c.npy',c)
q=np.float32([[165,122],[925,106],[982,1120],[90,1112]])
M=cv2.getPerspectiveTransform(q,np.float32([[0,0],[W,0],[W,H],[0,H]]))
cv2.imwrite('tex/C_raw.png',cv2.warpPerspective(c,M,(W,H),flags=cv2.INTER_CUBIC))

C=cv2.imread('tex/C_raw.png').astype(np.float32); C=cv2.resize(C,(692,865),interpolation=cv2.INTER_AREA)
P=lambda x,y:np.median(C[y-4:y+5,x-4:x+5].reshape(-1,3),0)
sh=[(28,700),(28,840),(60,620),(60,650),(200,600),(150,650)]
print({p:P(*p) for p in sh+[(28,480),(600,840),(60,500),(560,650),(480,650),(200,500),(440,640),(270,640),(100,530)]})
