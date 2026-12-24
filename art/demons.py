from m import *
from p import *
YE=(255,214,60); CY=(60,220,255)
def rays(sc): sc.paint(np.exp(-(np.hypot(XX-CX,(YY-120))/95)**2)*.2,ACID)
def d0(sc):
    armb(sc,[(140,142),(98,120),(66,142)],11,14); armb(sc,[(224,142),(266,118),(300,140)],11,14)
    inferna(sc,Tf(CX,84,.62),ACID,None,False,3.9,1.35,ex=([torso(130)],[])); dhand(sc,66,146,.95,1,.12); dhand(sc,302,144,.95,-1,.12)
def d1(sc): # Yodelzebub: round, big belly, short thick arms
    armb(sc,[(136,160),(100,152),(86,120)],16,13); armb(sc,[(228,160),(264,152),(278,120)],16,13)
    belly=spline([(CX-26,124),(CX-60,140),(CX-72,170),(CX-58,198),(CX-27,219),(CX,224),(CX+27,219),(CX+58,198),(CX+72,170),(CX+60,140),(CX+26,124)])
    yodel(sc,Tf(CX,88,.60,.06),ACID,None,3.9,1.35,ex=([belly],[]))
    # lederhosen braces
    for s in(-1,1):
        sc.line(spline([(CX+s*34,133),(CX+s*42,158),(CX+s*36,192)],False),(20,8,30),7.5); sc.line(spline([(CX+s*34,133),(CX+s*42,158),(CX+s*36,192)],False),PINK,5,.35)
        sc.circ(CX+s*37,190,3.6,YE,(90,40,10),1,.3)
    sc.line(spline([(CX-41,162),(CX,170),(CX+41,162)],False),(20,8,30),7.5); sc.line(spline([(CX-41,162),(CX,170),(CX+41,162)],False),PINK,5,.35)
    dhand(sc,82,112,.95,-1,.1,'ears'); dhand(sc,282,112,.95,1,.1,'ears')
def d2(sc): # Jazzmodeus: tall and thin, snake body, long whippy arms
    thin=lambda p,a,b:armb(sc,p,a,b)
    thin([(178,146),(140,126),(108,168),(62,150),(46,112)],7,6); thin([(190,150),(228,140),(252,178),(300,170),(322,148)],7,6)
    T=Tf(CX-6,72,.56,-.05); sp,lw=3.9,1.35
    face=T.P([(-50,-24),(-36,-56),(0,-64),(36,-56),(50,-24),(46,20),(28,56),(9,82),(3,112),(-5,112),(-9,82),(-28,56),(-46,20)])
    horns=[tap(T,[(s*34,-44),(s*66,-66),(s*66,-104),(s*36,-108),(s*34,-86),(s*48,-84)],12,2) for s in(-1,1)]
    ears=[tap(T,[(s*46,-4),(s*64,-4),(s*82,-18)],10,1.2) for s in(-1,1)]
    c=spline([(178,110),(196,132),(192,152),(168,170),(168,190),(182,214)],False); n=len(c); snake=[(x,y,float(np.interp(i/n,[0,.25,.6,1],[9,15,17,27]))) for i,(x,y) in enumerate(c)]
    ey=[T.P([(s*25+22*math.cos(a),-6+15*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]; mo=T.P([(-24,34),(2,42),(32,24),(26,42),(6,54),(-16,48)])
    body(sc,T,[face],horns+ears+[snake],ey+[mo],ACID,sp,lw)
    for s in(-1,1):
        sc.poly(ey[(s+1)//2],BONE,.2); x,y=T(s*25,2); sc.circ(x+3*T.k,y,7*T.k,(40,0,60)); lid=T.P([(s*25-24,-3),(s*25-14,-22),(s*25+14,-22),(s*25+24,-3),(s*25,1)]); sc.poly(lid,(150,50,230),.3)
        sc.line(T.P([(s*25-24,-3),(s*25,1),(s*25+24,-3)],False),BONE,2.2*T.k); sc.poly(T.R([(s*6,-26),(s*10,-32),(s*46,-34),(s*46,-27)]),ACID,.4)
    grin(sc,T,[(-24,34),(2,42),(32,24)],[(-24,34),(-14,49),(6,55),(26,43),(32,24)],6); x,y=T(-13,40); sc.poly([(x-2.4,y-2),(x+2.4,y-1.4),(x,y+5)],YE,.5)
    sc.poly(T.P([(-7,90),(3,90),(1,116),(-4,116)]),ACID,.3) if 0 else None
    bx,by=188,128                                                       # bow tie
    for s in(-1,1): sc.poly([(bx,by),(bx+s*19,by-10),(bx+s*21,by+9)],PINK,.4); sc.line([(bx+s*5,by),(bx+s*15,by-1)],(120,14,70),1.2)
    sc.circ(bx,by,4.4,(255,140,200),(120,14,70),1,.2)
    dhand(sc,46,104,.72,-1,.1,'ears'); dhand(sc,322,152,.76,-1,.1)
def d3(sc): # Beelzebass: wide brute, one speaker eye, equalizer teeth, no neck
    armb(sc,[(128,132),(80,128),(50,158)],20,17); armb(sc,[(236,132),(284,128),(314,158)],20,17)
    T=Tf(CX,86,1)
    head=T.P([(-52,-4),(-46,-36),(-20,-50),(20,-50),(46,-36),(52,-4),(50,26),(30,42),(-30,42),(-50,26)])
    bod=spline([(CX-56,112),(CX-82,120),(CX-78,146),(CX-48,172),(CX-34,196),(CX-27,219),(CX,224),(CX+27,219),(CX+34,196),(CX+48,172),(CX+78,146),(CX+82,120),(CX+56,112)])
    ant=[tap(T,[(s*30,-42),(s*48,-60),(s*76,-58),(s*84,-42)],8,3) for s in(-1,1)]; sp_=[tap(T,[(s*62,40),(s*80,24),(s*88,4)],10,1) for s in(-1,1)]
    eye=T.P([(27*math.cos(a),-14+25*math.sin(a)) for a in np.linspace(0,6.283,13)[:-1]]); mo=T.P([(-40,17),(40,17),(38,36),(-38,36)])
    chest=[[(CX+s*30+13*math.cos(a),144+12*math.sin(a)) for a in np.linspace(0,6.283,20)] for s in(-1,1)]
    body(sc,Tf(0,0,.7),[head,bod],ant+sp_,[eye,mo]+chest,ACID,4.1,1.35)
    for s in(-1,1): sc.circ(CX+s*84,45,5.5,PINK,BONE,1,.5)
    def cone(x,y,r,c):
        sc.circ(x,y,r,(16,6,26),BONE,1.5,.2); 
        for k,q in((.8,c),(.62,mulc(c,.6)),(.45,c)): sc.circ(x,y,r*k,None,q,r*.075,.45)
        for i in range(8): a=i*math.pi/4+.39; sc.circ(x+r*.9*math.cos(a),y+r*.9*math.sin(a),r*.045,BONE)
    mulc=lambda c,k:tuple(int(v*k) for v in c)
    cone(CX,72,25,PINK); sc.circ(CX,73,10.5,(250,236,255),glow=.25); sc.poly([(CX+1,64),(CX+4.6,73),(CX+1,82),(CX-2.6,73)],(40,0,50))
    sc.poly([(CX-32,58),(CX-28,47),(CX+2,59),(CX+28,47),(CX+32,58),(CX+2,69)],ACID,.45); sc.line([(CX-32,58),(CX+2,69),(CX+32,58)],(6,12,4),1.3)
    for s in(-1,1): cone(CX+s*30,144,12.5,(190,90,255))
    m0=T.P([(-40,17),(0,15),(40,17),(39,30),(28,38),(0,39),(-28,38),(-39,30)]); sc.poly(m0,(18,0,16)); 
    for i,h in enumerate((3,5,4,2,4,5,3,5,2)):
        x=CX-34+i*7.7
        for j in range(h): sc.rr((x,86+34-j*3.6,x+6,86+36.6-j*3.6),.7,(BONE,BONE,BONE,PINK,PINK)[j],glow=.2)
    sc.line(m0+[m0[0]],BONE,1.5,.2)
    for s in(-1,1): sc.poly([(CX+s*42,125),(CX+s*32,125),(CX+s*39,103)],BONE,.3)
    dhand(sc,46,160,1.22,1,.1); dhand(sc,318,160,1.22,-1,.1)
DEM=[("Disco Inferna",d0),("Yodelzebub",d1),("Jazzmodeus",d2),("Beelzebass",d3)]
