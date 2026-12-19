# Check the joins inside a shot for a sudden change in the speed of movement (which reads as a splice), since the shot cannot be watched here.
# Usage: python3 join_check.py <shot.mp4> <join time in seconds> [<join time> ...]
# For each join it compares how fast things move in the half second before with the half second after, for the whole picture,
# for the people (middle and right of frame) and for the water and smoke (lower left). "x1.0" means no change; much above x1.5 will be seen.
import subprocess,sys,numpy as np,cv2
p=sys.argv[1]; W,H=480,270
raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'fps=24,scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,H,W); cl=cv2.createCLAHE(clipLimit=3.0,tileGridSize=(8,8)); g=[cl.apply(cv2.GaussianBlur(x,(0,0),1.2)) for x in f]
def speed(a,b):
    r=[]
    for i in range(max(1,a),min(len(g),b)):
        m=np.linalg.norm(cv2.calcOpticalFlowFarneback(g[i-1],g[i],None,0.5,3,21,3,5,1.2,0),axis=2); r.append((m.mean(),m[60:200,200:480].mean(),m[150:270,0:230].mean()))
    return np.array(r).mean(0) if r else np.zeros(3)
for t in map(float,sys.argv[2:]):
    n=round(t*24); b=speed(n-12,n); a=speed(n+1,n+13); bright=[f[max(0,n-6):n].mean(),f[n:n+6].mean()]
    print(f'join at {t:.2f} s   whole {b[0]:.3f} -> {a[0]:.3f} (x{a[0]/max(b[0],1e-3):.1f})   people {b[1]:.3f} -> {a[1]:.3f} (x{a[1]/max(b[1],1e-3):.1f})   water/smoke {b[2]:.3f} -> {a[2]:.3f} (x{a[2]/max(b[2],1e-3):.1f})   brightness {bright[0]:.1f} -> {bright[1]:.1f}')
