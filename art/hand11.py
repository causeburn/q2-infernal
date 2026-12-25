"""The pointing hand, cut out of a photo (pb.png), as a left hand to go with hand9."""
from hand7 import *
from scipy import ndimage as nd
import hand9
C={'b':dict(f='pb.png',flip=0,tip=(173,49),rot=25,sc=.355,w=(151,338),lo=(146,447),cw=51)}
UP=4
def cut(o):
    a=Image.open(o['f']).convert('RGB'); a=a.transpose(Image.FLIP_LEFT_RIGHT) if o['flip'] else a; a=np.asarray(a).astype('f4'); bg=np.median(np.concatenate([a[:12].reshape(-1,3),a[:80,-10:].reshape(-1,3)]),0)
    d=np.maximum((bg-a).max(2)*.9,((a.max(2)-a.min(2))-(bg.max()-bg.min()))*1.5); m=nd.binary_opening(nd.binary_fill_holes(d>26),iterations=1); lb,n=nd.label(m); m=lb==1+np.argmax(nd.sum(m,lb,range(1,n+1)))
    p=nd.gaussian_filter(np.pad(m,((0,30),(0,0)),mode='edge').astype('f4'),2.2)>.5; m=nd.binary_erosion(p,iterations=1)[:-30]; core=nd.binary_erosion(np.pad(m,((0,30),(0,0)),mode='edge'),iterations=2)[:-30]
    i=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); a=np.where(core[...,None],a,a[i[0],i[1]]); al=np.clip(nd.gaussian_filter(np.pad(m,((0,30),(0,0)),mode='edge').astype('f4'),.8)[:-30]*1.5-.3,0,1)
    if o['f']=='pb.png':                            # same vein smoothing as the record hand
        im=Image.new('L',(a.shape[1],a.shape[0])); ImageDraw.Draw(im).polygon([(100,250),(126,232),(160,228),(190,232),(212,250),(205,300),(192,350),(195,470),(95,470),(105,330)],fill=255); r=(nd.gaussian_filter(np.asarray(im)/255.,8)*np.clip(nd.distance_transform_edt(np.pad(m,((0,30),(0,0)),mode='edge'))[:-30]/9,0,1))[...,None]; f=m.astype('f4'); G=lambda x,s: nd.gaussian_filter(x,(s,s,0)if x.ndim==3 else s)
        for s in(13,9): b=G(a*f[...,None],s)/np.maximum(G(f,s),1e-3)[...,None]; fine=a-G(a*f[...,None],1.1)/np.maximum(G(f,1.1),1e-3)[...,None]; a=a*(1-r)+(b+fine*.9)*r
    q=np.asarray(hand9.cut()).astype('f4'); t=q[q[...,3]>250][:,:3]; s=a[al>.99]; k=min(1.35,t.mean(1).std()/s.mean(1).std()); a=(a-s.mean(0))*k+t.mean(0)*np.array([.99,.98,.97])
    # clean outline: work at UP times the size, smooth the contour itself, tuck it inside the skin and fill the edge from further in
    hh,ww=m.shape; pad=40; mm=np.pad(m,((0,pad),(0,0)),mode='edge'); sd=(nd.distance_transform_edt(mm)-nd.distance_transform_edt(~mm)).astype('f4')
    sd=nd.gaussian_filter(sd,2.6); core=sd>3.6; i=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); a=np.pad(a,((0,pad),(0,0),(0,0)),mode='edge'); e=a[i[0],i[1]]; e=nd.gaussian_filter(e,(1.6,1.6,0)); w=np.clip((sd-3.2)/2,0,1)[...,None]; a=a*w+e*(1-w)
    z=lambda x,o_: np.asarray(Image.fromarray(x.astype('f4')).resize((ww*UP,(hh+pad)*UP),o_))[:hh*UP]
    sd=nd.gaussian_filter(z(sd,Image.BICUBIC),2.); a=np.stack([z(a[...,j],Image.BICUBIC) for j in range(3)],-1)
    a*=(1-.30*np.exp(-np.maximum(sd-1.3,0)/2.2))[...,None]          # skin turning away at the edge
    al=np.clip((sd-1.3)*UP*.5+.5,0,1); return Image.fromarray(np.dstack([np.clip(a,0,255),al*255]).astype('u1'),'RGBA')
def draw(which):
    o=C[which]; q=cut(o)
    def f(sc,tx,ty):
        k=UP/(o['sc']*S); t=math.radians(o['rot']); c,s=math.cos(t)*k,math.sin(t)*k; x,y=tx*S,ty*S; p=Image.new('RGBA',(q.width+40,q.height+20)); p.paste(q,(20,20)); u,v=o['tip'][0]*UP+20,o['tip'][1]*UP+20
        h=p.transform((W*S,H*S),Image.AFFINE,(c,s,u-c*x-s*y,-s,c,v+s*x-c*y),Image.BICUBIC); hand9.comp(sc,h)
        P=lambda p:(tx+((p[0]-o['tip'][0])*math.cos(t)-(p[1]-o['tip'][1])*math.sin(t))*o['sc'],ty+((p[0]-o['tip'][0])*math.sin(t)+(p[1]-o['tip'][1])*math.cos(t))*o['sc'])
        cuff(sc,P(o['w']),P(o['lo']),o['cw']*o['sc']*1.22,8)
    return f
