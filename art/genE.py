"""Demons with moods, both hands, the meters, the lettering, and the two mini games: the scratch solo and the crate dig.
Run after genC.py. A cover listed in covers/ is in the game, so leaving a file out leaves that record out."""
import glob, os, random, wave, sys, numpy as np, math, m
from genC import small, spr1, panel, u32, spr
from concurrent.futures import ProcessPoolExecutor as P
from ui import *
import moods, hand9, hand11, crowd, haunt, arms
COVER,DN=178,24                                       # the covers' size, and how far down the stand is
KEEP=2.2                                              # outline round the lettering
def col(a): return np.ascontiguousarray(a)
def demon_job(a):                                     # the body alone; the arms are apart
    i,md=a; g,al=spr1(arms.body(i,md)); B,Hd=spr(f'dem{i}{md}',g,al); _,al=spr1(lambda s:moods.MD[i](s,md))
    ext=np.array([np.abs(np.where(al[y]>40)[0]-CX).max() if (al[y]>40).any() else 0 for y in range(H)],float); em=np.array([ext[max(0,y-9):y+10].max() for y in range(H)]); em=np.convolve(np.pad(em,8,mode='edge'),np.ones(17)/17,'valid'); B.append((f'ext{i}{md}',np.maximum(em,10).astype('<i4'))); return B,Hd
def arm_job(a):
    i,s=a; c=arms.record_calls(i); B=[];Hd=[]
    for k in range(arms.WIG+2): b,h=spr(f'arm{i}{s}{k}',*spr1(arms.arm(i,s,k,c))); B+=b; Hd+=h
    return B,Hd
HEAD=[(137,6,228,122),(126,21,241,132),(127,2,227,108),(129,33,235,126)]; CHIN=[.05,.2,.1,.04]
def face_job(a):                                      # a small one for the bar: the head alone, chin at (100, 100)
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    i,md=a; Z=4; h=36*Z; f=arms.body(i,md); m.BG=(0,0,0); p=Scr(); f(p); m.BG=(255,255,255); q=Scr(); f(q); m.BG=(5,3,9)
    b=tuple(v*S for v in HEAD[i]); A=np.asarray(p.done().crop(b)).astype(float); al=255-np.clip((np.asarray(q.im.crop(b)).astype(float)-np.asarray(p.im.crop(b))).mean(2),0,255); al=np.maximum(al,A.max(2))
    w=round(h*(b[2]-b[0])/(b[3]-b[1])); im=Image.fromarray(np.dstack([A,al]).astype('u1')).resize((w,h),Image.BOX)
    e=Image.new('L',(w,h),0); d=ImageDraw.Draw(e); d.rectangle((0,0,w,int(h*.62)),fill=255); d.ellipse((w*CHIN[i],h*.2,w*(1-CHIN[i]),h),fill=255)
    a=np.asarray(im).astype(np.float32)*(np.asarray(e)/255.)[...,None].astype(np.float32); o=np.zeros((H*Z,W*Z,4),np.float32); y,x=100*Z-h,100*Z-w//2; o[y:y+h,x:x+w]=a
    k=np.asarray(Image.fromarray(((o[...,3]>110)*255).astype('u1')).filter(ImageFilter.MaxFilter(2*Z+3))).astype(np.float32); k=k*(1-o[...,3]/255)
    o[...,:3]+=k[...,None]/255*np.array([6,3,12],np.float32); o[...,3]+=k; o=o.reshape(H,Z,W,Z,4).mean((1,3)); return spr(f'face{i}{md}',o[...,:3],o[...,3])
def bubble_job(_):
    B=[];Hd=[]
    for n,f in(('burst',arms.burst),('bubble0',arms.bubble(*arms.BUB[0])),('bubble1',arms.bubble(*arms.BUB[1]))): b,h=spr(n,*spr1(f)); B+=b; Hd+=h
    Hd.append('static const short hit_at[4][2][2] = {'+', '.join('{'+', '.join('{%d, %d}'%arms.at(i,s) for s in(0,1))+'}' for i in range(4))+'};')
    Hd.append(f'enum {{ WIG={arms.WIG}, MARKS={len(arms.SHEET)}, MARK_N=88, TINY_N=34, ARROW_N=48 }};')
    return B+[('marks',col(arms.big_marks())),('swear',col(arms.small_marks())),('arrow',col(arms.arrow_mask()))],Hd
def over_job(_):                                      # GAME OVER, as wide as the screen, on a soft dark halo
    from PIL import Image, ImageFilter
    im=Image.open('gameover.png').convert('RGBA'); im=im.crop(im.getbbox()); h=round(W*im.height/im.width); a=np.asarray(im).astype(np.float32); a[...,:3]*=a[...,3:]/255
    a=np.dstack([np.asarray(Image.fromarray(a[...,k]).resize((W,h),Image.BOX)) for k in range(4)]); f=np.zeros((H,W,4),np.float32); f[6:6+h]=a
    al=f[...,3]; dark=np.minimum(np.asarray(Image.fromarray(al.astype('u1')).filter(ImageFilter.GaussianBlur(5))).astype(np.float32)*.9,255)*(1-al/255)
    return spr('over',f[...,:3]+dark[...,None]/255*np.array([6,3,12],np.float32),al+dark)
def hand_job(_):
    g,al=spr1(lambda sc:hand9.rest(sc,20,-16)); g[318:]=0; al[318:]=0; B,Hd=spr('hand',g,al); Hd.append('enum { HAND_DX=20,HAND_DY=-16 };'); return B,Hd
def point_job(_):
    f=hand11.draw('b'); g,al=spr1(lambda sc:f(sc,240,5)); B,Hd=spr('point',g,al); Hd.append('enum { TIP_X=240,TIP_Y=6 };'); return B,Hd
def claw_job(_):
    g,al=spr1(claws); return spr('claws',g,al)
def meter_job(_):
    B=[];Hd=[]
    for n,f in(('heart0',lambda s:heart(s,100,100,9.5,0)),('heart1',lambda s:heart(s,100,100,9.5,1)),('heart2',lambda s:heart(s,100,100,11,1,True)),('big0',lambda s:heart(s,100,100,12.5,0)),('big1',lambda s:heart(s,100,100,12.5,1)),('tarm',lambda s:tonearm(s,po(.66,-24)))): b,h=spr(n,*spr1(f)); B+=b; Hd+=h
    return B,Hd
def title_job(_):
    a=[small(title(k)) for k in range(3)]; return [('title',u32(panel(a[0]))),('pills',col(np.array([u32(panel(v[240:278])) for v in a])))],['enum { PILL_Y=240, PILL_H=38 };']
def font_job(_):
    B=[];Hd=[]
    for name,f_,sz in(('fhuge','d',40),('fbig','d',33),('fmid','d',27),('fsm','8',25),('ftiny','7',21)):
        k=4; f=font(f_,sz); f=f.font_variant(size=sz*k); a,d=f.getmetrics(); pad=4; h=(a+d)//k+1+2*pad; off=0; tab=[]; px=[]; st=int(KEEP*k)
        for c in range(32,127):
            w=max(1,int((max(f.getbbox(chr(c))[2],f.getlength(chr(c)))+3)//k)+2*pad)
            for s in(0,st):
                im=Image.new('L',(w*k,h*k)); ImageDraw.Draw(im).text((pad*k,(pad+(a+d)/k/2)*k),chr(c),font=f,fill=255,stroke_width=s,anchor='lm'); px.append(np.asarray(im.resize((w,h),Image.BOX)).T[:,::-1].tobytes())
            tab+=[off,w,round(f.getlength(chr(c))*64/k)]; off+=2*w*h
        B+=[(name,np.frombuffer(b''.join(px),'u1')),(name+'_t',np.array(tab,'<i4'))]; Hd.append(f'enum {{ {name}_H={h},{name}_MID={round(pad+(a+d)/k/2)} }};')
    return B,Hd
# ---- the scratch solo
def deck_job(_):
    sc=Scr(); deck(sc); disc(sc,rot=9,cen=PUR); a=small(sc.done())[181:]; v=A/np.maximum(YY[::S,::S]+.5-HY,1); pu=(XX[::S,::S]+.5-CX)*v/F; pw=v-V0; r=np.hypot(pu,pw); th=np.arctan2(pw,pu); L=[]
    for x in range(W):
        for y in range(H-1,180,-1):
            if YY[y*S,0]>HY+4 and r[y,x]<.29: L+=[x*320+319-y,int(th[y,x]/(2*math.pi)*1024)&1023|(2 if r[y,x]<.03 else 1 if r[y,x]>.245 else 0)<<16 if r[y,x]<.27 else 3<<16]
    e=[int(round(np.interp(x,[-30,38,327,400],[320,181,181,320]))) for x in range(W)]
    return [('sdeck',u32(panel(a))),('slabel',np.array(L,'<u4')),('sedge',np.array(e,'<i4'))],[f'enum {{ SDECK_N=139, SLABEL_N={len(L)//2} }};']
def crowd_job(_):
    """a table per person, then the sprites: body, and raised arms in ARM_F places of their sway"""
    k=4; crowd.crowd(Image.new('RGB',(W*k,H*k)),0,0,1,k); T=[]; px=[]; n=[0]
    def put(im,ox,oy):
        a=np.asarray(im).astype('f4'); al=a[...,3:]/255; a=np.dstack([a[...,:3]*al,a[...,3]]); h,w=a.shape[0]//k,a.shape[1]//k; a=a[:h*k,:w*k].reshape(h,k,w,k,4).mean((1,3)); on=a[...,3]>1; ys=np.where(on.any(1))[0]; xs=np.where(on.any(0))[0]; a=a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; q=panel(a); o=n[0]; px.append(u32(q[...,:3],q[...,3]).ravel()); n[0]+=q.shape[0]*q.shape[1]; return [o,q.shape[0],q.shape[1],xs[0]+ox,ys[0]+oy]
    for p,x,y,s,ph,ar,sd,sk,sh in crowd.CA[(k,)]:
        x0,y0=round(x-crowd.OX*s),round(y-crowd.OY*s); pp=p.crop((0,0,p.width//k*k,min(p.height,int(((198 if 42<x<323 else 320)-y0)*k))//k*k)); row=put(pp,x0,y0)+[int(ph*256),int(ar*256),1 if sk else 0]
        for f in range(4):
            if not sk: row+=[0]*5; continue
            bx,by=round(x-4*s),round(y-3*s); im=Image.new('RGBA',(int(8*s+2)*k,int(7*s+2)*k),sk+(0,)); d=ImageDraw.Draw(im); sw=(-.45,-.15,.15,.45)[f]
            def Ln(a,q,w,c):
                a=(a[0]-bx,a[1]-by); q=(q[0]-bx,q[1]-by); d.line([(a[0]*k,a[1]*k),(q[0]*k,q[1]*k)],fill=c,width=max(1,int(w*k)))
                for u in(a,q): d.ellipse(((u[0]-w/2)*k,(u[1]-w/2)*k,(u[0]+w/2)*k,(u[1]+w/2)*k),fill=c)
            for g in((-1,1) if ph>.45 else (sd,)):
                a=(x+g*1.72*s,y+2.7*s); e=(x+g*2.2*s,y+.7*s); h=(x+g*1.95*s+sw*s,y-1.35*s); q=(e[0]+(h[0]-e[0])*.12,e[1]+(h[1]-e[1])*.12); Ln(e,h,.62*s,sk); d.ellipse(((h[0]-.46*s-bx)*k,(h[1]-.55*s-by)*k,(h[0]+.46*s-bx)*k,(h[1]+.42*s-by)*k),fill=sk); Ln(a,q,.95*s,sh)
            row+=put(im,bx,by)
        T.append(row)
    return [('crowd',np.concatenate(px)),('crowd_t',np.array(T,'<i4'))],[f'enum {{ CROWD_N={len(T)}, CROWD_COLS={len(T[0])} }};']
# ---- the crate dig
def shop_job(_):
    import shelf, wood
    sc=Scr(); r=lambda *v:[q*S for q in v]; sc.im.paste(Image.fromarray(shelf.wall(True).astype('u1'))); v=Image.new('L',(W*S,H*S)); ImageDraw.Draw(v).polygon(r(50,212+DN,79,40,295,40,324,212+DN),fill=205); v=v.filter(ImageFilter.GaussianBlur(9)); sc.im.paste((10,4,18),(0,0),v); sc.d=ImageDraw.Draw(sc.im)
    wood.post(sc.im,(79,54+DN//2),(56,212+DN),8,301); wood.post(sc.im,(295,54+DN//2),(318,212+DN),8,302); back=small(sc.done())
    f=wood.stand(); f_=Image.new('RGBA',f.size); f_.paste(f,(0,DN*S)); f=f_; G=Image.new('RGBA',f.size); gd=ImageDraw.Draw(G)
    for i in range(2):                               # records already flipped, lying against the stand
        y=202.5+DN+i*3.6; w=COVER+10+i*6; c=((150,30,44),(196,170,120))[i]; q=r(187-w/2,y,187+w/2,y,187+w/2+3,y+9,187-w/2-3,y+9); gd.polygon(q,fill=tuple(int(v*(.45+.12*i)) for v in c)+(255,)); gd.line(q[:4],fill=c+(255,),width=int(1.4*S))
    G.alpha_composite(f.crop((0,(209+DN)*S,W*S,H*S)),(0,(209+DN)*S)); lo=Image.new('RGBA',f.size); lo.paste(f.crop((0,0,W*S,(209+DN)*S)),(0,0)); lo.alpha_composite(G)
    a=np.asarray(lo).astype('f4'); a[...,:3]*=a[...,3:]/255; a=a.reshape(H,S,W,S,4).mean((1,3)); a[a[...,3]<2]=0; B,Hd=spr('stand',a[...,:3],a[...,3])
    y,x=np.mgrid[0:H,0:W]+.5; g=np.exp(-(np.maximum(np.maximum(np.abs(x-187)-COVER/2+2,0),np.maximum(np.abs(y-206.5-DN+COVER/2)-COVER/2+2,0))/17)**2)*.62*255
    d=np.hypot(*(np.mgrid[-28:29,-28:29])); hl=.75*np.exp(-(d/2.6)**2)+.38*np.exp(-(d/7.5)**2)+.13*np.exp(-(d/18)**2)-.012; led=np.dstack([np.clip((1.5-d)*.8+.5,0,1)*255,np.clip(hl,0,1.25)*200])
    Hd.append('static const short led_at[12][2] = {'+', '.join('{%d, %d}'%(round(a-.5),round(b-.5)+DN) for a,b in wood.LED)+'};')
    return B+[('shop',u32(panel(back))),('aura',col(panel(g.astype('u1')[...,None])[...,0])),('led',col(led.astype('u1')))],Hd
def cover_job(f):
    im=Image.open(f).convert('RGB'); hv=haunt.haunt(im.resize((560,560),Image.LANCZOS)); return [('_cov',col(np.array([u32(panel(np.asarray(v.resize((COVER,COVER),Image.LANCZOS)))) for v in(im,hv)])))],[]
# ---- sounds
def sound_job(_):
    SR=44100; rng=np.random.default_rng(21); fx=[]; Hd=[]
    def band(v,lo,hi): X=np.fft.rfft(v); f=np.fft.rfftfreq(len(v),1/SR); return np.fft.irfft(X*(f/lo)**2/(1+(f/lo)**2)/(1+(f/hi)**4)**.5,len(v))
    def add(name,v,g): v=v/np.abs(v).max()*g; v[-300:]*=np.linspace(1,0,300); Hd.append(f'enum {{ FX3_{name}={sum(map(len,fx))},FX3_{name}_N={len(v)} }};'); fx.append(v)
    t=np.arange(int(.21*SR))/SR; n=band(rng.standard_normal(len(t)),900,6500); add('FLIP',n/n.std()*np.sin(np.pi*np.clip(t/.12,0,1))**2*.3+np.sin(2*np.pi*(95*(t-.1)-180*(t-.1)**2))*np.exp(-np.maximum(t-.1,0)*38)*(t>.1)*.7,.34)
    t=np.arange(int(1.2*SR))/SR; s=0
    for k,f in enumerate((220,277.2,329.6,440)): q=np.maximum(t-k*.09,0); s=s+np.sign(np.sin(2*np.pi*f*q))*np.exp(-q*3.2)*(t>k*.09)
    add('GRAB',band(s,120,3200),.45)
    t=np.arange(int(.55*SR))/SR; ph=2*np.pi*np.cumsum(52+7*np.sin(2*np.pi*3.1*t))/SR; add('MURMUR',sum(np.sin(ph*k+k)/k**.7 for k in range(1,12))*(.6+.4*np.sin(2*np.pi*23*t))*np.sin(np.pi*np.clip(t/.55,0,1))**.7,.3)
    # claws clicking together, and one being swatted away
    t=np.arange(int(.62*SR))/SR; o=np.zeros(len(t))
    for k in range(13): a=int((.02+k*.043+rng.uniform(-.006,.006))*SR); u=np.arange(len(t)-a)/SR; f=rng.uniform(1900,3400); o[a:]+=(np.sin(2*np.pi*f*u)+.6*np.sin(2*np.pi*f*1.53*u)+.5*rng.standard_normal(len(u)))*np.exp(-u*95)*rng.uniform(.6,1)*(.5+.5*k/12)
    add('CLAW',band(o,900,6000),.5)
    t=np.arange(int(.6*SR))/SR; o=np.sin(2*np.pi*(70*t+9*(1-np.exp(-t*30))))*np.exp(-t*11)*1.2+band(rng.standard_normal(len(t)),500,4200)*np.exp(-t*34)*1.3
    for f,g_ in((523,.5),(1187,.35),(1741,.25),(2630,.16)): o+=g_*np.sin(2*np.pi*f*t)*np.exp(-t*(9+f/260))
    add('BLOCK',np.tanh(o),.75)
    import subprocess
    # the person's own sounds, silence trimmed off both ends
    for name,f in(('SUCCESS','success.wav'),('DEATH','death.mp3')): v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float); on=np.where(np.abs(v)>.004)[0]; add(name,v[max(0,on[0]-800):on[-1]+800].copy(),.66)
    # drums for the solo, four beats a loop: steady, and for going nuts
    BT=79380//4; dr=np.zeros((2,79380*2)); tt=np.arange(12000)/SR; z=rng.standard_normal(12000); kick=np.sin(2*np.pi*(48*tt+7*(1-np.exp(-tt*28))))*np.exp(-tt*13); hat=np.diff(z,prepend=0)*np.exp(-tt*45); clap=(z-np.convolve(z,np.ones(40)/40,'same'))*np.exp(-tt*16)
    def put(k,y,b,g_): a=int(b*BT); dr[k,a:a+len(y)]+=y*g_
    for k in(0,1):
        for b in range(4):
            put(k,kick,b,.75); put(k,hat,b+.5,.13)
            if b&1: put(k,clap,b,.16)
            if k: put(k,kick,b+.5,.45); put(k,hat,b+.25,.1); put(k,hat,b+.75,.1)
    dr=dr[:,:79380]+dr[:,79380:]; dr=np.tanh(dr*.8)
    # a crowd: many short voices over a wash, wrapped so it loops
    def voices(N,count,rise,wrap):
        o=np.zeros(N); 
        for _ in range(count):
            L=int(rng.uniform(.5,1.7)*SR); u=np.arange(L)/L; f0=rng.uniform(190,560)*(1+rise*np.sin(np.pi*u*rng.uniform(.5,1))*rng.uniform(.1,.6)); f0*=1+.012*np.sin(2*np.pi*rng.uniform(4,7)*u*L/SR); p=np.cumsum(f0)/SR; v=2*((p+rng.random())%1)-1; F1,F2=((700,1150),(430,1000),(560,1800),(800,1300))[rng.integers(4)]
            X=np.fft.rfft(v+.25*rng.standard_normal(L)); f=np.fft.rfftfreq(L,1/SR); v=np.fft.irfft(X*(1/(1+((f-F1)/110)**2)+.6/(1+((f-F2)/170)**2)+.12/(1+((f-2800)/500)**2)),L); v/=v.std(); v*=np.minimum(u/.12,1)*np.minimum((1-u)/.4,1)*rng.uniform(.3,1)
            a=int(rng.integers(N if wrap else max(1,int(N*.45)))); np.add.at(o,(np.arange(L)+a)%N,v) if wrap else o.__setitem__(slice(a,min(N,a+L)),o[a:min(N,a+L)]+v[:min(N,a+L)-a])
        return o
    N=4*SR; c=voices(N,110,1,True); w=rng.standard_normal(N); X=np.fft.rfft(w); f=np.fft.rfftfreq(N,1/SR); w=np.fft.irfft(X*np.exp(-(np.log((f+1)/1300)/.55)**2),N); c=c/c.std()+.9*w/w.std()
    for _ in range(420): a=int(rng.integers(N)); L=900; np.add.at(c,(np.arange(L)+a)%N,band(rng.standard_normal(L),900,4500)*np.exp(-np.arange(L)/170)*rng.uniform(.5,1.6))
    c=np.tanh(c/c.std()*.5)
    N=int(2.4*SR); r=voices(N,150,1.6,False); w=rng.standard_normal(N); w=band(w,700,2600); t=np.arange(N)/SR; e=np.minimum(t/.12,1)*np.exp(-np.maximum(t-.9,0)*1.7); r=(r/r.std()+w/w.std())*e
    for a,f in((.25,2300),(.7,2700)): q=np.clip(t-a,0,None); r+=1.1*np.sin(2*np.pi*(f*q+500*q*q))*(q>0)*np.exp(-q*7)*np.minimum(q/.02,1)
    add('ROAR',np.tanh(r/r.std()*.6),.7)
    return [('drums',(dr*22000).astype('<i2')),('fx3',(np.concatenate(fx)*32000).astype('<i2')),('cheer',(c/np.abs(c).max()*26000).astype('<i2'))],Hd+[f'enum {{ CHEER_N={len(c)} }};']
def go(a): return a[0](a[1])
if __name__=='__main__':
    cv=sorted(glob.glob('covers/*.jpg')); J=[(demon_job,(i,k)) for i in range(4) for k in range(3)]+[(face_job,(i,k)) for i in range(4) for k in range(3)]+[(arm_job,(i,k)) for i in range(4) for k in(0,1)]+[(bubble_job,0)]+[(f,0) for f in(over_job,point_job,hand_job,claw_job,shop_job,meter_job,title_job,font_job,deck_job,crowd_job,sound_job)]+[(cover_job,f) for f in cv]
    if len(sys.argv)>1: J=[j for j in J if j[0].__name__.split('_')[0] in sys.argv[1:]]
    with P(4) as p: R=list(p.map(go,J))
    blobs=[]; hdr=[f'enum {{ COVERS={len(cv)}, COVER={COVER}, COVER_Y2={int(413+2*DN)} }};']; co=[]
    for B,Hd in R:
        hdr+=Hd
        for n,a in B:
            if n=='_cov': co.append(a)
            else: np.ascontiguousarray(a).tofile(f'../gen/{n}.bin'); blobs.append(n)
    if co: np.array(co).tofile('../gen/covers.bin'); blobs.append('covers')
    if len(sys.argv)==1:
        open('../gen/assets5.h','w').write('\n'.join(hdr)+'\n'+''.join(f'extern const unsigned char a_{b}[];\n' for b in blobs))
        open('../gen/assets5.S','w').write('.section .note.GNU-stack,"",%progbits\n.section .rodata\n'+''.join(f'.balign 16\n.globl a_{b}\na_{b}:\n.incbin "gen/{b}.bin"\n' for b in blobs))
