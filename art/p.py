from m import *
from scipy.ndimage import map_coordinates, gaussian_filter
import random, os
CX,HY,F,A,V0=182,95,350,325.5,2.5
def pl(u,w): v=V0+w; return CX+F*u/v, HY+A/v
def po(r,t): t=math.radians(t); return pl(r*math.cos(t),r*math.sin(t))
_v=A/np.maximum(YY-HY,1); PU=(XX-CX)*_v/F; PW=_v-V0; PR=np.hypot(PU,PW); PT=np.arctan2(PW,PU)
def arcp(r,a,b,n=60): return [po(r,t) for t in np.linspace(a,b,n)]
def city(sc,tint):
    rnd=random.Random(5)
    g=np.exp(-((YY-150)/70)**2); sc.paint(g*.55,(70,18,110))
    for lay,(n,c,wc) in enumerate(((13,(34,14,58),(96,48,150)),(9,(22,9,40),(150,70,215)))):
        for i in range(n):
            w=rnd.uniform(24,40)+lay*12; x=i*375/n+rnd.uniform(-8,8)-8; mid=abs(x+w/2-187)/187
            t=rnd.uniform(60,100)-mid*(70+lay*25)+lay*18
            sc.d.rectangle([v*S for v in(x,t,x+w,190)],fill=c); sc.line([(x,190),(x,t),(x+w,t),(x+w,190)],tuple(int(v*1.7) for v in c),.7)
            for yy in np.arange(t+6,185,7):
                for xx in np.arange(x+4,x+w-4,6):
                    if rnd.random()<.33: sc.d.rectangle([v*S for v in(xx,yy,xx+2.6,yy+3.4)],fill=tuple(int(v*rnd.uniform(.45,1)) for v in(wc if rnd.random()<.85 else PINK)))
    def sign(x,y,t,c,sz=13):
        h=len(t)*sz*.92+7; sc.rr((x-8,y,x+8,y+h),3,(16,6,28),c,1.3,.5)
        for i,ch in enumerate(t): sc.text(x,y+4+sz*.46+i*sz*.92,ch,'8',sz,c,'mm',.6)
    sign(20,72,"VINYL",PINK); sign(305,22,"DISCO",(190,90,255)); sign(62,72,"OPEN",(190,90,255),11)
def deck(sc):
    q=[(-30,320),(38,181),(327,181),(400,320)]
    sc.poly(q,(20,12,30)); sc.line([(38,181),(327,181)],PUR,1.6,.5); sc.line([(38,181),(-30,320)],PUR,1.2,.3); sc.line([(327,181),(400,320)],PUR,1.2,.3)
    for y0,r in((1.12,(30,18,46)),(1.07,(8,5,13))): sc.poly(arcp(y0,0,360,120),r)
    for i in range(72): 
        a,b=po(1.115,i*5),po(1.075,i*5); sc.line([a,b],(150,80,220) if i%3 else ACID,1.0,.2)
def disc(sc,cen=ACID,rot=0,warp=.03):
    m=PR<1; sc.paint(m*1.,(10,5,17))
    f=PR*F/V0+4*warp/.03*np.exp(-((PR-.3)/.22)**2)*np.sin(PT*3+PR*12)
    sp=4.6; g=iso(f,sp,1.0)*m
    sh=np.clip(np.cos(2*(PT-rot)),0,1)**8; near=np.exp(-(PR/.42)**2)
    sc.paint(g*.8,DPUR); sc.paint(g*sh*.85,PUR,.25); sc.paint(g*np.clip(near*1.3,0,1),cen,.6)
    for b in(.55,.8): sc.paint((np.abs(PR-b)<.013)*1.,(6,3,11))
    sc.line(arcp(1,0,360,160),PUR,1.8,.6)
def vortex(sc,c=ACID):
    sc.poly(arcp(.27,0,360),(2,10,0)); 
    for r,w in((.27,2.2),(.34,1.2)): sc.line(arcp(r,0,360),c,w,.8)
def solid(sc,parts,pal,outline=(8,3,12),ow=1.6,L=(-.45,-.6,.65),rimc=None,glow=0):
    """parts: list of circle lists (x,y,r,z). Toon-shaded volume."""
    Hh=np.full((H*S,W*S),-1e3,np.float32)
    for p in parts:
        for x,y,r,z in p:
            x0,x1=max(0,int((x-r)*S)),min(W*S,int((x+r)*S)+2); y0,y1=max(0,int((y-r)*S)),min(H*S,int((y+r)*S)+2)
            if x0>=x1 or y0>=y1: continue
            d=r*r-(XX[y0:y1,x0:x1]-x)**2-(YY[y0:y1,x0:x1]-y)**2
            np.maximum(Hh[y0:y1,x0:x1],np.where(d>0,z+np.sqrt(np.maximum(d,0)),-1e3),out=Hh[y0:y1,x0:x1])
    M=Hh>-500; D=edt(~M)/S; sc.paint((D<ow)*1.,outline)
    h=gaussian_filter(np.where(M,Hh,0),2.2); gy,gx=np.gradient(h); gx*=S;gy*=S
    n=np.sqrt(gx*gx+gy*gy+1); l=(-gx*L[0]-gy*L[1]+L[2])/n
    l=gaussian_filter(l,1.5)
    st=lambda t:np.clip((l-t)*14+.5,0,1)*M
    sc.paint(M*1.,pal[0]); sc.paint(st(.28),pal[1]); sc.paint(st(.72),pal[2])
    gy,gx=np.gradient(np.where(M,Hh,Hh)); cr=(np.hypot(gx,gy)*S>4.2)&M&(edt(M)/S>1.6)
    sc.paint(gaussian_filter(cr*1.,1.2)*.8,pal[0] if rimc is None else outline)
    if rimc:
        D=edt(M)/S; sc.paint(np.clip((1.7-D)*3,0,1)*M*np.clip(.55-(-gx*L[0]*S)/n,0.25,1),rimc,glow)
def ch(pts,rs,zs):
    c=spline(pts,False,56); n=len(c); t=np.linspace(0,1,n); k=np.linspace(0,1,len(rs))
    R=np.interp(t,k,rs); Z=np.interp(t,k,zs); return [(x,y,r,z) for (x,y),r,z in zip(c,R,Z)]
SK=((92,44,92),(190,112,120),(240,172,150))
def myhand(sc,dx=0,dy=0):
    o=lambda p:[(x+dx,y+dy) for x,y in p]
    # jacket sleeve + frilly cuff
    sc.poly(spline(o([(20,350),(28,318),(50,296),(88,312),(98,350)])),(26,12,44)); sc.line(spline(o([(20,350),(28,318),(48,297)]),False),PUR,1.6,.4)
    parts=[ch(o([(70,318),(94,290),(116,272)]),[21,22,21],[0,2,4]),ch(o([(92,300),(118,284),(134,268)]),[17,17,13],[0,3,3]),
      ch(o([(98,268),(100,244),(116,229)]),[9.5,8,6],[4,6,0]),
      ch(o([(110,262),(120,231),(142,217)]),[10.5,8.8,6.6],[6,9,1]),
      ch(o([(122,261),(140,229),(165,217)]),[11,9,6.8],[7,11,2]),
      ch(o([(131,268),(155,239),(181,230)]),[11,9,6.8],[7,11,2]),
      ch(o([(110,296),(142,291),(166,274)]),[13,10,7],[4,7,2])]
    solid(sc,parts,SK,rimc=(255,120,235),glow=.12)
    for x,y,a in((115,229,-.75),(142,216,-.45),(165,216.5,-.35),(181,229.5,-.3),(165,273,-.7)):
        x+=dx;y+=dy; T=Tf(x+1,y-.8,1,a); e=[T(4.3*math.cos(t),3.0*math.sin(t)) for t in np.linspace(0,6.283,24)]; sc.poly(e,(252,214,205)); 
    # ring
    T=Tf(134+dx,238+dy,1,-1.0); sc.line([T(-0,-8),T(2,0),T(0,8)],(255,214,90),3,.25); sc.circ(*T(2,-2),2.6,BONE,glow=.5)
    # white dress cuff, then jacket sleeve
    q=lambda p:spline(o(p),False)
    sc.poly(q([(44,284),(62,297),(82,309),(106,318)])+q([(98,336),(72,326),(50,312),(32,298)]),BONE)
    sc.poly(q([(38,291),(56,305),(77,317),(102,327)])+q([(98,336),(72,326),(50,312),(32,298)]),(188,168,214))
    sc.line(q([(44,284),(62,297),(82,309),(106,318)]),(70,40,100),1.4)
    sc.poly(q([(30,293),(48,309),(70,323),(100,334)])+o([(100,360),(0,360),(0,320)]),(24,12,40)); sc.line(q([(30,293),(48,309),(70,323),(100,334)]),PUR,1.8,.5)
    sc.circ(66+dx,307+dy,3.2,(255,214,90),(120,70,20),.8,.3)
def dhand(sc,cx,cy,k,s,rot,pose='reach'):
    T=Tf(cx,cy,k,rot*s); t=lambda pts:[T(s*x,y) for x,y in pts]
    pal=((8,20,4),(26,56,8),(70,120,14)); fs=[]; cl=[]
    if pose=='reach':
        F_=[[(-13,-3),(-28,-20),(-36,6)],[(-5,-8),(-12,-32),(-17,4)],[(5,-8),(7,-33),(5,8)],[(13,-3),(26,-24),(26,8)],[(16,8),(36,6),(40,24)]]
        C=[(-32,30),(-15,32),(6,36),(23,34),(36,42)]
    else:
        F_=[[(-10,-10),(-20,-26),(-30,-34)],[(-14,-4),(-30,-14),(-43,-18)],[(-14,4),(-32,0),(-46,0)],[(-12,11),(-26,15),(-38,17)],[(4,-14),(0,-30),(-8,-42)]]
        C=[(-42,-34),(-58,-16),(-61,6),(-51,24),(-20,-50)]
    par=[ch([T(0,4),T(0,8)],[17*k,16*k],[0,0])]
    for f in F_: par.append(ch(t(f),[8*k,7.4*k,5.4*k],[2,14*k,18*k]))
    solid(sc,par,pal,(4,8,2),1.8,rimc=ACID,glow=.5)
    for f,c in zip(F_,C):
        a=np.array(T(s*f[2][0],f[2][1]));b=np.array(T(s*c[0],c[1])); d=b-a; n=np.array([-d[1],d[0]])/(np.hypot(*d)+1e-6)*4.6*k
        m=a+d*.45; p=[tuple(a+n),tuple(m+n*.8),tuple(b),tuple(m-n*.5),tuple(a-n),tuple(a-d*.15)]
        sc.poly([tuple(np.array(q)+(np.array(q)-a-d*.4)*.18) for q in p],(6,12,4)); sc.poly(p,BONE,.25)
def armb(sc,pts,r0,r1):
    c=spline(pts,False); n=len(c); body(sc,Tf(0,0,.7),[],[[(x,y,r0+(r1-r0)*i/n) for i,(x,y) in enumerate(c)]],[],ACID,3.6,1.2)
def tonearm(sc,tip):
    px,py=338,212
    sc.poly([(px+18*math.cos(a),py+8*math.sin(a)) for a in np.linspace(0,6.3,40)],(38,22,58)); sc.line([(px+18*math.cos(a),py+8*math.sin(a)) for a in np.linspace(0,6.3,40)],PUR,1.2,.3)
    sc.circ(px,py-6,7,(70,44,100),BONE,1)
    c=[(px+5,py-20),(px,py-6),(px-10,py+22),(tip[0]+6,tip[1]-6)]
    sc.line(c,(8,4,12),6); sc.line(c,(200,185,225),3); 
    T=Tf(tip[0]+4,tip[1]-6,1,-.35); sc.poly([T(-9,-4),T(8,-5),T(8,5),T(-9,4)],BONE,.1); sc.poly([T(-9,-4),T(-3,-4.4),T(-3,4.4),T(-9,4)],PINK,.4)
def torso(y0,cx=CX): return spline([(cx-24,y0-8),(cx-58,y0+8),(cx-46,y0+34),(cx-20,y0+62),(cx-27,y0+88),(cx,y0+95),(cx+27,y0+88),(cx+20,y0+62),(cx+46,y0+34),(cx+58,y0+8),(cx+24,y0-8)])
def bar(sc,x,y0,y1,val,crack):
    sc.rr((x-9,y0,x+9,y1),9,(14,6,24),(214,196,238),1.6)
    n=16; h=(y1-y0-10)/n
    for i in range(n):
        t=(i+.5)/n; y=y1-5-(i+1)*h; on=t<val; c=PINK if t>crack else ACID
        sc.rr((x-5,y+.9,x+5,y+h-.9),1.6,c if on else tuple(int(v*.22+14) for v in c),glow=.5 if on else 0)
def p1():
    sc=Scr(); city(sc,0); sc.paint(np.exp(-(np.hypot(XX-CX,(YY-120))/95)**2)*.2,ACID); deck(sc); disc(sc,rot=.5); vortex(sc)
    armb(sc,[(140,142),(98,120),(66,142)],11,14); armb(sc,[(224,142),(266,118),(300,140)],11,14)
    inferna(sc,Tf(CX,84,.62),ACID,None,False,3.9,1.35,ex=([torso(130)],[]))
    sc.line(arcp(.27,-172,-8),ACID,2.6,.9)
    # lasso of groove: fingers -> waist
    for i,c in enumerate((PINK,BONE,PINK)):
        y=192+i*4.5; w=20+abs(i-.3)*.6
        sc.line([(CX+w*math.cos(t),y+4.5*math.sin(t)) for t in np.linspace(math.pi,0,30)],c,1.8,.6)
        sc.line(spline([(CX-w,y),(166-i,212+i*2),(180,229)],False),c,1.8,.6)
    dhand(sc,66,146,.95,1,.12); dhand(sc,302,144,.95,-1,.12)
    # arrow in the plane, reverse spin
    a=arcp(.8,-86,-30); sc.line(a,BONE,3.4,.35); sc.poly([po(.9,-32),po(.7,-32),po(.8,-17)],BONE,.35)
    tonearm(sc,po(.62,8)) if 0 else None
    myhand(sc)
    sc.text(12,6,"Pull!",'d',31,ACID,glow=.3); 
    bar(sc,354,40,170,.66,.75); sc.text(354,28,"CRACK",'7',13,PINK,'mm')
    return sc.done()
def words(sc,ws):
    N=1200; tx={}
    for w,th,rad,sz,c,gl,inw in ws:
        t=Image.new('L',(N,N)); f=ImageFont.truetype('barlow-condensed-latin-800-normal.woff',sz)
        wd=[f.getlength(k)+5 for k in w]; tot=sum(wd); pos=-tot/2
        for k,q in zip(w,wd):
            off=(pos+q/2)/(rad*N/2)*(1 if inw else -1); a=math.radians(th)+off; pos+=q
            g=Image.new('L',(260,260)); ImageDraw.Draw(g).text((130,130),k,font=f,fill=255,anchor='mm')
            # texture: x right, y toward viewer. glyph up = toward centre (inw) or outward
            deg=math.degrees(a); g=g.rotate(deg+90 if inw else deg-90,Image.BICUBIC)
            x=N/2+rad*N/2*math.cos(a);y=N/2-rad*N/2*math.sin(a); t.paste(255,(int(x-130),int(y-130)),g)
        al=map_coordinates(np.array(t,np.float32)/255,[N/2-PW*N/2,N/2+PU*N/2],order=1)*(PR<1.0)
        sc.paint(al,c,gl)
def p2():
    sc=Scr(); city(sc,0); sc.paint(np.exp(-(np.hypot(XX-CX,(YY-120))/95)**2)*.2,ACID); deck(sc); disc(sc,rot=2.4,warp=.045)
    # needle's glowing groove
    sc.line(arcp(.66,-100,-8),PINK,1.4,.6); 
    words(sc,[("MY",-52,.74,215,PINK,.7,True),("OFF",38,.76,180,(205,150,255),.3,False),("GET",160,.76,180,(205,150,255),.3,False)])
    vortex(sc)
    armb(sc,[(138,146),(88,156),(107,98)],11,11); armb(sc,[(226,146),(277,158),(257,102)],11,11)
    yodel(sc,Tf(CX,90,.60,.07),ACID,None,3.9,1.35,ex=([torso(132)],[]))
    sc.line(arcp(.27,-172,-8),ACID,2.6,.9)
    dhand(sc,113,88,.72,-1,0,'ears'); dhand(sc,251,93,.72,1,0,'ears')
    tonearm(sc,po(.66,-24)); myhand(sc,-8,4)
    # chant strip
    f8=font('d',18)
    for x,y,w,st in((12,6,"Get",0),(50,6,"off",0),(12,29,"my",1),(50,29,"record",2)):
        c=((160,128,200),PINK,ACID)[st]; sc.text(x,y,w,'d',18,c,glow=.35 if st else 0)
        if st==1: sc.line([(x,54),(x+f8.getlength(w)/S,54)],PINK,2.4,.5)
    return sc.done()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(2) as p: B=[f.result() for f in [p.submit(p1),p.submit(p2)]]
    for i,a in enumerate(B,1): a.resize((W*3,H*3),Image.LANCZOS).save(f'p{i}.png')
    G=36;w=W*3;h=H*3;cap=64
    c=Image.new('RGB',(w+2*G,G+2*(h+cap)+10),(30,24,38)); d=ImageDraw.Draw(c); f=ImageFont.truetype('barlow-condensed-latin-600-normal.woff',36)
    m=Image.new('L',(w*2,h*2)); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),24,fill=255); m=m.resize((w,h))
    for i,(a,t) in enumerate(zip(B,("1. Tug of war: haul Disco Inferna out before the record cracks","2. Backwards chant: scratch the words in, last one first"))):
        y=G+i*(h+cap); c.paste(a.resize((w,h),Image.LANCZOS),(G,y),m); d.text((G+4,y+h+9),t,font=f,fill=(225,214,238))
    c.save('sheet.png')
    t=Image.new('RGB',(W*2+10,H)); [t.paste(a.resize((W,H),Image.BOX),(i*(W+10),0)) for i,a in enumerate(B)]; t.save('true2.png')
