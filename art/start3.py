from start import *
def start_s(k):
    im=Image.open('../docs/banner.png').convert('RGB'); w,h=im.size; cw=h*W/H; cx=w*.5045
    sc=Scr(); sc.im.paste(im.crop((int(cx-cw/2),0,int(cx+cw/2),h)).resize((W*S,H*S),Image.LANCZOS))
    sc.paint(np.clip((YY-268)/30,0,1)*.8,(6,3,12)); n=("Sound on","Effects only","No sound")[k]; a,b=122,252
    sc.rr((a,270,b,293),11.5,(12,6,20),ACID,1.8,.45); c=ACID; x,y=a+17,281.5
    sc.poly([(x-5,y-2.5),(x-2,y-2.5),(x+2.5,y-6.5),(x+2.5,y+6.5),(x-2,y+2.5),(x-5,y+2.5)],c)
    if k<2: sc.arc(x+2,y,5,-50,50,c,1.5)
    if k<1: sc.arc(x+2,y,8.5,-50,50,c,1.5)
    if k==2: sc.line([(x+5.5,y-3),(x+11,y+3)],c,1.6); sc.line([(x+11,y-3),(x+5.5,y+3)],c,1.6)
    sc.text((x+11+b-4)/2,y+.3,n,'8',17,c,'mm',.15)
    for s,X in((-1,a-9),(1,b+9)): sc.poly([(X,y-7),(X,y+7),(X+s*9,y)],BONE,.35)
    sc.text(187,306.5,"Press Centre to start",'8',17,BONE,'mm',.2); return sc.done()
if __name__=='__main__':
    B=[start_s(k) for k in range(3)]; g=20; bw,bh=W*3,H*3; sw=int(W*1.45); sh=int(H*1.45); t=Image.new('RGB',(bw+sw+g*3,bh+g*2),(24,18,32)); t.paste(B[0].resize((bw,bh),Image.LANCZOS),(g,g))
    for i in(1,2): t.paste(B[i].resize((sw,sh),Image.LANCZOS),(bw+g*2,g+(i-1)*(bh-sh)))
    t.save('infernal-sound2.png'); B[0].resize((W,H),Image.LANCZOS).save('tiny3.png')
