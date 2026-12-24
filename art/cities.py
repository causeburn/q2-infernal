from m import *
from p import *
from scipy.ndimage import gaussian_filter as gf
CY=(60,220,255); YE=(255,214,60); RD=(255,50,60); OR=(255,130,40); GN=(70,255,150); WARM=(255,214,150)
def sky(sc,st):
    y=np.arange(H*S)/S; a=np.stack([np.interp(y,[k for k,_ in st],[c[i] for _,c in st]) for i in range(3)],-1)
    sc.im.paste(Image.fromarray(np.repeat(a[:,None],W*S,1).astype('u1')))
def mul(c,k): return tuple(int(min(255,v*k)) for v in c)
def reflect(sc,y0,stretch,gain,amp,freq,tint,seed=1):
    a=np.minimum(np.asarray(sc.im).astype('u2')+np.asarray(sc.gl)//2,255).astype('u1'); n=H*S-y0*S; yy=np.arange(n)
    src=np.clip(y0*S-(yy*stretch).astype(int)-1,0,None); r=np.random.default_rng(seed)
    row=a[src][:,::3].astype('f4'); row=gf(row,(5,5,0))
    w=np.sin(yy/S*freq)+.7*np.sin(yy/S*freq*2.3+1)+.5*r.standard_normal(n//10+2)[yy//10]
    xs=np.arange(W*S//3)
    for i in range(n): row[i]=row[i][np.clip(xs+int(w[i]*amp*(1+i/n*2)*2),0,len(xs)-1)]
    shade=(.78+.22*np.sin(yy/S*freq*1.7+.6))[:,None,None]*np.linspace(1,.55,n)[:,None,None]
    row=row*gain*shade+np.array(tint)
    sc.im.paste(Image.fromarray(np.clip(row,0,255).astype('u1')).resize((W*S,n),Image.BILINEAR),(0,y0*S)); sc.g.rectangle((0,y0*S,W*S,H*S),fill=0)
def wins(sc,x0,x1,y0,y1,rnd,cols,dens=.4,dx=6,dy=7,w=2.6,h=3.4):
    for y in np.arange(y0,y1,dy):
        for x in np.arange(x0,x1-w,dx):
            if rnd.random()<dens: sc.d.rectangle([v*S for v in(x,y,x+w,y+h)],fill=mul(rnd.choice(cols),rnd.uniform(.4,.95)))
def bld(sc,x0,x1,t,b,face,edge,glow=0): sc.poly([(x0,t),(x1,t),(x1,b),(x0,b)],face); sc.line([(x0,b),(x0,t),(x1,t),(x1,b)],edge,.9,glow)
def vsign(sc,x,y,t,c,sz=12,fill=False):
    h=len(t)*sz*.9+7; w=sz*.62; sc.rr((x-w,y,x+w,y+h),2.5,mul(c,.8) if fill else mul(c,.1),c,1.2,.16 if fill else .5)
    for i,ch_ in enumerate(t): sc.text(x,y+3.6+sz*.46+i*sz*.9,ch_,'8',sz,(14,6,24) if fill else c,'mm',0 if fill else .6)
def hsign(sc,x,y,t,c,sz=11,fill=False):
    w=font('8',sz).getlength(t)/S+8; sc.rr((x,y,x+w,y+sz+3),2.5,mul(c,.8) if fill else mul(c,.12),c,1.2,.16 if fill else .5); sc.text(x+w/2,y+(sz+3)/2,t,'8',sz,(14,6,24) if fill else c,'mm',0 if fill else .6)
def person(sc,x,y,k,c=(6,3,12),rim=None,stride=1):
    sc.circ(x,y-15*k,2.1*k,c); sc.line([(x,y-11*k),(x,y-6*k)],c,4.4*k); sc.line([(x,y-6*k),(x-2.2*k*stride,y)],c,1.9*k); sc.line([(x,y-6*k),(x+2.4*k*stride,y)],c,1.9*k); sc.line([(x+1.6*k,y-11*k),(x+3*k,y-6*k)],c,1.3*k)
    if rim: sc.line([(x+2.1*k,y-12.6*k),(x+2.4*k,y-7*k)],rim,.6,.3)
def alley(sc):
    rnd=random.Random(4); sky(sc,[(0,(10,54,120)),(70,(16,90,160)),(135,(40,40,96)),(320,(8,5,16))])
    # far end of the street
    for x0,x1,t in((146,172,66),(168,196,50),(192,222,72)): bld(sc,x0,x1,t,146,(14,14,40),(50,70,150)); wins(sc,x0+3,x1-2,t+5,140,rnd,[CY,PINK,YE],.45,5,6,2.2,2.6)
    L=[(112,148,38,150,(16,12,44),(60,80,190)),(70,116,14,158,(12,18,48),(40,120,200)),(-4,74,-6,182,(14,8,36),(110,60,220))]
    R=[(224,262,44,150,(12,20,46),(50,110,200)),(258,308,10,158,(16,10,40),(120,60,210)),(302,380,-6,182,(10,12,32),(60,80,170))]
    for i in range(3):
        for A_ in(L,R):
            x0,x1,t,b,f,e=A_[i]; bld(sc,x0,x1,t,b,f,e,.15)
            if i<2: wins(sc,x0+4,x1-3,t+6,b-14,rnd,[CY,(120,150,255),YE,PINK],.38)
    for k,x in enumerate(range(2,72,7)): sc.line([(x,-2),(x,84)],(CY,(90,80,255),PINK,(90,80,255))[k%4],1.1,.35)       # neon ribs, near left
    for y in range(4,128,8): sc.line([(304,y),(376,y+1)],(28,44,92),.9)
    for x0,y0 in((322,96),(346,96),(322,112),(346,112)): sc.d.rectangle([v*S for v in(x0,y0,x0+18,y0+12)],fill=(26,70,110))
    # dancer in neon tube on the ribs
    sc.poly([(8,14),(58,14),(58,80),(8,80)],(12,6,30)); 
    for q in([(26,28),(31,42),(27,56)],[(29,36),(42,26),(50,16)],[(29,37),(18,46),(12,38)],[(27,56),(38,64),(34,78)],[(27,56),(16,66),(20,78)]): sc.line(spline(q,False),(RD if q[0][1]<50 else PINK),2,.7)
    sc.circ(25,22,4.2,None,RD,1.8,.7)
    # signs, both sides
    vsign(sc,86,20,"KARAOKE",PINK,11); vsign(sc,104,30,"BASS",CY,12,True); vsign(sc,121,36,"VINYL",YE,11); vsign(sc,136,58,"24H",RD,9.5,True); vsign(sc,149,72,"BAR",(200,110,255),8.5)
    vsign(sc,316,8,"NOODLES",RD,12.5,True); vsign(sc,293,26,"DISCO",YE,13); vsign(sc,275,14,"CLUB",CY,12,True); vsign(sc,256,50,"OPEN",PINK,11); vsign(sc,240,62,"TEA",GN,10); vsign(sc,227,84,"BAO",OR,8.5,True)
    hsign(sc,97,98,"LATE NIGHT",OR,8.5); hsign(sc,262,98,"RECORDS",(200,110,255),10); hsign(sc,116,114,"DUMPLINGS",PINK,8)
    # curved awning and warm shop at the left
    sc.poly([(0,112),(80,118),(80,170),(0,186)],(70,22,16)); 
    for x in(6,28,50): sc.poly([(x,126),(x+16,126.5),(x+16,160),(x,163)],(255,170,70),.12); sc.line([(x+8,126),(x+8,161)],(120,50,20),1)
    hsign(sc,8,113,"SNACKS",RD,10,True)
    top=spline([(-6,76),(40,80),(76,92),(93,108)],False); bot=spline([(-6,104),(36,106),(68,112),(93,120)],False)
    sc.poly(top+bot[::-1],(120,44,30))
    for i in range(0,len(top),2):
        a,b=top[i],bot[i]; sc.line([a,b],(OR,YE,GN)[(i//2)%3],1.1,.35)
    sc.line(top,RD,2.2,.7); sc.line(bot,YE,1.8,.6)
    # kiosk on the right
    sc.poly([(276,120),(376,114),(376,184),(276,166)],(44,10,34)); sc.line([(276,120),(376,114)],PINK,2,.6); sc.line([(276,120),(276,166)],PINK,1.4,.4)
    hsign(sc,284,122,"HOT RECORDS",YE,10,True)
    for x in(284,308,332,356): sc.poly([(x,140),(x+18,140),(x+18,160+(x-284)*.13),(x,157+(x-284)*.13)],(255,150,80),.12)
    for i in range(16): sc.circ(280+i*6.2,119.4-i*.36,1.2,WARM,glow=.8)
    reflect(sc,150,3.9,1.25,1.1,.8,(8,5,18))
    for x,y,k,r,s in((196,156,.75,CY,1),(170,154,.6,None,-1),(262,172,1.5,CY,1),(272,173,1.55,PINK,-1),(108,160,.95,PINK,1)): person(sc,x,y,k,rim=r,stride=s)
    sc.poly(spline([(94,146),(108,137),(122,146)],False),(150,20,60)); sc.line([(108,138),(109,150)],(40,20,50),.8)
def toronto(sc):
    rnd=random.Random(9); sky(sc,[(0,(12,14,24)),(60,(22,30,50)),(130,(20,50,90)),(180,(8,14,28)),(320,(5,3,10))])
    n=gf(np.random.default_rng(3).standard_normal((40,47)),2.6); n=np.asarray(Image.fromarray(((n-n.min())/(n.max()-n.min())*255).astype('u1')).resize((W*S,H*S),Image.BICUBIC))/255.
    sc.paint(np.clip(n-.45,0,1)*.7*(YY<150),(64,90,130))
    for x0,x1,t in((-4,14,112),(12,34,96),(350,380,92),(338,352,120)): bld(sc,x0,x1,t,178,(10,12,28),(40,60,110)); wins(sc,x0+3,x1-2,t+5,168,rnd,[WARM,CY],.35)
    # the two curved towers of City Hall
    for s,xo,xi,xe,t0,t1 in((1,36,62,120,48,72),(-1,338,308,244,14,46)):
        face=lambda u,v:(xi+(xe-xi)*u, (t0+(t1-t0)*u**.8)*(1-v)+v*176+10*math.sin(math.pi*u)*(1-v)*.8)
        sc.poly([face(u,0) for u in np.linspace(0,1,24)]+[(xe,176),(xi,176)],(16,18,34))
        nf=17 if s>0 else 21
        for f in range(nf):
            v=(f+.5)/nf*.93; ln=[face(u,v) for u in np.linspace(.02,.985,30)]; sc.line(ln,(44,54,86),.8)
            for u in np.linspace(.05,.96,17):
                if rnd.random()<.72: x,y=face(u,v+.014); sc.d.rectangle([q*S for q in(x-1.1,y-.4,x+1.1,y+2.4)],fill=mul(WARM,rnd.uniform(.5,1)))
        sc.line([face(u,0) for u in np.linspace(0,1,24)]+[(xe,176)],CY,1.4,.5)
        # blank outer wall, lit like water
        a,b=min(xo,xi),max(xo,xi); m=(XX>a)&(XX<b)&(YY>t0-(0 if s>0 else 0)+6*((XX-xi)/(xo-xi)))&(YY<176)
        wv=.5+.5*np.sin(XX*.9+3*np.sin(YY*.06+s)+YY*.05)*np.sin(YY*.11+XX*.1); sc.paint(m*1.,(10,44,96)); sc.paint(m*np.clip(wv*1.3-.3,0,1)*.85,(90,190,255),.22); sc.paint(m*np.clip(wv*3-2.35,0,1),(235,250,255),.3)
        sc.line([(xo,176),(xo,t0+6),(xi,t0),(xi,176)],CY,1.5,.6)
    # lasers behind the whale
    for x,y,x2,y2 in((160,150,70,-4),(166,150,196,-4),(214,150,150,-4),(214,150,300,-4),(120,164,-4,60),(118,166,-4,112),(256,164,380,58),(258,166,380,104)): sc.line([(x,y),(x2,y2)],(70,170,240),1.0,.55)
    # breaching whale, in the demon's contour-line style
    T=Tf(0,0,.8); wh=spline([(150,158),(156,128),(172,104),(196,80),(222,58),(243,46),(252,52),(247,70),(236,92),(226,116),(220,140),(218,158)])
    fl=[ch([(184,104),(164,92),(142,92)],[8,6,1.5],[0,0,0]),ch([(222,112),(238,118),(250,130)],[7,5,1.5],[0,0,0])]
    body(sc,T,[wh],[[(x,y,r) for x,y,r,_ in f] for f in fl],[],CY,4.4,1.1,None,.4)
    for i in range(5): sc.line(spline([(250-i*3,60+i*3),(238-i*4,86+i*4),(222-i*5,116+i*4)],False),(225,248,255),.8,.2)
    sc.circ(230,66,2.2,(230,250,255),glow=.5)
    for i in range(260):
        a=rnd.gauss(0,1); y=158-abs(rnd.gauss(0,20)); x=186+a*(26+(158-y)*.25); sc.circ(x,y,rnd.uniform(.4,1.3),(200,235,255),glow=.15)
    # stage
    sc.poly([(134,150),(160,130),(214,130),(240,150),(240,176),(134,176)],(8,10,20)); sc.line([(134,176),(134,150),(160,130),(214,130),(240,150),(240,176)],CY,2,.7); sc.rr((158,138,216,156),2,(20,90,150),CY,1.2,.4)
    person(sc,187,156,.75,(5,8,18)); sc.rr((150,157,224,171),2,(6,10,20),CY,1,.4); sc.text(187,164.3,"TORONTO",'8',14,(225,248,255),'mm',.6)
    for x in(122,252): sc.rr((x-8,132,x+8,174),2,(14,70,130),CY,1.2,.5)
    for x,s in((146,-1),(228,1)):
        for j in range(9): sc.circ(x+s*j*2.6,148-j*3.6,2+j*.75,mul((110,150,190),.3+.05*j))
    # crowd
    for lay,(y,k,c) in enumerate(((172,1.,(14,20,40)),(180,1.35,(5,5,14)))):
        for i in range(46-lay*8):
            x=i*375/(45-lay*8)+rnd.uniform(-3,3); yy=y+rnd.uniform(-2,3)
            sc.circ(x-.5,yy-.8,3.1*k,(50,120,170) if lay==0 else (26,70,110)); sc.circ(x,yy,3.1*k,c); sc.poly([(x-5*k,yy+14*k),(x-4*k,yy+4*k),(x+4*k,yy+4*k),(x+5*k,yy+14*k)],c)
            if rnd.random()<.5 and not 138<x<236:
                s=rnd.choice((-1,1)); hx,hy=x+s*4*k,yy-9*k-rnd.uniform(0,4); sc.line([(x+s*3.6*k,yy+5*k),(hx,hy)],c,1.9*k)
                if rnd.random()<.6: sc.rr((hx-1.1,hy-3.2,hx+1.1,hy),.4,(225,245,255),glow=.6)
    m=(YY>181+14)*1.; sc.paint(m,(6,6,16))
def sunset(sc):
    rnd=random.Random(12); sky(sc,[(0,(10,34,84)),(34,(48,40,116)),(62,(136,34,112)),(92,(214,40,84)),(122,(240,92,40)),(146,(236,134,50)),(166,(70,24,60)),(320,(12,5,20))])
    cl=np.random.default_rng(7)
    for x,y,w,h in((40,26,60,5),(130,14,80,4),(98,40,46,4),(250,30,70,7),(330,52,60,6),(214,52,40,4),(300,18,50,3),(20,66,40,4),(160,72,46,3.5),(350,84,40,3.5),(196,98,34,2.4),(60,100,30,2.2),(318,106,30,2)):
        e=1-((XX-x)/w)**2-((YY-y-1.2*np.sin(XX*.17+x)-1.4*np.sin(XX*.07))/h)**2; sc.paint(np.clip(e*1.6,0,1)*.8,(52,22,78)); sc.paint(np.clip(1-np.abs(e-.12)*7,0,1)*(YY>y)*.6,(255,110,120),.1)
    def tw(x0,x1,t,edge,cols,b=178,d=.42): bld(sc,x0,x1,t,b,(14,14,38),edge,.3); wins(sc,x0+3,x1-2,t+6,b-4,rnd,cols,d,5.4,6.4,2.4,3)
    W_=[(110,190,255),WARM,(255,170,90)]
    for i in range(24): x=i*16-4; t=rnd.uniform(118,142); bld(sc,x,x+rnd.uniform(13,20),t,178,(26,14,48),(110,40,110)); wins(sc,x+2,x+14,t+4,166,rnd,W_+[PINK],.35,4.6,5.4,1.8,2.2)
    tw(-4,20,74,(150,70,220),W_); tw(66,84,54,(90,120,255),W_); tw(80,104,64,(90,120,255),W_); sc.line([(75,54),(75,40)],(90,120,255),1.2,.4)
    sc.rr((82,98,102,104),1,OR,glow=.5); tw(36,58,104,(150,70,220),W_); tw(116,142,66,(150,70,220),W_); sc.line([(120,66),(138,66)],BONE,1.2,.4)
    tw(244,292,56,(90,140,255),[(130,210,255),WARM,GN],d=.55); tw(254,284,44,(90,140,255),W_); sc.rr((262,33,276,44),1.5,(20,120,70),GN,1.4,.7); tw(228,247,82,(150,70,220),W_); tw(306,328,100,(150,70,220),W_); tw(334,362,88,(200,70,170),W_); 
    # traffic far below
    for i in range(230):
        x=rnd.uniform(0,375); y=rnd.uniform(142,168); sc.circ(x,y,rnd.uniform(.5,1.4),rnd.choice((RD,OR,YE,WARM,PINK,GN)),glow=.4)
    for k in(-1,1): 
        for i in range(26): t=i/25; x=187+k*(18+t*70); sc.circ(x,136+t*38,0.5+t*.5,(RD if k<0 else WARM),glow=.7)
    # glass balcony
    sc.paint(((YY>158)&(YY<181))*.26,(120,60,190)); 
    for x in(24,140,234,350): sc.poly([(x-1.6,156),(x+1.6,156),(x+1.6,182),(x-1.6,182)],(10,6,18)); sc.line([(x+1.6,158),(x+1.6,181)],PINK,.7,.3)
    for x in(50,170,262): sc.poly([(x,160),(x+9,160),(x-3,181),(x-12,181)],(150,80,170)); 
    sc.line([(-4,156),(380,156)],(12,6,20),7); sc.line([(-4,152.6),(380,152.6)],PINK,1.5,.6); sc.poly([(0,181),(375,181),(375,320),(0,320)],(14,7,24))
def river(sc):
    rnd=random.Random(21); sky(sc,[(0,(8,22,72)),(50,(12,52,130)),(92,(20,96,160)),(126,(110,150,160)),(132,(20,30,60)),(320,(5,8,24))])
    for x,y,w,h in((60,64,90,9),(330,58,90,10),(200,84,110,7),(20,92,60,5),(290,98,80,4),(180,30,90,4)):
        e=1-((XX-x)/w)**2-((YY-y-2*np.sin(XX*.08+y))/h)**2; sc.paint(np.clip(e,0,1)*.8,(12,22,60))
    G_=[(255,196,90),(255,226,150),(255,150,60)]
    def tw(x0,x1,t,edge=(70,90,190),d=.5,b=132): bld(sc,x0,x1,t,b,(10,10,30),edge,.2); wins(sc,x0+3,x1-2,t+6,b-2,rnd,G_,d,4.8,5.6,2.3,2.4)
    for x0,x1,t in((-4,18,70),(16,30,98),(28,46,88),(150,166,112),(164,190,118),(196,216,114),(214,240,120),(344,380,112)): tw(x0,x1,t)
    sc.line([(-4,70),(18,70)],GN,1.4,.4)
    # round glass towers: four around one, red bands on top
    def cyl(cx,w,t,band):
        x0,x1=cx-w/2,cx+w/2; sc.poly([(x0,t),(x1,t),(x1,132),(x0,132)],(8,8,24)); 
        for a in np.linspace(-1.25,1.25,9 if w>22 else 7):
            x=cx+math.sin(a)*w/2*1.02
            for y in np.arange(t+8,130,4.6):
                if rnd.random()<.6: sc.d.rectangle([v*S for v in(x-1.1*math.cos(a)-.2,y,x+1.1*math.cos(a)+.2,y+2.3)],fill=mul(rnd.choice(G_),rnd.uniform(.45,1)*(.55+.45*math.cos(a))))
        sc.poly([(x0,t),(x1,t),(x1,t+5),(x0,t+5)],(30,8,24)); sc.line([(x0,t+.8),(x1,t+.8)],band,2.4,.9); sc.line([(x0,132),(x0,t),(x1,t),(x1,132)],(90,70,200),1,.3)
    cyl(80,22,62,RD); cyl(124,22,62,RD); cyl(102,27,40,(255,244,240)); sc.line([(89,45),(115,45)],RD,1.4,.8); cyl(68,20,68,PINK); cyl(136,20,68,PINK)
    for x in(79,126): sc.line([(x,88),(x,130)],(60,90,255),2.4,.8)
    sc.poly(spline([(88,132),(94,122),(103,118),(112,122),(118,132)],False),(60,46,24)); sc.line(spline([(88,132),(94,122),(103,118),(112,122),(118,132)],False),YE,1.2,.5)
    for cx in(278,316): cyl(cx,29,84,PINK); sc.rr((cx-7,78,cx+7,85),1.5,(60,8,30),RD,1.2,.8)
    sc.poly([(-2,128),(377,128),(377,133),(-2,133)],(16,10,26))
    for i in range(94): sc.circ(i*4+1,130.4+(i%3)*.5,1.1 if i%4 else 1.5,rnd.choice(G_),glow=.6)
    reflect(sc,133,2.0,.8,1.6,1.15,(4,10,30),4)
    for x,w,c,k in((102,13,(255,40,110),.6),(80,5,(80,90,255),.4),(126,5,(80,90,255),.4),(278,7,(255,60,120),.45),(316,7,(255,60,120),.45)):
        z=np.exp(-((XX-x-1.8*np.sin(YY*1.1)*(1+(YY-133)/60))/(w*(1+(YY-133)/70)))**2)*(YY>134)*(.6+.4*np.sin(YY*1.9))*np.clip(1-(YY-134)/80,0,1); sc.paint(z*k,c,.12)
    for i in range(70): x,y=rnd.uniform(0,375),rnd.uniform(138,181); sc.line([(x,y),(x+rnd.uniform(3,11),y)],(60,120,200),.6)
CITIES=[("Neon Alley",alley),("City Hall",toronto),("Sunset Rooftop",sunset),("Riverfront",river)]
