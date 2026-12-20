# Shot 16, his father: a front-lit START PICTURE from other picture tools (stills, a few cents each).
# The video relight test (prompts/r8_relight.py video 480P) kept his face but did not move the light, and
# Seedream and Bria kept the nose shadow too. These tools are tried on the same picture (stills/r8/n16h.jpg).
#
#   python3 prompts/r8_relight2.py            all of them, side by side -> stills/r8/n16_fl_<name>.jpg
#   python3 prompts/r8_relight2.py nb3 qwen3  only those
#   python3 prompts/r8_relight2.py warm       second step: put the gold back on the evenly lit 'delight' picture (tools; most brought the shadow back)
#   python3 prompts/r8_relight2.py final      the picture offered to the user -> stills/r8/n16_frontlit.jpg
import base64, json, os, sys, urllib.request, concurrent.futures as cf, numpy as np
from PIL import Image
K = os.environ['FAL_KEY']; B = '/home/user/misc/storyboard'; R = B+'/stills/r8'; SRC = R+'/n16h.jpg'
P = ("Relight this photograph. Keep everything else identical: the same man, the same narrow face, the same pale eyes looking straight into the camera lens, the same grave closed-mouth expression, "
     "the same greying hair and beard, the same hide coat, the same out-of-focus villagers with raised arms behind him, the same dusky blue sky, the same framing and film grain. "
     "Change ONLY the light on him. The low golden sun of early morning is now directly behind the camera, so warm sunlight falls flat and evenly on the whole front of his face. "
     "His left cheek and his right cheek are equally bright. Remove the dark shadow that covers the left half of his face in the picture and the shadow that his nose casts on his cheek. "
     "Only small soft shadows remain, directly under his brows, under the tip of his nose and under his lower lip. The light is warm and gentle, with no blown-out white patches.")
def data(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p, 'rb').read()).decode()
def call(ep, x):
    r = urllib.request.Request('https://fal.run/'+ep, data=json.dumps(x).encode(), headers={'Authorization': 'Key '+K, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=600))
JOBS = {
 'nb3':     lambda u: ('google/nano-banana-3/edit', dict(prompt=P, image_urls=[u], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
 'nbpro':   lambda u: ('fal-ai/nano-banana-pro/edit', dict(prompt=P, image_urls=[u], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
 'kontext': lambda u: ('fal-ai/flux-pro/kontext/max', dict(prompt=P, image_url=u, aspect_ratio='16:9', output_format='jpeg')),
 'qwen3':   lambda u: ('alibaba/qwen-image-3/edit', dict(prompt=P, image_urls=[u], enable_prompt_expansion=False, output_format='jpeg')),
 'delight2': lambda u: ('fal-ai/qwen-image-edit-plus-lora-gallery/remove-lighting', dict(image_urls=[u], output_format='jpeg', image_size=dict(width=2048, height=1152), acceleration='none', num_inference_steps=12)),
 'delight': lambda u: ('fal-ai/qwen-image-edit-plus-lora-gallery/remove-lighting', dict(image_urls=[u], output_format='jpeg')),
}
# second step: the 'delight' picture is evenly lit but grey. These put the gold of the sunrise back without bringing the side shadow back.
W = ("Keep this photograph exactly: the same man, the same narrow face, the same pale eyes looking straight into the camera lens, the same grave closed-mouth expression, the same greying hair and beard, the same hide coat, "
     "the same out-of-focus villagers with raised arms behind him, the same framing. Keep its soft, even, frontal light exactly: both of his cheeks stay equally bright and there is no shadow beside his nose. "
     "Change ONLY the colour and mood of the light: it is the first warm golden sunlight of sunrise, shining from directly behind the camera straight onto his face. "
     "His skin, hair and beard glow warm gold, with rich colour and gentle contrast; the villagers behind him are lit by the same golden light; the sky behind them is a deep dusky blue. Photographic, 35mm film grain, shallow depth of field.")
D = R+'/n16_fl_delight.jpg'
JOBS2 = {
 'warm_nb3':   lambda u: ('google/nano-banana-3/edit', dict(prompt=W, image_urls=[u], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
 'warm_qwen3': lambda u: ('alibaba/qwen-image-3/edit', dict(prompt=W, image_urls=[u], enable_prompt_expansion=False, output_format='jpeg')),
 'warm_seed':  lambda u: ('bytedance/seedream/v5.5/edit', dict(prompt=W, image_urls=[u], image_size=dict(width=2560, height=1440))),
 'warm_kontext': lambda u: ('fal-ai/flux-pro/kontext/max', dict(prompt=W, image_url=u, aspect_ratio='16:9', output_format='jpeg')),
}
def grade():
    # the same thing by plain colour maths: warm the evenly lit picture, add a little contrast and colour
    a = np.asarray(Image.open(D).convert('RGB'), dtype=float)/255; lum = (.2126*a[..., 0]+.7152*a[..., 1]+.0722*a[..., 2])[..., None]
    warm = np.clip((a[..., 0:1]-a[..., 2:3]+.02)/.12, 0, 1)                       # skin, hair, hide: not the blue sky
    g = a*(1+warm*(np.array([1.22, 1.00, 0.70])-1)); g = lum_keep = g*(1+.10*warm)
    g = np.clip(.5+(g-.5)*1.12, 0, 1); m = g.mean(-1, keepdims=True); g = np.clip(m+(g-m)*(1+.25*warm), 0, 1)
    Image.fromarray((g*255+.5).astype(np.uint8)).save(R+'/n16_fl_warm_grade.jpg', quality=95); return 'warm_grade', 'ok'
def final():
    # The start picture offered to the user: the evenly lit 'delight' picture given the golden skin colour of the sunlit cheek in the approved
    # picture (so it is the same sunrise, on the whole face now), the dusky blue sky put back, and a little sharpening -> stills/r8/n16_frontlit.jpg
    from PIL import ImageFilter
    size = (2560, 1440)
    def load(q): return (np.asarray(Image.open(q).convert('RGB').resize(size, Image.LANCZOS), dtype=float)/255)**2.2          # linear light
    def box(a, x0, x1, y0, y1): return a[int(y0*1440):int(y1*1440), int(x0*2560):int(x1*2560)].reshape(-1, 3).mean(0)
    ref = load(SRC); a = load(D)
    skin = box(ref, .545, .609, .427, .534)/((box(a, .545, .609, .427, .534)+box(a, .352, .417, .427, .534))/2)             # sunlit cheek then / both cheeks now
    sky = (box(ref, 0, .05, 0, .12)+box(ref, .93, 1, 0, .08))/(box(a, 0, .05, 0, .12)+box(a, .93, 1, 0, .08))
    srgb = a**(1/2.2); warm = np.clip((srgb[..., 0]-srgb[..., 2]+.10)/.30, 0, 1)                                              # 1 on skin, hair and hide; 0 on the blue sky; a wide, soft change-over
    warm = np.asarray(Image.fromarray((warm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), dtype=float)[..., None]/255  # so that the soft edges of the raised hands stay soft
    g = a*(warm*skin**.9+(1-warm)*sky); g = np.where(g > .6, .6+.4*np.tanh((g-.6)/.4), g)
    im = Image.fromarray((np.clip(g, 0, 1)**(1/2.2)*255+.5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    im.save(R+'/n16_frontlit.jpg', quality=95); print('wrote', R+'/n16_frontlit.jpg', 'left/right cheek %.2f' % evenness(R+'/n16_frontlit.jpg'))
def one(name):
    out = f'{R}/n16_fl_{name}.jpg'
    if os.path.exists(out): return name, 'already made'
    try:
        ep, x = JOBS[name](data(SRC)) if name in JOBS else JOBS2[name](data(D)); r = call(ep, x); im = (r.get('images') or [r.get('image')])[0]
        urllib.request.urlretrieve(im['url'], out); return name, 'ok'
    except Exception as e:
        body = e.read().decode()[:300] if hasattr(e, 'read') else ''
        return name, 'FAILED '+str(e)[:120]+' '+body
def evenness(p):
    # brightness of the cheek on the left of the picture divided by the cheek on the right (1.0 = evenly lit; the approved take is about 0.2)
    a = np.asarray(Image.open(p).convert('RGB').resize((832, 468)), dtype=float)/255; L = .2126*a[..., 0]+.7152*a[..., 1]+.0722*a[..., 2]
    return L[200:250, 293:347].mean()/L[200:250, 453:507].mean()
if __name__ == '__main__':
    if sys.argv[1:] == ['final']: final(); sys.exit()
    names = sys.argv[1:] or list(JOBS)
    if names == ['warm']: names = list(JOBS2); print(*grade()); names_extra = ['warm_grade']
    else: names_extra = []
    with cf.ThreadPoolExecutor(len(names)) as ex:
        for n, s in ex.map(one, names): print(n, s, flush=True)
    print('n16h (now)   left/right cheek %.2f' % evenness(SRC))
    for n in names+names_extra:
        p = f'{R}/n16_fl_{n}.jpg'
        if os.path.exists(p): print('%-12s left/right cheek %.2f  size %s' % (n, evenness(p), Image.open(p).size))
