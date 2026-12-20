#!/usr/bin/env python3
"""Shot 16 (his father): make the real render of the code-made movement ready for the film. Free, no model is called.

The render (Kling 3.0 Motion Control) comes back at 30 frames a second, 9.87 s, 1920x1088, with every 6th frame a repeat
of the one before, with more contrast than the film's shot, and with light that swells and then falls.
This script:
  1. drops the repeated frames and spreads the rest over the film's slot: 240 frames, 24 a second, 10.0 s
  2. crops 1088 -> 1080
  3. takes out the quick side-to-side rocking of the man in the last seconds (it came with draft 4's movement): he is
     moved back by the few pixels he rocks, the background is left where it is
  4. gives every frame the brightness, contrast and colour the film's shot (version B) has at that moment, with one
     smooth curve per frame, so the sunlight on his face grows the way it does in the film. Nothing is painted or masked.

The number says how far the look moves from the render's own (0) to the film's shot (1). The light grows over the shot
the way it does in the film at any setting.
  python3 prompts/r8_father_mc.py            -> clips/kling_l/shot16_mc_v2_film.mp4     (0.6, the version shown to the user)
  python3 prompts/r8_father_mc.py 1.0        -> clips/kling_l/shot16_mc_v2_film100.mp4  (the film's look in full: flatter, pastel)
  python3 prompts/r8_father_mc.py 0.6 rocking -> clips/kling_l/shot16_mc_v2_film_rocking.mp4  (the rocking left in, to compare)
"""
import subprocess, sys, numpy as np, cv2
B='/home/user/misc/storyboard'
SRC=B+'/clips/kling_l/shot16_mc_v2.mp4'; REF=B+'/clips/kling_l/shot16_sunB.mp4'
W,H,FPS,N=1920,1080,24,240
PCT=[5,25,50,75,95]
def frames(path,vf):      # read as 8-bit BGR, colours read as bt709 (the render carries no colour tags)
    w,h=[int(x) for x in subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip().split(',')[:2]]
    if 'crop' in vf: h=H
    if 'scale=1920' in vf: w,h=W,H
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-vf',vf,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
def luma(f): return (0.0722*f[...,0]+0.7152*f[...,1]+0.2126*f[...,2])/255.0
def tsmooth(a,sig):
    r=int(3*sig+1); k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); k/=k.sum()
    p=np.pad(a,((r,r),(0,0)),mode='edge'); return np.stack([np.convolve(p[:,j],k,mode='valid') for j in range(a.shape[1])],1)
def pcts(F): return np.array([np.percentile(luma(f[::4,::4].astype(np.float32)),PCT) for f in F])
def curve(p,q):           # one smooth, rising brightness curve taking the render's levels p to the film's levels q
    x=np.linspace(0,1,1024)
    b0=max(0.0,q[0]-1.5*p[0])                                  # blacks are lifted by adding, not by stretching (no banding)
    s=float(np.clip((q[4]-q[3])/max(p[4]-p[3],1e-3),0.6,1.3)); top=min(1.0,q[4]+s*(1-p[4]))
    y=np.interp(x,[0]+list(p)+[1],[b0]+list(q)+[top])
    k=np.exp(-0.5*(np.arange(-60,61)/20.0)**2); k/=k.sum(); y=np.convolve(np.pad(y,60,mode='edge'),k,mode='valid')
    return np.maximum.accumulate(y)

def lowpass(a,sig=14):     # the slow part of a movement (anything slower than about two seconds); the ends follow the trend
    r=int(3*sig); k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); k/=k.sum()
    return np.convolve(np.pad(a,r,mode='reflect',reflect_type='odd'),k,mode='valid')
def sway(P,t0=5.0,t1=6.5):  # the quick side-to-side rocking of the man, frame by frame, and how much of it each height of the picture has
    G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32) for f in P]
    def follow(y0,y1,x0,x1): return np.concatenate([[0],np.cumsum([cv2.phaseCorrelate(G[i][y0:y1,x0:x1],G[i+1][y0:y1,x0:x1])[0][0] for i in range(len(G)-1)])])
    lm=follow(100,860,700,1220)                                                      # his face, left to right, followed to a fraction of a pixel
    s=lm-lowpass(lm); i0=int(6.0*FPS); ys=[];ks=[]
    for y0,y1,x0,x1 in ((60,260,760,1160),(640,860,760,1160),(900,1080,560,1400)):   # forehead, beard, collar: he rocks from the waist, so the top moves most
        r=follow(y0,y1,x0,x1); r=r-lowpass(r); ys.append((y0+y1)/2); ks.append(float(np.dot(r[i0:],s[i0:])/np.dot(s[i0:],s[i0:])))
    b,a=np.polyfit(ys,ks,1); t=np.arange(len(P))/FPS; u=np.clip((t-t0)/(t1-t0),0,1); w=u*u*(3-2*u)   # only from 5 s on, eased in: the earlier movement is left alone
    return s*w, np.clip(a+b*np.arange(H),0.5,1.25).astype(np.float32), dict(gains=ks,size_before=float(np.ptp(s[int(8*FPS):])))
def who():                 # for every point: the man in front (1) or the background (0)
    sys.path.insert(0,B+'/prompts'); import r8_puppet as RP, mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision
    seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=RP.SEG),output_confidence_masks=True))
    ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))
    def m(f):
        h=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA)
        r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(h[...,::-1])))
        a=(1-np.squeeze(r.confidence_masks[0].numpy_view())).astype(np.float32)
        a=cv2.GaussianBlur(cv2.dilate(a,ker),(0,0),11)                               # a little wider than him and soft, so loose hair moves with him
        return cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
    return m

def main(amount=1.0,out=B+'/clips/kling_l/shot16_mc_v2_film.mp4',steady=True):
    F=frames(SRC,'scale=in_color_matrix=bt709:in_range=tv,crop=1920:1080')
    keep=[i for i in range(len(F)) if i%6!=4]                  # frames 4, 10, 16 ... repeat the frame before them
    pick=[keep[int(round(j*(len(keep)-1)/(N-1)))] for j in range(N)]
    R=frames(REF,'scale=1920:-2,crop=1920:1080')[:N]
    if steady:               # take out the quick side-to-side rocking near the end (it came with draft 4's movement); the background is not moved
        sx,gy,info=sway(F[pick]); mask=who(); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
        P=np.empty((N,H,W,3),np.uint8)
        for j,i in enumerate(pick):
            P[j]=F[i] if abs(sx[j])<0.05 else cv2.remap(F[i],X+float(sx[j])*gy[:,None]*mask(F[i]),Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        print('rocking near the end: %.1f px before; share at forehead, beard, collar: %s'%(info['size_before'],' '.join('%.2f'%k for k in info['gains'])))
        F=P; pick=list(range(N))
    p=tsmooth(pcts(F[pick]),10); q=tsmooth(pcts(R),10)
    own=np.median(p,0)[None,:]*(q/q.mean(0)[None,:])            # the render's own contrast, but brightening over the shot the way the film's shot does
    q=own+amount*(q-own)
    x=np.linspace(0,1,1024)
    def tone(f,j):            # f: BGR 0..1
        L=luma(f*255.0); L2=np.interp(L,x,curve(p[j],q[j])).astype(np.float32)
        w=np.clip((L-0.02)/0.10,0,1)[...,None]                 # bright parts are scaled (keeps the colour), dark parts are shifted (keeps them clean)
        return np.clip(w*(f*(L2/np.maximum(L,1e-3))[...,None])+(1-w)*(f+(L2-L)[...,None]),0,1).astype(np.float32)
    def ab(f):                # mean and spread of the two colour axes
        l=cv2.cvtColor(f,cv2.COLOR_BGR2Lab); return [l[...,1].mean(),l[...,1].std(),l[...,2].mean(),l[...,2].std()]
    cs=tsmooth(np.array([ab(tone(F[i][::4,::4].astype(np.float32)/255.0,j)) for j,i in enumerate(pick)]),10)
    cr=tsmooth(np.array([ab(f[::4,::4].astype(np.float32)/255.0) for f in R]),10)
    co=np.median(cs,0)[None,:]; cr=co+amount*(cr-co)             # colour: steady through the shot, part of the way from the render's own to the film's
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','13','-pix_fmt','yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for j,i in enumerate(pick):
        l=cv2.cvtColor(tone(F[i].astype(np.float32)/255.0,j),cv2.COLOR_BGR2Lab)
        for c,(m,sd) in ((1,(0,1)),(2,(2,3))):                 # colour: the film's shot is paler and less orange; move to its balance and strength
            k=float(np.clip(cr[j,sd]/max(cs[j,sd],1e-3),0.5,1.2)); t=(l[...,c]-cs[j,m])*k+cr[j,m]
            l[...,c]=t
        g=cv2.cvtColor(l,cv2.COLOR_Lab2BGR)
        ff.stdin.write((np.clip(g,0,1)*255+0.5).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
    print('wrote',out,'frames kept',len(keep),'->',N)

if __name__=='__main__':
    a=float(sys.argv[1]) if len(sys.argv)>1 else 0.6           # 0.6 is the version shown to the user
    if 'rocking' in sys.argv: main(a,B+'/clips/kling_l/shot16_mc_v2_film_rocking.mp4',steady=False)   # as rendered, with the side-to-side rocking left in
    else: main(a) if a==0.6 else main(a,B+f'/clips/kling_l/shot16_mc_v2_film{int(a*100)}.mp4')
