from m import *
from p import *
RED=(255,34,48); WHITE=(255,255,255)
arc=lambda cx,cy,r,a,b,n=60:[(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))) for t in np.linspace(a,b,n)]
star=[(.86*math.cos(math.radians(-90+144*k)),.86*math.sin(math.radians(-90+144*k))) for k in range(6)]
inf=[(.62*math.cos(t)/(1+math.sin(t)**2),.58+.95*math.sin(t)*math.cos(t)/(1+math.sin(t)**2)*.62) for t in np.linspace(0,2*math.pi,80)]
SYM={
 'star':[arc(0,0,1,0,360),star],
 'horned':[arc(0,-1.05,.55,10,170),arc(0,-.08,.42,0,360),[(0,.34),(0,1)],[(-.42,.68),(.42,.68)]],
 'sulfur':[[(0,-1),(.72,.12),(-.72,.12),(0,-1)],[(0,.12),(0,1)],[(-.48,.58),(.48,.58)]],
 'levi':[inf,[(0,.58),(0,-1)],[(-.38,-.66),(.38,-.66)],[(-.62,-.2),(.62,-.2)]],
 'eye':[spline([(-1,0),(-.5,-.5),(0,-.66),(.5,-.5),(1,0)],False),spline([(-1,0),(-.5,.5),(0,.66),(.5,.5),(1,0)],False),arc(0,0,.34,0,360),[(0,-1),(0,-.72)],[(-.6,-.92),(-.46,-.7)],[(.6,-.92),(.46,-.7)]],
 'moon':[arc(-.1,0,.95,42,318),arc(.32,0,.72,68,292),[(.62,-.3),(.62,.3)],[(.32,0),(.92,0)]],
}
stem=[(0,.58),(0,-1)]; top=[(-.38,-.66),(.38,-.66)]; low=[(-.62,-.2),(.62,-.2)]
SYM.update({
 'L1':[inf,stem,top,low], 'L2':[inf,stem,[(-.62,-.66),(.62,-.66)],[(-.38,-.2),(.38,-.2)]], 'L3':[inf,stem,[(-.62,-.43),(.62,-.43)]],
 'L4':[arc(0,.62,.38,0,360),[(0,.24),(0,-1)],top,low], 'L5':[inf,stem,[(-.3,-.74),(.3,-.74)],[(-.46,-.42),(.46,-.42)],[(-.62,-.1),(.62,-.1)]],
 'L6':[arc(0,.36,.58,0,180),[(0,.94),(0,-1)],top,low]})
flip=[(x,-y) for x,y in star]
SYM.update({'P1':[arc(0,0,1,0,360),star],'P2':[arc(0,0,1,0,360),flip],'P3':[arc(0,0,1,0,360),star,arc(0,0,.12,0,360)],'P4':[arc(0,0,1,130,410),star]})
def sym(sc,k,x,y,r,c,w,glow):
    for s in SYM[k]: 
        q=[(x+a*r,y+b*r) for a,b in s]
        if len(q)<12: q=[(q[i][0]+(q[i+1][0]-q[i][0])*t,q[i][1]+(q[i+1][1]-q[i][1])*t) for i in range(len(q)-1) for t in np.linspace(0,1,12)]
        sc.line(q,c,w,glow)
def dim(sc,al):
    z=Image.new('RGB',sc.im.size,(5,2,9)); sc.im.paste(z,(0,0),Image.new('L',sc.im.size,int(al*255)))
    sc.gl.paste(Image.new('RGB',sc.gl.size),(0,0),Image.new('L',sc.gl.size,int(al*255)))
def scene():
    sc=Scr(); city(sc,0); deck(sc); disc(sc,rot=.5); vortex(sc)
    armb(sc,[(140,142),(98,120),(66,142)],11,14); armb(sc,[(224,142),(266,118),(300,140)],11,14)
    inferna(sc,Tf(CX,84,.62),ACID,None,False,3.9,1.35,ex=([torso(130)],[]))
    sc.line(arcp(.27,-172,-8),ACID,2.6,.9); dhand(sc,66,146,.95,1,.12); dhand(sc,302,144,.95,-1,.12); return sc
def b1():
    sc=scene(); 
    sc.poly([(0,206),(375,186),(375,268),(0,288)],(12,2,8)); sc.line([(0,206),(375,186)],RED,2.4,.8); sc.line([(0,288),(375,268)],RED,2.4,.8)
    t=Image.new('L',(W*S,H*S)); ImageDraw.Draw(t).text((187.5*S,237*S),"BANISH IT!",font=font('d',58),fill=255,anchor='mm')
    t=t.rotate(3,Image.BICUBIC,center=(187.5*S,237*S)); a=np.asarray(t)/255.; sc.paint(a,WHITE); sc.gl.paste(Image.new('RGB',t.size,(200,20,40)),(0,0),t)
    return sc.done()
def match(sel,l,r,target,hit=False):
    sc=scene(); dim(sc,.74)
    sc.paint(np.exp(-(np.hypot(XX-187,YY-82)/80)**2)*.55,(5,2,9))
    sym(sc,target,187,84,64,WHITE,8.5,.45 if not hit else .8)
    sc.d.rectangle((0,166*S,W*S,H*S),fill=(12,2,8)); sc.g.rectangle((0,168*S,W*S,H*S),fill=(0,0,0)); sc.line([(0,166),(375,166)],RED,2,.7)
    D=(135,16,30)
    sym(sc,l,50,243,40,D,5.5,.15); sym(sc,r,325,243,40,D,5.5,.15)
    if hit: sc.paint(np.exp(-(np.hypot(XX-187,YY-243)/62)**2)*.6*(YY>167),(200,10,30))
    sym(sc,sel,187,243,60,RED if not hit else (255,70,74),8.5,.7 if not hit else 1)
    if not hit:
        for s in(-1,1): sc.poly([(187+s*94,243),(187+s*84,234),(187+s*84,252)],BONE,.3)
    return sc.done()
def strip():
    sc=Scr(); sc.d.rectangle((0,0,W*S,H*S),fill=(12,2,8))
    for i in range(6): sym(sc,'L%d'%(i+1),33+i*61.8,42,26,RED,3.6,.5)
    return sc.done().crop((0,0,W*S,84*S))
from concurrent.futures import ProcessPoolExecutor as P
if __name__=='__main__':
    with P(3) as p: f=[p.submit(match,'L2','L4','L5','L1'),p.submit(match,'P2','P4','P3','P1'),p.submit(match,'L1','L6','L2','L1',True),p.submit(strip)]; B=[x.result() for x in f]
    G=36;w=W*3;h=H*3;cap=64;hw=(w-G)//2;hh=round(hw*H/W);sh=84*3
    c=Image.new('RGB',(w+2*G,G+h+sh+hh+3*cap+10),(30,24,38)); d=ImageDraw.Draw(c); f=ImageFont.truetype('barlow-condensed-latin-600-normal.woff',34)
    def put(a,x,y,ww,h_,t):
        m_=Image.new('L',(ww*2,h_*2)); ImageDraw.Draw(m_).rounded_rectangle((0,0,ww*2-1,h_*2-1),24,fill=255); c.paste(a.resize((ww,h_),Image.LANCZOS),(x,y),m_.resize((ww,h_))); d.text((x+4,y+h_+10),t,font=f,fill=(225,214,238))
    put(B[0],G,G,w,h,"Close, but wrong: the long bar is on top")
    y=G+h+cap; put(B[3],G,y,w,sh,"One full set. Only the first one matches the white symbol above")
    y+=sh+cap; put(B[1],G,y,hw,hh,"Another set: this star is upside down"); put(B[2],G+hw+G,y,hw,hh,"Exact match: press Centre")
    c.save('banish2.png')
    t=Image.new('RGB',(1145,320)); [t.paste(a.resize((W,H),Image.BOX),(i*385,0)) for i,a in enumerate(B[:3])]; t.save('banish1x.png')
