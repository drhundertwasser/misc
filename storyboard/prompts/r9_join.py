#!/usr/bin/env python3
"""Shot 5 (his mother): join the 23-second take and its longer ending so that the camera's speed carries through the join.

  python3 prompts/r9_join.py <take.mp4> <ending.mp4> <out.mp4> [zoom ease frames=48] [pan ease frames=30]
  CHECK=1 in the environment: print the speeds only, write nothing.

The ending is rendered from the take's last frame, so the pictures meet exactly. The camera's SPEED does not: a video model
starts every clip with a move of its own. Measured on the first draft of the ending (21 Dec): at the join the zoom dropped
from 14 % closer a second to 8 in one frame, and a pan to the left began at full speed in the same frame.

Fix, in the edit: the ending is re-framed by a few per cent for its first second or two. It starts with exactly the zoom speed
and drift the take ends with, and eases over to its own. The little extra enlargement and shift this needs (about 6 % and
2 % of the width) are then let go again, slowly, over the rest of the ending, so that its last frame is the model's own.
No picture is invented; nothing is blended across the join; the take itself is not touched.
"""
import sys, os, subprocess
import numpy as np, cv2

take, ending, dst = sys.argv[1], sys.argv[2], sys.argv[3]
TZ = int(sys.argv[4]) if len(sys.argv) > 4 else 48
TP = int(sys.argv[5]) if len(sys.argv) > 5 else 30
AW = 960      # width at which the camera's move is measured

def frames(p, last=None):
    c = cv2.VideoCapture(p); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); F = []
    if last: c.set(cv2.CAP_PROP_POS_FRAMES, max(0, n-last))
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    c.release(); return F
small = lambda f: cv2.cvtColor(cv2.resize(f, (AW, int(round(f.shape[0]*AW/f.shape[1]/2))*2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
def move(a, b):
    # the camera's move from picture a to picture b: (log of the enlargement, how far the middle of the picture moves sideways and down), in pixels of the AW-wide copy
    p = cv2.goodFeaturesToTrack(a, 800, 0.01, 7); q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(25, 25), maxLevel=3); ok = st.ravel() == 1
    M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    s = float(np.hypot(M[0, 0], M[1, 0])); cx, cy = a.shape[1]/2.0, a.shape[0]/2.0
    return np.log(s), M[0, 0]*cx+M[0, 1]*cy+M[0, 2]-cx, M[1, 0]*cx+M[1, 1]*cy+M[1, 2]-cy
def speeds(G, step=2):
    return np.array([np.array(move(G[i], G[i+step]))/step for i in range(len(G)-step)])     # per frame

A = frames(take, last=40); B = frames(ending)
H, W = A[0].shape[:2]
if B[0].shape[:2] != (H, W): B = [cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4) for f in B]
GA = [small(f) for f in A]; GB = [small(f) for f in B]
sa = speeds(GA); sb = speeds(GB[:40])
v0 = np.median(sa[-24:], axis=0)             # how the take ends
v1 = np.median(sb[:8], axis=0)               # how the ending begins
pct = lambda z: (np.exp(z*24)-1)*100
print(f'take ends:     zoom {pct(v0[0]):.1f} % a second, drift {v0[1]*24:+.1f}, {v0[2]*24:+.1f} px a second (of {AW})')
print(f'ending begins: zoom {pct(v1[0]):.1f} % a second, drift {v1[1]*24:+.1f}, {v1[2]*24:+.1f} px a second')

S = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1))
N = len(B)-1                                    # the ending's first frame is the take's last: it is left out
n = np.arange(N+1, dtype=np.float64)
T = max(TZ, TP); back = 1-S((n-T)/max(N-T, 1))  # (after the easing, the extra enlargement and shift are let go again slowly, to nothing by the last frame)
lz = np.cumsum((v0[0]-v1[0])*(1-S(n/TZ)))*back  # extra enlargement (log) the ending needs, frame by frame, to start at the take's zoom speed
E = np.exp(lz); hh = GA[0].shape[0]
# ... and the extra shift, to start with the take's drift. A shift needs room at the picture's edge, and the only room is what the extra enlargement gives. If the
# full shift needs more than that (by over 2 pixels), less of the drift is matched: the pan then begins with a small step in speed instead of none.
for PF in np.arange(1.0, 0.0, -0.05):
    dx = np.cumsum(PF*(v0[1]-v1[1])*(1-S(n/TP)))*back; dy = np.cumsum(PF*(v0[2]-v1[2])*(1-S(n/TP)))*back
    short = max(float((np.abs(dx)-(E-1)*AW/2.0).max()), float((np.abs(dy)-(E-1)*hh/2.0).max()))
    if short <= 2.0: break
print(f'drift matched: {100*PF:.0f} % (the pan begins with a step of {abs((1-PF)*(v0[1]-v1[1]))*24:.1f} px a second, {abs((1-PF)*(v0[1]-v1[1]))*24/AW*100:.1f} % of the width); short of room by at most {max(short, 0):.1f} px')
print(f'the ending is enlarged by up to {100*(E.max()-1):.1f} % and shifted by up to {np.abs(dx).max()/AW*100:.1f} % of the width; both are back to nothing by its last frame ({100*(E[-1]-1):.2f} %, {dx[-1]:.2f} px)')
if os.environ.get('CHECK'): raise SystemExit

k = W/float(AW)
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-an',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
c = cv2.VideoCapture(take); nt = 0
while True:
    ok, f = c.read()
    if not ok: break
    enc.stdin.write(f.tobytes()); nt += 1
c.release()
for i in range(1, len(B)):
    e, sx, sy = float(E[i-1]), float(dx[i-1])*k, float(dy[i-1])*k
    M = np.float32([[e, 0, (1-e)*W/2.0+sx], [0, e, (1-e)*H/2.0+sy]])
    enc.stdin.write(cv2.warpAffine(B[i], M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).tobytes())
enc.stdin.close(); enc.wait()
print(f'wrote {dst}: {nt} frames of the take + {len(B)-1} of the ending = {(nt+len(B)-1)/24:.1f} seconds; the join is at frame {nt}')
