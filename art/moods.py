"""The four demons with a face for how they feel: 0 as they are now, 1 pleased with itself, 2 furious."""
from demons import *
INK=(6,12,4); RED=(255,44,30); HOT=(255,120,30)
def brow(sc,T,s,x0,y0,x1,y1,t=9,c=ACID):   # inner end, outer end
    a=np.array(T(s*x0,y0)); b=np.array(T(s*x1,y1)); d=b-a; n=np.array([-d[1],d[0]])/np.hypot(*d)*t*T.k/2; m=a+d*.55
    p=[tuple(a+n),tuple(m+n*1.25),tuple(b),tuple(m-n*1.25),tuple(a-n)]; sc.poly(p,INK); sc.line(p+[p[0]],INK,2.2); sc.poly(p,c,.45)
def smile_eye(sc,T,x,y,w,h):               # the cheek pushes the eye up
    p=T.P([(x-w,y+h*.95),(x-w*.55,y+h*.1),(x,y-h*.14),(x+w*.55,y+h*.1),(x+w,y+h*.95),(x,y+h*1.35)]); sc.poly(p,INK)
    sc.line(spline([T(x-w*1.02,y+h*.42),T(x-w*.55,y+h*.08),T(x,y-h*.14),T(x+w*.55,y+h*.08),T(x+w*1.02,y+h*.42)],False),ACID,3.4*T.k**.6,.5)
def arch(sc,T,s,x,y,w,h):                  # a brow thrown up
    sc.line(spline([T(s*(x-w),y),T(s*x,y-h),T(s*(x+w),y+h*.1)],False),ACID,6*T.k**.7,.5)
def redeye(sc,T,x,y,r,k=.5):
    X,Y=T(x,y); R=r*T.k; sc.circ(X,Y,R*k,RED,(70,0,0),1.1,.9); sc.circ(X,Y,R*k*.42,(20,0,0)); sc.circ(X-R*.14,Y-R*.16,R*.1,BONE)
def steam(sc,x,y,s):
    for i,(dx,dy,r) in enumerate(((4,0,4.5),(12,-5,6.5),(22,-11,8.5))):
        sc.circ(x+s*dx,y+dy,r,(70,50,92),(226,214,240),1.5,.12)
def d0m(sc,md):
    armb(sc,[(140,142),(98,120),(66,142)],11,14); armb(sc,[(224,142),(266,118),(300,140)],11,14)
    T=Tf(CX,84,.62); face=T.P([(-62,-8),(-54,-42),(-24,-60),(24,-60),(54,-42),(62,-8),(54,34),(30,62),(0,72),(-30,62),(-54,34)])
    k=1.28 if md==2 else 1
    fl=[tap(T,[(x,y if i==0 else -45+(y+45)*k) for i,(x,y) in enumerate(p)],a*(1.12 if md==2 else 1),1) for p,a in(
     ([(-44,-38),(-56,-62),(-46,-84)],13),([(-26,-50),(-34,-80),(-18,-108)],15),([(0,-52),(-6,-90),(10,-126)],17),([(26,-50),(24,-80),(40,-104)],15),([(44,-38),(52,-60),(66,-78)],13))]
    horns=[tap(T,[(s*50,-26),(s*82,-34),(s*98,-62),(s*88,-96)],13,1.2) for s in(-1,1)]
    ey=[T.P([(s*27+20*math.cos(a),-10+20*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]
    mt,mb=(([(-42,24),(-20,31),(0,33),(20,31),(42,24)],[(-42,24),(-26,48),(0,57),(26,48),(42,24)]),
           ([(-51,9),(-27,25),(0,30),(27,25),(51,9)],[(-51,9),(-37,46),(0,66),(37,46),(51,9)]),
           ([(-44,56),(-27,28),(0,19),(27,28),(44,56)],[(-44,56),(-23,54),(0,47),(23,54),(44,56)]))[md]
    body(sc,T,[face,torso(130)],fl+horns,ey+[T.P(mt,False)+T.P(mb,False)[::-1]],ACID,3.9,1.35)
    for s in(-1,1): ball(sc,*T(s*27,-10),19*T.k,(.18,.22) if md<2 else (0,.15))
    if md==1: [ (smile_eye(sc,T,s*27,-8,21,20),arch(sc,T,s,29,-37,19,11)) for s in(-1,1)]
    elif md==2: [ (redeye(sc,T,s*24,-5,20,.55),brow(sc,T,s,2,-9,54,-44,15)) for s in(-1,1)]
    else: [sc.poly(T.R([(s*4,-20),(s*8,-27),(s*50,-43),(s*52,-33)]),ACID,.4) for s in(-1,1)]
    grin(sc,T,mt,mb,(7,8,6)[md]); 
    if md==2: steam(sc,CX+44,66,1); steam(sc,CX-44,66,-1)
    dhand(sc,66,146,.95,1,.12); dhand(sc,302,144,.95,-1,.12)
def d1m(sc,md):
    armb(sc,[(136,160),(100,152),(86,120)],16,13); armb(sc,[(228,160),(264,152),(278,120)],16,13)
    belly=spline([(CX-26,124),(CX-60,140),(CX-72,170),(CX-58,198),(CX-27,219),(CX,224),(CX+27,219),(CX+58,198),(CX+72,170),(CX+60,140),(CX+26,124)])
    T=Tf(CX,88,.60,(.06,.16,-.02)[md])
    face=T.P([(-46,-30),(-20,-42),(20,-42),(46,-30),(52,10),(40,52),(16,84),(-16,84),(-40,52),(-52,10)])
    hat=T.P([(-34,-46),(-30,-84),(-14,-102),(0,-92),(16,-104),(32,-82),(35,-46)]); brim=T.P([(-72,-40),(-40,-50),(0,-54),(40,-50),(72,-40),(40,-34),(0,-32),(-40,-34)])
    ears=[tap(T,[(s*46,-4),(s*70,-14),(s*92,-34 if md<2 else -4)],13,1.5) for s in(-1,1)]
    ey=[T.P([(s*27+20*math.cos(a),-9+18*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]
    if md==0: mt=mb=None; mo=T.P([(0,22),(20,28),(25,48),(14,68),(0,73),(-14,68),(-25,48),(-20,28)])
    else:
        mt,mb=(([(-38,20),(-18,32),(0,35),(18,32),(38,20)],[(-38,20),(-27,54),(0,72),(27,54),(38,20)]),([(-34,64),(-20,38),(0,30),(20,38),(34,64)],[(-34,64),(-17,63),(0,56),(17,63),(34,64)]))[md-1]; mo=T.P(mt,False)+T.P(mb,False)[::-1]
    body(sc,T,[face,hat,brim,belly],ears,ey+[mo],ACID,3.9,1.35)
    sc.line(T.P([(-34,-54),(0,-60),(35,-54)],False),PINK,7*T.k,.4)
    sc.poly(T.P([(30,-58),(38,-92),(62,-122),(82,-126),(74,-100),(52,-74)]),PUR,.4); sc.line(T.P([(30,-58),(50,-90),(78,-122)],False),BONE,1.6*T.k)
    for s in(-1,1):
        x,y=T(s*27,-9); r=19*T.k; sc.circ(x,y,r,(60,8,40),PINK if md<2 else RED,1.6*T.k,.35)
        for i in range(-3,4):
            for j in range(-3,4):
                a=(i+(j%2)*.5)*.3; b=j*.27
                if a*a+b*b<.66: sc.circ(x+a*r,y+b*r,r*.115,(PINK if md<2 else RED) if (i+j)%3 else BONE,glow=.2)
        if md==1: smile_eye(sc,T,s*27,-7,21,19); arch(sc,T,s,27,-31,16,6)
        if md==2: redeye(sc,T,s*24,-4,19,.6); brow(sc,T,s,3,-5,50,-32,13)
    if md==0:
        sc.poly(mo,(22,0,16)); sc.line(mo+[mo[0]],BONE,1.6*T.k); sc.poly(T.P([(0,54),(13,58),(10,68),(0,71),(-10,68),(-13,58)]),PINK,.2)
        for s in(-1,1): sc.poly(T.R([(s*5,24),(s*15,27),(s*10,40)]),BONE)
    else:
        grin(sc,T,mt,mb,6); 
    for s in(-1,1): sc.line(T.P([[(s*2,18),(s*18,13),(s*32,20),(s*42,13)],[(s*2,22),(s*17,21),(s*34,12),(s*46,-1)],[(s*2,20),(s*17,20),(s*32,31),(s*42,47)]][md],False),BONE,5.4*T.k,.1)
    for s in(-1,1):
        q=spline([(CX+s*34,133),(CX+s*42,158),(CX+s*36,192)],False); sc.line(q,(20,8,30),7.5); sc.line(q,PINK,5,.35); sc.circ(CX+s*37,190,3.6,YE,(90,40,10),1,.3)
    q=spline([(CX-41,162),(CX,170),(CX+41,162)],False); sc.line(q,(20,8,30),7.5); sc.line(q,PINK,5,.35)
    if md==2: steam(sc,CX+56,84,1); steam(sc,CX-56,84,-1)
    dhand(sc,82,112,.95,-1,.1,'ears'); dhand(sc,282,112,.95,1,.1,'ears')
def d2m(sc,md):
    armb(sc,[(178,146),(140,126),(108,168),(62,150),(46,112)],7,6); armb(sc,[(190,150),(228,140),(252,178),(300,170),(322,148)],7,6)
    T=Tf(CX-6,72,.60 if md else .56,(-.05,-.14,.02)[md])
    face=T.P([(-50,-24),(-36,-56),(0,-64),(36,-56),(50,-24),(46,20),(30,58),(9,82),(3,108),(-5,108),(-9,82),(-30,58),(-46,20)])
    horns=[tap(T,[(s*34,-44),(s*66,-66),(s*66,-104),(s*36,-108),(s*34,-86),(s*48,-84)] if md<2 else [(s*34,-44),(s*60,-62),(s*72,-92),(s*66,-122),(s*52,-136)],12,2) for s in(-1,1)]
    ears=[tap(T,[(s*46,-4),(s*64,-4),(s*82,-18)],10,1.2) for s in(-1,1)]
    c=spline([(178,110),(196,132),(192,152),(168,170),(168,190),(182,214)],False); n=len(c); snake=[(x,y,float(np.interp(i/n,[0,.25,.6,1],[9,15,17,27]))) for i,(x,y) in enumerate(c)]
    eh=15 if md<2 else 19
    ey=[T.P([(s*25+21*math.cos(a),-8+eh*math.sin(a)) for a in np.linspace(0,6.283,9)[:-1]]) for s in(-1,1)]
    mt,mb=(([(-24,34),(2,42),(32,24)],[(-24,34),(-14,49),(6,55),(26,43),(32,24)]),([(-39,14),(-18,31),(2,35),(20,30),(41,8)],[(-39,14),(-23,47),(4,62),(27,45),(41,8)]),([(-32,54),(-16,31),(1,25),(18,31),(33,52)],[(-32,54),(-14,55),(1,48),(16,55),(33,52)]))[md]
    body(sc,T,[face],horns+ears+[snake],ey+[T.P(mt,False)+T.P(mb,False)[::-1]],ACID,3.9,1.35)
    for s in(-1,1):
        sc.poly(ey[(s+1)//2],BONE if md<2 else (255,214,190),.2); x,y=T(s*25,0)
        if md==2: redeye(sc,T,s*23,-4,20,.56); brow(sc,T,s,1,-8,52,-40,14)
        elif md==1:
            sc.circ(x+2*T.k,y-7*T.k,6.5*T.k,(40,0,60)); smile_eye(sc,T,s*25,-7,21,16); sc.line(T.P([(s*25-22,-10),(s*25,-23),(s*25+22,-10)],False),(150,50,230),6*T.k,.3); arch(sc,T,s,27,-37,17,9)
        else:
            sc.circ(x+3*T.k,y+2*T.k,7*T.k,(40,0,60)); sc.poly(T.P([(s*25-24,-3),(s*25-14,-22),(s*25+14,-22),(s*25+24,-3),(s*25,1)]),(150,50,230),.3)
            sc.line(T.P([(s*25-24,-3),(s*25,1),(s*25+24,-3)],False),BONE,2.2*T.k); sc.poly(T.R([(s*6,-26),(s*10,-32),(s*46,-34),(s*46,-27)]),ACID,.4)
    grin(sc,T,mt,mb,(6,7,6)[md])
    if md<2: x,y=T(*((-13,40),(-16,37))[md]); sc.poly([(x-2.8,y-2.4),(x+2.8,y-1.4),(x,y+6)],YE,.6)
    if md==2: steam(sc,CX+34,62,1); steam(sc,CX-46,62,-1)
    bx,by=188,128
    for s in(-1,1): sc.poly([(bx,by),(bx+s*19,by-10),(bx+s*21,by+9)],PINK,.4); sc.line([(bx+s*5,by),(bx+s*15,by-1)],(120,14,70),1.2)
    sc.circ(bx,by,4.4,(255,140,200),(120,14,70),1,.2)
    dhand(sc,46,104,.72,-1,.1,'ears'); dhand(sc,322,152,.76,-1,.1)
def d3m(sc,md):
    armb(sc,[(128,132),(80,128),(50,158)],20,17); armb(sc,[(236,132),(284,128),(314,158)],20,17)
    T=Tf(CX,86,1); head=T.P([(-52,-4),(-46,-36),(-20,-50),(20,-50),(46,-36),(52,-4),(50,26),(30,42),(-30,42),(-50,26)])
    bod=spline([(CX-56,112),(CX-82,120),(CX-78,146),(CX-48,172),(CX-34,196),(CX-27,219),(CX,224),(CX+27,219),(CX+34,196),(CX+48,172),(CX+78,146),(CX+82,120),(CX+56,112)])
    ant=[tap(T,[(s*30,-42),(s*48,-60),(s*76,-58),(s*84,-42)] if md==0 else [(s*30,-42),(s*48,-62),(s*70,-74),(s*88,-72)] if md==1 else [(s*30,-42),(s*40,-60),(s*50,-74),(s*66,-80)],8,3) for s in(-1,1)]; tip=(45,14,7)[md],(84,88,66)[md]
    sp_=[tap(T,[(s*62,40),(s*80,24),(s*88,4)],10,1) for s in(-1,1)]
    ez=-14 if md==0 else -18; eye=T.P([(27*math.cos(a),ez+25*math.sin(a)) for a in np.linspace(0,6.283,13)[:-1]])
    mt,mb=(([(-40,17),(0,15),(40,17)],[(-40,17),(-39,30),(-28,38),(0,39),(28,38),(39,30),(40,17)]),([(-45,3),(-28,15),(0,20),(28,15),(45,3)],[(-45,3),(-37,28),(0,42),(37,28),(45,3)]),([(-45,40),(-30,19),(0,11),(30,19),(45,40)],[(-45,40),(-24,36),(0,32),(24,36),(45,40)]))[md]
    mo=T.P(mt,False)+T.P(mb,False)[::-1]; chest=[[(CX+s*30+13*math.cos(a),144+12*math.sin(a)) for a in np.linspace(0,6.283,20)] for s in(-1,1)]
    body(sc,Tf(0,0,.7),[head,bod],ant+sp_,[eye,mo]+chest,ACID,4.1,1.35)
    for s in(-1,1): sc.circ(CX+s*tip[1],tip[0],5.5,PINK if md<2 else RED,BONE,1,.6)
    mulc=lambda c,k:tuple(int(v*k) for v in c)
    def cone(x,y,r,c):
        sc.circ(x,y,r,(16,6,26),BONE,1.5,.2)
        for k,q in((.8,c),(.62,mulc(c,.6)),(.45,c)): sc.circ(x,y,r*k,None,q,r*.075,.45)
        for i in range(8): a=i*math.pi/4+.39; sc.circ(x+r*.9*math.cos(a),y+r*.9*math.sin(a),r*.045,BONE)
    y=86+ez; cone(CX,y,25,PINK if md<2 else RED); sc.circ(CX,y+1,10.5 if md<2 else 9,(250,236,255) if md<2 else (255,200,60),glow=.3 if md<2 else .6)
    q=5.2 if md==1 else 3.6 if md==0 else 2.4; sc.poly([(CX+1,y-9),(CX+1+q,y),(CX+1,y+10),(CX+1-q,y)],(40,0,50))
    if md==0: sc.poly([(CX-32,58),(CX-28,47),(CX+2,59),(CX+28,47),(CX+32,58),(CX+2,69)],ACID,.45); sc.line([(CX-32,58),(CX+2,69),(CX+32,58)],INK,1.3)
    elif md==1: smile_eye(sc,Tf(CX,y,1),0,6,27,20); sc.line(spline([(CX-29,y-21),(CX,y-35),(CX+29,y-21)],False),ACID,6,.5)
    else: p=[(CX-39,y-17),(CX-34,y-33),(CX,y-13),(CX+34,y-33),(CX+39,y-17),(CX,y+2)]; sc.poly(p,ACID,.5); sc.line([p[0],p[5],p[4]],INK,1.6)
    for s in(-1,1): cone(CX+s*30,144,12.5 if md<2 else 14,(190,90,255) if md<2 else HOT)
    sc.poly(mo,(18,0,16)); N=9; a_=np.array(T.P(mt,False)); b_=np.array(T.P(mb,False))
    for i in range(N):
        x=CX-34+i*7.7; X=x+3; t=float(np.interp(X,a_[:,0],a_[:,1])); o=np.argsort(b_[:,0]); bt=float(np.interp(X,b_[o,0],b_[o,1])); room=int((bt-t-2.5)/3.6)
        h=min(room,(3,5,4,2,4,5,3,5,2)[i]) if md==0 else room
        for j in range(max(h,1)): sc.rr((x,bt-2-(j+1)*3.6+.9,x+6,bt-2-j*3.6),.7,((BONE,BONE,BONE,PINK,PINK) if md<2 else (BONE,BONE,RED,RED,RED))[min(j,4)] if md!=1 or j<room-1 else PINK,glow=.2)
    sc.line(mo+[mo[0]],BONE,1.5,.2)
    if md!=1:
        for s in(-1,1): sc.poly([(CX+s*42,125),(CX+s*32,125),(CX+s*39,103)],BONE,.3)
    if md==2: steam(sc,CX+58,62,1); steam(sc,CX-58,62,-1)
    dhand(sc,46,160,1.22,1,.1); dhand(sc,318,160,1.22,-1,.1)
MD=[d0m,d1m,d2m,d3m]
