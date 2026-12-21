#!/usr/bin/env python3
"""Shot 12 (light in his eyes): let the boy's pupils react to the growing light.

  python3 prompts/r9_pupils.py <in.mp4> <out.mp4> [start=1.22] [end=0.92]
  CHECK=1 in the environment: print the track and the sizes only, write nothing.

The user (21 Dec): "his pupils don't really change in reaction to the light, and they probably should. It shouldn't be
drastic, but just a little bit of change." Measured in the finished shot: the pupils keep one size from the first frame to
the last (about 19 pixels across in irises about 62 across).

Nothing is painted and no light is added. Inside each iris the picture's own pixels are moved a pixel or two toward or away
from the centre of the pupil, the way an iris stretches: the pupil starts a little wider than the render made it (start,
times its size) and narrows as the light on his face grows (to end, times its size). The size follows the brightness of his
own skin, measured in every frame, a third of a second behind it. While a lid covers the pupil (a blink) nothing is moved.
The sound is copied as it is.
"""
import sys, os, subprocess, json
import numpy as np, cv2

src, dst = sys.argv[1], sys.argv[2]
S0 = float(sys.argv[3]) if len(sys.argv) > 3 else 1.22
S1 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.92
# where the pupils are in frame REF of shot12_r9_draftG_full.mp4 (1888 x 1072), read off an enlarged frame; from there each is followed frame by frame
REF = 330
SEED = [(765.5, 424.0), (1068.5, 412.0)]
P = 9.7        # radius of the pupil as rendered
RW = 24.0      # nothing moves further than this from the centre of the pupil (the iris is about 31 in radius; the lids stay out of it)
SKIN = (860, 440, 990, 520)     # a patch of skin between and below the eyes (x0, y0, x1, y1): its brightness is "the light"

cap = cv2.VideoCapture(src); FPS = cap.get(cv2.CAP_PROP_FPS) or 24.0; F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
cap.release(); N = len(F); H, W = F[0].shape[:2]
gray = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)

# ---- follow each pupil: the darkest disc of its size, looked for only within a few pixels of where it was in the frame before
r = int(round(P)); yy, xx = np.mgrid[-2*r:2*r+1, -2*r:2*r+1]; d = np.hypot(xx, yy)
KD = np.zeros(d.shape, np.float32); inn = d <= P-1.0; ring = (d > P+1.5) & (d <= 1.7*P); KD[inn] = -1.0/inn.sum(); KD[ring] = 1.0/ring.sum()
def find(g, cx, cy, reach=5):
    x0, y0 = int(round(cx))-reach-2*r, int(round(cy))-reach-2*r; roi = cv2.GaussianBlur(g[y0:y0+2*reach+4*r+1, x0:x0+2*reach+4*r+1], (0, 0), 1.0)
    resp = cv2.filter2D(roi, -1, KD, borderType=cv2.BORDER_REFLECT)[2*r:-2*r, 2*r:-2*r]
    _, mx, _, loc = cv2.minMaxLoc(resp); px, py = loc[0]+x0+2*r, loc[1]+y0+2*r
    # finer than a pixel: the centre of the darkness round that spot
    q = g[py-r-3:py+r+4, px-r-3:px+r+4]; lo, hi = float(np.percentile(q, 5)), float(np.percentile(q, 60)); w = np.clip((lo+(hi-lo)*0.5-q)/max(hi-lo, 1.0), 0, None)
    w *= (np.hypot(*np.mgrid[-r-3:r+4, -r-3:r+4]) <= r+2.5)
    if w.sum() > 0:
        gy, gx = np.mgrid[-r-3:r+4, -r-3:r+4]; px, py = px+float((w*gx).sum()/w.sum()), py+float((w*gy).sum()/w.sum())
    return px, py, mx
def ratio(g, cx, cy):                                   # how dark the disc at (cx, cy) is against the ring round it: about 0.3 for an open pupil, about 1 for a closed lid
    q = cv2.getRectSubPix(g, (4*r+1, 4*r+1), (float(cx), float(cy))); return float(q[inn].mean()/max(q[ring].mean(), 1.0))
T = np.zeros((2, N, 3), np.float32)
for e, (sx, sy) in enumerate(SEED):
    for rng in (range(REF, N), range(REF-1, -1, -1)):
        cx, cy = sx, sy
        for i in rng:
            g = gray(F[i]); px, py, c = find(g, cx, cy)
            if np.hypot(px-cx, py-cy) < 2.5 and ratio(g, px, py) < 0.6: cx, cy = px, py      # seen clearly, and close to where it was: follow it. Otherwise (a lid over it) wait.
            T[e, i] = (cx, cy, ratio(g, cx, cy))
VIS = np.clip((0.75-T[:, :, 2])/0.2, 0, 1)             # how clearly each pupil shows
vis = np.minimum(VIS[0], VIS[1])                      # both eyes blink together
k = np.ones(5, np.float32)                               # two frames' margin either side of a blink, then a soft edge
vis = np.minimum.reduce([np.roll(vis, s) for s in range(-2, 3)]); vis = np.convolve(np.pad(vis, (2, 2), mode='edge'), k/k.sum(), mode='valid')
def smooth(v, s):
    rr = int(4*s); kk = np.exp(-np.arange(-rr, rr+1)**2/(2*s*s)); kk /= kk.sum(); return np.convolve(np.pad(v, (rr, rr), mode='edge'), kk, mode='valid')
C = np.zeros((2, N, 2), np.float32)
for e in range(2):
    ok = VIS[e] > 0.9; idx = np.arange(N)
    for a in range(2): C[e, :, a] = smooth(np.interp(idx, idx[ok], T[e, ok, a]), 1.5)

# ---- the light: the brightness of his skin, a third of a second late, from 0 (first frames) to 1 (brightest)
x0, y0, x1, y1 = SKIN; lum = np.array([gray(f)[y0:y1, x0:x1].mean() for f in F]); lum = smooth(lum, 0.25*FPS)
lag = int(round(0.33*FPS)); lum = np.concatenate([np.full(lag, lum[0]), lum[:-lag]])
light = np.clip((lum-lum[:12].mean())/max(lum.max()-lum[:12].mean(), 1.0), 0, 1)
light = np.maximum.accumulate(light)                    # a pupil that has narrowed does not open again while the light holds
SC = S0+(S1-S0)*light                                   # the pupil's size against the render's, frame by frame

def radius(g, cx, cy):                                  # the pupil's radius: where the darkness gives way to the iris, averaged round the lower half (the lid shades the top)
    prof = []
    for rr in np.arange(4, 18, 0.5):
        a = np.radians(np.arange(20, 161, 10)); xs = cx+rr*np.cos(a); ys = cy+rr*np.sin(a)
        prof.append(cv2.remap(g, xs.astype(np.float32)[None], ys.astype(np.float32)[None], cv2.INTER_LINEAR).mean())
    prof = np.array(prof); lo, hi = prof[:4].mean(), prof[-6:].mean(); j = int(np.argmax(prof > lo+(hi-lo)*0.5)); return 4+0.5*j

if os.environ.get('CHECK'):
    for i in list(range(0, N, 24))+[N-1]:
        g = gray(F[i]); print(i, 'L %.1f %.1f r %.1f | R %.1f %.1f r %.1f | seen %.2f light %.2f size %.3f' % (C[0, i, 0], C[0, i, 1], radius(g, *C[0, i]), C[1, i, 0], C[1, i, 1], radius(g, *C[1, i]), vis[i], light[i], SC[i]))
    print('blink frames:', [i for i in range(N) if vis[i] < 0.5])
    raise SystemExit

# ---- move the pixels: a pupil of radius P becomes s*P; between it and RW the iris stretches or gathers evenly; beyond RW nothing moves
R = int(RW)+3; gy, gx = np.mgrid[-R:R+1, -R:R+1].astype(np.float32)
def warp(f, cx, cy, s):
    if abs(s-1) < 1e-3: return
    ix, iy = int(round(cx)), int(round(cy)); dx, dy = gx-(cx-ix), gy-(cy-iy); rr = np.hypot(dx, dy)
    src_r = np.where(rr <= s*P, rr/s, np.where(rr < RW, P+(rr-s*P)*(RW-P)/(RW-s*P), rr))       # where each pixel of the new picture comes from
    k = np.where(rr > 1e-6, src_r/np.maximum(rr, 1e-6), 1.0)
    mx = (ix+(cx-ix)+dx*k).astype(np.float32); my = (iy+(cy-iy)+dy*k).astype(np.float32)
    out = cv2.remap(f, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    keep = (np.abs(k-1) < 1e-4)[..., None]                                                    # untouched pixels stay exactly as they were
    f[iy-R:iy+R+1, ix-R:ix+R+1] = np.where(keep, f[iy-R:iy+R+1, ix-R:ix+R+1], out)

pr = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'json', src])).get('streams', [])
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{FPS:g}', '-i', '-']
if pr: cmd += ['-i', src, '-map', '0:v', '-map', '1:a', '-c:a', 'copy']
cmd += ['-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(N):
    f = F[i].copy(); s = 1.0+(SC[i]-1.0)*float(vis[i])
    for e in range(2): warp(f, float(C[e, i, 0]), float(C[e, i, 1]), s)
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait()
print(f'wrote {dst}: {N} frames; pupil size x{SC[0]:.2f} at the start to x{SC[-1]:.2f} at the end; {int((vis < 0.5).sum())} frames of blinks left alone')
