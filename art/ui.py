"""Hearts, circles, the slashes and the start screen's bottom strip."""
import random
from dprev import *
HOTP=(255,80,180)
def heart(sc,x,y,r,on,back=False):
    p=[(x+r*math.sin(t)**3,y-r*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in np.linspace(0,6.283,60)]
    q=[(a*S,b*S) for a,b in p]; d=sc.d; d.line(q+[q[0]],fill=(6,3,12),width=int(5*S),joint='curve'); d.polygon(q,fill=ACID if on else (44,34,58))
    if not on: d.line(q+[q[0]],fill=(120,96,150),width=int(1.4*S),joint='curve')
    if back: d.line(q+[q[0]],fill=BONE,width=int(2*S),joint='curve')
def pip(sc,x,y,r,on):
    sc.d.ellipse(((x-r-2)*S,(y-r-2)*S,(x+r+2)*S,(y+r+2)*S),fill=(6,3,12)); sc.d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=(255,60,150) if on else (44,20,44),outline=(255,190,225) if on else (130,80,120),width=int(1.4*S))
def claws(sc):                                       # four rips, edge to edge
    rnd=random.Random(8)
    for k in range(4):
        n=44; u=np.linspace(0,1,n); L=[-14,-34,-30,2][k]; B=[322,352,350,318][k]; w=[17,23,22,16][k]
        x=22+k*82+u*112-22*np.sin(u*3.1); y=L+(B-L)*u; tx,ty=np.gradient(x),np.gradient(y); q=np.hypot(tx,ty); nx,ny=-ty/q,tx/q; h=w/2*np.sin(np.pi*u**.8)**.6
        jag=np.array([[rnd.uniform(-1,1)*1.5 for _ in range(n)] for _ in(0,1)])
        for g,c,gl in((3,(24,0,8),0),(0,(255,24,44),.75),(-.62,(255,150,140),0)):
            hh=np.maximum(h+g,0) if g>=0 else h*.24; a=hh+(jag[0]*(hh>2) if g>=0 else 0); b=hh+(jag[1]*(hh>2) if g>=0 else 0)
            sc.poly([(x[i]+nx[i]*a[i],y[i]+ny[i]*a[i]) for i in range(n)]+[(x[i]-nx[i]*b[i],y[i]-ny[i]*b[i]) for i in range(n-1,-1,-1)],c,gl)
def title(k):
    a=Image.open('title_art.png').convert('RGB'); w,h=a.size; cw=h*W/H; cx=w*.5045; im=a.crop((int(cx-cw/2),0,int(cx+cw/2),h)).resize((W*S,H*S),Image.LANCZOS)
    y=np.clip((YY-222)/40,0,1)*.86; im=Image.composite(Image.new('RGB',im.size,(6,3,12)),im,Image.fromarray((y*255).astype('u1'))); d=ImageDraw.Draw(im); t=("Sound on","Effects only","No sound")[k]
    def tx(x,y,s,z,c,sh): d.text((x*S,y*S),s,font=font('8',z),fill=c,anchor='mm',stroke_width=int(sh*S),stroke_fill=(6,3,12))
    w=font('8',25).getlength(t)/S; a=187.5-(w+56)/2; b=375-a; d.rounded_rectangle((a*S,244*S,b*S,274*S),15*S,fill=(12,6,20),outline=ACID,width=int(2*S)); x,y=a+22,259
    d.polygon([(X*S,Y*S) for X,Y in((x-7,y-3.5),(x-3,y-3.5),(x+3,y-9),(x+3,y+9),(x-3,y+3.5),(x-7,y+3.5))],fill=ACID)
    if k<2:
        for r in(7,12)[:2-k]: d.arc(((x+2-r)*S,(y-r)*S,(x+2+r)*S,(y+r)*S),-50,50,fill=ACID,width=int(2*S))
    else: d.line([(v*S) for v in(x+6,y-4,x+13,y+4)],fill=ACID,width=int(2*S)); d.line([(v*S) for v in(x+13,y-4,x+6,y+4)],fill=ACID,width=int(2*S))
    tx((x+14+b-6)/2,y,t,25,ACID,0)
    for s,X in((-1,a-10),(1,b+10)): d.polygon([(X*S,(y-10)*S),(X*S,(y+10)*S),((X+s*12)*S,y*S)],fill=BONE)
    tx(187.5,294,"Press Centre to start",25,BONE,2.2); return im
