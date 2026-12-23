# Shot 15 (hands raised, the sun in the great arch): the Heel Stone added in the far distance, the sun resting on its tip. 23 Dec, the user: "the sun isn't right against the Heel
# Stone ... Let's fix it." and "don't change the symmetry and composition of the shots. simply place the heel stone in the shot where it needs to be".
# A minute or two after it comes up beside the stone, the midsummer sun has climbed up and to the right and stands over the stone's top: that is this shot.
# The stone is a small, pale, hazy shape under the sun (it is about 110 m away, seen straight into the glare), drawn the way the far stones in this shot already look:
# the picture is only darkened and warmed a little inside the stone's outline, so the drifting haze still shows on it. Nothing else is touched.
import cv2, numpy as np, os
HS=os.environ.get('S','/tmp')+'/hs'
def sun(im):
    g=cv2.GaussianBlur(im.astype(np.float32).mean(2),(0,0),4); core=(g>=250).astype(np.uint8); n,lab,st,cen=cv2.connectedComponentsWithStats(core)
    k=max(range(1,n),key=lambda i: st[i,4] if 800<cen[i][0]<1100 and 600<cen[i][1]<800 else 0); return float(cen[k][0]), float(cen[k][1]), st[k][3]/2.0
def stone(shape, cx, tip, h):
    # a blunt unworked boulder, about twice as tall as it is wide, leaning a little, its outline uneven and its top rounded
    m=np.zeros(shape[:2],np.float32); xs=np.arange(shape[1]); w0=0.50*h
    rng=np.random.RandomState(11); wl=cv2.GaussianBlur(rng.randn(300,1).astype(np.float32),(0,0),sigmaX=0.1,sigmaY=22).ravel()*22; wr=cv2.GaussianBlur(rng.randn(300,1).astype(np.float32),(0,0),sigmaX=0.1,sigmaY=22).ravel()*22
    for y in range(int(tip)-1, int(tip+h)+1):
        u=min(1.0,max(0.0,(y-tip)/h))                                       # 0 at the tip, 1 at the ground
        w=w0*(0.36+0.64*min(1.0,u/0.7)**0.75)*(max(u,0.004)/0.09)**0.5 if u<0.09 else w0*(0.36+0.64*min(1.0,u/0.7)**0.75)
        c=cx+0.10*h*(u-0.35)                                                # it leans
        l=c-w/2+wl[int(u*250)]*0.035*h; r=c+w/2+wr[int(u*250)]*0.035*h
        if r-l<1: continue
        m[y]=np.clip(xs-l+0.5,0,1)*np.clip(r-xs+0.5,0,1)
    return m
def fix(im, at=None, strength=1.0, h=64.0, into=0.42, dx=4.0):
    # at: (sun x, sun y, radius of its burnt-out core). into: how far the stone's tip stands up into the lower half of the sun's glare (0 = it only touches the glare's lower edge)
    src=im.astype(np.float32); sx,sy,r=sun(im) if at is None else at
    tip=sy+r*(1-into); foot=sy+66.0                                         # everything below 'foot' is behind the low stones and the ground smoke
    m=stone(im.shape, sx+dx, tip, h); m=cv2.GaussianBlur(m,(0,0),1.9)       # a far thing seen through haze and glare has no hard edge
    yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(np.float32); d=np.hypot(xx-sx,yy-sy)
    glare=np.clip((d-0.55*r)/(2.6*r-0.55*r),0,1)**0.8                       # the sun's glare floods over the tip: nothing shows inside the core, the stone comes up out of it lower down
    lowfade=np.clip((foot+4-yy)/14.0,0,1)                                   # the foot is lost behind the low stones and the smoke
    k=m*glare*lowfade*strength
    far=np.array([0.40,0.60,0.84],np.float32)                               # how much darker and warmer the far stones in this shot are than the haze beside them (blue, green, red)
    out=src*(far[None,None,:]**(0.9*k[...,None]))
    return np.clip(out,0,255).astype(np.uint8), dict(sun=(round(sx),round(sy)), r=round(r,1), tip=round(tip))
if __name__=='__main__':
    rows=[]
    for t in ['0','7','14.9']:
        im=cv2.imread(f'{HS}/s15_{t}.png'); o,info=fix(im); print(t,info); cv2.imwrite(f'{HS}/s15_{t}_fixed.png',o)
        z=lambda a: cv2.resize(a[600:850,780:1120],None,fx=2.3,fy=2.3,interpolation=cv2.INTER_LANCZOS4); rows.append(np.hstack([z(im),z(o)]))
    cv2.imwrite(f'{HS}/s15_pairs.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY,90])
