from dprev import *
from PIL import ImageFilter
def city(i): return base(i,None,False)
def start():
    im=Image.open('../docs/banner.png').convert('RGB'); w,h=im.size; cw=h*W/H; cx=w*.5045
    sc=Scr(); sc.im.paste(im.crop((int(cx-cw/2),0,int(cx+cw/2),h)).resize((W*S,H*S),Image.LANCZOS))
    sc.paint(np.clip((YY-262)/34,0,1)*.82,(6,3,12)); sc.text(187,303,"Press Centre to start",'8',20,BONE,'mm',.35); return sc.done()
def pick(cs,k):
    sc=Scr(); sc.im.paste(cs[k]); a=np.zeros((H*S,W*S)); a[:40*S]=.7; a[214*S:]=.88; sc.paint(a,(6,3,12))
    sc.text(187,20,"Pick your city",'d',25,ACID,'mm',.3)
    for i in range(5):
        x=12+i*71; on=i==k+1; e=2 if on else 0; b=(x-e,226-e,x+67+e,265+e)
        if i==0: sc.d.rectangle([v*S for v in b],fill=(34,16,54)); sc.text(x+33.5,245.5,"?",'d',25,PUR,'mm',.5)
        else:
            bw,bh=b[2]-b[0],b[3]-b[1]; q=cs[i-1].crop((20*S,0,335*S,int(315*S*bh/bw))).resize((int(bw*S),int(bh*S)),Image.LANCZOS); sc.im.paste(q if on else q.point(lambda v:int(v*.55)),(int(b[0]*S),int(b[1]*S)))
        sc.rr(b,2,None,ACID if on else (92,54,130),2.4 if on else 1.2,.7 if on else 0)
    sc.text(187,281,CITIES[k][0],'7',18,ACID,'mm',.2); sc.text(187,304,"Turn the wheel, press Centre to play",'7',16,BONE,'mm'); return sc.done()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    with P(4) as q: cs=list(q.map(city,range(4)))
    A=[start(),pick(cs,0)]; g=24; t=Image.new('RGB',(W*6+g*3,H*3+g*2+44),(24,18,32)); d=ImageDraw.Draw(t); f=ImageFont.truetype('barlow-condensed-latin-700-normal.woff',34)
    for i,(a,n) in enumerate(zip(A,("1. Start screen","2. City picker, after you press Centre"))): t.paste(a.resize((W*3,H*3),Image.LANCZOS),(g+i*(W*3+g),g)); d.text((g+4+i*(W*3+g),g+H*3+8),n,font=f,fill=(232,220,244))
    t.save('infernal-start-mockup.png'); o=Image.new('RGB',(W*2+10,H)); [o.paste(a.resize((W,H),Image.LANCZOS),(i*(W+10),0)) for i,a in enumerate(A)]; o.save('tiny2.png')
