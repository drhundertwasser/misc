# Check a render of the dark moment after the torches, second by second, since the clip cannot be watched here.
# Usage: python3 dark_check.py <clip.mp4> [<sheet.jpg>]
#   bright : average picture brightness (0-255). It should stay close to the first second: no relighting, no brightening.
#   fire   : share of the picture that is bright orange (per ten thousand). It should stay at 0.
#   motion : how much the picture changes from frame to frame. Very low = frozen; a jump = people changing places or a bad join.
#   stones : how much the top band of the picture (stones and sky) changes: it should stay near 0 (camera steady, stones unchanged).
# The sheet shows one frame per second, brightened so the people can be seen.
import subprocess,sys,numpy as np
p=sys.argv[1]; W,H=480,270
raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'fps=12,scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).astype(np.float32); n=len(f)
print(f'{p}: {n/12:.1f} s'); print(' sec  bright  fire  motion  stones')
for s in range(0,n//12+ (1 if n%12 else 0)):
    g=f[s*12:(s+1)*12]
    if len(g)<2: break
    r,b=g[...,0],g[...,2]; fire=((r>150)&(r-b>60)).mean()*1e4
    d=np.abs(np.diff(g.mean(-1),axis=0)); print(f'{s:4d}  {g.mean():6.1f}  {fire:4.1f}  {d.mean():6.2f}  {d[:,:70].mean():6.2f}')
if len(sys.argv)>2:
    k=int(np.ceil(n/12)); cols=5; rows=int(np.ceil(k/cols))
    subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-vf',f'fps=1,eq=gamma=2.0,scale=640:-1,tile={cols}x{rows}','-frames:v','1','-q:v','3',sys.argv[2]],check=True); print('sheet',sys.argv[2])
