"""Reclaimed barn wood, drawn from scratch: amber, dark weathered grain, knots, splits, black iron straps."""
import random
from dprev import *
from scipy.ndimage import gaussian_filter as gf
def nz(shape,sig,seed): 
    n=gf(np.random.default_rng(seed).standard_normal(shape).astype('f4'),sig,mode='wrap'); return n/n.std()
def beam(la,lb,seed,knots=2,splits=2):
    """texture with the grain running along axis 0; la x lb in game pixels, returned at S"""
    q=S; h,w=int(la*q),int(lb*q); rg=np.random.default_rng(seed); a,b=np.mgrid[0:h,0:w].astype('f4')/q
    warp=nz((h//4+1,w//4+1),(26,5),seed+1); warp=np.asarray(Image.fromarray(warp).resize((w,h),Image.BICUBIC)); bb=b+warp*1.5; kn=np.zeros((h,w),'f4'); ring=np.zeros((h,w),'f4')
    for _ in range(knots):
        ka,kb,r=rg.uniform(.1,.95)*la,rg.uniform(.2,.8)*lb,rg.uniform(1.8,3.6); da,db=(a-ka)/2.1,b-kb; d=np.hypot(da,db); bb+=np.sign(db)*r*2.0*np.exp(-(d/(r*2.6))**2)*(1-np.exp(-(np.abs(db)/1.2)))*-1
        kn=np.maximum(kn,np.exp(-(d/(r*.62))**2)); ring+=np.exp(-(d/(r*1.7))**2)*np.sin(d*4.2)
    T=lambda f,s: np.interp(bb*f+500,np.arange(4000),gf(np.random.default_rng(s).standard_normal(4000),1.1)/.5)
    g=.34*T(1.3,seed+2)+.52*T(4.2,seed+3)+.42*T(7.5,seed+6); fine=nz((h,w),(9*q,.32*q/3),seed+4); wear=np.asarray(Image.fromarray(nz((h//6+1,w//6+1),(9,4),seed+5)).resize((w,h),Image.BICUBIC))
    v=np.clip(.60-.17*np.maximum(g,-.6)-.07*fine-.10*wear-.16*ring,0,1)
    c=np.stack([np.interp(v,[0,.28,.5,.72,1],[k[i] for k in((34,16,8),(104,52,20),(182,98,36),(224,142,66),(250,190,112))]) for i in range(3)],-1)
    gr=np.clip(wear*.5+.1,0,.42)[...,None]; c=c*(1-gr)+(c.mean(-1,keepdims=True)*np.array([1.02,.80,.62]))*gr                  # greyed, weathered patches
    c*=(1-.72*kn)[...,None]
    for _ in range(splits):
        n=60; t=np.linspace(0,1,n); a0=rg.uniform(-.1,.5)*la; L=rg.uniform(.35,.8)*la; x=rg.uniform(.12,.88)*lb+np.cumsum(rg.normal(0,.16,n)); wd=rg.uniform(.5,1.3)*np.sin(np.pi*t)**.7
        m=Image.new('L',(w,h)); d=ImageDraw.Draw(m); y=a0+L*t; d.polygon([((x[i]-wd[i]/2)*q,y[i]*q) for i in range(n)]+[((x[i]+wd[i]/2)*q,y[i]*q) for i in range(n-1,-1,-1)],fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(1.1))).astype('f4')/255; li=np.roll(m,int(.5*q),1)*(1-m); c=c*(1-m[...,None]*.94)+li[...,None]*np.array([70,44,20])
    return c
def edge(c,r=2.2,dark=.62):          # rounded, shadowed sides
    h,w=c.shape[:2]; x=(np.arange(w)+.5)/S; d=np.minimum(x,w/S-x); return c*(1-dark*np.clip(1-d/r,0,1)**1.5)[None,:,None]
def strap(im,x,y,w,h,tilt=0):
    k=S; p=Image.new('RGBA',(int((w+6)*k),int((h+6)*k))); d=ImageDraw.Draw(p); d.rounded_rectangle([3*k,3*k,(3+w)*k,(3+h)*k],int(.7*k),fill=(20,18,24,255)); d.line([3.5*k,3.4*k,(2.6+w)*k,3.4*k],fill=(92,80,112,255),width=int(.5*k)); d.line([3.5*k,(2.7+h)*k,(2.6+w)*k,(2.7+h)*k],fill=(4,3,6,255),width=int(.6*k))
    for f in(.13,.38,.62,.87):
        cx,cy=3+w*f,3+h/2; r=1.35; d.ellipse([(cx-r-.45)*k,(cy-r-.45)*k,(cx+r+.45)*k,(cy+r+.45)*k],fill=(66,60,76,255)); d.ellipse([(cx-r)*k,(cy-r)*k,(cx+r)*k,(cy+r)*k],fill=(30,27,36,255)); d.ellipse([(cx-.75)*k,(cy-.8)*k,(cx-.1)*k,(cy-.2)*k],fill=(120,112,134,255))
    p=p.rotate(tilt,Image.BICUBIC); sh=Image.new('RGBA',p.size); sh.putalpha(p.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.6))); im.paste(sh,(int((x-3)*k),int((y-2)*k)),sh); im.paste(p,(int((x-3)*k),int((y-3)*k)),p)
def stand():
    """front of the stand on a clear layer (S scale)"""
    f=np.zeros((H*S,W*S,3),'f4'); x=38
    for i,w in enumerate((68,80,82,68)):
        c=edge(beam(108,w,20+i*13,3 if i%2 else 2,3),2.0,.93); f[212*S:320*S,x*S:(x+w)*S]=c[:108*S]; x+=w
    top=np.swapaxes(beam(300,9,91,2,1),0,1); top=(top*.7+np.array([255,205,150])*.3)*1.08; f[205*S:214*S,38*S:336*S]=top[:, :298*S]
    yy=np.clip((YY-212)/108,0,1); lit=np.exp(-((XX-187)/150)**2)*.42+.62; f*=(lit*(1-.25*yy))[...,None]
    f+=(np.exp(-((YY-214)/1.0)**2)*52)[...,None]*np.array([1,.72,.5])+(np.exp(-np.abs(XX-40)/9)*30+np.exp(-np.abs(XX-334)/9)*30)[...,None]*np.array([.75,.2,1.1])     # worn front lip, violet spill at the ends
    im=Image.fromarray(np.clip(f,0,255).astype('u1')).convert('RGBA'); m=Image.new('L',im.size); ImageDraw.Draw(m).polygon([(a*S,b*S) for a,b in((49,205),(325,205),(331,214),(336,320),(38,320),(43,214))],fill=255); im.putalpha(m)
    for i,sx in enumerate((106,186,268)): strap(im,sx-21,(224,232,224)[i],42,8.5,(0,.8,-.6)[i])
    m2=im.getchannel('A'); return im
def post(im,p0,p1,w,seed):
    L=math.dist(p0,p1); t=np.clip(edge(beam(L+4,w,seed,1,1),1.6,.6)*.92,0,255); t=Image.fromarray(t.astype('u1')).convert('RGBA'); a=math.degrees(math.atan2(p1[0]-p0[0],p1[1]-p0[1])); r=t.rotate(a,Image.BICUBIC,expand=True); cx,cy=(p0[0]+p1[0])/2*S,(p0[1]+p1[1])/2*S; im.paste(r,(int(cx-r.width/2),int(cy-r.height/2)),r)

ST=[(106,224,0),(186,232,.8),(268,224,-.6)]; LEDC=[(255,36,48),(50,255,80),(176,62,255),(255,250,240),(40,232,255)]
LED=[(sx+42*(f-.5)*math.cos(math.radians(t)),y+4.25-42*(f-.5)*math.sin(math.radians(t))) for sx,y,t in ST for f in(.13,.38,.62,.87)]
