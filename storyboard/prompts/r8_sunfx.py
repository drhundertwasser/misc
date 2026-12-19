#!/usr/bin/env python3
"""Add the rising sun and the lens-flare streak to the sunrise wide shot, with exact timing.

Kling fills in gradually between a first and a last frame and does not keep to the clock for the light, so the sun
and the flare are laid over its shot here instead. Everything else (people, stones, camera, the glow of dawn on hair
and grass) is Kling's. The sun is pinned to the world by following the horizon and the lone distant stone in every frame.

  python3 prompts/r8_sunfx.py <shot.mp4> <out.mp4> [hasflare]

  hasflare : the shot already has Kling's own late sun and flare in it (the test drafts); only the missing part is added.

All sizes below are in the units of the 2560-wide design pictures (stills/r8/s2dawn_*.jpg).
"""
import sys, subprocess, json
import numpy as np

T_PEEK  = 1.0     # second at which the top edge of the sun breaks the horizon
H_END   = 11.0    # how much of the sun shows above the horizon at the end of the shot (a little under half its disc)
T_FLARE = 4.4     # second at which the flare streak starts to show (clear by about 5 s: a beat of bare sun first)
SUN_A, SUN_B = 15.5, 12.5   # half-width and half-height of the sun's disc (it is slightly flattened near the horizon)
LEN_END = 220.0   # how gently the streak fades along its length at the end of the shot (bigger = longer)
A0      = 250.0   # the streak's strength
SUN_X0  = 1262.0  # the sun's left-right place in the first frame
ORANGE  = np.array([1.0, 0.42, 0.07])

src, dst = sys.argv[1], sys.argv[2]; HASFLARE = 'hasflare' in sys.argv[3:]
pr = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',src]))['streams'][0]
W, H = pr['width'], pr['height']; U = W/2560.0; FPS = 24.0
raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',src,'-vf','fps=24','-f','rawvideo','-pix_fmt','rgb24','-'])
V = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); N = len(V); DUR = (N-1)/FPS
lum = lambda a: 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]

def edge(v):                                   # sub-pixel place of the steepest fall in a row of numbers
    g = np.clip(v[:-1]-v[1:], 0, None); g = np.clip(g-g.max()*0.4, 0, None); return 0.5+(g*np.arange(len(g))).sum()/g.sum()
def track(l, sx, hz0):                         # the horizon in the middle gap, and the lone distant stone's left edge and top
    k = lambda d: int(d)                       # (measured on a copy of the shot 848 wide, the size these windows were checked at)
    cols = np.r_[int(sx)-k(26):int(sx)-k(9), int(sx)+k(9):int(sx)+k(15)]
    hz = int(hz0)-k(10)+edge(l[int(hz0)-k(10):int(hz0)+k(11)][:,cols].mean(1))
    ex = int(sx)+k(8)+edge(l[int(hz)-k(14):int(hz)-k(4), int(sx)+k(8):int(sx)+k(50)].mean(0))
    top = int(hz)-k(60)+edge(l[int(hz)-k(60):int(hz)-k(8), int(ex)+k(3):int(ex)+k(11)].mean(1))
    return hz, ex, top
# The tracking is done on a small copy of the shot (848 wide): at full size the fine grain of the stone threw the edge finder off by a few pixels.
TW = 848; TH = int(round(H*TW/W)); FX, FY = W/TW, H/TH
VT = np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',src,'-vf',f'fps=24,scale={TW}:{TH}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-']), np.uint8).reshape(-1, TH, TW, 3)
T = np.zeros((N,3)); sx, hz = SUN_X0*TW/2560.0, 0.5025*TH
for i in range(N):
    T[i] = track(lum(VT[i].astype(np.float32)), sx, hz); hz = T[i,0]
T[:,0] = (T[:,0]+0.5)*FY-0.5; T[:,1] = (T[:,1]+0.5)*FX-0.5; T[:,2] = (T[:,2]+0.5)*FY-0.5      # back to full-size pixels
del VT
def smooth(v, s=6.0):                          # the hand-held drift is slow: smooth the measurements so the sun cannot jitter
    r = int(4*s); kk = np.exp(-np.arange(-r,r+1)**2/(2*s*s)); kk /= kk.sum(); return np.convolve(np.pad(v,(r,r),mode='edge'), kk, mode='valid')
HZ, EX, TOP = smooth(T[:,0]), smooth(T[:,1]), smooth(T[:,2])
Z = (HZ-TOP)/(HZ[0]-TOP[0])                    # how much the camera has closed in since the first frame
SX = EX-(EX[0]-SUN_X0*U)*Z                     # the sun keeps its place beside the lone stone
if HASFLARE:                                   # the shot has Kling's own sun late on: check the tracked place against it, and sit exactly on it
    off = []
    for i in range(int(8*FPS), N):
        x0, y0 = int(SX[i]-40*U), int(HZ[i]-30*U); r = lum(V[i, y0:int(HZ[i]+4*U), x0:int(SX[i]+40*U)].astype(np.float32)); m = r >= r.max()-25
        if r.max() > 200: off.append(x0+np.nonzero(m)[1].mean()-SX[i])
    off = np.array(off); print(f"Kling's own sun is {np.median(off):+.2f} px from the tracked place (spread {off.std():.2f}, {len(off)} frames)", flush=True)
    if abs(np.median(off)) < 6*U*2: SX = SX+np.median(off)
print(f'{N} frames {W}x{H}; horizon {HZ[0]:.1f}->{HZ[-1]:.1f}, sun x {SX[0]:.1f}->{SX[-1]:.1f}, closer by {Z[-1]:.3f}', flush=True)

enc = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-',
                        '-c:v','libx264','-crf','12','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',dst], stdin=subprocess.PIPE)
yy, xx = np.mgrid[0:H,0:W].astype(np.float32); rng = np.random.default_rng(7)
def streak(dxu, dyu, g):                       # the flare's light, for a growth of g (0 = none, 1 = as at the end of the shot)
    if g <= 0: return 0.0
    ln = 70.0+(LEN_END-70.0)*g              # it is born long enough to show on the stones either side of the gap
    amp = A0*min(1.0, 0.35+0.65*g)*min(1.0, g*12.0)*np.exp(-np.abs(dxu)/ln)*(1-0.7*np.exp(-(dxu/40.0)**2))
    sig = 3.0+2.5*(1-np.exp(-(dxu/60.0)**2))
    return amp*(np.exp(-dyu**2/(2*sig**2))+0.2*np.exp(-dyu**2/(2*16.0**2)))
for i in range(N):
    t = i/FPS; a = V[i].astype(np.float32); s = U*Z[i]                       # s: screen pixels per design unit in this frame
    h = H_END*np.clip((t-T_PEEK)/(DUR-T_PEEK), 0, 1)**0.85                   # how much of the sun shows now
    g = np.clip((t-T_FLARE)/(DUR-T_FLARE), 0, 1)**0.8                        # how far the flare has grown
    dxu = (xx-SX[i])/s; yl = HZ[i]-h*s/2.0; dyu = (yy-yl)/s                  # the streak runs through the middle of the visible sun
    e = streak(dxu, dyu, g)
    if HASFLARE: e = np.clip(e-np.clip((t-6.0)/9.0, 0, 1)**1.6*streak(dxu, (yy-(HZ[i]-H_END*s/2.0))/s, 1.0), 0, None)
    if np.ndim(e): a = 255-(255-a)*(255-np.clip(e[...,None]*ORANGE, 0, 255))/255
    if h > 0:                                                                # the sun: a sharp white-gold segment of a disc, cut off flat by the land
        cy = HZ[i]+(SUN_B-h)*s; q = np.sqrt(((xx-SX[i])/(SUN_A*s))**2+((yy-cy)/(SUN_B*s))**2)
        disc = np.clip((1-q)*SUN_A*s/1.2+0.5, 0, 1)*np.clip((HZ[i]-yy)/0.9+0.5, 0, 1)
        halo = 60*min(1.0, h/4.0)*np.exp(-(((xx-SX[i])/s)**2+((yy-(HZ[i]-h*s))/s)**2)/(2*9.0**2))*np.clip((HZ[i]-yy)/1.5+0.5, 0, 1)
        a = 255-(255-a)*(255-np.clip(halo[...,None]*np.array([1.0,0.6,0.22]), 0, 255))/255
        col = np.array([255,214,120])+(np.array([255,247,218])-np.array([255,214,120]))*np.clip(1.25-q, 0, 1)[...,None]
        col = col+rng.normal(0, 2.0, col.shape)
        a = a*(1-disc[...,None])+col*disc[...,None]
    enc.stdin.write(np.clip(a, 0, 255).round().astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('wrote', dst)
