import re,m,pickle
src=open('cities.py').read()
# split the moving things out of the still pictures
a=src.index("    # dancer in neon tube"); b=src.index("    # signs, both sides"); src=src[:a]+"    sc.poly([(8,14),(58,14),(58,80),(8,80)],(12,6,30))\n"+src[b:]
a=src.index("    # breaching whale"); b=src.index("    # stage\n"); src=src[:a]+src[b:]
src=src.replace("def wins(sc,x0,x1,y0,y1,rnd,cols,dens=.4,dx=6,dy=7,w=2.6,h=3.4):","REC=[]\ndef wins(sc,x0,x1,y0,y1,rnd,cols,dens=.4,dx=6,dy=7,w=2.6,h=3.4):")
src=src.replace("            if rnd.random()<dens: sc.d.rectangle([v*S for v in(x,y,x+w,y+h)]","            if rnd.random()<dens: REC.append((x,y,w,h)); sc.d.rectangle([v*S for v in(x,y,x+w,y+h)]")
exec(src)
def deckon(sc): deck(sc); disc(sc,rot=.5); vortex(sc); tonearm(sc,po(.66,-24)); return sc
def two(im): return im.resize((W*2,H*2),Image.BOX)
def still(i): 
    sc=Scr(); REC.clear(); CITIES[i][1](sc); deckon(sc); two(sc.done()).save(f'a_bg{i}.png'); return list(REC)
def skyonly():
    s2=src[src.index("def river(sc):"):]; s2=s2[:s2.index("    G_=[")]; g=dict(globals()); exec(s2,g); sc=Scr(); g['river'](sc); two(sc.done()).save('a_sky3.png')
def sprite(f,box):
    r=[]
    for bg in((0,0,0),(255,255,255)):
        m.BG=bg; sc=Scr(); f(sc); r.append((np.asarray(two(sc.im)).astype('f4'),sc))
    m.BG=(5,3,9); B,Wt=r[0][0],r[1][0]; al=255-np.clip((Wt-B).mean(2),0,255); g=np.asarray(two(r[0][1].done())).astype('f4'); g[(g.max(2)<4)&(al<2)]=0
    x0,y0,x1,y1=[v*2 for v in box]; return np.dstack([g,al])[y0:y1,x0:x1].astype('u1')
def whale(sc):      # swims to the right, centre 187,120
    o=lambda p:[(187+x,120+y) for x,y in p]
    b=spline(o([(-62,4),(-40,-9),(-10,-19),(22,-20),(50,-12),(64,-1),(60,9),(40,15),(12,17),(-14,12),(-42,9)]))
    fl=[ch(o([(-56,5),(-70,-4),(-84,-18)]),[5,6,1.2],[0]*3),ch(o([(-56,5),(-72,10),(-88,8)]),[5,6,1.2],[0]*3),ch(o([(16,10),(4,26),(-14,38)]),[7,6,1.4],[0]*3),ch(o([(-14,-16),(-22,-24)]),[4,1],[0]*2)]
    body(sc,Tf(0,0,.8),[b],[[(x,y,r) for x,y,r,_ in f] for f in fl],[],CY,4.4,1.2,None,.45)
    for i in range(5): sc.line(spline(o([(60-i*2,6+i*1.4),(38,10+i*1.2),(6-i*2,9+i*1.5)]),False),(225,248,255),.9,.2)
    sc.circ(187+44,120+1,2.2,(235,250,255),glow=.5)
def kaiju(ph):
    def f(sc):
        t=ph*2*math.pi; bob=1.6*abs(math.sin(t)); o=lambda x,y:(187+x*1.12,150+(y+(bob if y<-20 else 0))*1.12); c=(150,140,255)
        tp=lambda p,r:[(x,y,q*1.12) for x,y,q,_ in ch([o(*v) for v in p],r,[0]*len(r))]
        def leg(a):
            s=math.sin(a); lift=max(0,math.cos(a))*7; fx=5+s*13; return [tp([(6,-30),(1+s*7,-18-lift*.6),(fx,-4-lift)],[12,9,6.5]),tp([(fx+2,-3.5-lift),(fx-10,-2.6-lift)],[4,2.8])]
        far=leg(t+math.pi); body(sc,Tf(0,0,.6),[],far,[],(84,76,170),3.4,1,None,.2)
        sw=math.sin(t)*5
        back=[(-4,-88),(6,-78),(13,-64),(20,-48),(29,-34),(41,-23),(54,-15+sw*.4),(67,-12+sw*.8)]; hs=[6,10,14,17,14,10,7,4]
        for (x,y),h,(nx,ny) in zip(back,hs,[(.55,-.85),(.75,-.65),(.85,-.5),(.85,-.55),(.7,-.75),(.55,-.85),(.4,-.9),(.4,-.9)]):
            b1,b2=(x-ny*h*.42,y+nx*h*.42),(x+ny*h*.42,y-nx*h*.42); tip=(x+nx*h,y+ny*h); n1=((b1[0]+tip[0])/2-nx*1.5,(b1[1]+tip[1])/2); q=[o(b1[0]-nx*6,b1[1]-ny*6),o(*b1),o(*tip),o(*b2),o(b2[0]-nx*6,b2[1]-ny*6)]
            sc.poly(q,(30,110,170),.5); sc.line(q[1:4],CY,1.3,.8)
        near=leg(t)
        torso_=[tp([(8,-34),(1,-54),(-7,-72),(-13,-83)],[17,14,9.5,8]),tp([(-12,-84),(-30,-81)],[8,4.6]),tp([(-12,-78),(-26,-73.5)],[5.5,2.4]),tp([(12,-32),(33,-17),(54,-11+sw*.4),(78,-14+sw)],[15,10,5.5,1])]
        arm=[tp([(-7,-59),(-20,-53+math.sin(t)*2),(-26,-59+math.sin(t)*2)],[5,3.6,2.2])]
        body(sc,Tf(0,0,.6),[],torso_+near,[],c,3.7,1.1,None,.4); body(sc,Tf(0,0,.6),[],arm,[],c,3.2,1,None,.4)
        sc.line([o(-14,-79.4),o(-29,-77)],(10,4,24),1.6); 
        for i in range(4): x=-17-i*3.4; sc.poly([o(x,-79.4+i*.6),o(x-2.4,-79+i*.6),o(x-1.4,-76.6+i*.6)],BONE)
        sc.poly([o(-15,-87),o(-21,-85),o(-16,-83.6)],(255,60,70),.9)
    return f
def job(k):
    if k<4: return still(k)
    if k==4: return skyonly()
    if k==5: Image.fromarray(sprite(whale,(90,70,270,170))).save('a_whale.png'); return
    Image.fromarray(sprite(kaiju((k-6)/12),(120,20,310,155))).save(f'a_kj{k-6}.png')
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as q: r=list(q.map(job,range(18)))
    pickle.dump(r[2],open('a_rec.pkl','wb'))
    t=Image.new('RGB',(1200,900),(20,40,90))
    for i,n in enumerate(('a_whale.png','a_kj0.png','a_kj2.png','a_kj4.png','a_kj6.png','a_kj8.png')):
        a=np.asarray(Image.open(n)).astype('f4'); w=np.array([20,40,90])*(1-a[...,3:]/255)+a[...,:3]; t.paste(Image.fromarray(np.clip(w,0,255).astype('u1')),((i%3)*400,(i//3)*300))
    t.save('a_prev.png')
