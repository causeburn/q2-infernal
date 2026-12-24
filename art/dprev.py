from cities import *
from demons import *
import hand7
def base(c,d=None,hand=True):
    sc=Scr(); CITIES[c][1](sc)
    if d is not None: sc.paint(np.exp(-(np.hypot((XX-CX)/1.25,(YY-110))/88)**2)*.5,(4,6,8)); G=np.asarray(sc.gl).astype('f4'); G*=(1-.6*np.exp(-(np.hypot((XX-CX)/1.25,(YY-110))/88)**2))[...,None]; sc.gl.paste(Image.fromarray(G.astype('u1')))
    deck(sc); disc(sc,rot=.5); vortex(sc)
    if d is not None: DEM[d][1](sc)
    sc.line(arcp(.27,-172,-8),ACID,2.6,.9); tonearm(sc,po(.66,-24))
    if hand: hand7.rest(sc)
    return sc.done()
def j(a): return base(*a)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as q: B=list(q.map(j,[(i,None) for i in range(4)]+[(0,1),(1,2),(2,3),(3,0)]))
    for i,b in enumerate(B): b.save(f'full{i}.png')
    for nm,bb in(('c4.png',B[:4]),('d4.png',B[4:])):
        t=Image.new('RGB',(W*4+10,H*4+10)); [t.paste(b.resize((W*2,H*2),Image.LANCZOS),((i%2)*(W*2+10),(i//2)*(H*2+10))) for i,b in enumerate(bb)]; t.save(nm)
