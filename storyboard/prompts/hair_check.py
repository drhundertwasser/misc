# Check a hair test for the stones shot. Usage: python3 hair_check.py <clip.mp4> [<clip.mp4> ...]
# For each second of the clip it prints:
#   - how much the hair moves inside boxes drawn on four heads (optical flow, after the same crop the film uses)
#   - how lively the whole picture is (flames included): a value far below the rest means the picture has nearly frozen
#   - how much the stones and sky change: they should hardly change at all, so a spike means a visible jump (for example at a join)
import cv2,sys,subprocess,numpy as np,os
BOX={'left woman':(130,560,330,820),'blonde':(330,560,520,800),'middle woman':(760,560,960,820),'right woman':(1560,640,1840,960)}   # x0,y0,x1,y1 at 1920x1080 after the film crop
def frames(p,fps):
    c=['ffmpeg','-v','error','-i',p,'-vf',f'fps={fps},scale=3840:2160,crop=2370:1334:820:455,scale=960:540,format=gray','-f','rawvideo','-']
    raw=subprocess.run(c,capture_output=True).stdout; n=len(raw)//(960*540)
    return np.frombuffer(raw[:n*960*540],np.uint8).reshape(n,540,960)
for p in sys.argv[1:]:
    F=frames(p,12); S=len(F)//12; print(os.path.basename(p),f'{len(F)/12:.1f} s')
    res={k:[] for k in BOX}
    for i in range(1,len(F)):
        fl=cv2.calcOpticalFlowFarneback(F[i-1],F[i],None,0.5,3,21,3,5,1.1,0)
        for k,(x0,y0,x1,y1) in BOX.items():
            r=fl[y0//2:y1//2,x0//2:x1//2]; res[k].append(np.hypot(r[...,0],r[...,1]).mean()*2)      # pixels per frame at 1920 wide
    print('  second          '+' '.join(f'{s:5d}' for s in range(S)))
    for k,v in res.items(): print(f'  {k:13s}   '+' '.join(f'{np.mean(v[s*12:(s+1)*12]):5.2f}' for s in range(S)))
    G=frames(p,24).astype(float); d=np.abs(np.diff(G,axis=0)).mean(axis=(1,2)); ds=np.abs(np.diff(G[:,:190,:],axis=0)).mean(axis=(1,2)); T=len(d)//24
    print('  whole picture   '+' '.join(f'{d[s*24:(s+1)*24].mean():5.2f}' for s in range(T)))
    med=np.median(d); slow=[i for i in range(len(d)-6) if d[i:i+6].max()<0.4*med]
    print('  near-frozen stretches (6 frames or more far below normal):','none' if not slow else f'around {sorted(set(round(i/24,1) for i in slow))} s')
    ms=np.median(ds); pops=[(round(i/24,2),round(ds[i]/ms,1)) for i in np.argsort(ds)[::-1][:5] if ds[i]>4*ms]
    print('  jumps in the stones and sky (time in s, times the normal change):','none' if not pops else sorted(pops))
