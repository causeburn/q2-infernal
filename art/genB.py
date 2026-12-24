"""Second asset pack: look-alike symbols, banner, mist, scream. Run after gen.py."""
import numpy as np, math, wave
from m import *
import banish2 as bn
from scipy.ndimage import gaussian_filter
S_=bn.SYM; arc=bn.arc; star=bn.star
lid=[S_['eye'][0],S_['eye'][1]]; iris=arc(0,0,.34,0,360); lash=S_['eye'][3:]
dn=[[(x,-y) for x,y in l] for l in lash]
sm=[(x*.8,y*.8) for x,y in star]
SETS=[[S_['L%d'%i] for i in range(1,7)],
 [S_['P1'],S_['P2'],S_['P3'],S_['P4'],[arc(0,0,1,0,360),arc(0,0,.76,0,360),sm],[arc(0,0,1,0,360),star[:3],star[3:]]],
 [lid+[iris]+lash,lid+[iris]+dn,lid+[iris]+lash[1:],lid+[iris]+lash+dn[:1],lid+[[(0,-.42),(0,.42)]]+lash,lid+[iris,arc(0,0,.1,0,360)]+lash]]
flat=[s for g in SETS for s in g]
N=152; K=4; masks=[]; paths=[]
for s in flat:
    im=Image.new('L',(N*K,N*K)); d=ImageDraw.Draw(im); w=8.5*K
    for st in s:
        q=[(N*K/2+a*60*K,N*K/2+b*60*K) for a,b in st]; d.line(q,fill=255,width=int(w),joint='curve')
        for x,y in q: d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255)
    c=np.asarray(im.resize((N,N),Image.BOX)).astype(float); gl=np.clip(gaussian_filter(c,6)*.75+gaussian_filter(c,2)*.25,0,255)
    e=np.minimum(np.arange(N),np.arange(N)[::-1])/10; gl*=np.clip(np.minimum.outer(e,e),0,1)
    masks.append(np.stack([c.T[:,::-1],gl.T[:,::-1]],-1))
    L=[np.array(st,float) for st in s]; ln=[np.hypot(*np.diff(l,axis=0).T).sum() for l in L]; n=[max(6,int(640*x/sum(ln))) for x in ln]; n[int(np.argmax(ln))]+=640-sum(n)
    pt=[]
    for l,k in zip(L,n):
        dd=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; t=np.linspace(0,dd[-1],k); pt.append(np.c_[np.interp(t,dd,l[:,0]),np.interp(t,dd,l[:,1])])
    paths.append(np.vstack(pt)[:640])
blobs={}; hdr=[f'enum {{ GLYPH_N={N}, SETS=3, SET_N=6 }};']
blobs['glyph']=np.array(masks).astype('u1'); blobs['path']=(np.clip(np.array(paths),-1.05,1.05)*120).astype('i1')
# banner: BANISH IT! on its slanted band
def ban(bg):
    im=Image.new('RGB',(W*S,H*S),bg); d=ImageDraw.Draw(im)
    d.polygon([(x*S,y*S) for x,y in((0,206),(375,186),(375,268),(0,288))],fill=(12,2,8))
    for a,b in(((0,206),(375,186)),((0,288),(375,268))): d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=(255,34,48),width=15)
    t=Image.new('L',im.size); ImageDraw.Draw(t).text((187.5*S,237*S),"BANISH IT!",font=font('d',58),fill=255,anchor='mm'); t=t.rotate(3,Image.BICUBIC,center=(187.5*S,237*S))
    g=t.resize((W,H),Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize(im.size,Image.BILINEAR)
    m=Image.new('L',im.size); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in((0,207),(375,187),(375,267),(0,287))],fill=255)
    im.paste(Image.new('RGB',im.size,(215,20,40)),(0,0),ImageChops.multiply(g,m)); im.paste((255,255,255),(0,0),t); return np.asarray(im.resize((W,H),Image.BOX)).astype(float)
B,Wt=ban((0,0,0)),ban((255,255,255)); al=255-np.clip((Wt-B).mean(2),0,255)
q=np.dstack([B,al]).transpose(1,0,2)[:,::-1]; on=q.max(2)>0; ys=np.where(on.any(0))[0]; q=q[:,ys[0]:ys[-1]+1].astype(np.uint32)
blobs['banner']=(q[...,3]<<24|q[...,0]<<16|q[...,1]<<8|q[...,2]).astype('<u4'); hdr.append(f'enum {{ banner_X=0,banner_P={ys[0]},banner_W={W},banner_N={q.shape[1]} }};')
rng=np.random.default_rng(4)
n=sum(gaussian_filter(rng.standard_normal((64,64)),s,mode='wrap')*s**1.1 for s in(2,4,8)); r=n.ravel().argsort().argsort(); blobs['noise']=(r*255//4095).reshape(64,64).astype('u1')
y,x=np.mgrid[-24:24,-24:24]+.5; blobs['puff']=(np.clip(1-np.hypot(x,y)/24,0,1)**1.6*255).astype('u1')
SR=44100; fx=[]
def add(name,v,g): v=v/np.abs(v).max()*g; v[-300:]*=np.linspace(1,0,300); hdr.append(f'enum {{ FX2_{name}={sum(map(len,fx))},FX2_{name}_N={len(v)} }};'); fx.append(v)
def lp(v,c): X=np.fft.rfft(v); f=np.fft.rfftfreq(len(v),1/SR); return np.fft.irfft(X/(1+(f/c)**4)**.5,len(v))
t=np.arange(int(2.5*SR))/SR; f=(520+620*np.sin(np.pi*np.clip(t/2.2,0,1))**.8)*(1-.35*np.clip(t-1.2,0,2))*(1+.05*np.sin(2*np.pi*(17*t+3*t*t)))
ph=2*np.pi*np.cumsum(f)/SR; nz=rng.standard_normal(len(t)); v=np.tanh(2.2*(np.sin(ph)+.6*np.sin(1.498*ph+1)+.5*np.sin(.5*ph)+.35*nz))
breath=(nz-lp(nz,1200)); add('SCREAM',(lp(v,3600)*np.exp(-np.clip(t-.9,0,9)*2.1)+.35*lp(breath,5000)*np.clip(t/1.2,0,1)*np.exp(-np.clip(t-1.3,0,9)*2.5))*np.minimum(t/.04,1),.8)
t=np.arange(int(.035*SR))/SR; add('TICK',np.sin(2*np.pi*1300*t)*np.exp(-t*130),.4)
t=np.arange(int(.09*SR))/SR; add('TOCK',np.sin(2*np.pi*620*t)*np.exp(-t*50),.5)
t=np.arange(int(1.1*SR))/SR; add('BANISH',1.2*np.sin(2*np.pi*(41*t+12*(1-np.exp(-t*20))))*np.exp(-t*3.5)+.5*lp(sum(np.sign(np.sin(2*np.pi*f*t)) for f in(110,165,220,262)),1500)*np.exp(-t*3)*.5+.4*lp(rng.standard_normal(len(t)),3000)*np.exp(-t*16),.85)
blobs['fx2']=(np.concatenate(fx)*32000).astype('<i2')
for k,v in blobs.items(): np.ascontiguousarray(v).tofile(f'../gen/{k}.bin')
open('../gen/assets2.h','w').write('\n'.join(hdr)+'\n'+''.join(f'extern const unsigned char a_{b}[];\n' for b in blobs))
open('../gen/assets2.S','w').write('.section .note.GNU-stack,"",%progbits\n.section .rodata\n'+''.join(f'.balign 16\n.globl a_{b}\na_{b}:\n.incbin "gen/{b}.bin"\n' for b in blobs))
im=np.array(masks)[...,0].transpose(0,2,1)[:,::-1]; Image.fromarray(np.vstack([np.hstack(im[i*6:i*6+6]) for i in range(3)]).astype('u1')).save('glyphs.png')
