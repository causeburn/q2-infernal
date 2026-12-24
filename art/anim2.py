import numpy as np, math, random, pickle, subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FPS,SEC=25,12; PW,PH,LB=750,480,44; CYA=(60,220,255)
F=ImageFont.truetype('barlow-condensed-latin-700-normal.woff',30)
load=lambda n:np.asarray(Image.open(n)).astype('f4')
def over(dst,s,x,y,mask=None,k=1.):
    h,w=s.shape[:2]; x,y=int(round(x)),int(round(y)); x0,y0,x1,y1=max(0,x),max(0,y),min(dst.shape[1],x+w),min(dst.shape[0],y+h)
    if x0>=x1 or y0>=y1: return
    q=s[y0-y:y1-y,x0-x:x1-x]*k; 
    if mask is not None: q=q*mask[y0:y1,x0:x1,None]
    dst[y0:y1,x0:x1]=np.minimum(dst[y0:y1,x0:x1]*(1-q[...,3:]/255)+q[...,:3],255)
def neon(w,h,draw,blur=5):
    im=Image.new('RGB',(w*3,h*3)); draw(ImageDraw.Draw(im)); a=im.resize((w,h),Image.BOX); g=a.filter(ImageFilter.GaussianBlur(blur)); return np.asarray(a).astype('f4')+np.asarray(g).astype('f4')*1.1
P_=[ # head, neck, hip, elbow+hand left, elbow+hand right, knee+foot left, knee+foot right
 [(25,22),(27,31),(27,53),(18,40),(11,30),(38,28),(49,17),(18,65),(20,77),(38,63),(35,77)],
 [(31,22),(29,31),(24,53),(19,26),(10,17),(40,40),(50,31),(14,63),(18,77),(33,66),(35,77)],
 [(33,23),(31,32),(33,54),(20,34),(26,44),(43,33),(50,44),(24,66),(20,77),(43,64),(37,77)],
 [(33,22),(31,31),(31,53),(21,25),(30,14),(42,25),(33,13),(20,62),(14,74),(39,66),(38,77)],
 [(26,23),(28,32),(33,53),(16,30),(11,18),(39,41),(47,51),(24,66),(20,77),(45,60),(48,71)],
 [(24,22),(27,31),(24,54),(17,42),(24,50),(40,26),(50,34),(12,64),(17,77),(34,65),(36,77)]]
def alley():
    bg=load('a_bg0.png'); B=.45
    def fr(t):
        f=bg.copy(); i=int(t/B); u=min(1,(t/B-i)*1.9); u=u*u*(3-2*u); a,b=np.array(P_[i%6],float),np.array(P_[(i+1)%6],float); p=a+(b-a)*u; bob=1.6*abs(math.sin(math.pi*t/B)); p[:7,1]+=bob-1
        def d(D):
            q=lambda v:((v[0]-4)*6,(v[1]-10)*6); c=(255,46,56)
            for ln in((1,2),(1,3,4),(1,5,6),(2,7,8),(2,9,10)):
                pts=[q(p[j]) for j in ln]; D.line(pts,fill=c,width=13,joint='curve')
                for x,y in pts: D.ellipse((x-6,y-6,x+6,y+6),fill=c)
            x,y=q(p[0]); D.ellipse((x-27,y-27,x+27,y+27),outline=c,width=12)
        n=neon(116,148,d); f[20:168,8:124]=np.minimum(f[20:168,8:124]+n,255); return f
    return fr
def toronto():
    bg=load('a_bg1.png'); wh=Image.open('a_whale.png'); wa=wh.resize((int(360*.9),int(200*.9)),Image.LANCZOS)
    m=Image.new('L',(750,640),255); D=ImageDraw.Draw(m); D.polygon([(v[0]*2,v[1]*2) for v in((133,150),(160,129),(214,129),(241,150),(241,200),(133,200))],fill=0); D.rectangle((0,316,750,640),fill=0)
    for x in(122,252): D.rectangle(((x-9)*2,131*2,(x+9)*2,400),fill=0)
    M=np.asarray(m)/255.; T0,DUR=3.0,2.8; X=lambda u:134+112*u; Y=lambda u:222-4*146*u*(1-u); r=random.Random(2)
    drops=[(s,r.gauss(0,1)*24,r.uniform(50,150),r.uniform(0,.55),r.uniform(.8,2.6)) for s in(0,1) for _ in range(170)]
    def fr(t):
        f=bg.copy(); u=(t-T0)/DUR
        if 0<u<1:
            a=math.degrees(math.atan2(-(-4*146*(1-2*u)),112)); q=wa.rotate(a,Image.BICUBIC,expand=True); over(f,np.asarray(q).astype('f4'),X(u)*2-q.width/2,Y(u)*2-q.height/2,M)
        im=Image.new('RGB',(750,340)); D=ImageDraw.Draw(im); on=0
        for s,vx,vy,dl,sz in drops:
            q=t-(T0+(.5 if s==0 else 2.05))-dl
            if 0<q<1.6:
                x=(158 if s==0 else 222)+vx*q*1.5+vx*.25; y=150-vy*q+95*q*q
                if y<152: on=1; k=1-q/1.7; c=tuple(int(v*k) for v in(190,236,255)); D.ellipse((x*2-sz,y*2-sz,x*2+sz,y*2+sz),fill=c)
        if on: g=np.asarray(im).astype('f4'); f[:340]=np.minimum(f[:340]+(g+np.asarray(im.filter(ImageFilter.GaussianBlur(4))).astype('f4'))*M[:340,:,None],255)
        return f
    return fr
def sunset():
    bg=load('a_bg2.png'); rec=pickle.load(open('a_rec.pkl','rb')); r=random.Random(5); ok=[]
    for x,y,w,h in rec:
        if y>150 or not(-2<x<370) : continue
        c=bg[int(y*2+h),int(x*2+w)]
        if c.max()>105 and y<128: ok.append((x,y,w,h))
    pick=r.sample(ok,16); sch=[(w,r.uniform(0,11),r.choice((.5,1.2,2.4))) for w in pick]
    signs=[((82,98,102,104),4.2),((262,33,276,44),7.6)]
    st=lambda q,d:(0<q<.07 or .15<q<.21 or .3<q<.3+d or .3+d+.08<q<.3+d+.14)
    birds=[(.4,6.2,1,44,1.9,0),(2.6,7.0,-1,70,1.45,1.3),(7.6,12.6,1,28,1.65,.6)]
    def fr(t):
        f=bg.copy()
        for (x,y,w,h),t0,d in sch:
            if st(t-t0,d): f[int(y*2):int((y+h)*2)+1,int(x*2):int((x+w)*2)+1]=(15,14,38)
        for (x0,y0,x1,y1),t0 in signs:
            if st(t-t0,.12): f[y0*2-6:y1*2+6,x0*2-6:x1*2+6]*=.32
        n=0
        for a,b,s,y,k,ph in birds:
            if a<t<b:
                n+=1; u=(t-a)/(b-a); x=(-16+407*u) if s>0 else 391-407*u; yy=y+5*math.sin(u*7+ph)
                gl=math.sin(t*1.5+ph)>.75; w=math.sin((t+ph)*2*math.pi*2.7) if not gl else .25; z=k*6
                S_=lambda px,py:(150+px*z*s,120+py*z)
                im=Image.new('L',(300,240)); D=ImageDraw.Draw(im)
                for o in(-1,1):   # far wing, near wing
                    tipx,tipy=(-1.5+o*4.6),(-w*6.2+(-.6 if o<0 else 0)); ex,ey=o*2.6-.2,-w*3.6-1.0
                    D.polygon([S_(1.6,-.3),S_(ex+1.1,ey),S_(tipx,tipy),S_(ex-1.2,ey+1.7),S_(-1.6,.5)],fill=255)
                D.polygon([S_(5.2,-.4),S_(3.6,-1.2),S_(0,-1),S_(-4,0),S_(-6.4,-.4),S_(-6.2,1),S_(-3,1),S_(1,1.2),S_(3.6,.5)],fill=255)
                al=np.asarray(im.resize((100,80),Image.BOX)).astype('f4'); rim=np.clip(al-np.roll(al,1,0),0,255)/255.
                sp=np.dstack([al/255*np.array([16,6,30]).reshape(1,1,3)[...,i]+rim*np.array([255,120,150])[i]*.8 for i in range(3)]+[al]); over(f,sp,x*2-50,yy*2-40)
        assert n<=2; return f
    return fr
def river():
    bg=load('a_bg3.png'); sk=load('a_sky3.png'); mk=np.clip(1-(np.abs(bg-sk).max(2)-6)/26,0,1); mk[264:]=0
    K=[load(f'a_kj{i}.png') for i in range(12)]; rf=np.zeros((640,750)); rf[268:360]=1
    def fr(t):
        f=bg.copy(); x=455-t/SEC*565; i=int(t*8.5)%12; s=K[i]
        over(f,s,(x-67)*2,262-260,mk)
        q=s[:260][::-1][::2]; n=len(q); q=q.copy(); 
        for j in range(n): q[j]=np.roll(q[j],int(3*math.sin(j*.45+t*3)+1.5*math.sin(j*1.1-t*2)),0)
        over(f,q*np.linspace(.42,.05,n)[:,None,None],(x-67)*2,268,rf); return f
    return fr
N=[(alley,"Neon Alley: the red stick man dances to the beat"),(toronto,"City Hall: the whale jumps once"),(sunset,"Sunset Rooftop: birds fly by, lights flicker"),(river,"Riverfront: a kaiju walks through once")]
def job(i):
    fr=N[i][0](); lab=Image.new('RGB',(PW,LB),(24,18,32)); ImageDraw.Draw(lab).text((6,3),N[i][1],font=F,fill=(232,220,244)); lab=np.asarray(lab)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{PW}x{PH+LB}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','8','-pix_fmt','yuv444p',f'a_p{i}.mp4'],stdin=subprocess.PIPE)
    for k in range(FPS*SEC): p.stdin.write(np.vstack([np.clip(fr(k/FPS)[:PH],0,255).astype('u1'),lab]).tobytes())
    p.stdin.close(); return p.wait()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as q: print(list(q.map(job,range(4))))
    subprocess.run(['ffmpeg','-v','error','-y']+sum([['-i',f'a_p{i}.mp4'] for i in range(4)],[])+['-filter_complex','[0][1][2][3]xstack=inputs=4:layout=0_0|w0+16_0|0_h0|w0+16_h0:fill=0x181220,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium','-movflags','+faststart','moving-cities.mp4'],check=True)
