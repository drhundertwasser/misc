# Shot 13: put the film's own middle lintel back over the pale one in the full-quality render (plain compositing: no new light).
import cv2, numpy as np, subprocess, sys
B='/home/user/misc/storyboard/clips/kling_l/'
def load(p,size=None):
    c=cv2.VideoCapture(p); fs=[]
    while True:
        ok,f=c.read()
        if not ok: break
        fs.append(f if size is None else cv2.resize(f,size,interpolation=cv2.INTER_LANCZOS4))
    return fs
fb=load(B+'shot13_r9_moon.mp4'); H,W=fb[0].shape[:2]; N=len(fb)
fa=load(B+'shot13_glow09.mp4',(W,H))
M=np.float32([[1,0,0],[0,1,-3.5]])     # the render sits 3.5 px higher than the film's shot at this size
sx,sy=W/1920.0,H/1080.0
def box(t):   # the middle lintel, measured on frames at 0, 7.5 and 15 s (1920x1080 scale); it drifts up and widens as the camera eases in
    x0=(778-23*t)*sx; x1=(1142+23*t)*sx; y0=(115-65*t)*sy; y1=(200-55*t)*sy
    return x0,x1,y0,y1
def mask(t):
    x0,x1,y0,y1=box(t); m=np.zeros((H,W),np.float32)
    cv2.rectangle(m,(int(round(x0-4)),int(round(y0-12))),(int(round(x1+4)),int(round(y1+5))),1.0,-1)
    return cv2.GaussianBlur(m,(0,0),5)
def nb(t):    # the lintels either side, for matching the level
    x0,x1,y0,y1=box(t); w=x1-x0
    return [(int(x0-0.85*w),int(x0-0.1*w),int(y0+8),int(y1-8)),(int(x1+0.1*w),int(x1+0.85*w),int(y0+8),int(y1-8))]
offs=[]
for i in range(N):
    t=i/(N-1); a=cv2.warpAffine(fa[i],M,(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32); b=fb[i].astype(np.float32)
    o=np.mean([ (b[y0:y1,x0:x1]-a[y0:y1,x0:x1]).reshape(-1,3).mean(0) for x0,x1,y0,y1 in nb(t)],axis=0)
    offs.append(o)
offs=np.array(offs); k=np.ones(25)/25
offs=np.stack([np.convolve(np.pad(offs[:,c],12,mode='edge'),k,mode='valid') for c in range(3)],1)   # smoothed over a second: no flicker from the match
print('level match (B,G,R) at start %s middle %s end %s'%(offs[0].round(2),offs[N//2].round(2),offs[-1].round(2)))
out=B+'shot13_r9_moon_lintel.mp4'
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r','24','-i','-','-c:v','libx264','-crf','10','-preset','slow','-pix_fmt','yuv420p','-an',out],stdin=subprocess.PIPE)
keep={}
for i in range(N):
    t=i/(N-1); a=cv2.warpAffine(fa[i],M,(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)+offs[i]; b=fb[i].astype(np.float32)
    m=mask(t)[...,None]; o=np.clip(b*(1-m)+a*m,0,255).astype(np.uint8)
    ff.stdin.write(o.tobytes())
    if i in (0,180,360): keep[i]=(fa[i],fb[i],o)
ff.stdin.close(); ff.wait()
def lift(x): return np.clip(255*(x/255.0)**0.45,0,255).astype(np.uint8)
rows=[]
for i in (0,180,360):
    a,b,o=keep[i]; rows.append(np.vstack([lift(b[0:300]),lift(o[0:300])]))
cv2.imwrite('/tmp/claude-0/s/493982551386/scratchpad/r9h/s13_lintel_fix.jpg',cv2.resize(np.vstack(rows),None,fx=0.9,fy=0.9),[cv2.IMWRITE_JPEG_QUALITY,88])
cv2.imwrite('/tmp/claude-0/s/493982551386/scratchpad/r9h/s13_lintel_fix_plain.jpg',np.vstack([cv2.resize(keep[180][1],(1280,727)),cv2.resize(keep[180][2],(1280,727))]),[cv2.IMWRITE_JPEG_QUALITY,90])
print('wrote',out)
