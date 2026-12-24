import m, p, numpy as np, wave, math
from m import *
from p import *
from PIL import Image
TURN=79380; NEED=-24; RN=.66
def panel(a): # HxWxC -> x-major, y descending
    return np.ascontiguousarray(np.transpose(a,(1,0,2))[:,::-1])
def u32(rgb,al=None):
    r=rgb.astype(np.uint32); a=np.full(r.shape[:2],255,np.uint32) if al is None else al.astype(np.uint32)
    return (a<<24|r[...,0]<<16|r[...,1]<<8|r[...,2]).astype('<u4')
def small(im): return np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)
def sprite(f):
    m.BG=(0,0,0); a=Scr(); f(a); m.BG=(255,255,255); b=Scr(); f(b); m.BG=(5,3,9)
    B,Wt=small(a.im),small(b.im); al=255-np.clip((Wt-B).mean(2),0,255); g=small(a.done()); g[(g.max(2)<4)&(al<2)]=0
    return g,al
hdr=[]; blobs=[]
def blob(name,arr): arr.tofile(f'../gen/{name}.bin'); blobs.append(name)
def spr(name,g,al):
    q=panel(np.dstack([g,al])); on=(q.max(2)>0); xs=np.where(on.any(1))[0]; ys=np.where(on.any(0))[0]
    x0,x1,y0,y1=xs[0],xs[-1]+1,ys[0],ys[-1]+1; q=q[x0:x1,y0:y1]; blob(name,u32(q[...,:3],q[...,3]))
    hdr.append(f'enum {{ {name}_X={x0},{name}_P={y0},{name}_W={x1-x0},{name}_N={y1-y0} }};')
# ---- audio
SR=44100; rng=np.random.default_rng(3)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
loop=np.zeros(TURN); bt=TURN//4
def put(x,at,g=1): 
    i=(np.arange(len(x))+int(at))%TURN; np.add.at(loop,i,x*g)
def tone(f,n,h=6,det=0): t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*(1+det)*k*t)/k for k in range(1,h+1))
def lp(x,c): 
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/c)**4)**.5,len(x))
def hp(x,c): return x-lp(x,c)
n=12000; t=np.arange(n)/SR; kick=np.sin(2*np.pi*(48*t+ 7*(1-np.exp(-t*28))))*np.exp(-t*13)
noi=rng.standard_normal(20000); hat=hp(noi[:6000],7000)*env(6000,.001,.045); clap=hp(lp(noi[:9000],4500),900)*env(9000,.001,.07)
for b in range(4):
    put(kick,b*bt,.95); put(hat,(b+.5)*bt,.32); put(hat[:2500],(b+.25)*bt,.1); put(hat[:2500],(b+.75)*bt,.1)
    if b%2: put(clap,b*bt,.5)
A1=55.
for i,s in enumerate((0,12,0,12,3,15,5,17)): 
    n=int(bt*.42); put(lp(tone(A1*2**(s/12),n,10),1100)*env(n,.004,.16),i*bt/2,.42)
for at,ch in ((0,(0,3,7,12)),(1.5,(0,3,7,12)),(2.25,(3,7,10,15)),(3.0,(5,9,12,17))):
    n=int(bt*.7); put(sum(lp(tone(440*2**(s/12),n,8,d),4200) for s in ch for d in(-.003,.003))*env(n,.008,.13),at*bt,.05)
n=int(bt*.8); t=np.arange(n)/SR; f0=230*(1+.03*np.sin(2*np.pi*6*t)); src=sum(np.sin(2*np.pi*k*np.cumsum(f0)/SR)*(math.exp(-((k*230-750)/260)**2)+.7*math.exp(-((k*230-1200)/220)**2)+.12) for k in range(1,14))
put(src*np.minimum(t/.02,1)*np.minimum((t[-1]-t)/.08,1),3.2*bt,.16)
loop=np.tanh(loop*1.05/np.abs(loop).max()*1.5); loop=loop/np.abs(loop).max()*.8
fx=[]
def add(name,x,g): x=np.asarray(x); x=x/np.abs(x).max()*g; x[-200:]*=np.linspace(1,0,200); hdr.append(f'enum {{ FX_{name}={sum(map(len,fx))},FX_{name}_N={len(x)} }};'); fx.append(x)
t=np.arange(int(.62*SR))/SR; f=70-22*t+9*np.sin(2*np.pi*27*t); ph=2*np.pi*np.cumsum(f)/SR
add('GROWL',np.tanh(2.5*sum(np.sin(k*ph)/k**.6*(1+math.exp(-((k*70-620)/250)**2)*2) for k in range(1,18))*(.7+.3*rng.standard_normal(len(t))*.5))*np.minimum(t/.05,1)*np.exp(-t*2.2),.6)
t=np.arange(int(.62*SR))/SR; nz=rng.standard_normal(len(t)); sw=0
for k,(lo,hi) in enumerate(((300,900),(900,2400),(2400,6000))): sw=sw+hp(lp(nz,hi),lo)*np.exp(-((t-.12-.18*k)/.13)**2)
add('CAST',sw+.25*np.sin(2*np.pi*(180*t+520*t*t))*np.sin(np.pi*t/t[-1])*nz.std(),.5)
t=np.arange(int(.95*SR))/SR; fq=900*np.exp(-t*1.6)+60*np.sin(2*np.pi*31*t)
add('HIT',1.3*np.sin(2*np.pi*(45*t+9*(1-np.exp(-t*22))))*np.exp(-t*7)+.5*np.tanh(3*np.sin(2*np.pi*np.cumsum(fq)/SR))*np.exp(-t*4)*np.minimum(t/.02,1)+.5*hp(rng.standard_normal(len(t)),1500)*np.exp(-t*12),.8)
t=np.arange(int(.4*SR))/SR; add('HURT',hp(rng.standard_normal(len(t)),900)*np.exp(-t*22)+.9*np.sin(2*np.pi*(150*t-110*t*t))*np.exp(-t*9),.75)
t=np.arange(int(.9*SR))/SR; add('WARN',lp(np.sign(np.sin(2*np.pi*(98*t))+.2)+np.sign(np.sin(2*np.pi*(104*t))+.2),900)*(.55+.45*np.sign(np.sin(2*np.pi*7*t)))*np.minimum(t/.03,1)*np.minimum((t[-1]-t)/.2,1),.5)
t=np.arange(int(.9*SR))/SR; add('CRACK',hp(rng.standard_normal(len(t)),500)*(np.exp(-t*30)+.6*np.exp(-np.clip(t-.09,0,9)*25)*(t>.09)+.35*np.exp(-np.clip(t-.22,0,9)*9)*(t>.22)),.75)
t=np.arange(int(1.3*SR))/SR; w=sum(np.exp(-np.clip(t-i*.11,0,9)*5)*(t>i*.11)*np.sin(2*np.pi*440*2**(s/12)*(t-i*.11))*(1) for i,s in enumerate((0,4,7,12,16,19,24))); add('WIN',w,.55)
blob('loop',(loop*32000).astype('<i2')); blob('fx',(np.concatenate(fx)*32000).astype('<i2'))
# ---- art
yy,xx=np.mgrid[0:H,0:W]+.5; v=A/np.maximum(yy-HY,1); pu=(xx-CX)*v/F; pw=v-V0; r=np.hypot(pu,pw); th=np.arctan2(pw,pu); ok=yy>HY+4
L=[]
for x in range(W):
    for y in range(H-1,-1,-1):
        if ok[y,x] and (.29<r[y,x]<.995 or 1.075<r[y,x]<1.115):
            a=int(th[y,x]/(2*math.pi)*1024)&1023; rr=min(63,int(r[y,x]*62)) if r[y,x]<1 else 255
            L.append((x*320+319-y)|0<<17); L.append(a|rr<<16)
blob('disc',np.array(L,'<u4')); hdr.append(f'enum {{ DISC_N={len(L)//2} }};')
an=int((NEED%360)/360*1024); hdr.append(f'enum {{ TURN={TURN},NEEDLE={an} }};')
e=np.array([np.sqrt((loop[(np.arange(-80,160)+((a-an)%1024)*TURN//1024)%TURN]**2).mean()) for a in range(1024)]); e=e/e.max()
blob('envl',(np.clip(e**.7,0,1)*255).astype('u1'))
C=np.zeros((64,1024),'u1'); rnd=random.Random(8)
def crack(a,r,lvl,dr,dep=0):
    while 18<r<63 or (r>=62):
        for k in range(-1,2):
            i=int(a+k*(1.1 if r>40 else 2))&1023; C[min(63,int(r)),i]=max(C[min(63,int(r)),i],int(lvl))
        a+=rnd.uniform(-7,7); r-=dr*.5; lvl-=1.6*dr*.5*1.5
        if dep<2 and rnd.random()<.03: crack(a+4,r,lvl-6,dr*1.0,dep+1)
        if lvl<8: break
for i in range(9): crack(rnd.uniform(0,1023),63,rnd.uniform(90,140),1)
blob('crack',C)
def ff(sc): sc.line(arcp(.27,-172,-8),ACID,2.4,.8); tonearm(sc,po(RN,NEED))
g,al=sprite(ff); spr('front',g,al)
def resamp(p,n=640):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])]
C_=lambda cx,cy,r,a,b,n=60:[(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))) for t in np.linspace(a,b,n)]
star=[(math.cos(math.radians(-90+144*k)),math.sin(math.radians(-90+144*k))) for k in range(6)]
bz=lambda a,b,c:[((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in np.linspace(0,1,24)]
S1=C_(0,0,1,-90,270,90)+star
S2=bz((-.6,-1),(-.45,-.45),(0,-.45))+bz((0,-.45),(.45,-.45),(.6,-1))+bz((.6,-1),(.45,-.45),(0,-.45))+C_(0,-.05,.4,-90,450,90)+[(0,1),(0,.68),(-.42,.68),(.42,.68)]
S3=bz((-1,0),(0,-1.15),(1,0))+bz((1,0),(0,1.15),(-1,0))+[(-.42,0)]+[(-(.42-.34*t)*math.cos(t*13),-(.42-.34*t)*math.sin(t*13)) for t in np.linspace(0,1,70)]
blob('sym',(np.array([resamp(s) for s in(S1,S2,S3)])*120).astype('i1')); hdr.append('enum { SYM_N=640 };')
yy_,xx_=np.mgrid[-7:8,-7:8]; blob('stamp',(np.clip(1-np.hypot(xx_,yy_)/7.5,0,1)**2*255).astype('u1'))
pmax=np.zeros(W,'<i4')
for x in range(W):
    ys=np.where((r[:,x]<.27)&ok[:,x])[0]; pmax[x]=ys.max() if len(ys) else 221
blob('pmax',pmax); hdr.append(f'enum {{ PORTAL_X={CX},PORTAL_Y={int(pmax.max())} }};')
# ---- fonts
def fnt(name,file,sz):
    f=ImageFont.truetype(file,sz*4); a,d=f.getmetrics(); h=(a+d)//4+2; off=0; tab=[]; px=[]
    for c in range(32,127):
        l,t,rr,b=f.getbbox(chr(c)); pad=2; w=max(1,int((max(rr,f.getlength(chr(c)))+3)//4)+2*pad)
        im=Image.new('L',(w*4,h*4)); ImageDraw.Draw(im).text((pad*4,4),chr(c),font=f,fill=255); q=np.asarray(im.resize((w,h),Image.BOX)).T[:,::-1]
        tab+= [off,w,round(f.getlength(chr(c))*64/4)]; px.append(q.tobytes()); off+=w*h
    open(f'../gen/{name}.bin','wb').write(b''.join(px)); blobs.append(name); blob(name+'_t',np.array(tab,'<i4')); hdr.append(f'enum {{ {name}_H={h} }};')
fnt('fbig','shrikhand-latin-400-normal.woff',34); fnt('fsm','barlow-condensed-latin-700-normal.woff',17)
open('../gen/assets.h','w').write('\n'.join(hdr)+'\n'+''.join(f'extern const unsigned char a_{b}[];\n' for b in blobs))
open('../gen/assets.S','w').write('.section .note.GNU-stack,"",%progbits\n.section .rodata\n'+''.join(f'.balign 16\n.globl a_{b}\na_{b}:\n.incbin "gen/{b}.bin"\n' for b in blobs))

import inspect, demons
g_d,_=sprite(lambda s:inferna(s,Tf(CX,84,.62),ACID,None,False,3.9,1.8))
for sz,n in((52,'icon.png'),(40,'icon-40.png')): Image.fromarray(np.clip(g_d[8:128,122:242],0,255).astype('u1')).resize((sz,sz),Image.LANCZOS).save(n)
