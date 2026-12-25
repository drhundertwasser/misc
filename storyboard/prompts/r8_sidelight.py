# Shot 16, his father: draft 4's movement with the film's light. The user: "4 is exceptionally great, but the lighting is, admittedly, so flat.
# In the end, I'd like the lighting of the shot currently in the film, with the movement of this shot 4."
#
# Draft 4 is lit from straight ahead. Going from front light to side light is the easy direction for the 3D method of prompts/r8_sim3d.py:
# nothing has to be brightened out of shadow, the far side of his face only has to be darkened, by exactly as much as the 3D shape says.
# For every frame: (1) the shape of the frame (MoGe-3, which way each surface faces), (2) each pixel is multiplied by
# (its light under the film's sun, low and from the right, plus blue sky light) / (its light under the sun straight ahead, plus sky light).
#
#   python3 prompts/r8_sidelight.py still <clip> <seconds>     cents: one frame, to judge the look -> scratch folder
#   python3 prompts/r8_sidelight.py clip <clip> <out>          cents per frame of shape: the whole clip
import base64, json, os, subprocess, sys, urllib.request, numpy as np
from PIL import Image
B = '/home/user/misc/storyboard'; S = '/tmp/claude-0/s/493982551386/scratchpad/sl'
SUN = np.array([1.00, 0.62, 0.34], dtype=np.float32); SKY = np.array([0.30, 0.38, 0.55], dtype=np.float32)
SOFT = 12                # the shape is smoothed this much (pixels at 1920 wide), so single hairs are not lit like ridges
AZ, EL = 72, 10          # the film's sun, measured on the film shot's start picture with the 3D light meter: 76 degrees to the right, 10 up
def blur(a, s):
    import cv2
    return cv2.GaussianBlur(np.ascontiguousarray(a, dtype=np.float32), (0, 0), s)
def shape_of(jpg, png):
    if os.path.exists(png): return
    x = dict(image_url='data:image/jpeg;base64,'+base64.b64encode(open(jpg, 'rb').read()).decode(), apply_mask=False, export_glb=False, export_ply=False, resolution_level=9)
    r = urllib.request.Request('https://fal.run/microsoft/moge-3', data=json.dumps(x).encode(), headers={'Authorization': 'Key '+os.environ['FAL_KEY'], 'Content-Type': 'application/json'})
    for k in range(4):
        try: r2 = json.load(urllib.request.urlopen(r, timeout=300)); urllib.request.urlretrieve(r2['normal_map']['url'], png); return
        except Exception as e: err = e
    raise err
def normals(png, size, soft=2.0):
    c = np.asarray(Image.open(png).convert('RGB').resize(size, Image.BILINEAR), dtype=np.float32)/255*2-1
    n = blur(c, soft); return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
def L(az, el):
    a, e = np.radians(az), np.radians(el); return np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)], dtype=np.float32)
FILL = np.array([.46, .38, .34], dtype=np.float32)      # what lights the shadow side: warm light bounced from the ground and the people, with a little sky
def gain(n, az=AZ, el=EL, fill=.13, power=1.40, wrap=.06):
    # light under the film's sun over light under the front sun, per colour. 'wrap' softens the edge of the shadow a little, as skin does.
    import cv2
    sf = np.clip(n@L(0, 2), 0, 1)[..., None]; ss = np.clip((n@L(az, el)+wrap)/(1+wrap), 0, 1)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)); ss = blur(np.maximum(ss, blur(cv2.morphologyEx(ss, cv2.MORPH_CLOSE, k), 6)), 2)[..., None]   # small dark pits in the estimated shape (one sits under his lip) are filled
    g = (SUN*ss*power+FILL*fill)/(SUN*sf+SKY*.20); return np.clip(g, .04, 2.4)
def grade(lin_in, lin_out, warm=(1.07, 1.0, .84), con=1.13):
    # the film shot is deeper gold and has more contrast than the flat draft: warm the skin, hair and hide (not the blue sky), add a little contrast
    sr = np.clip(lin_in, 0, 1)**(1/2.2); w = blur(np.clip((sr[..., 0]-sr[..., 2]+.10)/.30, 0, 1), 5)[..., None]
    o = lin_out*(1+w*(np.array(warm, dtype=np.float32)-1)); o = np.where(o > .6, .6+.4*np.tanh((o-.6)/.4), o)
    o = np.clip(o, 0, 1)**(1/2.2); return np.clip(.5+(o-.5)*con-.02*(con-1)*5, 0, 1)
def still(clip, t):
    os.makedirs(S, exist_ok=True); f = f'{S}/f.jpg'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', clip, '-frames:v', '1', '-vf', 'scale=1920:1080', '-q:v', '2', f], check=True)
    png = f'{S}/n_{os.path.basename(clip)}_{t}.png'; shape_of(f, png); n = normals(png, (1920, 1080), SOFT)
    a = (np.asarray(Image.open(f).convert('RGB'), dtype=np.float32)/255)**2.2
    o = grade(a, a*gain(n)); out = f'{B}/stills/r8/n16_s4_sidelit_test.jpg'; Image.fromarray((o*255+.5).astype(np.uint8)).save(out, quality=93); print('wrote', out)
def clip(src, dst, every=6, ramp=(1.25, 1.50)):
    # The whole clip. The shape is estimated on every 6th frame (a quarter of a second apart; he hardly moves) and blended in between, which also keeps the
    # shadow from flickering. The sun's strength rises a little from the first frame to the last: the sunlight grows on his face, as in the film's version.
    import cv2, concurrent.futures as cf
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,nb_frames', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')
    w, h, nf = int(pr[0]), int(pr[1]), int(pr[2]); tag = os.path.basename(src)[:-4]; d = f'{S}/{tag}'; os.makedirs(d, exist_ok=True); ws, hs = 960, 540
    keys = sorted(set(list(range(0, nf, every))+[nf-1]))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f"select='not(mod(n,{every}))+eq(n,{nf-1})',scale={ws}:{hs}", '-vsync', '0', '-q:v', '2', f'{d}/k%04d.jpg'], check=True)
    jobs = [(f'{d}/k{i+1:04d}.jpg', f'{d}/n{k:04d}.png') for i, k in enumerate(keys)]
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: shape_of(*j), jobs))
    N = {k: normals(f'{d}/n{k:04d}.png', (ws, hs), SOFT/2) for k in keys}; print('shape of', len(keys), 'frames', flush=True)
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], stdin=subprocess.PIPE)
    for i in range(nf):
        raw = rd.stdout.read(w*h*3)
        if len(raw) < w*h*3: break
        a = (np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)/255)**2.2
        k0 = max(k for k in keys if k <= i); k1 = min(k for k in keys if k >= i); t = 0 if k1 == k0 else (i-k0)/(k1-k0)
        n = (1-t)*N[k0]+t*N[k1]; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        g = cv2.resize(gain(n, power=ramp[0]+(ramp[1]-ramp[0])*i/max(nf-1, 1)), (w, h), interpolation=cv2.INTER_CUBIC)
        wr.stdin.write((grade(a, a*g)*255+.5).astype(np.uint8).tobytes())
    wr.stdin.close(); wr.wait(); rd.wait(); print('wrote', dst, i+1, 'frames', flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['still']: still(a[1], float(a[2]))
    elif a[:1] == ['clip']: clip(a[1], a[2])
    else: print(__doc__ or 'usage: still <clip> <seconds>')
