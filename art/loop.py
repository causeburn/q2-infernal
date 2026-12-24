import numpy as np,sys,json
from concurrent.futures import ProcessPoolExecutor as P
SR=44100
def an(i):
    x=np.fromfile(f's{i}.raw','<i2').reshape(-1,2).astype('f4').mean(1)/32768; h=441
    lo=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); kick=np.abs(np.fft.irfft(lo*((f>35)&(f<130)),len(x))); n=len(x)//h; e=kick[:n*h].reshape(n,h).max(1); on=np.maximum(np.diff(e,prepend=0),0)
    best=(0,)
    g={1:130,2:122,3:123,4:130}[i]
    for bpm in np.arange(g-1.5,g+1.5,.01):
        T=60/bpm*100; ph=np.exp(-2j*np.pi*np.arange(n)/T)@on; 
        if abs(ph)>best[0]: best=(abs(ph),bpm,(-np.angle(ph)/(2*np.pi)*T)%T/100)
    _,bpm,off=best; T=60/bpm
    # features on beats
    w=int(T*SR); nb=int((len(x)/SR-off)/T)-1; F=[]
    for b in range(nb):
        s=x[int((off+b*T)*SR):][:w]; M=np.abs(np.fft.rfft(s*np.hanning(len(s)),32768)); ed=np.geomspace(3,12000,49).astype(int); F.append([np.log1p(M[a:c].mean()) for a,c in zip(ed,np.maximum(ed[1:],ed[:-1]+1))])
    F=np.array(F); R=F.copy(); F=F-F.mean(0); F/=F.std(0)+1e-6; lv=np.array([np.sqrt((x[int((off+b*T)*SR):][:w]**2).mean()) for b in range(nb)])
    c=[]
    for B in range(16,nb):
        for A in range(4,B-48,1):
            if (B-A)%16: continue
            k=16; a0,b0=F[A:A+k],F[B:B+k]
            if len(b0)<8: b0=None
            pre=((F[A-4:A]-F[B-4:B])**2).mean()
            post=((a0[:len(b0)]-b0)**2).mean() if b0 is not None else 1.0
            c.append((pre+post-.004*(B-A)*.5-.0025*(B/4),A,B,round(float(pre),3),round(float(post),3)))
    c.sort(); return i,bpm,off,nb,len(x),c[:4],[round(float(v),2) for v in lv[::4]]
if __name__=='__main__':
    with P(4) as p:
        for r in p.map(an,range(1,5)): print(r)
    out=[]
    for i,A,B,bpm in((1,42,106,129.88),(2,59,203,122.),(3,105,233,123.),(4,85,213,129.83)):
        x=np.fromfile(f's{i}.raw','<i2').reshape(-1,2).astype('f4').mean(1); r=an(i); off=r[2]; bpm=r[1]; T=60/bpm*SR; a=int(off*SR+A*T); L0=round((B-A)*T); w=8*22050; best=(-9,)
        ref=x[a-w//2:a+w//2]
        for d in range(-900,901):
            q=x[a+L0+d-w//2:a+L0+d+w//2]
            if len(q)<w: q=np.pad(q,(0,w-len(q)))
            c=float((ref*q).sum()/np.sqrt((ref**2).sum()*(q**2).sum()+1)); best=max(best,(c,d))
        S=int(np.where(np.abs(x)>250)[0][0])-200; S=max(0,S); print(i,'corr',round(best[0],3),'shift',best[1],'start',S/SR)
        out.append((S,a,a+L0+best[1],int(off*SR),T))
    open('../gen/songs.h','w').write('/* start, loop start, loop end, first beat (samples); samples a beat in 1/256 */\nstatic const int song_tab[4][5] = {'+', '.join('{%d, %d, %d, %d, %d}'%(s,a,b,o,round(t*256)) for s,a,b,o,t in out)+'};\n'); print(open('../gen/songs.h').read())
