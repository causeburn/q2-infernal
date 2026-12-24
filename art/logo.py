import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter,binary_fill_holes,binary_closing,binary_dilation,label,distance_transform_edt
im=np.asarray(Image.open('../docs/banner.png').convert('RGB')).astype('f4'); h,w=im.shape[:2]; print(w,h)
r,g,b=im[...,0],im[...,1],im[...,2]
# demon: green pixels and what they enclose, y>236
dm=np.zeros((h,w),bool); gr=(g>r*1.12)&(g>b*1.5)&(g>45); gr[:238]=0; gr[:,:560]=0; gr[:,785:]=0; gr[440:]=0
lab,n=label(binary_closing(gr,iterations=2)); sz=np.bincount(lab.ravel()); sz[0]=0; big=lab==sz.argmax(); big[436:440,600:750]=1; dm=binary_fill_holes(big); dm=binary_dilation(dm,iterations=1)
Image.fromarray((dm*255).astype('u1')).crop((540,220,800,460)).resize((780,720)).save('dm.png')
da=gaussian_filter(dm*1.,.8); da=np.clip(da*1.3-.1,0,1); da[430:]=0
# logo cutout
poly=[(388,30),(440,56),(560,52),(800,52),(880,56),(930,30),(926,84),(958,50),(972,96),(958,110),(972,160),(985,160),(975,190),(976,250),(955,284),(700,284),(520,300),(500,284),(378,290),(384,250),(366,215),(380,176),(368,158),(400,150),(384,120),(400,96)]
m=Image.new('L',(w,h)); ImageDraw.Draw(m).polygon(poly,fill=255); la=gaussian_filter(binary_dilation(np.asarray(m)>0,iterations=4)*1.,5)
L=im.copy(); bad=binary_dilation(gr&(np.arange(h)[:,None]<300),iterations=7); bad[:232]=0; idx=distance_transform_edt(bad,return_distances=False,return_indices=True); F=L[idx[0],idx[1]]; F=np.dstack([gaussian_filter(F[...,i],3) for i in range(3)]); L=np.where(bad[...,None],F,L)
K=1.33; cx,cy=676,160; nx,ny=676,190    # logo centre, and where it goes
def warp(a): return np.asarray(Image.fromarray(np.clip(a,0,255).astype('u1')).transform((w,h),Image.AFFINE,(1/K,0,cx-nx/K,0,1/K,cy-ny/K),Image.BICUBIC)).astype('f4')
LA=warp(la*255)/255.; LL=warp(L)
sk=np.stack([np.interp(np.arange(w),[335,1010],[0,1])])  # sky behind the old logo
lf=gaussian_filter(im[:,325:340].mean(1),(3,0))[:,None]; rt=gaussian_filter(im[:,1005:1020].mean(1),(3,0))[:,None]; SK=lf*(1-sk[0][None,:,None])+rt*sk[0][None,:,None]
M0=gaussian_filter(binary_dilation(np.asarray(m)>0,iterations=16)*1.,6)*np.clip((200-np.arange(h))/40,0,1)[:,None]; base=im*(1-M0[...,None])+SK*M0[...,None]
o=base*(1-LA[...,None])+LL*LA[...,None]
sh=gaussian_filter(da,9)*.45*(LA>.02); o=o*(1-sh[...,None])        # the demon stands off the logo
gl=gaussian_filter(da,6)*(1-da); o=o+gl[...,None]*np.array([60,90,0])
o=o*(1-da[...,None])+im*da[...,None]
Image.fromarray(np.clip(o,0,255).astype('u1')).save('title_art.png')
cw=h*375/320; c=w*.5045; Image.open('title_art.png').crop((int(c-cw/2),0,int(c+cw/2),h)).save('title_crop.png')
