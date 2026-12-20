# Shot 16, his father, with the sunlight straight on his face (the user: "the light should be hitting his face
# straight on (unlike now where it comes from the right of frame, making the shadow of his nose)").
# Seedream keeps the light of the photograph it is given, so two purpose-built relighting models are used instead.
#
#   python3 prompts/r8_relight.py stills        FREE-ish stills (a few cents): the start picture relit from the front,
#                                               to see the look -> stills/r8/n16_front_<name>.jpg
#   python3 prompts/r8_relight.py sphere        free: draws the "lighting sphere" the video model wants -> stills/r8/n16_sphere.png
#   python3 prompts/r8_relight.py video 480P    PAID VIDEO, only with the user's yes: relights the approved take itself,
#                                               keeping his face, performance and camera. 10 s costs $0.50 at 480P,
#                                               $0.80 at 768P, $1.60 at 1080P -> clips/kling_l/shot16_front_<res>.mp4
import base64, json, os, sys, time, urllib.request, numpy as np
from PIL import Image
K = os.environ['FAL_KEY']; B = '/home/user/misc/storyboard'; R = B+'/stills/r8'
TAKE = B+'/clips/kling_l/shot16_k45_draftD2_full.mp4'      # the approved take
SPHERE = R+'/n16_sphere.png'
def data(p, mime): return f'data:{mime};base64,'+base64.b64encode(open(p, 'rb').read()).decode()
def call(url, x=None):
    r = urllib.request.Request(url, data=json.dumps(x).encode() if x is not None else None, headers={'Authorization': 'Key '+K, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=400))
STILLS = {'sunrise': 'sunrise light', 'lowsun': 'low-angle sunlight'}
def stills():
    for name, kind in STILLS.items():
        r = call('https://fal.run/bria/fibo-edit/relight', {'image_url': data(R+'/n16h.jpg', 'image/jpeg'), 'light_direction': 'front', 'light_type': kind})
        im = r.get('image') or r['images'][0]
        urllib.request.urlretrieve(im['url'], f'{R}/n16_front_{name}.jpg'); print('ok', name, flush=True)
def sphere():
    # a matte ball lit by a low golden sun directly behind the camera, soft-edged, with a little cool sky light in the shade
    n = 768; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); x = (xx-n/2)/(n*.42); y = (yy-n/2)/(n*.42); r2 = x*x+y*y
    z = np.sqrt(np.clip(1-r2, 0, 1)); inside = r2 <= 1
    L = np.array([0.0, -0.05, 1.0]); L /= np.linalg.norm(L)                 # from the camera, a hair below eye level (the sun is on the horizon)
    lam = np.clip(x*L[0]+y*L[1]+z*L[2], 0, 1)
    sun = np.array([1.00, 0.70, 0.42]); sky = np.array([0.20, 0.26, 0.38])
    col = (lam**0.8)[..., None]*sun*0.95+sky*0.22
    img = np.where(inside[..., None], col, np.array([0.10, 0.12, 0.17]))
    Image.fromarray((np.clip(img, 0, 1)**(1/2.2)*255).astype(np.uint8)).save(SPHERE); print('wrote', SPHERE)
def video(res):
    # PAID. Run only after the user has said yes to this exact render and price.
    out = f'{B}/clips/kling_l/shot16_front_{res.lower()}.mp4'
    if os.path.exists(out): print('already made', out); return
    if not os.path.exists(SPHERE): sphere()
    q = call('https://queue.fal.run/minimax/h3-max/relight', {'video_url': data(TAKE, 'video/mp4'), 'reference_image_url': data(SPHERE, 'image/png'), 'resolution': res, 'aspect_ratio': '16:9'})
    json.dump(q, open(f'/tmp/claude-0/s/493982551386/scratchpad/shot16_front_{res.lower()}.queue.json', 'w')); print('submitted', q.get('request_id'), flush=True)
    while True:
        time.sleep(8); s = call(q['status_url'])
        if s.get('status') == 'COMPLETED': break
        if s.get('status') not in ('IN_QUEUE', 'IN_PROGRESS'): raise SystemExit('failed: '+json.dumps(s)[:400])
    r = call(q['response_url']); urllib.request.urlretrieve(r['video']['url'], out); print('done', out)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['stills']: stills()
    elif a[:1] == ['sphere']: sphere()
    elif a[:1] == ['video'] and len(a) == 2 and a[1] in ('480P', '768P', '1080P', '2K'): video(a[1])
    else: print(__doc__ or 'usage: stills | sphere | video <480P|768P|1080P|2K>')
