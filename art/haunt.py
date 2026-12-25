"""The cover's true face: blood-red print of the same art with the demon staring out of it."""
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import numpy as np
def haunt(im):
    z=im.width; a=np.asarray(im.convert('L')).astype('f4')/255; a=(a-a.min())/(np.ptp(a)+1e-3); a=.5+(a-.5)*1.25; v=np.clip(1-a,0,1)*.75+.1
    c=np.stack([np.interp(v,[0,.5,1],k) for k in((8,120,235),(2,10,60),(12,28,80))],-1); yy,xx=np.mgrid[0:z,0:z]/z; c*=(1-.75*np.exp(-(((xx-.5)/.40)**2+((yy-.56)/.36)**2)**1.6))[...,None]; b=Image.fromarray(np.clip(c,0,255).astype('u1'))
    m=Image.new('L',(z,z)); d=ImageDraw.Draw(m); P=lambda *p:[(x*z,y*z) for x,y in p]
    for s in(-1,1): d.polygon(P(*[(.5+s*x,y) for x,y in((.07,.49),(.31,.36),(.33,.45),(.24,.53),(.13,.545))]),fill=255)
    n=13; X=np.linspace(.17,.83,n); up=.66-.03*np.cos((X-.5)*9)+.10*(1-((X-.5)/.33)**2)*.35; bot=up+.17*(1-((X-.5)/.335)**2)+.004
    d.polygon(P(*zip(X,up),*list(zip(X,bot))[::-1]),fill=255)
    t=ImageDraw.Draw(m)                              # gaps between the teeth
    zz=[]; 
    for i in range(2*n-1): x=.17+.66*i/(2*n-2); u=np.interp(x,X,up); l=np.interp(x,X,bot); zz.append((x,u+(l-u)*(.22 if i%2 else .80)))
    t.line(P(*zz),fill=0,width=max(2,int(.013*z)))
    p=Image.new('L',(z,z)); d=ImageDraw.Draw(p)
    for s in(-1,1): d.ellipse([(.5+s*.205-.022)*z,.425*z,(.5+s*.205+.022)*z,.525*z],fill=255)
    m=ImageChops.subtract(m,p); g=ImageChops.lighter(m.filter(ImageFilter.GaussianBlur(z*.03)),m.filter(ImageFilter.GaussianBlur(z*.01))); acid=np.array([182,255,40.]); r=np.asarray(b).astype('f4')+np.asarray(g).astype('f4')[...,None]/255*acid*.75; k=np.asarray(m).astype('f4')[...,None]/255; r=r*(1-k)+(acid*.75+60)*k
    return Image.fromarray(np.clip(r,0,255).astype('u1'))
