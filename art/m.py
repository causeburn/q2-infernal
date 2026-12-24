import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy.ndimage import distance_transform_edt as edt
S=6; W,H=375,320
BG=(5,3,9); PUR=(176,60,255); DPUR=(74,28,120); ACID=(182,255,40); BONE=(244,236,255); PINK=(255,60,150); DIM=(150,120,185)
YY,XX=np.mgrid[0:H*S,0:W*S].astype(np.float32)/S
def font(n,s): return ImageFont.truetype({'d':'shrikhand-latin-400-normal.woff','6':'barlow-condensed-latin-600-normal.woff','7':'barlow-condensed-latin-700-normal.woff','8':'barlow-condensed-latin-800-normal.woff'}[n],int(s*S))
def spline(p,closed=True,n=14):
    p=[np.array(q[:2],float) for q in p]; N=len(p); o=[]
    for i in range(N if closed else N-1):
        g=(lambda k:p[k%N]) if closed else (lambda k:p[max(0,min(N-1,k))])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed:o.append(p[-1])
    return [tuple(q) for q in o]
class Scr:
    def __init__(s): s.im=Image.new('RGB',(W*S,H*S),BG); s.gl=Image.new('RGB',(W*S,H*S),0); s.d=ImageDraw.Draw(s.im); s.g=ImageDraw.Draw(s.gl)
    def poly(s,p,c,glow=0):
        q=[(x*S,y*S) for x,y in p]; s.d.polygon(q,fill=c)
        s.g.polygon(q,fill=tuple(int(v*glow) for v in c))
    def line(s,p,c,w=1.5,glow=0):
        q=[(x*S,y*S) for x,y in p]
        for D,cc in ((s.d,c),(s.g,tuple(int(v*glow) for v in c))):
            if D is s.g and not glow: continue
            D.line(q,fill=cc,width=max(1,int(w*S)),joint='curve')
            r=w*S/2
            for x,y in (q[0],q[-1]): D.ellipse((x-r,y-r,x+r,y+r),fill=cc)
    def circ(s,x,y,r,c=None,o=None,w=1.5,glow=0):
        b=((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S); s.d.ellipse(b,fill=c,outline=o,width=int(w*S))
        if glow: s.g.ellipse(b,fill=c and tuple(int(v*glow) for v in c),outline=o and tuple(int(v*glow) for v in o),width=int(w*S))
    def rr(s,b,r,c=None,o=None,w=1.5,glow=0):
        b=[v*S for v in b]; s.d.rounded_rectangle(b,r*S,fill=c,outline=o,width=int(w*S))
        if glow: s.g.rounded_rectangle(b,r*S,fill=c and tuple(int(v*glow) for v in c),outline=o and tuple(int(v*glow) for v in o),width=int(w*S))
    def arc(s,x,y,r,a,b,c,w,glow=0): s.line([(x+r*math.cos(math.radians(t)),y+r*math.sin(math.radians(t))) for t in np.linspace(a,b,60)],c,w,glow)
    def text(s,x,y,t,f,sz,c,a='la',glow=0):
        s.d.text((x*S,y*S),t,font=font(f,sz),fill=c,anchor=a)
        if glow: s.g.text((x*S,y*S),t,font=font(f,sz),fill=tuple(int(v*glow) for v in c),anchor=a)
    def paint(s,al,c,glow=0):
        m=Image.fromarray((np.clip(al,0,1)*255).astype('uint8')); s.im.paste(Image.new('RGB',s.im.size,c),(0,0),m)
        s.gl.paste(Image.new('RGB',s.im.size,tuple(int(v*glow) for v in c)),(0,0),m)
    def done(s):
        q=s.gl.resize((W*2,H*2),Image.BOX); a=q.filter(ImageFilter.GaussianBlur(5)); b=q.filter(ImageFilter.GaussianBlur(16))
        g=ImageChops.add(a,b.point(lambda v:int(v*.8))).resize(s.im.size,Image.BILINEAR)
        return ImageChops.screen(s.im,g)
def iso(F,sp,w):
    gy,gx=np.gradient(F); G=np.hypot(gx,gy)*S+1e-4
    f=np.abs((F/sp)%1-.5)*sp           # distance to line in field units
    f=(sp/2-f) if False else f
    d=f/np.maximum(G,.35)
    return np.clip((w/2-d)*S+.5,0,1)
def tap(T,pts,w0,w1,mid=None):
    c=spline([T(*p) for p in pts],False); n=len(c); k=T.k; o=[]
    for i,(x,y) in enumerate(c):
        t=i/(n-1); o.append((x,y,k*(w0+(w1-w0)*t)))
    return o
class Tf:
    def __init__(s,cx,cy,k,rot=0): s.cx,s.cy,s.k,s.c,s.s=cx,cy,k,math.cos(rot),math.sin(rot)
    def __call__(s,x,y): return s.cx+s.k*(x*s.c-y*s.s), s.cy+s.k*(x*s.s+y*s.c)
    def P(s,pts,closed=True): return spline([s(*p) for p in pts],closed)
    def R(s,pts): return [s(*p) for p in pts]
def body(sc,T,shapes,taps,feats,col,sp=4.2,lw=1.5,clip=None,glow=.55,wob=1.2,edge=2):
    m=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(m)
    for p in shapes: d.polygon([(x*S,y*S) for x,y in p],fill=255)
    for t in taps:
        for x,y,r in t: d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=255)
    M=np.array(m)>0
    if clip is not None: M0=M; M=M&clip
    D=edt(M0 if clip is not None else M)/S
    f=Image.new('L',m.size); d=ImageDraw.Draw(f)
    for p in feats: d.polygon([(x*S,y*S) for x,y in p],fill=255)
    D2=edt(np.array(f)==0)/S if feats else D*0+99
    k=3.0; F=-k*np.log(np.exp(-D/k)+np.exp(-D2/k))   # smooth min: lines wrap edge and face
    F=F+wob*np.sin(XX*.21/T.k**.5+np.sin(YY*.13))*np.sin(YY*.19)*np.clip(D/6,0,1)
    sc.paint(M*1.,(6,12,4) if col==ACID else (10,4,18)); 
    fade=np.clip(1.05-D/ (34*T.k),.5,1)
    sc.paint(iso(F-sp*.05,sp,lw)*M*fade*(D>edge*.5),col,glow*.7)
    sc.paint(((D<=edge)&M)*1.,col,glow)
def almond(T,x,y,w,h,tilt): # eye
    c,s=math.cos(tilt),math.sin(tilt)
    return T.P([(x+a*c-b*s,y+a*s+b*c) for a,b in((-w,0),(-w*.4,-h),(w*.5,-h*.8),(w,0),(w*.4,h*.8),(-w*.5,h*.7))])
def grin(sc,T,pts_top,pts_bot,n,col=BONE):
    top=T.P(pts_top,False); bot=T.P(pts_bot,False); sc.poly(top+bot[::-1],(20,0,16))
    for row,s in((top,1),(bot,-1)):
        N=len(row)-1
        for i in range(n):
            a=row[int(i*N/n)];b=row[int((i+1)*N/n)];o=(bot if s>0 else top); mm=int((i+.5)*N/n); q=o[min(mm,len(o)-1)];m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            t=.62 if s>0 else .5
            sc.poly([a,b,(m[0]+(q[0]-m[0])*t,m[1]+(q[1]-m[1])*t)],col,.15)
    sc.line(top+bot[::-1]+[top[0]],col if 0 else BONE,1.1*max(T.k,.6))
def ball(sc,x,y,r,look=(0,0)):
    sc.circ(x,y,r+1.6,(8,4,14)); sc.circ(x,y,r,(70,30,110),None,glow=.3)
    n=6
    for i in range(-n,n):
        for j in range(-n,n):
            u,v=(i+.5)/n,(j+.5)/n
            if u*u+v*v>.93: continue
            f=lambda t:math.sin(t*math.pi/2)
            q=[(x+r*f(a/n)*math.sqrt(max(0,1-f(b/n)**2*.35)),y+r*f(b/n)*math.sqrt(max(0,1-f(a/n)**2*.35))) for a,b in((i+.08,j+.08),(i+.92,j+.08),(i+.92,j+.92),(i+.08,j+.92))]
            h=(i*7+j*13+i*j)%6; c=[BONE,PINK,(200,120,255),(120,60,190),(255,170,210),PUR][h]
            l=max(.35,min(1,.85-.35*(u+v))); sc.poly(q,tuple(int(a*l) for a in c),.25)
    sc.circ(x+look[0]*r,y+look[1]*r,r*.34,(6,2,10)); sc.circ(x+look[0]*r-r*.1,y+look[1]*r-r*.12,r*.09,BONE)
def inferna(sc,T,col=ACID,clip=None,arms=True,sp=4.2,lw=1.5,ex=([],[])):
    face=T.P([(-62,-8),(-54,-42),(-24,-60),(24,-60),(54,-42),(62,-8),(54,34),(30,62),(0,72),(-30,62),(-54,34)])
    fl=[tap(T,p,a,1) for p,a in(
     ([(-44,-38),(-56,-62),(-46,-84)],13),([(-26,-50),(-34,-80),(-18,-108)],15),([(0,-52),(-6,-90),(10,-130)],17),([(26,-50),(24,-80),(40,-104)],15),([(44,-38),(52,-60),(66,-78)],13))]
    horns=[tap(T,[(s*50,-26),(s*82,-34),(s*98,-62),(s*88,-96)],13,1.2) for s in(-1,1)]
    neck=T.P([(-40,45),(40,45),(74,90),(96,190),(-96,190),(-74,90)])
    ey=[T.P([(s*27+20*math.cos(a),-10+20*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]
    mt=[(-42,24),(-20,31),(0,33),(20,31),(42,24)];mb=[(-42,24),(-26,48),(0,57),(26,48),(42,24)]
    body(sc,T,[face]+([neck] if arms else [])+ex[0],fl+horns+ex[1],ey+[T.P(mt,False)+T.P(mb,False)[::-1]],col,sp,lw,clip)
    for s in(-1,1): ball(sc,*T(s*27,-10),19*T.k,(.18,.22))
    for s in(-1,1): sc.poly(T.R([(s*4,-20),(s*8,-27),(s*50,-43),(s*52,-33)]),col,.4)
    grin(sc,T,mt,mb,7)
def yodel(sc,T,col=ACID,clip=None,sp=4.2,lw=1.5,ex=([],[])):
    face=T.P([(-46,-30),(-20,-42),(20,-42),(46,-30),(52,10),(40,52),(16,84),(-16,84),(-40,52),(-52,10)])
    hat=T.P([(-34,-46),(-30,-84),(-14,-102),(0,-92),(16,-104),(32,-82),(35,-46)]); 
    brim=T.P([(-72,-40),(-40,-50),(0,-54),(40,-50),(72,-40),(40,-34),(0,-32),(-40,-34)])
    ears=[tap(T,[(s*46,-4),(s*70,-14),(s*92,-34)],13,1.5) for s in(-1,1)]
    ey=[T.P([(s*27+21*math.cos(a)*.95,-11+19*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]
    mo=T.P([(0,22),(20,28),(25,48),(14,68),(0,73),(-14,68),(-25,48),(-20,28)])
    body(sc,T,[face,hat,brim]+ex[0],ears+ex[1],ey+[mo],col,sp,lw,clip)
    sc.line(T.P([(-34,-54),(0,-60),(35,-54)],False),PINK,7*T.k,.4)
    f=tap(T,[(30,-58),(48,-92),(74,-118)],3,1)
    qs=T.P([(30,-58),(38,-92),(62,-122),(82,-126),(74,-100),(52,-74)]); sc.poly(qs,PUR,.4); sc.line(T.P([(30,-58),(50,-90),(78,-122)],False),BONE,1.6*T.k)
    for s in(-1,1):
        x,y=T(s*27,-11); r=19*T.k; sc.circ(x,y,r,(60,8,40),PINK,1.6*T.k,.35)
        for i in range(-3,4):
            for j in range(-3,4):
                a=(i+(j%2)*.5)*.3; b=j*.27
                if a*a+b*b<.66: sc.circ(x+a*r,y+b*r,r*.115,PINK if (i+j)%3 else BONE,glow=.2)
    sc.poly(mo,(22,0,16)); sc.line(mo+[mo[0]],BONE,1.6*T.k)
    sc.poly(T.P([(0,54),(13,58),(10,68),(0,71),(-10,68),(-13,58)]),PINK,.2)
    for s in(-1,1): sc.poly(T.R([(s*5,24),(s*15,27),(s*10,40)]),BONE)
    for s in(-1,1): sc.line(T.P([(s*2,18),(s*18,13),(s*32,20),(s*42,13)],False),BONE,5*T.k,.1)
def jazz(sc,T,col=ACID,sp=4.2,lw=1.5):
    face=T.P([(-52,-24),(-36,-56),(0,-64),(36,-56),(52,-24),(50,16),(32,48),(10,66),(4,92),(-4,92),(-10,66),(-32,48),(-50,16)])
    horns=[tap(T,[(s*34,-44),(s*58,-74),(s*44,-104),(s*22,-94),(s*30,-80)],12,2) for s in(-1,1)]
    ey=[T.P([(s*27+22*math.cos(a),-6+15*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]
    mo=T.P([(-20,38),(4,42),(28,28),(22,42),(4,50),(-14,46)])
    body(sc,T,[face],horns,ey+[mo],col,sp,lw)
    for s in(-1,1): # heavy lids
        sc.poly(ey[(s+1)//2],BONE,.2)
        x,y=T(s*27,2); sc.circ(x+3*T.k,y,7*T.k,(40,0,60))
        sc.poly(T.P([(s*27-24,-4),(s*27-14,-22),(s*27+14,-22),(s*27+24,-4),(s*27,0)]),(130,40,200),.3)
        sc.line(T.P([(s*27-24,-4),(s*27,0),(s*27+24,-4)],False),BONE,2.2*T.k)
    sc.poly(mo,PINK,.3); sc.line(T.P([(-14,28),(-4,25),(0,28),(6,25),(20,24)],False),BONE,4.5*T.k)
def record(sc,cx,cy,R,lab,bend=None,alpha=1,col=DPUR,sp=4.6,rot=0):
    r=np.hypot(XX-cx,YY-cy); F=r+(bend if bend is not None else 0)
    disc=(r<R); sc.paint(disc*1.,(11,6,18))
    th=np.arctan2(YY-cy,XX-cx)-rot
    sh=np.clip(np.cos(2*th),0,1)**10     # vinyl shine wedge
    g=iso(F,sp,1.0)*disc*(r>lab+5)*alpha
    sc.paint(g*.85,col); sc.paint(g*sh*.8,PUR,.25)
    for b in(.52,.78): sc.paint((np.abs(r-(lab+(R-lab)*b))<2.2)*disc*1.,(8,4,13))
    sc.paint(np.clip((1.1-np.abs(r-R+1))*S,0,1),PUR,.6)
def label(sc,cx,cy,r,a,b,sz):
    sc.circ(cx,cy,r,PUR,glow=.06); sc.circ(cx,cy,r-3.5,None,BONE,1)
    sc.text(cx,cy-r*.42,a,'d',sz,BONE,'mm'); sc.text(cx,cy+r*.45,b,'7',13,(26,6,44),'mm')
    sc.circ(cx,cy,4,BG)
def steps(sc,n,x,y):
    for i in range(4):
        c=ACID if i==n else (PUR if i<n else (62,44,84)); w=16 if i==n else 6
        sc.rr((x,y,x+w,y+6),3,c,glow=.5 if i==n else 0); x+=w+5
def s1():
    sc=Scr(); cx,cy,R=168,262,228; rs=112
    dem=np.hypot((XX-168)*.95,(YY-90))
    bend=-15*np.exp(-(np.maximum(0,dem-62)/26)**2)
    record(sc,cx,cy,R,56,bend,rot=-.95)
    r=np.hypot(XX-cx,YY-cy); T=Tf(168,103,.75)
    # split groove
    ang=lambda a,rr:(cx+rr*math.cos(math.radians(a)),cy+rr*math.sin(math.radians(a)))
    sc.poly([ang(a,rs+6) for a in range(212,329)]+[ang(a,rs-8*math.sin(math.radians((a-212)/116*180))) for a in range(328,211,-1)],(2,8,0))
    inferna(sc,T,ACID,clip=(r>rs-2))
    sc.line([ang(a,rs+1+5*math.sin(math.radians((a-212)/116*180))*0) for a in range(212,329)],ACID,2.6,.9)
    # claws hooked over the lip
    for s,a0 in((-1,232),(1,308)):
        for i in range(4):
            a=a0+s*(i-1.5)*7.2; L=(13,18,19,14)[i]
            p=[ang(a-s*1,rs+16),ang(a,rs+6),ang(a+s*.5,rs-6),ang(a+s*2.5,rs-L)]
            c=spline(p,False)
            for q,(col,ex) in enumerate((((6,12,4),1.7),(ACID,0))):
                for k,(x,y) in enumerate(c):
                    rr=5*(1-(k/len(c))**2.2)+.5; sc.circ(x,y,rr+ex,col,glow=.25 if q else 0)
            x,y=c[8]; sc.arc(x,y,2.6,200,340,(60,110,0),1)
    label(sc,cx,cy,54,"Burn, Baby","HAUNTED",13)
    # reverse arrow round label
    sc.arc(cx,cy,72,200,340,BONE,3.2,.3)
    x,y=ang(200,72); sc.poly([ang(191,72),ang(203,79.5),ang(203,64.5)],BONE,.3)
    # hud
    steps(sc,1,12,12); sc.text(12,21,"Drag it out",'8',17,BONE)
    # speed gauge
    gx=343; [q.rectangle((318*S,0,W*S,H*S),fill=c) for q,c in((sc.d,BG),(sc.g,(0,0,0)))]; sc.line([(318,0),(318,320)],DPUR,1)
    sc.text(347,20,"CRACKS",'7',13,PINK,'mm'); sc.text(347,300,"SINKS",'7',13,DIM,'mm')
    for i in range(32):
        y=34+i*8; z=11<=i<=17; c=ACID if z else (PINK if i<4 else (92,58,130)); w=22 if z else (14 if i%4 else 18)
        sc.line([(gx-8,y),(gx-8+w,y)],c,3,.6 if z else 0)
    y=34+13.6*8; sc.poly([(gx-11,y),(gx-22,y-8),(gx-22,y+8)],BONE,.5); 
    sc.text(366,34+14*8,"HOLD",'8',14,ACID,'mm') if 0 else None
    return sc.done()
def horn(sc,x,y,k,c):
    sc.poly([(x-10*k,y-4*k),(x-2*k,y-4*k),(x+9*k,y-10*k),(x+9*k,y+10*k),(x-2*k,y+4*k),(x-10*k,y+4*k)],c,.3)
    sc.line([(x+9*k,y-10*k),(x+9*k,y+10*k)],c,3*k)
    sc.rr((x-9*k,y+4*k,x-4*k,y+11*k),1.5*k,c)
def s2():
    sc=Scr(); d=np.hypot((XX-187),(YY-108))
    bend=9*np.exp(-(np.maximum(0,d-60)/30)**2)*np.sin(np.arctan2(YY-108,XX-187)*9)
    record(sc,187,118,196,20,bend,rot=.6)
    yodel(sc,Tf(187,128,.86,-.06))
    # yodel shout rings
    for i,rr in enumerate((104,116,128)):
        for a in((-24,24),(156,204)): sc.arc(187,140,rr,a[0]+i*3,a[1]-i*3,(PINK,(190,50,150),(120,36,110))[i],3,.4)
    # track
    [q.rectangle((0,222*S,W*S,H*S),fill=c) for q,c in((sc.d,(7,3,12)),(sc.g,(0,0,0)))]; sc.line([(0,222),(375,222)],PUR,1.4,.4)
    hx=74; ty=268; amp=25
    xs=[-34,2,38,74,110,146,182,236,272,300,328,364,400]; up=[1,-1,1,-1,1,-1,1,1,-1,1,-1,1,-1]
    pts=[(x,ty-u*amp) for x,u in zip(xs,up)]
    seg=pts[:7]; past=pts[:4]
    sc.line(pts[3:7],PUR,3,.35); sc.line(pts[6:9],PUR,3,.35); sc.line(pts[8:],PUR,3,.35); sc.line(past,ACID,4,.7)
    sc.line([(hx,228),(hx,312)],BONE,1.2,.3)
    for i,(x,y) in enumerate(pts[1:],1):
        if x<0 or x>372: continue
        if x==hx: sc.circ(x,y,13,(7,3,12),BONE,2.4,.6); sc.circ(x,y,7,ACID,glow=.9)
        elif x<hx: sc.circ(x,y,4.5,ACID,glow=.5)
        else: sc.circ(x,y,7,(7,3,12),PUR if up[i]<0 else (215,150,255),2.6,.3)
    x=209; sc.circ(x,ty,20,PINK,glow=.55); sc.circ(x,ty,20,None,BONE,1.6); horn(sc,x,ty,1.0,BONE)
    sc.text(10,232,"FORWARD",'7',12.5,(215,150,255),'lm') if 0 else None
    # hud
    steps(sc,2,12,12); sc.text(12,21,"Scratch battle",'8',19,BONE)
    sc.text(12,153,"14",'d',38,ACID,glow=.35); sc.text(13,208,"in a row",'7',14,BONE,'lm')
    sc.text(363,8,"Yodelzebub",'d',17,BONE,'ra')
    sc.rr((273,33,363,41),4,(50,24,74)); sc.rr((273,33,318,41),4,PINK,glow=.5)
    sc.text(363,196,"Airhorn next",'7',14,BONE,'ra') if 0 else None
    return sc.done()
def jar(sc,x,base,w,h,on,empty=False):
    c=ACID if on else (150,84,215); g=.5 if on else .12; t=base-h
    sc.rr((x-w/2,t+12,x+w/2,base),13,None,c,2.2 if on else 1.6,g)
    sc.rr((x-w/2+7,t,x+w/2-7,t+12),3,PUR if on else (92,44,140),None,glow=.3 if on else 0)
    for i in range(6): 
        u=x-w/2+12+i*(w-24)/5; sc.line([(u,t+3),(u,t+9)],(40,14,66),1)
    sc.arc(x-w/2+15,t+27,8,180,268,BONE if on else (120,90,155),2); sc.line([(x-w/2+7,t+32),(x-w/2+7,t+46)],BONE if on else (120,90,155),2)
def s3():
    sc=Scr(); 
    # faint back-room wall: record spines
    base=216
    sc.text(14,10,"The shelf",'d',25,BONE,glow=.12); sc.text(361,25,"3 of 4 caught",'6',15,DIM,'rm')
    X=[50,137,236,330]
    jar(sc,50,base,76,122,0); inferna(sc,Tf(50,base-47,.325),(150,84,215),None,False,3.6,1.1)
    jar(sc,137,base,76,122,0); yodel(sc,Tf(137,base-48,.36),(150,84,215),None,3.6,1.1)
    glow=np.exp(-(np.hypot(XX-236,YY-(base-70))/62)**2); sc.paint(glow*.22,ACID)
    jar(sc,236,base,104,156,1); jazz(sc,Tf(236,base-62,.62),ACID,3.8,1.3)
    jar(sc,330,base,72,122,0); 
    # B-side: empty jar with mirrored label
    t=Image.new('L',(60*S,30*S)); ImageDraw.Draw(t).text((30*S,15*S),"B-Side",font=font('d',14),fill=255,anchor='mm'); t=t.transpose(Image.FLIP_LEFT_RIGHT)
    sc.rr((300,base-62,360,base-34),3,(38,18,58)); sc.im.paste(Image.new('RGB',t.size,(190,150,225)),(300*S,int((base-63)*S)),t)
    # shelf plank with groove grain
    sc.d.rectangle((0,base*S+S,W*S,(base+13)*S),fill=(44,20,68)); sc.line([(0,base+1),(375,base+1)],PUR,1.6,.4)
    for i in range(3): sc.line([(x,base+4.5+i*3+math.sin(x*.05+i*2)*.9) for x in range(0,376,5)],(84,42,126),.8)
    sc.text(14,238,"Smooth Jazzmodeus",'d',21,ACID,glow=.2)
    sc.text(14,267,"Adds a sleazy sax to free scratch",'6',17,BONE)
    sc.line([(14,293),(361,293)],DPUR,1)
    sc.circ(20,306,5,None,ACID,2); sc.text(31,306,"Scratch with it",'7',15,BONE,'lm')
    sc.text(361,306,"Wheel to browse",'6',15,DIM,'rm')
    return sc.done()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(3) as p: fs=[p.submit(f) for f in(s1,s2,s3)]; A=[f.result() for f in fs]
    for i,a in enumerate(A,1): a.resize((W*3,H*3),Image.LANCZOS).save(f's{i}.png'); a.resize((W,H),Image.BOX).save(f't{i}.png')
    G=36; w=W*3; hw=(w-G)//2; hh=round(hw*H/W); cap=64
    c=Image.new('RGB',(w+2*G,G+H*3+cap+hh+cap+10),(30,24,38)); d=ImageDraw.Draw(c); f=ImageFont.truetype('barlow-condensed-latin-600-normal.woff',34)
    def put(a,x,y,ww,h,t):
        q=a.resize((ww,h),Image.LANCZOS); m=Image.new('L',(ww*2,h*2)); ImageDraw.Draw(m).rounded_rectangle((0,0,ww*2-1,h*2-1),24,fill=255); c.paste(q,(x,y),m.resize((ww,h)))
        d.text((x+4,y+h+10),t,font=f,fill=(225,214,238))
    put(A[0],G,G,w,H*3,"1. Spin backwards to drag Disco Inferna out of the groove")
    y=G+H*3+cap; put(A[1],G,y,hw,hh,"2. Scratch battle with Yodelzebub"); put(A[2],G+hw+G,y,hw,hh,"3. Your shelf of caught demons")
    import os; c.save('mockup.png')
    t=Image.new('RGB',(W*3+20,H))
    for i in range(3): t.paste(Image.open(f't{i+1}.png'),(i*(W+10),0))
    t.save('true.png')
