"""Cities, demons, hand, title, and everything that moves behind the deck."""
import m, numpy as np, math, pickle
import anim1; from anim1 import *
import hand7, demons, start3
from concurrent.futures import ProcessPoolExecutor as P
def small(im): return np.asarray(im.resize((W,H),Image.BOX)).astype(np.float32)
def spr1(f):
    m.BG=(0,0,0); a=Scr(); f(a); m.BG=(255,255,255); b=Scr(); f(b); m.BG=(5,3,9)
    B,Wt=small(a.im),small(b.im); al=255-np.clip((Wt-B).mean(2),0,255); g=small(a.done()); g[(g.max(2)<4)&(al<2)]=0; return g,al
def panel(a): return np.ascontiguousarray(np.transpose(a,(1,0,2))[:,::-1])
def u32(rgb,al=None):
    r=np.clip(rgb,0,255).astype(np.uint32); a=np.full(r.shape[:2],255,np.uint32) if al is None else np.clip(al,0,255).astype(np.uint32); return (a<<24|r[...,0]<<16|r[...,1]<<8|r[...,2]).astype('<u4')
def spr(name,g,al):
    q=panel(np.dstack([g,al])); on=q.max(2)>0; xs=np.where(on.any(1))[0]; ys=np.where(on.any(0))[0]; x0,x1,y0,y1=xs[0],xs[-1]+1,ys[0],ys[-1]+1; q=q[x0:x1,y0:y1]
    return [(name,u32(q[...,:3],q[...,3]))],[f'enum {{ {name}_X={x0},{name}_P={y0},{name}_W={x1-x0},{name}_N={y1-y0} }};']
def scene(i,moving=True):
    sc=Scr(); REC.clear(); CITIES[i][1](sc); rec=list(REC)
    deck(sc); sc.paint((PR<1.12)*(PR>1.07)*1.,(20,10,32)); G=np.array(sc.gl); G[(PR<1.13)&(YY>HY+5)]=0; sc.gl.paste(Image.fromarray(G)); disc(sc,rot=.5); vortex(sc); return small(sc.done()),rec
def lum(a): return a.max(2)
def city_job(i):
    a,rec=scene(i); B=[(f'bg{i}',u32(panel(a)))]; Hd=[]
    t=np.asarray(Image.fromarray(np.clip(a[0:181,20:355],0,255).astype('u1')).resize((67,38),Image.LANCZOS)); B.append((f'thumb{i}',u32(panel(t))))
    if i==1:
        im=Image.new('L',(W*4,H*4),255); D=ImageDraw.Draw(im); q=lambda v:[(x*4,y*4) for x,y in v]; D.polygon(q([(133,150),(160,129),(214,129),(241,150),(241,200),(133,200)]),fill=0); D.rectangle((0,158*4,W*4,H*4),fill=0)
        for x in(122,252): D.rectangle(((x-9)*4,131*4,(x+9)*4,H*4),fill=0)
        B.append(('mask1',panel(np.asarray(im.resize((W,H),Image.BOX))[...,None])[...,0]))
    if i==3:
        s2=anim1.src[anim1.src.index("def river(sc):"):]; s2=s2[:s2.index("    G_=[")]; g=dict(vars(anim1)); exec(s2,g); sc=Scr(); g['river'](sc); sk=small(sc.done())
        k=np.clip(1-(np.abs(a-sk).max(2)-6)/26,0,1); k[132:]=0; B.append(('mask3',(panel(k[...,None])[...,0]*255).astype('u1')))
    if i==2:
        r=random.Random(5); ok=[q for q in rec if q[1]<128 and -1<q[0]<368 and a[int(q[1]+q[3]/2),int(q[0]+q[2]/2)].max()>95]; pk=r.sample(ok,18)
        Hd.append('static const short flick[18][4] = {'+', '.join('{%d, %d, %d, %d}'%(int(x),int(y),math.ceil(w+.4),math.ceil(h+.4)) for x,y,w,h in pk)+'};')
    return B,Hd
def demon_job(i):
    g,al=spr1(demons.DEM[i][1]); B,Hd=spr(f'demon{i}',g,al)
    ext=np.array([np.abs(np.where(al[y]>40)[0]-CX).max() if (al[y]>40).any() else 0 for y in range(H)],float); em=np.array([ext[max(0,y-9):y+10].max() for y in range(H)]); em=np.convolve(np.pad(em,8,mode='edge'),np.ones(17)/17,'valid'); B.append((f'ext{i}',np.maximum(em,10).astype('<i4'))); return B,Hd
def hand_job(_):
    g,al=spr1(lambda sc:hand7.rest(sc,20,-16)); g[318:]=0; al[318:]=0; B,Hd=spr('hand',g,al); Hd.append('enum { HAND_DX=20,HAND_DY=-16 };'); return B,Hd
def point_job(_):
    g,al=spr1(lambda sc:hand7.draw(sc,240,2)); B,Hd=spr('point',g,al); Hd.append('enum { TIP_X=240,TIP_Y=6 };'); return B,Hd
def title_job(_):
    im=Image.open('title_art.png'); w,h=im.size; cw=h*W/H; cx=w*.5045; a=np.asarray(im.crop((int(cx-cw/2),0,int(cx+cw/2),h)).resize((W,H),Image.LANCZOS)).astype('f4')
    k=(np.clip((np.arange(H)-268)/30,0,1)*.8)[:,None,None]; a=a*(1-k)+np.array([6,3,12])*k; B=[('title',u32(panel(a)))]; Hd=[]
    s=open('start3.py').read(); s=s[s.index("def start_s(k):"):s.index("if __name__")]; s=s.replace(s[s.index("    im=Image.open"):s.index("    sc=Scr()")],"").replace(s[s.index("sc.im.paste"):s.index("\n",s.index("sc.im.paste"))],"").replace("sc=Scr(); ","").replace("def start_s(k):","def pill(sc,k):").replace("return sc.done()","return"); s='\n'.join(l for l in s.split('\n') if 'sc.paint(np.clip((YY-268)' not in l or True).replace("sc.paint(np.clip((YY-268)/30,0,1)*.8,(6,3,12)); ","")
    s=s.replace("    sc=Scr(); \n","\n"); g=dict(vars(start3)); exec(s,g)
    for k in range(3): b,hd=spr(f'pill{k}',*spr1(lambda sc:g['pill'](sc,k))); B+=b; Hd+=hd
    return B,Hd
def whale_job(_):
    g,al=spr1(whale); return spr('whale',g,al)
def kaiju_job(k):
    g,al=spr1(kaiju(k/12)); x0,y0,x1,y1=120,20,310,154; return [(f'_kj{k:02d}',u32(panel(np.dstack([g,al])[y0:y1,x0:x1])[...,:3],panel(np.dstack([g,al])[y0:y1,x0:x1])[...,3]))],[]
P_=None
def misc_job(_):
    s=open('anim2.py').read(); g={}; exec(s[:s.index("def alley():")],g); neon=g['neon']; PS=g['P_']; fr=[]
    for i in range(6):
        for j in range(8):
            u=j/7; u=u*u*(3-2*u); a,b=np.array(PS[i],float),np.array(PS[(i+1)%6],float); p=a+(b-a)*u; p[:7,1]+=1.6*math.sin(math.pi*j/8)-1
            def d(D):
                q=lambda v:((v[0]-4)*6,(v[1]-10)*6); c=(255,46,56)
                for ln in((1,2),(1,3,4),(1,5,6),(2,7,8),(2,9,10)):
                    pts=[q(p[z]) for z in ln]; D.line(pts,fill=c,width=13,joint='curve')
                    for x,y in pts: D.ellipse((x-6,y-6,x+6,y+6),fill=c)
                x,y=q(p[0]); D.ellipse((x-27,y-27,x+27,y+27),outline=c,width=12)
            n=neon(116,148,d).reshape(74,2,58,2,3).mean((1,3))[...,0]; fr.append(np.clip(n/2.1,0,255).astype('u1').T[:,::-1])
    B=[('dance',np.ascontiguousarray(np.array(fr)))]; bd=[]
    for f in range(9):
        w=math.sin((f/8-.5)*math.pi) ; z=1.65*6; S_=lambda px,py:(150+px*z,120+py*z); im=Image.new('L',(300,240)); D=ImageDraw.Draw(im)
        for o in(-1,1):
            tip=(-1.5+o*4.6,-w*6.2+(-.6 if o<0 else 0)); ex,ey=o*2.6-.2,-w*3.6-1.0; D.polygon([S_(1.6,-.3),S_(ex+1.1,ey),S_(*tip),S_(ex-1.2,ey+1.7),S_(-1.6,.5)],fill=255)
        D.polygon([S_(5.2,-.4),S_(3.6,-1.2),S_(0,-1),S_(-4,0),S_(-6.4,-.4),S_(-6.2,1),S_(-3,1),S_(1,1.2),S_(3.6,.5)],fill=255)
        bd.append(np.asarray(im.resize((50,40),Image.BOX)).T[:,::-1])
    B.append(('bird',np.ascontiguousarray(np.array(bd).astype('u1'))))
    yy,xx=np.mgrid[0:H,0:W]; dim=np.exp(-(np.hypot((xx-CX)/1.25,yy-110)/88)**2)*140+34; dim[182:]=0; B.append(('dim',np.ascontiguousarray(dim.astype('u1').T[:,::-1])))
    return B,['enum { DANCE_W=58, DANCE_N=74, BIRD_W=50, BIRD_N=40, KJ_W=190, KJ_N=134 };']
def go(a): return a[0](a[1])
if __name__=='__main__':
    J=[(city_job,i) for i in range(4)]+[(demon_job,i) for i in range(4)]+[(hand_job,0),(point_job,0),(title_job,0),(whale_job,0),(misc_job,0)]+[(kaiju_job,k) for k in range(12)]
    with P(4) as p: R=list(p.map(go,J))
    blobs=[]; hdr=[]; kj=[]
    for B,Hd in R:
        hdr+=Hd
        for n,a in B:
            if n[0]=='_': kj.append(a)
            else: np.ascontiguousarray(a).tofile(f'../gen/{n}.bin'); blobs.append(n)
    np.array(kj).tofile('../gen/kaiju.bin'); blobs.append('kaiju')
    open('../gen/assets3.h','w').write('\n'.join(hdr)+'\n'+''.join(f'extern const unsigned char a_{b}[];\n' for b in blobs))
    open('../gen/assets3.S','w').write('.section .note.GNU-stack,"",%progbits\n.section .rodata\n'+''.join(f'.balign 16\n.globl a_{b}\na_{b}:\n.incbin "gen/{b}.bin"\n' for b in blobs))
