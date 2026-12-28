"""Scene 3 (8.5 s): negotiator + agent icons get a red X; then the developer's building links straight to the homebuyer with a green arrow. Usage: see kit.py"""
from kit import *
for a in [('skin','#F2B98C',.6),('skin2','#E3A273',.6),('hair','#2B2220',.7),('suit','#24407A',.6),('suit2','#5B3F8C',.6),('shirt','#FFFFFF',.6),('tie','#F0A000',.5),
          ('xred','#E01220',.45),('go','#0BA648',.45),('buyer','#FFB400',.6),('win','#2C7FA6',.12),('navy2','#123A6B',.5),('gold','#F7A400',.28,0,.7)]: mat(*a)
soft_fill(); R=5.6
# voice-over starts at 0.8 s: REN 1.60 | ejen 2.53 | Anda 4.72 | terus 5.66 | pemaju 6.65
T1_,T2_=.55,.75; X1,X2=1.6,2.55; OUT_=3.72; T_DEV,T_BUY,T_ARR,T_END=4.0,4.5,5.55,6.6

# ---------- platform ----------
b=B(); b.cyl((0,0,-.32),R,R,.64,'white',160,bev=.12); b.cyl((0,0,-.36),R+.02,R+.02,.1,'ring',160); PLAT=obj(b.mesh('plat'),'plat')
b=B(); b.cyl((0,0,.02),R-.28,R-.28,.05,'grass',160); b.prism(clip_band(-3.6,-.6,R-.3),'z',.02,.09,'pave'); GROUND=obj(b.mesh('ground'),'ground')
def fplat(t): s=max(back(t/.65,1.3),.001); PLAT.scale=(s,)*3; PLAT.location.z=(1-out(t/.55))*-2
ANIM.append(fplat); ANIM.append(lambda t:(setattr(GROUND,'hide_render',t<=.28),setattr(GROUND,'scale',(max(.01,out((t-.28)/.45)),)*3)))

# ---------- camera ----------
def fcam(t):
    yaw=math.radians(-9+18*ease(t/8.5)); el=math.radians(14); d=43.5-2.5*out(t/2)-1.2*ease(t/8.5)
    tgt=Vector((0,0,3.45)); CAM_YAW[0]=yaw; p=tgt+Vector((math.sin(yaw)*math.cos(el),-math.cos(yaw)*math.cos(el),math.sin(el)))*d
    cam.location=p; cam.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler()
ANIM.insert(0,fcam)

# ---------- icon people (faceless, smooth) ----------
def lathe(bb,prof,m,sy=.72,n=56):
    t=bmesh.new(); g=[[t.verts.new((r*math.cos(2*math.pi*i/n),r*sy*math.sin(2*math.pi*i/n),z)) for i in range(n)] for r,z in prof]
    for u,v in zip(g,g[1:]):
        for i in range(n): t.faces.new((u[i],u[(i+1)%n],v[(i+1)%n],v[i]))
    t.faces.new(g[0][::-1]); t.faces.new(g[-1]); bmesh.ops.recalc_face_normals(t,faces=t.faces[:]); bb._merge(t,m,True)
PROF=[(.86,0),(.93,.06),(.95,.3),(.93,.9),(.88,1.25),(.78,1.5),(.6,1.68),(.36,1.79),(.22,1.84)]
def front(z):   # y of the chest surface at height z
    for (r0,z0),(r1,z1) in zip(PROF,PROF[1:]):
        if z0<=z<=z1: return -.72*(r0+(r1-r0)*(z-z0)/(z1-z0))
def patch(bb,pts,m,lift,th=.05):   # flat outline wrapped on the chest curve
    t=bmesh.new(); top=[]; bot=[]
    for x,z in pts:
        y=front(z)*math.sqrt(max(0,1-(x/ (abs(front(z))/.72))**2)); top.append(t.verts.new((x,y-lift,z))); bot.append(t.verts.new((x,y+th,z)))
    t.faces.new(top); t.faces.new(bot[::-1]); n=len(pts)
    for i in range(n): t.faces.new((top[i],bot[i],bot[(i+1)%n],top[(i+1)%n]))
    bmesh.ops.recalc_face_normals(t,faces=t.faces[:]); bb._merge(t,m)
def person(body,skin,suit=True,tie='tie'):
    bb=B(); lathe(bb,PROF,body); bb.cyl((0,0,1.86),.2,.2,.3,skin,32); bb.ball((0,-.02,2.42),.56,skin,(1,.96,1.05),4)
    bb.ball((0,.1,2.55),.585,'hair',(1.02,.98,.98),4); bb.ball((-.16,-.2,2.86),.27,'hair',(1.6,1,.62),3)
    for s in (-1,1): bb.ball((s*.56,.0,2.4),.12,skin,(.6,1,1))
    if suit:
        patch(bb,[(-.27,1.7),(0,1.76),(.27,1.7),(0,.72)],'shirt',.03); patch(bb,[(-.09,1.66),(.09,1.66),(.06,1.52),(-.06,1.52)],tie,.075); patch(bb,[(-.05,1.53),(.05,1.53),(.11,.98),(0,.84),(-.11,.98)],tie,.07)
        for s in (-1,1): patch(bb,[(s*.26,1.71),(s*.4,1.62),(s*.36,1.25),(s*.04,.66),(s*.0,.74)],'navy2' if body=='suit' else 'hair',.05)
    else: patch(bb,[(-.2,1.77),(0,1.8),(.2,1.77),(0,1.58)],skin,.02)
    return bb
def child(me,par,loc=(0,0,0),rx=0): o=obj(me,'c',loc,0,par); o.rotation_euler.x=rx; return o
def label(txt,par,loc,size,m='navy',w=None,cardm='white',h=.62):   # standing name plate facing the viewer
    c=card(w,h,.2,cardm); c.data.extrude=.05; c.data.bevel_depth=.03; c.parent=par; c.location=loc; c.rotation_euler=(math.pi/2-.12,0,0); tx=text(txt,size,m,c,(0,-.01,.1),.03); tx.data.bevel_depth=.005; return [c,tx]
def rootpop(loc,t0,kids,base,t_out=None,extra=None):
    r=bpy.data.objects.new('root',None); COL.objects.link(r); r.location=loc
    for k_ in kids: k_.parent=r
    def f(t):
        s=max(back((t-t0)/.55,2.1),0) if t>t0 else 0
        if t_out and t>t_out: s=max(0,1+.25*min(1,(t-t_out)/.12)-1.25*ease((t-t_out)/.34))
        s*=base; hid=s<.004
        for k_ in ALLK[r]: k_.hide_render=hid
        if not hid: r.scale=(s,)*3; r.rotation_euler.z=CAM_YAW[0]*.8+(extra(t) if extra else 0)
    ALLK[r]=[c for k_ in kids for c in (k_,*k_.children_recursive)]; ANIM.append(f); return r
ALLK={}
# negotiator: navy suit, lanyard + REN pass
b=person('suit','skin'); 
for s in (-1,1): patch(b,[(s*.3,1.69),(s*.36,1.66),(s*.2,1.0),(s*.13,1.0)],'xred',.085)
b.box(-.27,.27,-.84,-.76,.38,1.0,'white',.03); b.box(-.27,.27,-.852,-.80,.83,1.0,'ring',.02); REN=obj(b.mesh('ren'),'ren')
tr=text('REN',.23,'navy',REN,(0,-.85,.6),.015); tr.rotation_euler.x=math.pi/2; tr.data.bevel_depth=.002
# agent: purple suit, holding a house sign
b=person('suit2','skin2',tie='tie'); b.cyl((.98,-.42,1.0),.045,.045,2.0,'trunk',16); b.ball((.92,-.42,1.02),.17,'skin2')
b.box(.5,1.46,-.5,-.4,1.72,2.4,'white',.04); b.prism([(.74,1.8),(1.22,1.8),(1.22,2.07),(1.32,2.07),(.98,2.33),(.64,2.07),(.74,2.07)],'y',-.55,-.47,'tie'); b.box(.92,1.04,-.57,-.5,1.8,1.98,'white',.01); AGT=obj(b.mesh('agt'),'agt')
XPTS=[(0,.26),(.6,.86),(.86,.6),(.26,0),(.86,-.6),(.6,-.86),(0,-.26),(-.6,-.86),(-.86,-.6),(-.26,0),(-.86,.6),(-.6,.86)]
def bigx(par,t0):
    rim=shape(rnd([(x*1.13+math.copysign(.03,x)*(abs(x)>.01),y*1.13+math.copysign(.03,y)*(abs(y)>.01)) for x,y in XPTS],.06,3),'white',.05,.03); x=shape(rnd(XPTS,.05,3),'xred',.1,.035); x.parent=rim; x.location.z=.06
    rim.parent=par; rim.location=(0,-1.35,1.32)
    def f(t):     # slams in from large to 1 with a shake
        q=(t-t0)/.3; h=q<=0 or par.children[0].hide_render
        rim.hide_render=x.hide_render=h
        if not h:
            s=.86*(1+1.4*(1-out(q))) if q<1 else .86*(1+.12*math.sin((q-1)*9)*math.exp(-(q-1)*2.2)); u=max(0,t-t0-.1)
            rim.scale=(s,)*3; rim.rotation_euler=(math.pi/2-.1,math.radians(14*math.sin(u*26)*math.exp(-u*7)),0)
    ANIM.append(f)
shake=lambda t0:(lambda t: math.radians(13)*math.sin((t-t0-.12)*30)*math.exp(-(t-t0-.12)*6) if t>t0+.12 else 0)
for me,x,t0,tx,txt,sz,w in ((REN,-2.5,T1_,X1,'REN',.5,1.7),(AGT,2.35,T2_,X2,'EJEN',.5,1.9)):
    r_=rootpop((x,.2,.07),t0,[me],1.42,OUT_,shake(tx)); l_=label(txt,r_,(0 if x<0 else .06,-1.7,.38),sz,w=w); ALLK[r_]+=l_; bigx(r_,tx)

# ---------- developer building ----------
b=B(); b.box(-1.5,1.5,-1.0,1.0,0,.12,'pave',.02); b.box(-1.25,1.25,-.8,.8,.1,3.5,'white',.04); b.box(-1.33,-.95,-.88,.86,.1,3.75,'navy2',.04)
b.box(-1.0,1.36,-.92,.88,.98,1.1,'orange',.03); b.box(-1.0,1.33,-.88,.86,3.45,3.6,'navy2',.03)
for i in range(4):
    x=-.78+i*.5
    for z in (1.27,1.99,2.71): b.box(x,x+.4,-.845,-.78,z,z+.56,'win',.02); b.box(x+.19,x+.21,-.855,-.78,z,z+.56,'white',0)
    for z in (1.27,1.99,2.71): 
        if i<3: b.box(1.22,1.29,-.6+i*.45,-.25+i*.45,z,z+.56,'win',.02)
b.box(-.35,.55,-.86,-.78,.12,.9,'navy2',.02); b.box(-.3,.08,-.88,-.8,.15,.86,'win',.01); b.box(.12,.5,-.88,-.8,.15,.86,'win',.01)
for x0 in (-.82,.68): b.box(x0,x0+.42,-.85,-.78,.35,.85,'win',.02)
for x in (-.55,.75): b.cyl((x,-.98,.2),.1,.13,.2,'white',20); b.ball((x,-.98,.42),.19,'leaf')
b.box(.35,1.0,.0,.55,3.6,3.85,'metal',.03)
DEV=obj(b.mesh('dev'),'dev'); sg=card(2.5,.62,.16,'orange'); sg.data.extrude=.06; sg.data.bevel_depth=.03; sg.parent=DEV; sg.location=(.05,-.62,4.02); sg.rotation_euler=(math.pi/2,0,0); text('PEMAJU',.5,'white',sg,(0,-.01,.1),.03).data.bevel_depth=.005
rD=rootpop((-2.95,.35,.07),T_DEV,[DEV],1.22)
def fdev(t):   # rises like a tower, then a happy squash on "pemaju"
    if DEV.hide_render: return
    q=(t-T_DEV)/.75; z=max(.02,back(q,1.6)); u=t-T_END; k_=.09*math.sin(u*13)*math.exp(-u*3.5) if u>0 else 0; DEV.scale=(1-k_*.6,1-k_*.6,z*(1+k_))
ANIM.append(fdev)
# ---------- homebuyer with their new home ----------
b=person('buyer','skin',False); torus(b,(.62,-.78,1.2),.15,.045,'gold',RX); b.cyl((.62,-.78,.86),.04,.04,.42,'gold',16); b.box(.64,.8,-.81,-.75,.66,.73,'gold',.01); b.box(.64,.77,-.81,-.75,.78,.84,'gold',.01); b.ball((.62,-.66,1.32),.17,'skin'); BUY=obj(b.mesh('buy'),'buy')
rB=rootpop((2.75,-.3,.07),T_BUY,[BUY],1.22); ALLK[rB]+=label('PEMBELI',rB,(0,-1.45,.38),.43,w=2.5)
def fbuy(t):   # hop when the arrow arrives and on the last word
    BUY.location.z=sum(.5*abs(math.sin(u*math.pi/.42))*math.exp(-u*2.6) for u in (t-T_ARR-.35,t-T_END-.1) if u>0)
ANIM.append(fbuy)
Yd,Bo,Ro=build_house(hero=True); HM=[obj(m,'h') for m in (Yd,Bo,Ro)]; rH=rootpop((3.0,2.7,.05),T_BUY-.2,HM,1.25)
# ---------- green arrow: developer -> buyer ----------
L=3.05; g=rnd([(0,-.3),(L-.95,-.3),(L-.95,-.68),(L,0),(L-.95,.68),(L-.95,.3),(0,.3)],.07,4)
o_=rnd([(-.1,-.4),(L-1.05,-.4),(L-1.05,-.9),(L+.17,0),(L-1.05,.9),(L-1.05,.4),(-.1,.4)],.09,4)
AR=shape(o_,'white',.05,.03); A2=shape(g,'go',.1,.035); A2.parent=AR; A2.location.z=.06; AT=text('TERUS',.54,'white',A2,(1.12,-.01,.14),.03); AT.data.bevel_depth=.005
def farr(t):
    q=(t-T_ARR)/.5; h=q<=0; AR.hide_render=A2.hide_render=h; AT.hide_render=t<T_ARR+.3
    if h: return
    s=max(.02,back(q,1.7)); u=t-T_ARR-.5; p=1+(.05*math.sin(u*6.5) if u>0 else 0); y=CAM_YAW[0]
    AR.location=(-1.5+.08*math.sin(max(0,u)*6.5),-1.75,1.95); AR.scale=(s,min(1,.3+q)*p,1); AR.rotation_euler=(math.pi/2-.08,0,y*.6)
    v=max(.01,back((t-T_ARR-.3)/.35,2.4)); AT.scale=(v/s,v,1)
ANIM.append(farr)

# ---------- greenery, sparkles, signs, clouds ----------
def put(me,x,y,t,s=1): pop(obj(me,'p',(x,y,.06),0 if me is BUSH else x),t,.5,base=s)
for x,y,t,s,m in ((-4.5,1.6,.8,1.6,T2),(4.75,1.0,.9,1.5,T2),(-3.6,3.3,.85,1.9,T1),(0,4.5,.95,1.7,T1),(-1.4,4.2,1.0,1.4,T2),(1.3,4.3,1.05,1.4,T2)): put(m,x,y,t,s)
for x,t in ((-2.1,.85),(-.7,.92),(.7,.99),(2.1,1.06)): put(BUSH,x,-4.55,t,1.25)
def burst(x,y,t0,n,cols=('yellow','white')):
    for i in range(n):
        a=2*math.pi*(i+.3)/n; o=shape(star,cols[i%2],.02,.012); ui(o,x,y,.3); o0=o.location.copy(); sz=random.uniform(.22,.36)
        def f(t,o=o,o0=o0,a=a,sz=sz):
            q=(t-t0)/.75; o.hide_render=not 0<q<1
            if 0<q<1: d=.45+.8*out(q); s=sz*math.sin(math.pi*q)+.001; o.scale=(s,)*3; o.location=(o0.x+d*math.cos(a),o0.y+d*math.sin(a),o0.z); o.rotation_euler.z=q*2
        ANIM.append(f)
burst(.45,-.05,T_ARR+.35,8); burst(-.5,.12,T_END,8)
title("BUKAN\nREN",3.7,2.0,'white','xred',.86,X1-.1,X2-.3)
title("BUKAN EJEN\nHARTANAH",4.6,2.0,'yellow','navy',.76,X2-.08,OUT_)
title("TERUS DENGAN\nPEMAJU",4.7,2.0,'orange','white',.69,T_ARR,None)
for x,y,s,d,t0 in ((-.8,.30,.5,-1,.3),(.8,.33,.42,-1,.4),(.62,.93,.36,-2,.5),(-.66,.9,.42,-2,.45)):
    o=obj(CLOUD,'cloud'); ui(o,x,y,d); pop(o,t0,.6,base=s); X=o.location.x
    ANIM.append(lambda t,o=o,X=X,q=t0: setattr(o.location,'x',X+.12*math.sin(t*.9+q*5)))
run()
