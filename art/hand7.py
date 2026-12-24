from PIL import Image,ImageDraw,ImageFont
from m import *
from p import *
from scipy.ndimage import gaussian_filter as gf
import banish2 as bn
RAMP=[(0,(46,18,30)),(.22,(104,48,46)),(.45,(166,92,72)),(.66,(214,142,108)),(.84,(240,184,146)),(1,(255,222,190))]
def skin(sc,parts,creases,nails,k,warm=(),veins=(),L=(-.42,-.62,.66)):
    """parts: (points,radii,z,flat). Smooth-shaded skin from a height map."""
    Hh=np.full((H*S,W*S),-1e3,np.float32)
    for pts,rs,zs,fl in parts:
        for x,y,r,z in ch(pts,rs,zs):
            x0,x1=max(0,int((x-r)*S)),min(W*S,int((x+r)*S)+2); y0,y1=max(0,int((y-r)*S)),min(H*S,int((y+r)*S)+2)
            if x0>=x1 or y0>=y1: continue
            d=r*r-(XX[y0:y1,x0:x1]-x)**2-(YY[y0:y1,x0:x1]-y)**2
            np.maximum(Hh[y0:y1,x0:x1],np.where(d>0,z+fl*np.sqrt(np.maximum(d,0)),-1e3),out=Hh[y0:y1,x0:x1])
    M=Hh>-500; D=edt(~M)/S
    # contact shadow on the vinyl
    q_=np.roll(M*1.,(int(4*S),int(3*S)),(0,1)); q_[:int(4*S)]=0; q_[:,:int(3*S)]=0; sh=gf(q_[::3,::3],5); sh=np.asarray(Image.fromarray(sh.astype('f4')).resize((W*S,H*S),Image.BILINEAR)); sc.paint(sh*.75*~M,(3,1,6)); 
    G=np.asarray(sc.gl).copy(); G[M]=0; sc.gl.paste(Image.fromarray(G))
    base=np.where(M,Hh,0); w=gf(M*1.,1.6*S*k)+1e-3
    h=gf(base,1.0*S*k)/np.maximum(gf(M*1.,1.0*S*k),1e-3)
    gy,gx=np.gradient(h); gx*=S;gy*=S; n=np.sqrt(gx*gx+gy*gy+1)
    l=(-gx*L[0]-gy*L[1]+L[2])/n
    # creases between fingers: lower than the surroundings
    ao=np.clip((gf(base,2.6*S*k)/np.maximum(gf(M*1.,2.6*S*k),1e-3)-h)*.16,0,.4)
    v=.12+.8*np.clip(l,0,1)-ao
    line=np.zeros_like(v)
    for pts,wd,a in creases+list(veins):
        im=Image.new('L',(W*S,H*S)); ImageDraw.Draw(im).line([(x*S,y*S) for x,y in spline(pts,False)],fill=255,width=max(1,int(wd*S)))
        q=gf(np.asarray(im)/255.,wd*S*.45); line+=q*a; v+=np.roll(q,(int(wd*S*.9),int(wd*S*.7)),(0,1))*max(0,a)*.35
    v=np.clip(v-line,0,1)
    ks=[a for a,_ in RAMP]; rgb=np.stack([np.interp(v,ks,[c[i] for _,c in RAMP]) for i in range(3)],-1)
    for x,y,r,a in warm:                      # pinker knuckles and fingertips
        g=np.exp(-((XX-x)**2+(YY-y)**2)/r**2)[...,None]*a; rgb=rgb*(1-g)+g*rgb*np.array([1.06,.78,.76])
    for (x,y),(rx,ry),an in nails:
        c,s=math.cos(an),math.sin(an); u=((XX-x)*c+(YY-y)*s)/rx; t=(-(XX-x)*s+(YY-y)*c)/ry; q=np.abs(u)**2.6+np.abs(t)**2.6
        m=np.clip((1-q)*6,0,1)[...,None]; e=np.clip(1-np.abs(q-1.05)*4,0,1)[...,None]
        col=np.array([244,190,170])*(.72+.35*np.clip(l,0,1))[...,None]+np.clip(1-((u+.15)**2*3+(t+.35)**2*9),0,1)[...,None]*55
        rgb=rgb*(1-m)+col*m; rgb=rgb*(1-.38*e*(1-m))
    # neon spill: violet from the city on the lit edge, acid off the portal
    di=edt(M)/S; rim=np.clip(1-di/2.0,0,1)*M
    rgb+=(rim*np.clip(-(gx*-.2+gy*-1)/n*1+.0,0,1)*0)[...,None]
    up=np.clip(gy/n,0,1)*rim; rt=np.clip(-gx/n,0,1)*rim
    rgb+=up[...,None]*np.array([90,30,150])*.9+rt[...,None]*np.array([150,20,120])*.7
    A=np.clip((di-.0)*S*.9,0,1)*M
    im=Image.fromarray(np.clip(rgb,0,255).astype('u1')); sc.im.paste(im,(0,0),Image.fromarray((A*255).astype('u1')))
Z=.78
def rest(sc,dx=0,dy=0):
    k=.41*Z
    T=lambda X,Y:(122+dx+(66-(X-198)*.41)*Z,266+dy+(-37+(Y-240)*.375)*Z)
    Q=lambda *p:[T(*q) for q in p]; r=lambda *v:[q*k for q in v]
    P_=[ (Q((400,402),(480,450),(600,515),(840,640)),r(66,62,67,86),r(-2,4,2,0),.68),
         
         (Q((300,352),(360,400),(440,440)),r(34,52,58),r(14,14,6),.62),
         (Q((345,322),(395,372),(460,430)),r(33,46,56),r(18,18,6),.62),
         (Q((388,312),(425,355),(475,420)),r(30,42,54),r(16,16,6),.62),
         (Q((422,318),(452,352),(490,410)),r(26,36,50),r(10,10,4),.62),
         # fingers, little finger first
         (Q((343,233),(383,266),(424,316)),r(15.5,18.5,25),r(4,14,3),.85),
         (Q((266,207),(322,247),(390,312)),r(17,20.5,29),r(6,20,8),.85),
         (Q((214,202),(272,250),(345,322)),r(18,22,31),r(8,23,10),.85),
         (Q((198,240),(240,291),(300,350)),r(18,22,32),r(8,21,6),.85),
         (Q((209,368),(246,398),(306,432),(372,440)),r(20,25,37,50),r(2,8,6,-6),.8)]
    cr=[]
    for (a,b),n_ in (((254,234),(-.62,.78)),((299,232),(-.62,.78)),((222,268),(-.72,.7)),((368,253),(-.6,.8))):
        for o in(-7,0,7): 
            c=(a+o*.75,b+o*.7); cr.append((Q((c[0]+15*.72,c[1]-15*.7),(c[0]+2,c[1]+2),(c[0]-15*.72,c[1]+15*.7)),1.0*k*2.0,.17 if o else .24))
    for a,b in((236,392),): cr+=[(Q((a+o+6,b-19),(a+o,b),(a+o-10,b+17)),1.8*k,.18) for o in(-5,4)]
    for a,b in((302,346),(346,318),(390,308)): cr.append((Q((a+14,b-10),(a+4,b+3),(a-9,b+13)),2.4*k,.09))
    for a,b,c in(((318,362),(380,405),(440,436)),((362,334),(410,380),(462,426)),((404,322),(440,364),(484,414))): cr.append((Q(a,b,c),5*k,-.09))
    vn=[(Q((342,360),(372,372),(398,402),(440,410)),4.5*k,-.07),(Q((398,402),(420,440),(470,470)),4*k,-.06),(Q((520,440),(600,500),(700,540)),5*k,-.05)]
    na=[(T(206,192),(9*k,11.5*k*.92),.72),(T(257,200),(8.4*k,10.5*k*.92),.62),(T(189,231),(8.6*k,11.5*k*.92),.85),(T(336,226),(7.4*k,9.5*k*.92),.6),(T(199,361),(9.5*k,12.5*k*.92),-.62)]
    wm=[(*T(300,346),13*1,.55),(*T(346,318),12,.55),(*T(390,308),11,.5),(*T(254,236),7,.4),(*T(222,268),7,.4),(*T(200,240),8,.35),(*T(215,204),8,.35)]
    skin(sc,P_,cr,na,.66,wm,vn); cuff(sc,T(516,470),T(704,576),30*Z,9)
TIP2=(206,46)
def draw(sc,tx,ty):
    # the same arm, raised: it comes from the right too
    ox,oy=tx,ty; sy=lambda y:6+(y-6)*.44 if y<86 else y-44.8
    t=lambda *p:[(ox-x*Z,oy+sy(y)*Z) for x,y in p]
    P_=[(t((36,138),(48,160),(84,222),(128,320),(172,420)),[21,19.5,22.5,29,33],[1,2,0,0,0],.7),
        (t((24,100),(36,140)),[13.5,19],[6,2],.62),(t((37,102),(42,140)),[13,18],[6,2],.62),(t((49,108),(47,140)),[11.5,17],[5,2],.62),(t((59,117),(52,144)),[9.5,16],[2,1],.62),
        (t((60,108),(60,119)),[7,8],[-3,1],.8),(t((50,98),(50,110)),[7.8,8.8],[-2,3],.8),(t((38,91),(38,104)),[8.2,9.4],[-1,4],.8),
        (t((1,6),(9,44),(21,86),(27,108)),[6.4,8.3,10.6,13],[8,11,8,1],.85),
        (t((9,92),(6,108),(14,128),(32,146)),[6.2,7.8,10,15],[1,3,3,-3],.85)]
    cr=[(t((x+7,y-2),(x,y+.8),(x-7,y+1.5)),.8,.2) for x,y in((8,42),(9,45),(4.5,24),(5,26.3))]
    cr+=[(t((x-3,109),(x-1,113),(x-3,118)),.8,.1) for x in(9,11)]
    cr+=[(p,2,-.08) for p in(t((38,104),(42,122),(46,144)),t((50,110),(50,126),(49,146)),t((26,104),(34,122),(42,142)))]
    vn=[(t((42,128),(50,150),(62,182)),1.9,-.06)]
    na=[(t((0,5.2))[0],(4.6,3.5),-1.35),(t((8,91.5))[0],(3.2,4),-.1)]
    wm=[(*t((24,100))[0],9,.5),(*t((38,103))[0],8,.5),(*t((50,109))[0],8,.5),(*t((60,118))[0],7,.45),(*t((1,6))[0],8,.35),(*t((9,44))[0],7,.35),(*t((6,106))[0],7,.3)]
    P_=[(a,[q*Z for q in b],[q*Z for q in c],f) for a,b,c,f in P_]; na=[(a,(b[0]*Z,b[1]*Z),c) for a,b,c in na]; wm=[(a,b,c*Z,d) for a,b,c,d in wm]
    skin(sc,P_,cr,na,.66,wm,vn); cuff(sc,(ox-69*Z,oy+154*Z),(ox-117*Z,oy+248*Z),28*Z,9)
def cuff(sc,a,b,hw,cl=19):
    """white shirt cuff at a, dark jacket sleeve running on towards b and off the screen"""
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n;dy/=n
    X=XX-a[0];Y=YY-a[1]; s=X*dx+Y*dy; c=-X*dy+Y*dx
    global_im=np.asarray(sc.im).astype('f4').copy(); gl=np.asarray(sc.gl).copy()
    L=np.array([-.42,-.62,.66])
    def tube(s0,s1,w,slope,bow,ramp,gloss):
        ww=w+slope*np.maximum(s-s0,0); u=c/ww; q=s+bow*(u*u-1)          # bowed hem, as it wraps the wrist
        ins=np.minimum(np.minimum(q-s0,s1-q),(1-np.abs(u))*ww); al=np.clip(ins*S*.9,0,1)
        nz=np.sqrt(np.clip(1-u*u,0,1)); l=np.clip(u*(-dy*L[0]+dx*L[1])+nz*L[2],0,1)
        fold=.05*np.sin(s*.33+u*2.6)+.035*np.sin(s*.17-u*4)
        v=np.clip(.1+.95*l+fold*gloss-.45*np.clip(1-(q-s0)/1.3,0,1)*.6,0,1)
        col=np.stack([np.interp(v,[0,.5,1],[r[i] for r in ramp]) for i in range(3)],-1)
        return al,col,q,u
    # soft shadow the cuff drops on the wrist
    sh=np.clip(1-np.abs(s-0)/7,0,1)*(np.abs(c)<hw*.93)*(s<4)*.24
    skinm=(global_im[...,0]>70)&(global_im[...,0]>global_im[...,2]*1.05)&(gl.sum(-1)==0)
    global_im*=(1-sh*skinm)[...,None]
    out=[]
    al,col,q,u=tube(0,cl+8,hw,.05,5,[(92,78,132),(196,186,222),(255,252,255)],.8)
    st=np.exp(-((q-1.6)/.35)**2)*.28; col*=(1-st)[...,None]
    out.append((al,col))
    al,col,q,u=tube(cl,600,hw+4,.09,6,[(7,4,14),(22,14,40),(62,42,100)],.8)
    rim=np.clip(1-np.abs(q-cl-.9)/1.1,0,1)[...,None]; col=col*(1-rim)+np.array([176,74,255])*rim
    ed=np.clip(1-(1-np.abs(u))*hw/1.6,0,1)[...,None]*.8; col=col*(1-ed)+np.array([150,60,235])*ed
    out.append((al,col))
    for al,col in out: global_im=global_im*(1-al[...,None])+col*al[...,None]; gl[al>.5]=0
    # gold button on the cuff
    bx,by=a[0]+dx*4.6-dy*hw*-.28,a[1]+dy*4.6+dx*hw*-.28; d=np.hypot(XX-bx,YY-by); m=np.clip((2.2-d)*S*.8,0,1)[...,None]
    g=np.clip(.72-((XX-bx)*.5+(YY-by)*.75)/4.2,0,1)[...,None]; col=np.array([130,70,20])*(1-g)+np.array([255,226,130])*g
    global_im=global_im*(1-m)+col*m
    sc.im.paste(Image.fromarray(np.clip(global_im,0,255).astype('u1'))); sc.gl.paste(Image.fromarray(gl))
RED=(255,34,48); SX,SY,SR=187.5,161,110
def scene():
    sc=Scr(); city(sc,0); sc.paint(np.exp(-(np.hypot(XX-CX,(YY-120))/95)**2)*.2,ACID); deck(sc); disc(sc,rot=.5); vortex(sc)
    armb(sc,[(140,142),(98,120),(66,142)],11,14); armb(sc,[(224,142),(266,118),(300,140)],11,14)
    inferna(sc,Tf(CX,84,.62),ACID,None,False,3.9,1.35,ex=([torso(130)],[])); sc.line(arcp(.27,-172,-8),ACID,2.6,.9)
    dhand(sc,66,146,.95,1,.12); dhand(sc,302,144,.95,-1,.12); tonearm(sc,po(.66,-24)); return sc
def path():
    c=[(SX+SR*math.cos(t),SY+SR*math.sin(t)) for t in np.linspace(-math.pi/2,1.5*math.pi,121)]
    v=[(SX+SR*math.cos(math.radians(-90+144*i)),SY+SR*math.sin(math.radians(-90+144*i))) for i in range(6)]
    for a,b in zip(v,v[1:]): c+=[(a[0]+(b[0]-a[0])*u/24,a[1]+(b[1]-a[1])*u/24) for u in range(1,25)]
    return c
def symbol(sc,n,fade):
    p=path()[:n]; q=12
    for i in range(0,len(p)-1,q):
        u=1-(i/max(1,len(p))) if fade else 0; k=1-.6*u
        sc.line(p[i:i+q+1],tuple(int(c*k) for c in RED),5.5,.8*k)
        sc.line(p[i:i+q+1],tuple(int(c*k) for c in(255,120,110)),1.8,0)
    return p[-1]
def hud(im):
    d=ImageDraw.Draw(im); f=ImageFont.truetype('barlow-condensed-latin-700-normal.woff',17*S)
    d.text((10*S,5*S),'You',font=f,fill=(255,255,255)); d.text((10*S,25*S),'Demon',font=f,fill=(255,255,255)); d.text((334*S,5*S),'CRACK',font=f,fill=(255,60,140))
    for i in range(8): d.rectangle([(67+i*10)*S,10*S,(74+i*10)*S,19*S],fill=ACID)
    for i in range(10): d.rectangle([(67+i*10)*S,30*S,(74+i*10)*S,39*S],fill=(255,45,140) if i<7 else (70,16,44))
    for x0,x1 in((10,22),(345,363)): d.rectangle([x0*S,(52 if x0<99 else 28)*S,x1*S,(183 if x0<99 else 163)*S],outline=(240,230,255),fill=(12,5,20),width=2*S)
    d.rectangle([12*S,120*S,20*S,181*S],fill=ACID); return im
def job(i):
    sc=scene()
    if i==0: rest(sc)
    if i==1:
        x,y=symbol(sc,121+24*2+13,True); draw(sc,x,y-4)
    if i==2: symbol(sc,999,False); rest(sc)
    return hud(sc.done())
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(3) as q: B=list(q.map(job,range(3)))
    t=Image.new('RGB',(W*6+40,H*2),(12,8,18)); u=Image.new('RGB',(W*3+20,H))
    for i,a in enumerate(B): t.paste(a.resize((W*2,H*2),Image.LANCZOS),(i*(W*2+20),0)); u.paste(a.resize((W,H),Image.BOX),(i*(W+10),0))
    t.save('hand-mockup4.png'); u.save('h1x.png')
