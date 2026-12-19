#!/usr/bin/env python3
"""First and last frame of the sunrise shot as the moment the sun first cracks the horizon.

  first frame: the sun is still below the horizon; only the low red glow of dawn; no direct light, no flare
               (stills/r8/s2pre2.jpg, the chosen dark picture a few moments earlier, darkened to the last minute of night)
  last frame : only a sliver of the sun shows; a thin, exactly level lens-flare streak runs through the middle of it;
               the first light is on hair, shoulders and grass (the chosen dark picture, stills/r8/s2low2.jpg, with the sun
               lowered so only its top shows), and the camera is 15 percent closer.

  python3 prompts/r8_dawn.py   ->  stills/r8/s2dawn_first.jpg, s2dawn_last_wide.jpg, s2dawn_last.jpg
"""
import numpy as np
from PIL import Image
R='/home/user/misc/storyboard/stills/r8'
load=lambda n: np.asarray(Image.open(f'{R}/{n}.jpg').convert('RGB')).astype(float)
save=lambda a,n: Image.fromarray(np.clip(a,0,255).round().astype(np.uint8)).save(f'{R}/{n}.jpg',quality=96)
XS=1262.0          # the sun's left-right position
DROP=1.0           # how many lines the sun is lowered in the last frame, so that only its top shows
A0,LEN=250.0,220.0 # the streak's strength at the sun and how fast it fades along its length
# ---- first frame: darker, the light gathered in the glowing band on the horizon
pre=load('s2pre2'); lum=pre.mean(2); t=np.clip((lum-50)/110.0,0,1); s=t*t*(3-2*t)
save(pre*(0.62+0.38*s)[...,None],'s2dawn_first')
# ---- last frame
a=load('s2low2'); H,W,_=a.shape; out=a.copy()
rows=np.arange(H).astype(float)
def land(x):                                                # the line where the land begins in a column (steepest fall in brightness)
    r=a[700:740,x,0]; return 700+int(np.argmax(r[:-2]-r[2:]))+1
hl=float(np.median([land(x) for x in range(int(XS)-75,int(XS)-34)])); hr=float(np.median([land(x) for x in range(int(XS)+35,int(XS)+76)]))
hz={x: int(round(hl+(hr-hl)*(x-(XS-55))/110.0)) for x in range(int(XS)-75,int(XS)+76)}   # under the sun itself the ground glows, so take the horizon from either side
for x in range(int(XS)-75,int(XS)+76):                     # lower the sky (with the sun in it) behind the horizon, only around the sun
    h=hz[x]; w=np.clip((75-abs(x-XS))/25.0,0,1)             # full effect near the sun, fading out to the sides
    yy=rows[:h]; src=yy-DROP*w*np.clip((yy-(h-140))/140.0,0,1)   # move the sky down a little, most at the horizon, nothing higher up
    for c in range(3): out[:h,x,c]=np.interp(src,yy,a[:h,x,c])
sunonly=out.copy()                                          # the picture with the lowered sun and no flare: the sun is kept from here
g=out.mean(2); box=g[690:hz[int(XS)],int(XS)-40:int(XS)+41]; ys,xs=np.where(box>200)
top,bot=ys.min()+690,ys.max()+690; YN=(top+bot)/2.0        # the middle of the segment of sun that still shows: the streak goes through it
print('sun segment: lines',top,'to',bot,'width',xs.max()-xs.min()+1,'| streak line at',YN,'| horizon at',hz[int(XS)])
cols=np.arange(W)[None,:].astype(float); rr=rows[:,None]; dx=cols-XS
# The streak must never outshine or hide the sun: it is dimmer and thinner close to the sun, and the sun's own disc is laid back on top.
amp=A0*np.exp(-np.abs(dx)/LEN)*(1-0.7*np.exp(-(dx/40.0)**2))
sig=3.0+2.5*(1-np.exp(-(dx/60.0)**2))
prof=np.exp(-(rr-YN)**2/(2*sig**2))+0.2*np.exp(-(rr-YN)**2/(2*16.0**2))
ex=np.clip((amp*prof)[...,None]*np.array([1.0,0.42,0.07]),0,255)
out=255-(255-out)*(255-ex)/255
m=np.clip((sunonly.mean(2)-170)/50.0,0,1)*(np.abs(dx)<30)*((rr>=690)&(rr<=hz[int(XS)]))   # the sun's disc, soft-edged
out=out*(1-m[...,None])+sunonly*m[...,None]
save(out,'s2dawn_last_wide')
im=Image.open(f'{R}/s2dawn_last_wide.jpg'); cw,ch=W/1.15,H/1.15
im.crop((round((W-cw)/2),round((H-ch)/2),round((W+cw)/2),round((H+ch)/2))).resize((W,H),Image.LANCZOS).save(f'{R}/s2dawn_last.jpg',quality=96)
# close views round the sun, for checking the sliver and the streak line by eye
for n,cx,cy in (('s2dawn_first',1262,720),('s2dawn_last',1259,719)):
    Image.open(f'{R}/{n}.jpg').crop((cx-320,cy-180,cx+320,cy+180)).resize((W,H),Image.LANCZOS).save(f'{R}/{n}_zoom.jpg',quality=94)

# ---- the same last frame with NO sun and NO flare, for the version of the shot that the sun and flare are added to afterwards (prompts/r8_sunfx.py)
plate=a.copy()
for x in range(int(XS)-75,int(XS)+76):
    h=hz[x]; w=np.clip((75-abs(x-XS))/25.0,0,1); yy=rows[:h]; src=yy-15.0*w*np.clip((yy-(h-140))/140.0,0,1)
    for c in range(3): plate[:h,x,c]=np.interp(src,yy,a[:h,x,c])
save(plate,'s2dawn_plate_last_wide')
im=Image.open(f'{R}/s2dawn_plate_last_wide.jpg')
im.crop((round((W-cw)/2),round((H-ch)/2),round((W+cw)/2),round((H+ch)/2))).resize((W,H),Image.LANCZOS).save(f'{R}/s2dawn_plate_last.jpg',quality=96)
