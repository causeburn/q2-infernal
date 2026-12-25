"""Record shop wall: black cube shelves packed with worn, leaning sleeves. Drawn from scratch."""
import random
from dprev import *
from scipy.ndimage import gaussian_filter as gf
CR=[(236,222,196),(224,204,172),(208,188,160),(240,232,214),(196,172,148),(214,196,186)]; DK=[(40,36,44),(58,52,60),(74,70,82),(30,28,36),(92,80,84)]
AC=[(206,44,60),(232,60,130),(176,60,220),(236,192,70),(60,140,160),(150,200,60),(222,120,70),(110,80,190)]
def wall(ww=False):
    im=Image.new('RGB',(W*S,H*S),(17,14,22)); FR=np.ones((H*S,W*S),bool); d=ImageDraw.Draw(im); rnd=random.Random(11); r=lambda p:[(x*S,y*S) for x,y in p]
    cw,chh,gx,gy=79,80,9,10
    for ro in range(3):
        for co in range(5):
            x0=-30+co*(cw+gx); y0=-6+ro*(chh+gy); y1=y0+chh
            FR[max(0,int(y0*S)):int(y1*S),max(0,int(x0*S)):max(0,int((x0+cw)*S))]=False; d.rectangle([v*S for v in(x0,y0,x0+cw,y1)],fill=(7,5,11)); d.rectangle([v*S for v in(x0,y1,x0+cw,y1+1)],fill=(52,44,62))
            x=x0+1; end=x0+cw-rnd.uniform(4,11); lean0=rnd.uniform(0,.8); lm=rnd.uniform(4,8); warm=rnd.random()
            while x<end:
                w=rnd.choice((1.1,1.4,1.7,2.0,2.4,1.5)); u=(x-x0)/cw; le=lean0+lm*u**2.2; top=y0+5+rnd.uniform(-1.3,1.8)+le*.25
                c=rnd.choices((CR,DK,AC),(.60 if warm>.35 else .4,.25 if warm>.35 else .4,.17))[0]; c=rnd.choice(c); k=rnd.uniform(.82,1.06); c=tuple(min(255,int(v*k)) for v in c)
                a,b=(x-le,top),(x+w-le,top+rnd.uniform(-.2,.2)); d.polygon(r([a,b,(x+w,y1),(x,y1)]),fill=c)
                d.line(r([b,(x+w,y1)]),fill=tuple(int(v*.42) for v in c),width=max(1,int(.38*S))); d.line(r([a,(x,y1)]),fill=tuple(min(255,int(v*1.12)) for v in c),width=1)
                q=rnd.random(); T=lambda yy:x-le*(1-(yy-top)/(y1-top))
                if q<.5:                              # printed title, too small to read
                    y=top+rnd.uniform(5,30); L=rnd.uniform(10,26); ink=(40,30,40) if sum(c)>330 else (225,215,205)
                    while L>0: g=rnd.uniform(.9,2.6); d.line(r([(T(y)+w*.5,y),(T(y+g)+w*.5,y+g)]),fill=tuple(int(i*.6+j*.4) for i,j in zip(ink,c)),width=max(1,int(w*.34*S))); y+=g+.7; L-=g+.7
                for _ in range(rnd.randrange(4)):     # scuffs
                    y=rnd.uniform(top+2,y1-6); g=rnd.uniform(1,6); d.line(r([(T(y)+w*rnd.random(),y),(T(y+g)+w*rnd.random(),y+g)]),fill=tuple(int(v*rnd.choice((.7,1.2))) if v*1.2<255 else 255 for v in c),width=max(1,int(.3*S)))
                for _ in range(2): p=x-le+rnd.uniform(0,w); d.line(r([(p,top+.3),(p+rnd.uniform(-1,1.2),top-rnd.uniform(.4,1.7))]),fill=(120,112,134),width=max(1,int(.25*S)))   # torn plastic
                x+=w+rnd.choice((0,0,.15,.4))
    a=np.asarray(im).astype('f4'); n=gf(np.random.default_rng(2).standard_normal((H*S//3,W*S//3)),(5,.7)); n=np.asarray(Image.fromarray((n/n.std()).astype('f4')).resize((W*S,H*S),Image.BILINEAR)); a*=(1+.09*n)[...,None]
    for ro in range(3):                               # each cube is darker at the top and sides
        y0=-6+ro*(chh+gy); a*=(1-.55*np.exp(-np.maximum(YY-y0,0)/7)*((YY>=y0)&(YY<y0+chh)))[...,None]
    g=a.mean(-1,keepdims=True); a=g+(a-g)*1.12
    sp=np.exp(-(((XX-187)/170)**2+((YY-118)/105)**2))                                # club light: violet, brightest behind the crate
    lt=np.array([.60,.43,.68])*(.32+.60*sp)[...,None]+np.array([.30,.05,.16])*np.exp(-((XX-20)/90)**2-((YY-150)/90)**2)[...,None]+np.array([.05,.18,.16])*np.exp(-((XX-360)/80)**2-((YY-90)/90)**2)[...,None]
    if ww:                                            # shelves in the same wood
        import wood
        T=np.zeros_like(a); 
        for co in range(6): x=int((-39+co*88)*S); c=wood.edge(wood.beam(H,9,400+co,1,1),1.5,.5); x0=max(0,x); n=min(W*S,x+9*S)-x0; T[:,x0:x0+n]=c[:H*S,x0-x:x0-x+n] if n>0 else 0
        for ro in range(3): y=int((74+ro*90)*S); c=np.swapaxes(wood.edge(wood.beam(W,10,500+ro,2,1),1.5,.5),0,1); T[y:y+10*S]=c[:10*S,:W*S]
        T[264*S:]*=.5; b=(T*np.array([.80,.62,.66])*(.30+.62*sp)[...,None]); a=a*lt; a[FR]=b[FR]; return np.clip(a+np.array([9,3,18]),0,255)
    a=a*lt+np.array([9,3,18]); return np.clip(a,0,255)
if __name__=='__main__': Image.fromarray(wall().astype('u1')).resize((W*3,H*3),Image.LANCZOS).save('wall.png')
