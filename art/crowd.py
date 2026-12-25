"""The audience: flat, faceless, colourful people, drawn from scratch. Unit = half a head width."""
from PIL import Image,ImageDraw
import math,random
SH=[(150,52,226),(104,40,176),(62,30,112),(236,46,138),(168,32,104),(32,20,54),(164,226,44),(186,84,255),(228,40,70),(84,34,150)]
SK=[(246,196,184),(228,164,152),(188,120,112),(134,78,88),(94,52,70)]          # real skin tones under purple club light
HR=[(30,16,40),(20,12,32),(70,30,96),(48,22,52),(24,12,30)]
DYE=[(255,60,150),(172,72,255),(176,240,48)]
Q=12; BW,BH=8.4,16; OX,OY=4.2,4.0          # sprite size and head centre, in units
def person(rnd,s,k,dim):
    sk=rnd.randrange(5); hc=rnd.choice([0,1,2,3,0] if sk<2 else [0,4,1,0]); ty=rnd.choice([0,0,1,1,2,3,3,4,5,6,7]); sh=rnd.choice(SH); S_,H_=SK[sk],HR[hc]
    if rnd.random()<.24: H_=rnd.choice(DYE)
    if ty==4: H_=rnd.choice([(104,40,176),(168,32,104),(48,26,92)])
    if ty==2 and H_ not in DYE: H_=HR[rnd.choice([0,2])]
    f=lambda c:tuple(int(v*dim+w*(1-dim)) for v,w in zip(c,(20,8,40))); S_,H_,sh=f(S_),f(H_),f(sh); ns=tuple(int(v*.84) for v in S_)
    n=max(1,int(s*k*3)); im=Image.new('RGBA',(int(BW*n),int(BH*n)),H_+(0,)); d=ImageDraw.Draw(im)
    E=lambda x,y,rx,ry,c:d.ellipse(((OX+x-rx)*n,(OY+y-ry)*n,(OX+x+rx)*n,(OY+y+ry)*n),fill=c)
    G=lambda p,c:d.polygon([((OX+x)*n,(OY+y)*n) for x,y in p],fill=c)
    R=lambda x0,y0,x1,y1,r,c:d.rounded_rectangle(((OX+x0)*n,(OY+y0)*n,(OX+x1)*n,(OY+y1)*n),r*n,fill=c)
    m=rnd.choice((-1,1)); j=random.Random(rnd.random())
    if ty==0: E(0,-.25,1.45,1.5,H_); R(-1.5,-.3,1.5,2.35,.7,H_)                                   # long
    if ty==2: [E(1.35*math.cos(a),-.35+1.45*math.sin(a),.62,.62,H_) for a in [i*math.pi/7+math.pi*.86 for i in range(10)]]; E(0,-.4,1.45,1.5,H_)
    if ty==3:                                                                                      # spikes
        p=[]; 
        for i in range(17): a=math.pi*(1.02+.96*i/16); r=2.25 if i%2 else 1.35; p.append((r*.88*math.cos(a),-.15+r*math.sin(a)))
        G(p+[(1.1,.2),(-1.1,.2)],H_)
    if ty==5: E(0,-.25,1.5,1.45,H_); R(-1.5,-.3,1.5,1.25,.55,H_)                                  # bob
    if ty==7: E(0,-2.0,.68,.62,H_)                                                                # bun
    R(-2.15,2.0,2.15,18,1.25,sh); 
    if ty==4: E(0,1.75,1.7,1.35,H_); E(0,-.05,1.5,1.75,H_); E(0,.15,.98,1.22,S_); return im.resize((int(BW*s*k),int(BH*s*k)),Image.LANCZOS)
    E(0,2.15,.92,.62,ns); R(-.48,.7,.48,2.25,.2,ns); 
    E(-1.02,.2,.24,.34,S_); E(1.02,.2,.24,.34,S_); E(0,.05,1.0,1.28,S_)
    if ty in(0,5): 
        for g in(-1,1): G([(m*.25,-1.3),(g*1.12,-1.1),(g*1.25,.55),(g*.9,.1),(g*.72,-.45)],H_)
        E(0,-1.0,1.0,.42,H_)
    if ty==1: E(m*.2,-1.08,1.12,.55,H_); E(-m*.55,-1.25,.62,.5,H_); R(-1.12,-1.1,-.86,.0,.1,H_); R(.86,-1.1,1.12,.0,.1,H_)
    if ty==2: E(0,-1.02,.98,.42,H_)
    if ty==3: G([(-1.08,-.05),(-1.05,-1.1),(1.05,-1.1),(1.08,-.05),(.72,-.62),(.35,-.42),(0,-.7),(-.35,-.42),(-.72,-.62)],H_)
    if ty==6: E(0,-1.05,1.08,.5,H_); d.chord(((OX-1.02)*n,(OY-.75)*n,(OX+1.02)*n,(OY+1.5)*n),28,152,fill=H_)
    if ty==7: E(0,-.98,1.08,.52,H_); G([(-1.08,-.95),(1.08,-.95),(.98,-.15),(.7,-.6),(-.7,-.6),(-.98,-.15)],H_)
    im=im.resize((int(BW*s*k),int(BH*s*k)),Image.LANCZOS); im.sk,im.sh=S_,sh; return im
CA={}
def crowd(base,t,hy,BT,k,W=375):
    key=(k,)
    if key not in CA:
        rnd=random.Random(23); L=[]
        for row,(y0,s,n,dim) in enumerate(((124,5.3,18,.6),(141,6.2,16,.78),(160,7.4,13,.97))):
            for i in range(n):
                p=person(rnd,s,k,dim); L.append((p,(i+.5+(row%2)*.5-.25)*W/n+rnd.uniform(-3,3),y0+rnd.uniform(-3,3),s*rnd.uniform(.96,1.04),rnd.random(),rnd.random(),rnd.choice((-1,1)),getattr(p,'sk',None),getattr(p,'sh',None)))
        CA[key]=L
    d=ImageDraw.Draw(base); b=abs(math.sin(math.pi*t/BT))
    for p,x,y,s,ph,ar,sd,sk,sh in CA[key]:
        up=(b*.55+abs(math.sin(math.pi*(t/BT+ph)))*.45)*(2.2+4.2*hy); y-=up; sw=math.sin(t*4.6+ph*6)*.45
        def Ln(a,q,w,c):
            d.line([(a[0]*k,a[1]*k),(q[0]*k,q[1]*k)],fill=c,width=max(1,int(w*k)))
            for u in(a,q): d.ellipse(((u[0]-w/2)*k,(u[1]-w/2)*k,(u[0]+w/2)*k,(u[1]+w/2)*k),fill=c)
        if sk and ar<.34+.5*hy:
            for g in((-1,1) if ph>.45 else (sd,)):
                a=(x+g*1.72*s,y+2.7*s); e=(x+g*2.2*s,y+.7*s); h=(x+g*(1.95)*s+sw*s,y-1.35*s); m=(e[0]+(h[0]-e[0])*.12,e[1]+(h[1]-e[1])*.12)
                Ln(e,h,.62*s,sk); d.ellipse(((h[0]-.46*s)*k,(h[1]-.55*s)*k,(h[0]+.46*s)*k,(h[1]+.42*s)*k),fill=sk); Ln(a,m,.95*s,sh)
        base.paste(p,(int((x-OX*s)*k),int((y-OY*s)*k)),p)
