#!/usr/bin/env python3
"""The sunrise wide shot with NO flare streak: the sun rises bare, or with one of twenty glows.

  python3 prompts/r8_sunglow.py <shot.mp4> <out folder> <width> [numbers...]

  width    1888 = full quality; 944 = quick copies to compare
  numbers  which versions to make: 0 = the bare sun, 1 to 20 = the glows (see GLOWS). None given = all 21.
  FRAMES=8,14.9 in the environment: write only those seconds, as pictures, instead of clips.

The shot is Kling's (people, stones, the slow move in, the dawn light). Kling's own late flare streak is taken out,
and the sun is laid in here, pinned to the horizon, so its timing is exact: hidden at the start, first edge at 1 second.
A glow never shows before the sun does: it grows as more of the sun clears the horizon.

All sizes are in the units of the 2560-wide design pictures (stills/r8/s2dawn_*.jpg).
"""
import sys, os, subprocess, json
import numpy as np

T_PEEK  = 1.0     # second at which the top edge of the sun breaks the horizon
H_END   = 11.0    # how much of the sun shows above the horizon at the end of the shot (a little under half its disc)
SUN_A, SUN_B = 15.5, 12.5   # half-width and half-height of the sun's disc (slightly flattened near the horizon)
SUN_X0  = 1262.0  # the sun's left-right place in the first frame
# SUN_AT="12,1,0.5" in the environment: the sun is ALREADY UP when the shot starts. At second 1 of the take (the film's first frame of this shot) it stands where it used to
# stand at second 12, and from there it goes on rising at half its old speed. (23 Dec, the user: "at 2:34 the sun is too low since we've already seen that it's shining on
# the boy's (and others') face ... have the sun already risen to where it is at the current 2:45 (thus, by the new 2:45 it will be even a little higher)".) Unset: as before.
SUN_AT = [float(x) for x in os.environ['SUN_AT'].split(',')] if os.environ.get('SUN_AT') else None
CRF = os.environ.get('CRF')   # quality of the clip written (default 12 at full size)

GOLD, WHITE, AMBER, RED = (1.0, 0.80, 0.45), (1.0, 0.93, 0.78), (1.0, 0.56, 0.18), (1.0, 0.36, 0.10)
SKY5, SKY9 = float(os.environ.get('SKY5', 70)), float(os.environ.get('SKY9', 90))     # strength of the whole-sky glow in versions 5 and 9
# A glow is one or more layers of light, each added over the picture the way light adds (a screen blend).
#   kind  'g' a round soft-edged glow; 'soft' the same with a long gentle tail; 'rays' a fan of soft rays; 'star' six short soft points;
#         'sky' the dawn glow in the sky itself, across the WHOLE width of the frame: strongest low over the sun, fading slowly sideways along the
#         horizon (sig) and faster upward (rise). It shows only in open sky, in every gap between the stones and outside them alike.
#         (The user, of versions 5 and 9: "if the sky glow changes between the stones, then it also needs to change accordingly on the far left
#         and far right of the frame, outside the stones." Before this, their glow only reached the middle gap.)
#   sig   its size; ax stretches it sideways; amp its strength at the centre by the end of the shot (255 = white)
#   behind=True  the light is in the air beyond the stones: stones and people block it (insky=True: blocked by everything that is not open sky)
#   wrap=True    ... and it spills a little round the edges of the stones
#   pulse=(seconds, depth)  it slowly swells and sinks; shimmer=depth  it flickers finely like heat haze
GLOWS = {
 0:  ('Bare sun, no glow', []),
 1:  ('Tiny halo, faint',                      [dict(kind='g', sig=14, amp=90, col=GOLD)]),
 2:  ('Small halo, soft',                      [dict(kind='g', sig=22, amp=110, col=GOLD)]),
 3:  ('Medium bloom, soft',                    [dict(kind='soft', sig=30, amp=110, col=GOLD)]),
 4:  ('Wide bloom, faint',                     [dict(kind='soft', sig=70, amp=80, col=AMBER)]),
 5:  ('Wide bloom, strong',                    [dict(kind='soft', sig=70, amp=140, col=AMBER), dict(kind='g', sig=20, amp=120, col=GOLD), dict(kind='sky', sig=1100, rise=220, amp=SKY5, col=AMBER)]),
 6:  ('Glow in the sky behind the stones, faint',  [dict(kind='g', sig=60, amp=110, col=AMBER, behind=True)]),
 7:  ('Glow in the sky behind the stones, strong', [dict(kind='g', sig=60, amp=190, col=AMBER, behind=True)]),
 8:  ('Very wide sky glow, faint',             [dict(kind='soft', sig=140, amp=95, col=AMBER, behind=True)]),
 9:  ('Very wide sky glow, strong',            [dict(kind='soft', sig=140, amp=150, col=AMBER, behind=True, insky=True), dict(kind='sky', sig=1100, rise=220, amp=SKY9, col=AMBER)]),
 10: ('Low glow along the horizon, amber',     [dict(kind='g', sig=26, ax=3.2, amp=130, col=AMBER, behind=True)]),
 11: ('Low glow along the horizon, deep red',  [dict(kind='g', sig=34, ax=3.0, amp=170, col=RED, behind=True)]),
 12: ('White-hot core',                        [dict(kind='g', sig=8, amp=220, col=WHITE), dict(kind='g', sig=20, amp=60, col=GOLD)]),
 13: ('Hot core in a wide amber glow, soft',   [dict(kind='g', sig=9, amp=200, col=WHITE), dict(kind='soft', sig=90, amp=75, col=AMBER)]),
 14: ('Hot core in a wide amber glow, strong', [dict(kind='g', sig=10, amp=230, col=WHITE), dict(kind='soft', sig=90, amp=120, col=AMBER), dict(kind='g', sig=30, amp=80, col=GOLD)]),
 15: ('Light spilling round the stone edges',  [dict(kind='g', sig=45, amp=170, col=GOLD, behind=True, wrap=True)]),
 16: ('Warm veil over the whole gap',          [dict(kind='soft', sig=200, amp=60, col=AMBER)]),
 17: ('Breathing glow',                        [dict(kind='soft', sig=32, amp=120, col=GOLD, pulse=(3.5, 0.30))]),
 18: ('Shimmering core',                       [dict(kind='g', sig=10, amp=200, col=WHITE, shimmer=0.15), dict(kind='g', sig=26, amp=70, col=GOLD)]),
 19: ('Soft rays behind the stones',           [dict(kind='rays', sig=120, amp=75, col=GOLD, behind=True, wrap=True), dict(kind='g', sig=22, amp=90, col=GOLD)]),
 20: ('Soft star',                             [dict(kind='star', sig=28, amp=120, col=WHITE), dict(kind='g', sig=14, amp=80, col=GOLD)]),
}

if __name__ != '__main__': raise SystemExit      # (GLOWS can be imported by the board script without running anything)
src, outdir, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); WHICH = [int(x) for x in sys.argv[4:]] or sorted(GLOWS)
os.makedirs(outdir, exist_ok=True)
pr = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',src]))['streams'][0]
H = int(round(pr['height']*W/pr['width']/2))*2; U = W/2560.0; FPS = 24.0; K = W/1888.0     # K: this size against full quality
sc = [] if W == pr['width'] else [f'scale={W}:{H}:flags=area']
raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',src,'-vf',','.join(['fps=24']+sc),'-f','rawvideo','-pix_fmt','rgb24','-'])
V = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); N = len(V); DUR = (N-1)/FPS; del raw
lum = lambda a: 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]

# ---- where the sun belongs in every frame: follow the horizon and the lone distant stone (as in r8_sunfx.py, on a copy 848 wide)
def edge(v):
    g = np.clip(v[:-1]-v[1:], 0, None); g = np.clip(g-g.max()*0.4, 0, None); return 0.5+(g*np.arange(len(g))).sum()/g.sum()
def track(l, sx, hz0):
    cols = np.r_[int(sx)-26:int(sx)-9, int(sx)+9:int(sx)+15]
    hz = int(hz0)-10+edge(l[int(hz0)-10:int(hz0)+11][:,cols].mean(1))
    ex = int(sx)+8+edge(l[int(hz)-14:int(hz)-4, int(sx)+8:int(sx)+50].mean(0))
    top = int(hz)-60+edge(l[int(hz)-60:int(hz)-8, int(ex)+3:int(ex)+11].mean(1))
    return hz, ex, top
TW = 848; TH = int(round(H*TW/W)); FX, FY = W/TW, H/TH
VT = np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',src,'-vf',f'fps=24,scale={TW}:{TH}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-']), np.uint8).reshape(-1, TH, TW, 3)
T = np.zeros((N,3)); sx, hz = SUN_X0*TW/2560.0, 0.5025*TH
for i in range(N):
    T[i] = track(lum(VT[i].astype(np.float32)), sx, hz); hz = T[i,0]
T[:,0] = (T[:,0]+0.5)*FY-0.5; T[:,1] = (T[:,1]+0.5)*FX-0.5; T[:,2] = (T[:,2]+0.5)*FY-0.5
del VT
def smooth(v, s=6.0):
    r = int(4*s); kk = np.exp(-np.arange(-r,r+1)**2/(2*s*s)); kk /= kk.sum(); return np.convolve(np.pad(v,(r,r),mode='edge'), kk, mode='valid')
HZ, EX, TOP = smooth(T[:,0]), smooth(T[:,1]), smooth(T[:,2])
Z = (HZ-TOP)/(HZ[0]-TOP[0]); SX = EX-(EX[0]-SUN_X0*U)*Z
off = []                                       # Kling's own late sun: sit exactly on it
for i in range(int(8*FPS), N):
    x0, y0 = int(SX[i]-40*U), int(HZ[i]-30*U); r = lum(V[i, y0:int(HZ[i]+4*U), x0:int(SX[i]+40*U)].astype(np.float32)); m = r >= r.max()-25
    if r.max() > 200: off.append(x0+np.nonzero(m)[1].mean()-SX[i])
off = np.array(off)
if len(off) and abs(np.median(off)) < 12*U: SX = SX+np.median(off)
print(f'{N} frames {W}x{H}; horizon {HZ[0]:.1f}->{HZ[-1]:.1f}, sun x {SX[0]:.1f}->{SX[-1]:.1f}, closer by {Z[-1]:.3f}; Kling sun offset {np.median(off) if len(off) else 0:+.2f}', flush=True)

# ---- taking Kling's own streak out (see r8_sunfx.py): on the dark stones and people, whatever stands out in a band of rows around the
# sun's line above a straight blend of the picture just above and just below it, and runs on smoothly sideways, is the streak.
from numpy.lib.stride_tricks import sliding_window_view as swv
KB = max(4, int(round(18*K)))
def gx(v, sg):
    r = max(1, int(3*sg)); k = np.exp(-np.arange(-r, r+1)**2/(2*sg*sg)).astype(np.float32); k /= k.sum()
    return np.tensordot(swv(np.pad(v, [(0,0),(r,r)]+[(0,0)]*(v.ndim-2), mode='edge'), 2*r+1, axis=1), k, axes=([-1],[0]))
def ridge(a, i):
    yc = int(round(HZ[i]-3.5*K)); y0, y1 = yc-KB, yc+KB+1; q = max(2, KB//4)
    top = a[y0-q:y0].mean(0); bot = a[y1:y1+q].mean(0); lt, lb = lum(top), lum(bot)
    m = ((lt < 80) & (lb < 80) & (np.abs(lt-lb) < 22)).astype(np.float32)
    e = max(1, int(round(4*K))); m = np.minimum.reduce([np.roll(m, d) for d in range(-e, e+1)])
    fr = ((np.arange(y0, y1)-(y0-q/2.0))/((y1+q/2.0)-(y0-q/2.0)))[:, None, None].astype(np.float32)
    d = a[y0:y1]-(top[None]+(bot-top)[None]*fr)
    sg = 10.0*K; mm = gx(m[None], sg)[0]
    ds = np.clip(gx(d*m[None, :, None], sg)/np.maximum(mm, 0.05)[None, :, None], 0, None)
    # It is measured well inside the stones (m), but taken out right up to their edges: with no flare laid over it any more,
    # what was left at the edges showed as small bright dots. At an edge the streak can be stronger than further in, so there
    # the picture's own excess over the blend (lightly smoothed) is used where it is the larger.
    soft = np.clip((95.0-np.maximum(lt, lb))/40.0, 0, 1).astype(np.float32); soft = np.clip(gx(soft[None], max(0.8, 1.5*K))[0], 0, 1)
    inner = np.clip(gx(m[None], max(1.0, 3.0*K))[0], 0, 1)
    near = np.clip(gx(np.clip(d, 0, None).transpose(1, 0, 2), max(0.8, 1.5*K)).transpose(1, 0, 2) if False else np.clip(d, 0, None), 0, None)
    near = (near[:-2]+near[1:-1]+near[2:])/3.0; near = np.concatenate([near[:1], near, near[-1:]], 0)          # a light smoothing up and down
    edgez = (soft*(1-inner))[None, :, None]
    return y0, y1, ds*soft[None, :, None]*(1-edgez)+np.maximum(ds, near)*edgez*soft[None, :, None]
def unflare(a, i, t):
    w = float(np.clip((t-5.3)/0.7, 0, 1))
    if w > 0:
        y0, y1, r = ridge(a, i); a[y0:y1] -= r*w
    return a

def box(a, r, axis):                           # a quick blur: the mean over 2r+1 pixels along one axis
    if r < 1: return a
    p = np.pad(a, [(r+1, r) if ax == axis else (0, 0) for ax in range(a.ndim)], mode='edge'); c = np.cumsum(p, axis=axis, dtype=np.float32)
    n = a.shape[axis]; hi = np.take(c, np.arange(2*r+1, 2*r+1+n), axis=axis); lo = np.take(c, np.arange(0, n), axis=axis)
    return (hi-lo)/(2*r+1)
def blur(a, r):
    for _ in range(3): a = box(box(a, r, 0), r, 1)
    return a

yy, xx = np.mgrid[0:H,0:W].astype(np.float32); rng = np.random.default_rng(7)
RAYF = [(3, 0.3, 0.04), (7, 1.9, -0.03), (11, 4.1, 0.05)]      # the ray fan: (how many, turn, drift per second)
def layer_light(L, dxu, dyu, r2, t):
    k, sig, ax = L['kind'], float(L['sig']), float(L.get('ax', 1.0))
    if k == 'g':      e = np.exp(-((dxu/ax)**2+dyu**2)/(2*sig*sig))
    elif k == 'soft': e = (1.0+((dxu/ax)**2+dyu**2)/(sig*sig))**-1.5
    elif k == 'sky':  e = np.exp(-np.clip(-dyu, 0, None)/float(L.get('rise', 220.0)))*(1.0+(dxu/sig)**2)**-0.75
    elif k == 'rays':
        th = np.arctan2(-dyu, dxu); p = sum(np.cos(n*th+ph+w*t) for n, ph, w in RAYF)/len(RAYF)
        r = np.sqrt(r2); e = np.clip(0.55+0.6*p, 0, 1)*np.exp(-r/sig)*(1-np.exp(-(r/20.0)**2))*np.clip(-dyu/6.0+0.2, 0, 1)      # broad and soft, never hard-edged
    elif k == 'star':
        e = 0
        for deg in (30, 90, 150):
            c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg)); d = dxu*s_-dyu*c; al = np.abs(dxu*c+dyu*s_)
            e = e+np.exp(-d*d/(2*2.2**2))*np.exp(-al/sig)
        e = np.clip(e, 0, 1.4)
    m = 1.0
    if 'pulse' in L: m *= 1.0+L['pulse'][1]*np.sin(2*np.pi*t/L['pulse'][0])
    if 'shimmer' in L: m *= 1.0+L['shimmer']*(0.6*np.sin(2*np.pi*5.3*t)+0.4*np.sin(2*np.pi*8.7*t+1.0))
    return e*L['amp']*m
def reach(L):                                  # how far from the sun a layer needs working out, in units (sideways, up and down)
    if L['kind'] == 'sky': return 1e5, 1e5      # the whole frame
    r = {'g': 3.6, 'soft': 7.0, 'rays': 4.5, 'star': 4.5}[L['kind']]*L['sig']; return r*L.get('ax', 1.0), r
def skymask(a, i):
    # Open sky (1) against stones, people and land (0), whatever its brightness. The sky has colour and is either bluish (blue to violet) or, where it is
    # warm, clearly brighter than anything in front of it. Stones and people are grey or black; late in the shot the sun warms the stones beside the gap,
    # but they stay much darker than warm sky (measured at the end: warm sky 47 and up, the warmest stone 36).
    r = max(1, int(round(2*K))); R, G, B = blur(a[..., 0], r), blur(a[..., 1], r), blur(a[..., 2], r)
    chroma = np.maximum(np.maximum(R, G), B)-np.minimum(np.minimum(R, G), B)
    sky = np.clip((chroma-6.0)/3.0, 0, 1)*np.maximum(np.clip((B-R+4.0)/6.0, 0, 1), np.clip((0.299*R+0.587*G+0.114*B-38.0)/6.0, 0, 1))
    # Drop slivers and specks that pass the colour test but are not sky (sunlit strands of hair, a bright patch of hide): keep only what lies in or
    # right beside a broad area of sky.
    r2 = max(1, int(round(12*K))); core = np.clip((blur(sky, r2)-0.85)/0.1, 0, 1); sky = sky*np.clip(blur(core, 2*r2)*20.0, 0, 1)
    if os.environ.get('MATTE') != 'old':
        # (21 Dec) The colour test above works on a slightly blurred picture and takes bluish stone right beside the sky for sky. So at a stone's edge the matte was
        # wrong by a pixel or three either way: a little glow spilled onto the stone, and the pixels where stone blends into sky got less glow than the sky beside
        # them. Beside the brightened sky that read as a line drawn round the stones (the user: "the inside edges of the arches feel extremely black, almost like
        # outlined in crayon"). Now, within a few pixels of the matte's edge, wherever the picture has real contrast there, a pixel counts as sky by its own
        # brightness between the darkest and the brightest thing right beside it: the glow runs up to the stone's real edge, follows its soft blend, and stays off
        # the stone. MATTE=old gives the earlier matte (the shot in the film until 21 Dec).
        import cv2
        L = lum(a).astype(np.float32); rr = max(2, int(round(6*K))); kk = np.ones((2*rr+1, 2*rr+1), np.uint8)
        hard = (sky > 0.5).astype(np.uint8); zone = (cv2.dilate(hard, kk) > 0) & (cv2.erode(hard, kk) == 0)
        Lhi = cv2.dilate(L, kk); Llo = cv2.erode(L, kk); span = Lhi-Llo
        alpha = np.clip((L-Llo-0.30*span)/(0.5*np.maximum(span, 1.0)), 0, 1)      # (below 30 % of the way from stone to sky: a pale streak on the stone, not sky)
        w = np.clip((span-15.0)/20.0, 0, 1)*zone
        sky = sky*(1-w)+alpha*w
        # ... and further into a stone than that, a dark pixel with something much brighter within 20 pixels of it is stone, not sky, however bluish it is.
        k2 = np.ones((2*int(round(20*K))+1,)*2, np.uint8); lo2 = cv2.erode(L, k2); sp2 = cv2.dilate(L, k2)-lo2
        sky = sky*(1-np.clip((sp2-30.0)/20.0, 0, 1)*np.clip(2.0-(L-lo2)/np.maximum(0.10*sp2, 1.0), 0, 1)*np.clip((46.0-L)/8.0, 0, 1))      # (only what is as dark as stone: never a dark streak of cloud in bright sky)
    return (sky*np.clip((HZ[i]-yy)/max(0.5, 1.5*K)+0.5, 0, 1)).astype(np.float32)

FR = [float(x) for x in os.environ.get('FRAMES', '').split(',') if x]
enc = {}
if not FR:
    for n in WHICH:
        enc[n] = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264',
                                   '-crf',CRF or ('12' if W >= 1800 else '18'),'-preset','slow' if W >= 1800 else 'medium','-pix_fmt','yuv420p','-movflags','+faststart',f'{outdir}/glow_{n:02d}.mp4'], stdin=subprocess.PIPE)
todo = [int(round(f*FPS)) for f in FR] if FR else range(N)
for i in todo:
    t = i/FPS; base = unflare(V[i].astype(np.float32), i, t); s = U*Z[i]
    te = t if SUN_AT is None else SUN_AT[0]+(t-SUN_AT[1])*SUN_AT[2]          # where the sun is on its old timetable (SUN_AT: see the top of this file)
    u = (te-T_PEEK)/(DUR-T_PEEK)
    h = H_END*np.clip(u, 0, 1 if SUN_AT is None else 9)**0.85                # how much of the sun shows now
    grow = float(np.clip(h/H_END, 0, 1)**0.6)                                # the glow follows the sun
    growsky = float(np.clip(u, 0, 1))                                        # the whole sky brightens steadily, from nothing: no jump on the frame the sun first shows
    yc = HZ[i]-h*s/2.0                                                       # the middle of the part of the sun that shows
    # which parts of the picture are open sky and lit land (1) and which are stones and people in front (0)
    Rm = int(min(max(W, H), 1000*s)); bx0, bx1 = max(0, int(SX[i]-Rm)), min(W, int(SX[i]+Rm)); by0, by1 = max(0, int(yc-Rm)), min(H, int(yc+Rm*0.5))
    mat = wrapm = skym = None
    if h > 0:                                                                # the sun itself: a sharp white-gold segment of a disc, cut off flat by the land
        cy = HZ[i]+(SUN_B-h)*s; q = np.sqrt(((xx-SX[i])/(SUN_A*s))**2+((yy-cy)/(SUN_B*s))**2)
        disc = np.clip((1-q)*SUN_A*s/1.2+0.5, 0, 1)*np.clip((HZ[i]-yy)/max(0.5, 0.9*K)+0.5, 0, 1)
        colr = np.array([255,214,120])+(np.array([255,247,218])-np.array([255,214,120]))*np.clip(1.25-q, 0, 1)[...,None]
        sel = disc > 0; noise = rng.normal(0, 2.0, (int(sel.sum()), 3))
    for n in WHICH:
        a = base.copy()
        if h > 0:
            for L in GLOWS[n][1]:
                rx, ry = reach(L); x0, x1 = max(0, int(SX[i]-rx*s)), min(W, int(SX[i]+rx*s)+1); y0, y1 = max(0, int(yc-ry*s)), min(H, int(yc+ry*s)+1)
                dxu = (xx[y0:y1, x0:x1]-SX[i])/s; dyu = (yy[y0:y1, x0:x1]-yc)/s; r2 = dxu*dxu+dyu*dyu
                e = layer_light(L, dxu, dyu, r2, t)*(growsky if L['kind'] == 'sky' else grow)*np.clip(1-(dxu/rx)**2, 0, 1)*np.clip(1-(dyu/ry)**2, 0, 1)      # fades to nothing at the edge of its patch
                if L['kind'] == 'sky' or L.get('insky'):
                    if skym is None: skym = skymask(base, i)
                    e = e*skym[y0:y1, x0:x1]
                elif L.get('behind'):
                    if mat is None:
                        mat = np.zeros((H, W), np.float32); lb = blur(lum(base[by0:by1, bx0:bx1]), max(1, int(round(2*K))))
                        mat[by0:by1, bx0:bx1] = np.clip((lb-30.0)/45.0, 0, 1)
                        wrapm = mat.copy(); wrapm[by0:by1, bx0:bx1] = np.maximum(mat[by0:by1, bx0:bx1], 0.8*blur(mat[by0:by1, bx0:bx1], max(2, int(round(9*K)))))
                    e = e*(wrapm if L.get('wrap') else mat)[y0:y1, x0:x1]
                a[y0:y1, x0:x1] = 255-(255-a[y0:y1, x0:x1])*(255-np.clip(e[..., None]*np.array(L['col'], np.float32), 0, 255))/255
            d3 = disc[sel][:, None]; a[sel] = a[sel]*(1-d3)+(colr[sel]+noise)*d3
        out = np.clip(a, 0, 255).round().astype(np.uint8)
        if FR:
            p = f'{outdir}/glow_{n:02d}_{t:05.2f}.png'
            subprocess.run(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-i','-','-frames:v','1',p], input=out.tobytes(), check=True)
        else: enc[n].stdin.write(out.tobytes())
    if not FR and i % 60 == 0: print('frame', i, flush=True)
for n, e in enc.items(): e.stdin.close(); e.wait()
print('wrote', len(WHICH), 'versions to', outdir)
