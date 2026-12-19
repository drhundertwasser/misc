#!/usr/bin/env python3
"""The sunrise shot's lens-flare streak, made exactly level and passing through the middle of the sun.

The chosen picture (stills/r8/s2Af2.jpg, 'Flare 2') has a streak that is tilted by about 0.8 degrees and passes
a few lines above the middle of the sun. A real anamorphic streak is always level in the frame and centred on the
light. This lifts only the streak's own light out of the picture and puts it back level (nothing else is touched),
then builds the last frame of the shot: the same picture with the streak grown longer, 15 percent closer.

  python3 prompts/r8_flare.py     ->  stills/r8/s2Af2_level.jpg (first frame), s2Af2_level_end.jpg (last frame)
"""
import numpy as np
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view
def median_x(m,n):                              # running median along each row
    pad=np.pad(m,((0,0),(n//2,n//2)),mode='edge'); return np.median(sliding_window_view(pad,n,axis=1),axis=-1)
def gauss_x(m,s):                               # soft blur along each row
    r=int(4*s); k=np.exp(-np.arange(-r,r+1)**2/(2.0*s*s)); k/=k.sum()
    pad=np.pad(m,((0,0),(r,r)),mode='edge'); return np.stack([np.convolve(row,k,mode='valid') for row in pad])
def shift_down(m,sh):                           # move every column down by its own (fractional) number of lines
    out=np.zeros_like(m); yy=np.arange(m.shape[0]).astype(float)
    for x in range(m.shape[1]): out[:,x]=np.interp(yy-sh[x],yy,m[:,x],left=0,right=0)
    return out
R='/home/user/misc/storyboard/stills/r8'
a=np.asarray(Image.open(f'{R}/s2Af2.jpg').convert('RGB')).astype(float)      # the chosen picture, with the streak
b=np.asarray(Image.open(f'{R}/s2low2.jpg').convert('RGB')).astype(float)     # the same picture before the flare was added
H,W,_=a.shape; XS=1262.0                       # the sun's left-right position
OLD=lambda x: 708.5-0.0136*(x-XS)             # where the streak's centre line is now (measured)
YN=714.5                                       # the middle of the sun's bright half disc: the level line it should lie on
X0,X1=820,1720; SLOT=(1182,1345)               # the columns the streak covers; the central gap between the stones
rows=np.arange(H)[:,None].astype(float); cols=np.arange(W)[None,:].astype(float)
dy=rows-OLD(cols)                              # distance of every pixel from the old streak line
D=a-b; Y0,Y1=640,790                            # the strip of lines the streak lives in
# the streak's own light = what the flare picture added, minus the broad even glow either side of the thin line
E=np.zeros_like(a)
for x in range(X0,X1):
    d=dy[:,x]; up=(d>=-22)&(d<=-14); dn=(d>=14)&(d<=22); band=np.abs(d)<=22
    for c in range(3):
        u=D[up,x,c].mean(); l=D[dn,x,c].mean()
        base=u+(l-u)*(d[band]+18)/36.0
        E[band,x,c]=np.clip(D[band,x,c]-base,0,None)
win=np.clip((14-np.abs(dy))/3.0,0,1)                                   # keep only the thin core of the line
inslot=(cols>=SLOT[0])&(cols<=SLOT[1])
win=np.where(inslot&(dy>9),np.clip((11.5-dy)/2.5,0,1)*win,win)         # in the gap, stay clear of the horizon just below the line
ends=np.clip((cols-X0)/60.0,0,1)*np.clip((X1-cols)/60.0,0,1)            # fade the change in at the two ends
sun=np.clip((np.abs(cols-XS)-50)/30.0,0,1)                             # leave the sun itself alone
sky=(b[int(YN)-12:int(YN)-6,:,0].mean(0)>70)[None,:]&~inslot            # other gaps, where the line is lost in the bright sky anyway
E*=(win*ends*sun*np.where(sky,0.0,1.0))[...,None]
for c in range(3):                                                     # the streak is smooth along its length: drop specks of texture
    E[Y0:Y1,:,c]=gauss_x(median_x(E[Y0:Y1,:,c],31),4)
shift=YN-OLD(cols)                                                     # how far each column's light has to move to be level
Em=np.zeros_like(E)
for c in range(3): Em[Y0:Y1,:,c]=shift_down(E[Y0:Y1,:,c],shift[0])
first=np.clip(a-E+Em,0,255)
Image.fromarray(first.round().astype(np.uint8)).save(f'{R}/s2Af2_level.jpg',quality=96)
# last frame: the level streak grown to about twice its length (same thickness and colour), then 15 percent closer
dx=cols-XS; A0,L1,L2=250.0,145.0,300.0
amp=np.clip(A0*np.exp(-np.abs(dx)/L2)-A0*np.exp(-np.abs(dx)/L1),0,None)
prof=np.exp(-(rows-YN)**2/(2*5.5**2))+0.2*np.exp(-(rows-YN)**2/(2*16.0**2))
ex=np.clip((amp*prof)[...,None]*np.array([1.0,0.42,0.07]),0,255)
grow=255-(255-first)*(255-ex)/255
im=Image.fromarray(grow.round().astype(np.uint8)); cw,ch=W/1.15,H/1.15
im.crop((round((W-cw)/2),round((H-ch)/2),round((W+cw)/2),round((H+ch)/2))).resize((W,H),Image.LANCZOS).save(f'{R}/s2Af2_level_end.jpg',quality=96)
print('wrote s2Af2_level.jpg and s2Af2_level_end.jpg')
