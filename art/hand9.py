"""The resting hand, cut from a photo (hand_src.png)."""
from hand7 import *
from scipy import ndimage as nd
import os
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'hand_src.png')
ROT,SC,PIV,AT=21,.32,(128,318),(73,297)          # degrees clockwise, size, wrist in the picture, wrist on screen
_c=[None]
def smooth(a,m):                                   # take the veins out: keep the broad shading and the fine skin grain, drop what's between
    im=Image.new('L',(m.shape[1],m.shape[0])); ImageDraw.Draw(im).polygon([(70,190),(84,160),(112,142),(150,126),(188,124),(212,128),(236,146),(243,180),(256,204),(284,214),(268,250),(216,292),(196,350),(184,470),(10,470),(36,350),(44,290),(58,235)],fill=255)
    f=m.astype('f4'); G=lambda x,s: nd.gaussian_filter(x,(s,s,0) if x.ndim==3 else s,mode='nearest')
    r=nd.gaussian_filter(np.asarray(im)/255.,7)*np.clip((nd.distance_transform_edt(np.pad(m,((0,40),(0,0)),mode='edge'))[:-40]-1)/7,0,1); r=r[...,None]
    o=a.copy()
    for s in(15,11):
        k=f[...,None]; b=G(o*k,s)/np.maximum(G(f,s),1e-3)[...,None]; fine=a-G(a*k,1.1)/np.maximum(G(f,1.1),1e-3)[...,None]; o=o*(1-r)+(b+fine*.9)*r
    return o
def cut():
    a=np.asarray(Image.open(SRC).convert('RGB')).astype('f4'); D=np.abs(a-22).max(2)
    m=nd.binary_fill_holes(nd.binary_closing(np.pad(D>26,8),iterations=3))[8:-8,8:-8]; lb,n=nd.label(m); m=lb==1+np.argmax(nd.sum(m,lb,range(1,n+1)))
    m=nd.binary_erosion(m,iterations=1,border_value=1); i=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=2,border_value=1),return_distances=False,return_indices=True); a2=a[i[0],i[1]]; a=np.where(m[...,None],a,a2)
    a=smooth(a,m)
    al=np.clip(nd.gaussian_filter(m.astype('f4'),.9)*1.5-.3,0,1)
    g=a.mean(2,keepdims=True); a=g+(a-g)*1.28; a=255*np.clip(a/255*np.array([1.13,1.03,.97]),0,1)**.96
    return Image.fromarray(np.dstack([np.clip(a,0,255),al*255]).astype('u1'),'RGBA')
def place(dx,dy):
    k=1/(SC*S); t=math.radians(ROT); c,s=math.cos(t)*k,math.sin(t)*k; x,y=(AT[0]+dx)*S,(AT[1]+dy)*S
    if _c[0] is None: _c[0]=cut()
    q=_c[0]; p=Image.new('RGBA',(q.width+40,q.height+40)); p.paste(q,(20,20)); u,v=PIV[0]+20,PIV[1]+20
    return p.transform((W*S,H*S),Image.AFFINE,(c,s,u-c*x-s*y,-s,c,v+s*x-c*y),Image.BICUBIC)
def scr(p,dx=0,dy=0):                              # picture point to screen point
    t=math.radians(ROT); x,y=(p[0]-PIV[0])*SC,(p[1]-PIV[1])*SC; return (AT[0]+dx+x*math.cos(t)-y*math.sin(t),AT[1]+dy+x*math.sin(t)+y*math.cos(t))
def rest(sc,dx=0,dy=0):
    comp(sc,place(dx,dy))
    cuff(sc,scr((128,306),dx,dy),scr((92,484),dx,dy),26.8,8)
def comp(sc,h):
    A=np.asarray(h)[...,3]; Q=S//2 or 1; sm=np.asarray(h.getchannel('A').resize((W*2,H*2),Image.BOX)).astype('f4')/255
    sh=np.maximum(nd.shift(nd.gaussian_filter(sm,4),(9,5),order=1)*.8,nd.shift(nd.gaussian_filter(sm,1.8),(4,2),order=1)*.75); sh=np.asarray(Image.fromarray((np.clip(sh,0,1)*255).astype('u1')).resize((W*S,H*S),Image.BILINEAR)).astype('f4')/255
    im=np.asarray(sc.im).astype('f4')*(1-sh[...,None]*.92); a=np.asarray(h).astype('f4'); al=a[...,3:]/255; c=a[...,:3]
    # neon from the record on the edges facing it
    e=np.asarray(Image.fromarray((np.clip(sm-nd.shift(nd.gaussian_filter(sm,2.2),(2.5,-2.5),order=1),0,1)*255).astype('u1')).resize((W*S,H*S),Image.BILINEAR)).astype('f4')[...,None]/255
    c=c*(1-e*.35)+np.array([190,70,255.])*e*.45
    sc.im.paste(Image.fromarray(np.clip(im*(1-al)+c*al,0,255).astype('u1')))
    G=np.asarray(sc.gl).astype('f4'); G*=(1-np.maximum(al,sh[...,None]*.7)); sc.gl.paste(Image.fromarray(G.astype('u1')))
