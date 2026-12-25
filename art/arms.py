"""The demons' arms on their own, so one can rise, wiggle its claws and be knocked away; what they shout; the symbols that float behind them."""
import p as P_, moods
from ui import *
R0=[(11,14),(16,13),(7,6),(20,17)]
L=lambda pts:[(2*CX-x,y) for x,y in pts]                          # the other side
UP=[([(140,142),(104,154),(78,149)],(74,137),.86),([(136,160),(100,158),(84,140)],(81,132),.86),([(178,146),(140,126),(108,168),(74,160),(62,142)],(61,132),.76),([(128,132),(84,146),(62,154)],(63,142),.94)]
OFF=[([(140,142),(96,150),(58,164)],(50,162),.88),([(136,160),(94,160),(56,168)],(47,163),.86),([(178,146),(140,126),(108,168),(76,172),(52,164)],(44,162),.76),([(128,132),(82,140),(48,164)],(42,164),.96)]
def side(pts,s): return pts if s==0 else L(pts)
def claw(sc,cx,cy,k,s,rot,ph=None,amp=.2):                        # a raised hand, s=1 on the left of the screen
    T=Tf(cx,cy,k,rot); t=lambda pts:[T(s*x,y) for x,y in pts]; pal=((8,20,4),(26,56,8),(70,120,14))
    F=[[(-15,-6),(-26,-24),(-32,-42)],[(-6,-11),(-11,-34),(-12,-54)],[(5,-11),(8,-35),(11,-55)],[(15,-7),(25,-26),(33,-42)],[(15,6),(32,0),(43,-13)]]
    cl=[(-26,-66),(-4,-80),(20,-80),(35,-68),(49,-36)]; fs=[];cs=[]
    def rt(q,o,a): return (o[0]+(q[0]-o[0])*math.cos(a)-(q[1]-o[1])*math.sin(a),o[1]+(q[0]-o[0])*math.sin(a)+(q[1]-o[1])*math.cos(a))
    for i,(f,c) in enumerate(zip(F,cl)):                          # the wave runs from finger to finger
        a=0 if ph is None else amp*math.sin(ph-i*1.0); b=a*1.3; j=rt(f[1],f[0],a*.6); e=rt(f[2],f[0],a*.6); c=rt(c,f[0],a*.6); fs.append([f[0],j,rt(e,j,b)]); cs.append(rt(c,j,b))
    P_.solid(sc,[P_.ch([T(0,4),T(0,9)],[18*k,16*k],[0,0])]+[P_.ch(t(f),[8*k,7.4*k,5.4*k],[2,14*k,18*k]) for f in fs],pal,(4,8,2),1.8,rimc=ACID,glow=.5)
    for i,(f,c) in enumerate(zip(fs,cs)):
        a=np.array(T(s*f[2][0],f[2][1])); b=np.array(T(s*c[0],c[1])); d=b-a; n=np.array([-d[1],d[0]])/(np.hypot(*d)+1e-6)*4.8*k; m=a+d*.45; q=[tuple(a+n),tuple(m+n*.8),tuple(b),tuple(m-n*.5),tuple(a-n),tuple(a-d*.15)]
        sc.poly([tuple(np.array(z)+(np.array(z)-a-d*.4)*.18) for z in q],(6,12,4)); sc.poly(q,BONE,.25)
        if ph is None: continue
        o=np.array(T(s*F[i][0][0],F[i][0][1])); u=b-o; th=math.degrees(math.atan2(u[1],u[0])); r=np.hypot(*u)+1*k
        for sg in(-1,1): q=[(o[0]+r*math.cos(math.radians(th+sg*g)),o[1]+r*math.sin(math.radians(th+sg*g))) for g in np.linspace(6.5,14,9)]; sc.line(q,(6,3,12),4.4); sc.line(q,(255,214,60),2.4,.6)
def record_calls(i):                                              # how moods.py draws this demon's arms at rest
    A,H_=[],[]; a,d=moods.armb,moods.dhand; moods.armb=lambda sc,*v:A.append(v); moods.dhand=lambda sc,*v:H_.append(v)
    try: moods.MD[i](Scr(),0)
    finally: moods.armb,moods.dhand=a,d
    return A,H_
def body(i,md):                                                   # everything but the arms
    def f(sc):
        a,d=moods.armb,moods.dhand; moods.armb=moods.dhand=lambda *v:None
        try: moods.MD[i](sc,md)
        finally: moods.armb,moods.dhand=a,d
    return f
WIG=6
def arm(i,s,k,calls):                                             # k: 0 at rest, 1..WIG the wiggle, WIG+1 knocked away
    A,H_=calls
    def f(sc):
        if k==0: armb(sc,*A[s]); dhand(sc,*H_[s]); return
        pts,(x,y),z=(UP if k<=WIG else OFF)[i]; armb(sc,side(pts,s),*R0[i]); x=x if s==0 else 2*CX-x
        g=1 if s==0 else -1; claw(sc,x,y,z,g,g*(-.06 if k<=WIG else -.95),1.1+(k-1)*2*math.pi/WIG if k<=WIG else None)
    return f
def at(i,s): x,y=UP[i][1]; return (x+12 if s==0 else 2*CX-x-12),y-15   # where a blocked claw is hit
def burst(sc):
    r=random.Random(4); x=y=100; pt=[]
    for i in range(20): a=i*math.pi/10; q=(31+r.uniform(-5,7)) if i%2==0 else 13; pt.append((x+q*math.cos(a),y+q*math.sin(a)))
    g=lambda k:[(x+(a-x)*k,y+(b-y)*k) for a,b in pt]; sc.poly(g(1.16),(6,3,12)); sc.poly(g(1),(255,60,150),.7); sc.poly(g(.66),(255,214,60),.4); sc.poly(g(.36),BONE,.3)
def bubble(x,y,w,h,tail):
    def f(sc):
        M=Image.new('L',sc.im.size); d=ImageDraw.Draw(M); d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),17*S,fill=255); d.polygon([(a*S,b*S) for a,b in tail],fill=255)
        o=M.filter(ImageFilter.GaussianBlur(2.6*S)).point(lambda v:min(255,max(0,(v-14)*12))); sc.im.paste((6,3,12),(0,0),o); sc.im.paste((250,246,255),(0,0),M)
    return f
BUB=[(209,50,102,44,[(215,76),(238,90),(202,105)]),(28,46,110,44,[(110,86),(132,74),(152,101)])]   # right of the face, left of it
# ---- symbols, from the person's sheet
SHEET=dict(spiral=(157,70,206,121),horn=(351,502,387,551),trident=(403,397,443,439),bull=(34,291,67,334),crown=(89,341,142,385),tent=(154,449,210,501),ram=(223,552,269,602),sun=(161,505,203,546),dome=(159,394,205,441),knot=(545,240,593,280),step=(557,503,581,549),delta=(90,12,141,58))
def symb(n,h):                                                    # crisp mask, h px tall in the end, S times that here
    c=Image.open('symbols.png').convert('L').crop(SHEET[n]); c=c.crop(c.point(lambda v:255*(v>90)).getbbox()); q=c.resize((c.width*16,c.height*16),Image.LANCZOS).filter(ImageFilter.GaussianBlur(7)).point(lambda v:max(0,min(255,int((v-112)*8+128)))); k=min(h*S/q.height,h*1.12*S/q.width)
    return q.resize((int(q.width*k),int(q.height*k)),Image.LANCZOS)
def mask(im,n):                                                   # centred in n by n
    M=Image.new('L',(n*S,n*S)); M.paste(im,((n*S-im.width)//2,(n*S-im.height)//2)); return M
def small_marks(): return np.array([np.asarray(mask(symb(n,28),34).resize((34,34),Image.BOX)).T[:,::-1] for n in SHEET])
def big_marks():                                                  # shape and glow in one
    o=[]
    for n in SHEET: M=mask(symb(n,54),88); g=np.asarray(M.filter(ImageFilter.GaussianBlur(3.6*S)).resize((88,88),Image.BOX)).astype('f4'); m=np.asarray(M.resize((88,88),Image.BOX)).astype('f4'); o.append(np.clip(np.maximum(m,g*.6),0,255).astype('u1').T[:,::-1])
    return np.array(o)
def arrow_mask():                                                 # to the right: the shape, and its outline
    r=16.5; p=[(24+r*a,24+r*q) for a,q in((1,0),(.05,-.95),(.05,-.42),(-.95,-.42),(-.95,.42),(.05,.42),(.05,.95))]; q=[(a*S,b*S) for a,b in p]; o=[]
    for w in(0,1):
        M=Image.new('L',(48*S,48*S)); d=ImageDraw.Draw(M); d.polygon(q,fill=255)
        if w: d.line(q+q[:2],fill=255,width=int(5.4*S),joint='curve')
        o.append(np.asarray(M.resize((48,48),Image.BOX)).T[:,::-1])
    return np.stack(o,-1)
