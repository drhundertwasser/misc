# rough guide: the lit half of his face reflected onto the shadowed half (about the tilted middle line of his face)
import numpy as np, sys
from PIL import Image, ImageFilter
R='/home/user/misc/storyboard/stills/r8'
img=np.asarray(Image.open(R+'/n16h.jpg').convert('RGB'),np.float32); H,W,_=img.shape
le=np.array([980.,410.]); re=np.array([1410.,430.])          # his eyes (frame left, frame right)
c=(le+re)/2; d=(re-le)/np.linalg.norm(re-le)                  # middle of the face, direction of the eye line
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
t=(xx-c[0])*d[0]+(yy-c[1])*d[1]                               # signed distance from the middle line (negative = frame left = shadow side)
mx=xx-2*t*d[0]; my=yy-2*t*d[1]                                # the reflected point
mxi=np.clip(np.round(mx),0,W-1).astype(int); myi=np.clip(np.round(my),0,H-1).astype(int)
mirror=img[myi,mxi]
def blur(a,s): return np.asarray(Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)),np.float32)
side=np.clip((-t+10)/40,0,1)                                  # 1 on the shadow side, fading across the nose line
m=1-np.clip((np.sqrt(((xx-c[0])/430)**2+((yy-610)/600)**2)-.8)/.3,0,1)   # face and beard only, not the hair edge
w=(side*m)[...,None]; w=blur(np.repeat(w*255,3,2),10)/255
out=img*(1-w)+mirror*w
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(R+'/n16w_guide.jpg',quality=95); print('ok')
