# Shot 16, his father: a 3D simulation of his face lit from straight ahead (the user: "you might want to create a 3D
# simulation of his face with light shining directly on it so you can get a grasp of realistic shading. For instance I
# don't think his nose would have a shadow. The sun might be reflected subtly in his pupils").
#
# 1. MoGe-3 estimates the 3D shape of the picture: for every pixel, which way the surface faces (its "normal").
# 2. With the shape known, light is simple physics: a surface is as bright as it faces the light (Lambert's law).
#    The sun is put exactly behind the camera, on the horizon. A shadow always falls directly away from the light,
#    so from the camera it is hidden behind the thing that casts it: no nose shadow can be seen at all.
# 3. The start picture is then matched to that simulated shading, so no leftover shade remains beside his nose.
#
#   python3 prompts/r8_sim3d.py shape     a few cents: asks MoGe-3 for the shape of stills/r8/n16_frontlit.jpg -> stills/r8/n16_normals.png
#   python3 prompts/r8_sim3d.py sim       free: the simulation pictures -> stills/r8/n16_sim_front.jpg (sun behind the camera), n16_sim_side.jpg (sun from the right, as in the film now)
#   python3 prompts/r8_sim3d.py meter a.jpg b.jpg   free: the 3D model as a light meter: where the sun is in each picture (0 to the side = straight ahead)
#   python3 prompts/r8_sim3d.py match     free: the start picture relit by the simulation (right light, rough patches) -> stills/r8/n16_frontlit3d.jpg
#   python3 prompts/r8_sim3d.py final     free: what goes on the board -> stills/r8/n16_sim_pair.jpg (the simulation) and n16_front3d.jpg (the start picture)
#   python3 prompts/r8_sim3d.py clean     cents: picture tools make a clean photograph of it -> stills/r8/n16_3d_<tool>.jpg
import base64, json, os, sys, urllib.request, numpy as np
from PIL import Image, ImageFilter
B = '/home/user/misc/storyboard'; R = B+'/stills/r8'
PIC = R+'/n16_frontlit.jpg'; NRM = R+'/n16_normals.png'; W, H = 1920, 1080
def shape():
    K = os.environ['FAL_KEY']; small = '/tmp/claude-0/s/493982551386/scratchpad/n16_frontlit_1920.jpg'
    Image.open(PIC).convert('RGB').resize((W, H), Image.LANCZOS).save(small, quality=95)
    x = dict(image_url='data:image/jpeg;base64,'+base64.b64encode(open(small, 'rb').read()).decode(), apply_mask=False, export_glb=False, export_ply=False, resolution_level=9)
    r = urllib.request.Request('https://fal.run/microsoft/moge-3', data=json.dumps(x).encode(), headers={'Authorization': 'Key '+K, 'Content-Type': 'application/json'})
    r = json.load(urllib.request.urlopen(r, timeout=600)); urllib.request.urlretrieve(r['normal_map']['url'], NRM)
    print('wrote', NRM, Image.open(NRM).size, 'field of view', round(r['fov_x'], 1), 'degrees')
def blur(a, s):
    import cv2
    return cv2.GaussianBlur(np.ascontiguousarray(a, dtype=np.float32), (0, 0), s)
def normals():
    # MoGe paints a normal as a colour: red = how far it points right, green = up, blue = toward the camera
    c = np.asarray(Image.open(NRM).convert('RGB').resize((W, H), Image.BILINEAR), dtype=np.float32)/255*2-1
    n = blur(c, 1.5); return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)       # x right, y up, z toward the camera
def lit(n, az, el):
    # brightness of each surface for a sun at this compass angle (0 = straight behind the camera, 90 = from the right) and height above the horizon, in degrees
    a, e = np.radians(az), np.radians(el); L = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)])
    return np.clip(n@L, 0, 1)
SUN = np.array([1.00, 0.62, 0.34]); SKY = np.array([0.30, 0.38, 0.55])          # low golden sun; cool light from the rest of the sky
def clay(n, az, el):
    # the head as if made of plain matte clay: sunlight where the surface faces the sun, a little sky light from above everywhere
    s = lit(n, az, el)[..., None]; amb = (.5+.5*n[..., 1:2])*.16
    return np.clip(.62*(s*SUN*1.25+amb*SKY), 0, 1)**(1/2.2)
def sim():
    n = normals()
    for name, az, el in (('front', 0, 2), ('side', 62, 6)):
        Image.fromarray((clay(n, az, el)*255+.5).astype(np.uint8)).save(f'{R}/n16_sim_{name}.jpg', quality=93); print('wrote', f'{R}/n16_sim_{name}.jpg')
    f = lit(n, 0, 2); print('sun behind the camera: brightness just left of the nose %.2f, just right of it %.2f (equal = no nose shadow)' % (f[450:560, 760:830].mean(), f[450:560, 985:1055].mean()))
def skin_of(srgb, lum, face):
    var = np.sqrt(np.clip(blur(lum**2, 4)-blur(lum, 4)**2, 0, None))                                           # busy texture = hair, brows, lashes, beard
    return (srgb[..., 0]-srgb[..., 2] > .10) & (lum > .22) & (var < .035) & (face > .5)
def match(src=PIC, dst=R+'/n16_frontlit3d.jpg', cap=2.0, soft=9, knee=1.15):
    # The start picture relit by the simulation. First the 3D model is used to MEASURE the light in the picture: which sun position (plus a little sky light) best explains
    # how bright each bit of skin is. Then that light is swapped for a sun straight behind the camera: every pixel is multiplied by
    # (its brightness under the front sun) / (its brightness under the measured sun). Colour, skin detail, eyes and hair are untouched; only the light changes.
    import cv2
    n = normals(); n = blur(n, 2.5); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    big = (np.asarray(Image.open(src).convert('RGB'), dtype=np.float32)/255)**2.2; BH, BW = big.shape[:2]
    pic = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA); srgb = pic**(1/2.2); lum = srgb@np.array([.2126, .7152, .0722], dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X0, Y0 = .469*W, .40*H                                   # the middle of his face
    face = 1-np.clip((np.sqrt(((xx-X0)/(.155*W))**2+((yy-Y0)/(.40*H))**2)-.80)/.25, 0, 1)
    sk = skin_of(srgb, lum, face); ns = n[sk]; ls = np.log(np.clip(pic[sk]@np.array([.2126, .7152, .0722], dtype=np.float32), 1e-4, None))
    best = None
    for az in range(-20, 81, 4):
        for el in range(-10, 41, 5):
            a_, e_ = np.radians(az), np.radians(el); L = np.array([np.sin(a_)*np.cos(e_), np.sin(e_), np.cos(a_)*np.cos(e_)], dtype=np.float32); d = np.clip(ns@L, 0, 1)
            for amb in (.05, .1, .15, .2, .3, .4, .6):
                m = np.log(d+amb); k = np.median(ls-m); err = np.mean(np.abs(ls-m-k))
                if best is None or err < best[0]: best = (err, az, el, amb)
    err, az, el, amb = best; print('measured light in the picture: %d degrees to the right, %d degrees up, sky light %.2f (misfit %.3f)' % (az, el, amb, err))
    Sf = lit(n, 0, 2)[..., None]; Sm = lit(n, az, el)[..., None]
    # one gain for all three colours (a gain per colour turned the lifted side orange), capped, and smoothed so that small errors in the 3D shape do not print as blotches
    g = (Sf+amb)/(Sm+amb); g = np.clip(g, .62, cap); g = blur(g, soft)[..., None] if soft else g
    head = 1-np.clip((np.sqrt(((xx-X0)/(.30*W))**2+((yy-.45*H)/(.62*H))**2)-.85)/.3, 0, 1)                  # his head, hair, beard and collar; the far background keeps its light
    g = 1+(g-1)*head[..., None]
    out = big*cv2.resize(g, (BW, BH), interpolation=cv2.INTER_CUBIC).reshape(BH, BW, 1)
    # keep the overall exposure of the lit cheek where it was
    out *= np.median(pic[sk & (xx > X0+.035*W)])/max(np.median(cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA)[sk & (xx > X0+.035*W)]), 1e-3)
    # no hot patches: skin brighter than a little above the lit cheek is rolled off softly
    top = float(np.median((pic@np.array([.2126, .7152, .0722], dtype=np.float32))[sk & (xx > X0+.035*W)]))*knee
    lo = out@np.array([.2126, .7152, .0722], dtype=np.float32); roll = np.where(lo > top, top+(1-top)*.5*np.tanh((lo-top)/((1-top)*.5)), lo)/np.maximum(lo, 1e-4)
    out = out*(1+(roll-1)*cv2.resize(head, (BW, BH)))[..., None]
    out = np.where(out > .6, .6+.4*np.tanh((out-.6)/.4), out)
    Image.fromarray((np.clip(out, 0, 1)**(1/2.2)*255+.5).astype(np.uint8)).save(dst, quality=95)
    o = cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA)**(1/2.2)@np.array([.2126, .7152, .0722], dtype=np.float32)
    print('wrote', dst, '| skin brightness left of his nose %.2f, right of it %.2f (before: %.2f, %.2f)' % (o[sk & (xx < X0-.03*W) & (yy > .3*H) & (yy < .6*H)].mean(), o[sk & (xx > X0+.03*W) & (yy > .3*H) & (yy < .6*H)].mean(),
          lum[sk & (xx < X0-.03*W) & (yy > .3*H) & (yy < .6*H)].mean(), lum[sk & (xx > X0+.03*W) & (yy > .3*H) & (yy < .6*H)].mean()))
def match2(src=PIC, dst=R+'/n16_frontlit3d.jpg', strength=.9, sc=.14, ss=12, tsoft=6, amb=.15, show=None):
    # A cleaner way to do the same swap. Instead of trusting one fitted sun, the light that is in the picture now is read straight off the skin:
    # the broad brightness and colour of the skin (fine detail such as pores and wrinkles left out, sharp shadow edges followed). That broad light is then replaced
    # by the simulation's: the skin colour of his sunlit cheek, times how much each bit of the 3D face turns toward a sun straight behind the camera.
    import cv2
    n = normals(); nf = blur(n, tsoft); nf /= np.maximum(np.linalg.norm(nf, axis=-1, keepdims=True), 1e-6)
    big = (np.asarray(Image.open(src).convert('RGB'), dtype=np.float32)/255)**2.2; BH, BW = big.shape[:2]
    pic = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA); srgb = pic**(1/2.2); Y = np.array([.2126, .7152, .0722], dtype=np.float32); lum = srgb@Y
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X0, Y0 = .469*W, .40*H
    face = 1-np.clip((np.sqrt(((xx-X0)/(.155*W))**2+((yy-Y0)/(.40*H))**2)-.80)/.25, 0, 1); sk = skin_of(srgb, lum, face)
    S = np.clip(cv2.bilateralFilter(np.ascontiguousarray(srgb), -1, sc, ss), 1e-3, 1)**2.2                       # the light on the skin now
    T = lit(nf, 0, 2)+amb                                                                                         # the light the simulation says it should be
    ref = sk & (xx > X0+.035*W) & (yy > .3*H) & (yy < .6*H); C = np.median(S[ref], axis=0); Tref = float(np.median(T[ref]))
    lg = strength*np.log(np.clip(C*(T/Tref)[..., None]/S, .45, 3.2))
    # hair, brows, eyes, lips and beard are not skin: they take the change of the skin around them; far from any skin, the change the fitted sun predicts
    m = cv2.erode(sk.astype(np.float32), np.ones((3, 3), np.uint8)); near = blur(m, 16); fill = blur(lg*m[..., None], 16)/np.maximum(near, 1e-3)[..., None]
    L = light_of(src, None); Sm = lit(nf, L['side'], L['up']); model = np.log(np.clip((lit(nf, 0, 2)+L['sky'])/(Sm+L['sky']), .62, 2.0)); model = blur(model, 9)[..., None]
    conf = np.clip(near/.12, 0, 1)[..., None]; off = fill*conf+model*(1-conf); ms = np.clip(blur(m, 2.5), 0, 1)[..., None]
    lg = blur(lg*ms+off*(1-ms), 1.0)
    head = 1-np.clip((np.sqrt(((xx-X0)/(.30*W))**2+((yy-.45*H)/(.62*H))**2)-.85)/.3, 0, 1)
    g = np.exp(lg*head[..., None]); out = big*cv2.resize(g, (BW, BH), interpolation=cv2.INTER_CUBIC)
    out = np.where(out > .6, .6+.4*np.tanh((out-.6)/.4), out)
    Image.fromarray((np.clip(out, 0, 1)**(1/2.2)*255+.5).astype(np.uint8)).save(dst, quality=95)
    if show: Image.fromarray((np.clip(g/2.5, 0, 1)*255).astype(np.uint8)).save(show)
    print('wrote', dst, light_of(dst))
def final():
    # What goes on the board. (1) the simulation, side light next to front light. (2) the start picture: of all the tool pictures the one whose light the 3D meter
    # reads closest to straight ahead and which still looks like a photograph of the same man (n16_3d_gpt_ref.jpg), given half of the small remaining correction and the film's gold.
    import cv2
    from PIL import ImageDraw, ImageFont
    S = '/tmp/claude-0/s/493982551386/scratchpad'; n = normals(); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    pair = Image.new('RGB', (W, H))
    for i, (az, el, t) in enumerate(((62, 6, 'Sun from the side (the film now)'), (0, 2, 'Sun straight behind the camera'))):
        im = Image.fromarray((clay(n, az, el)*255+.5).astype(np.uint8)).crop((420, 0, 1380, H)); d = ImageDraw.Draw(im)
        d.text((24, H-60), t, fill=(255, 255, 255), font=f, stroke_width=3, stroke_fill=(0, 0, 0)); pair.paste(im, (i*960, 0))
    pair.save(R+'/n16_sim_pair.jpg', quality=92); print('wrote', R+'/n16_sim_pair.jpg')
    src = R+'/n16_3d_gpt_ref.jpg'; match(src=src, dst=S+'/fin_tmp.jpg', cap=1.5, soft=14, knee=1.3)
    a = (np.asarray(Image.open(src).convert('RGB').resize((2560, 1440), Image.LANCZOS), dtype=np.float32)/255)**2.2
    b = (np.asarray(Image.open(S+'/fin_tmp.jpg').convert('RGB').resize((2560, 1440), Image.LANCZOS), dtype=np.float32)/255)**2.2; x = .5*a+.5*b
    # the film's gold: the sunlit cheek of the approved take (clips/kling_l/shot16_k45_draftD2_full.mp4) against the same cheek here; skin, hair and hide go 60% of the way, the blue sky stays
    os.system(f'ffmpeg -v error -y -ss 1 -i {B}/clips/kling_l/shot16_k45_draftD2_full.mp4 -frames:v 1 -q:v 2 {S}/d2_f.jpg')
    film = (np.asarray(Image.open(S+'/d2_f.jpg').convert('RGB').resize((2560, 1440), Image.LANCZOS), dtype=np.float32)/255)**2.2
    box = (slice(600, 760), slice(1330, 1460)); want = np.median(film[box].reshape(-1, 3), 0); have = np.median(x[box].reshape(-1, 3), 0)
    gain = (want/have); gain = gain/gain[1]; gain = 1+(gain-1)*.6; sr = x**(1/2.2); warm = blur(np.clip((sr[..., 0]-sr[..., 2]+.10)/.30, 0, 1), 5)[..., None]
    x = x*(1+warm*(gain-1)); x = np.where(x > .6, .6+.4*np.tanh((x-.6)/.4), x)
    Image.fromarray((np.clip(x, 0, 1)**(1/2.2)*255+.5).astype(np.uint8)).save(R+'/n16_front3d.jpg', quality=95)
    print('wrote', R+'/n16_front3d.jpg', 'colour gains', np.round(gain, 2), light_of(R+'/n16_front3d.jpg'))
def light_of(path, n=None):
    # the 3D model as a light meter: the sun position that best explains the skin brightness in a picture. A truly front-lit picture measures near 0 degrees to the side.
    import cv2
    if n is None: n = normals(); n = blur(n, 2.5); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    pic = (np.asarray(Image.open(path).convert('RGB').resize((W, H), Image.LANCZOS), dtype=np.float32)/255)**2.2; srgb = pic**(1/2.2); lum = srgb@np.array([.2126, .7152, .0722], dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X0, Y0 = .469*W, .40*H
    face = 1-np.clip((np.sqrt(((xx-X0)/(.155*W))**2+((yy-Y0)/(.40*H))**2)-.80)/.25, 0, 1); sk = skin_of(srgb, lum, face)
    ns = n[sk]; ls = np.log(np.clip(pic[sk]@np.array([.2126, .7152, .0722], dtype=np.float32), 1e-4, None)); best = None
    for az in range(-40, 81, 4):
        for el in range(-10, 41, 5):
            a_, e_ = np.radians(az), np.radians(el); L = np.array([np.sin(a_)*np.cos(e_), np.sin(e_), np.cos(a_)*np.cos(e_)], dtype=np.float32); d = np.clip(ns@L, 0, 1)
            for amb in (.05, .1, .15, .2, .3, .4, .6, 1.0, 2.0):
                m = np.log(d+amb); k = np.median(ls-m); err = np.mean(np.abs(ls-m-k))
                if best is None or err < best[0]: best = (err, az, el, amb)
    l = lum[sk & (xx < X0-.03*W) & (yy > .3*H) & (yy < .6*H)].mean(); r = lum[sk & (xx > X0+.03*W) & (yy > .3*H) & (yy < .6*H)].mean()
    return dict(side=best[1], up=best[2], sky=best[3], left=round(float(l), 2), right=round(float(r), 2))
# The relit picture has the right light but rough patches (the 3D shape is an estimate). Picture tools then make a clean photograph of it:
# either by retouching the relit picture, or by relighting the earlier picture with the simulation given as a guide.
CLEAN = ("Retouch this portrait photograph. Its lighting is correct and must stay: the low golden sun of sunrise is exactly behind the camera, so his whole face is lit evenly from straight in front, "
         "both cheeks are equally bright and there is no shadow beside his nose on either side. Fix only the flaws: the brightness of his skin is blotchy and patchy (an over-bright orange patch on one cheek and beside the nose, "
         "a dull grey band down one side of the nose, an uneven forehead). Make the light on his skin smooth, continuous and natural, as in a real photograph lit by one soft sun behind the lens: both sides of his nose equally bright, "
         "a gentle highlight along the bridge of the nose, on the forehead and on both cheekbones, a little darker only at the far edges of his face and under his jaw. Each pupil is small and black with one small warm glint of the sun in its centre. "
         "Keep everything else identical: the same man, the same narrow face, his pale eyes looking straight into the camera lens, the same grave closed-mouth expression, the same greying hair and beard, the same hide coat, "
         "the same out-of-focus villagers with raised arms behind him, the same deep dusky blue sky, the same framing, 35mm film grain.")
GUIDE = ("Image 1 is a portrait photograph. Image 2 is a plain clay 3D model of the same head in exactly the same position, lit by a low sun exactly behind the camera: it shows the correct light and shade. "
         "Relight the man in image 1 so that the light and shade on his face match image 2: fully and evenly lit from straight in front, both sides of his nose equally bright, no shadow beside his nose on either side, "
         "both cheeks equally bright, a little darker only at the far edges of his face and under his jaw. Each pupil is small and black with one small warm glint of the sun in its centre. "
         "The result is the photograph of image 1, not the clay model: keep the same man, the same narrow face, his pale eyes looking straight into the camera lens, the same grave closed-mouth expression, the same warm golden skin, "
         "the same greying hair and beard, the same hide coat, the same out-of-focus villagers with raised arms behind him, the same deep dusky blue sky, the same framing, 35mm film grain.")
REF = ("Image 1 and image 2 show the same man in the same pose. Image 2 has exactly the right LIGHT: the low golden sun is straight behind the camera, his face is lit evenly from the front, both sides of his nose are equally bright "
       "and no shadow falls beside his nose. Image 1 has exactly the right MAN: his narrow face, his ash-grey hair, his grey beard, his pale grey-blue eyes. "
       "Give image 1 the light of image 2. Keep the man of image 1 unchanged: the same narrow face, the same grey hair and grey beard (not blond, not brown), the same eyes looking straight into the lens with a small black pupil and one small warm glint of the sun in it, "
       "the same grave closed-mouth expression, the same hide coat, the same out-of-focus villagers with raised arms, the same deep dusky blue sky, the same framing, 35mm film grain.")
REF2 = ("Edit image 1. Keep its lighting exactly as it is: lit evenly from straight in front by the low golden sun behind the camera, no shadow beside his nose. Change only the man so that he is exactly the man of image 2: "
        "the same narrow face, the same ash-grey hair and grey beard (not blond, not brown), the same pale grey-blue eyes looking straight into the lens, each with a small black pupil and one small warm glint of the sun, the same grave closed-mouth expression. "
        "Keep the hide coat, the out-of-focus villagers with raised arms, the deep dusky blue sky, the framing and the 35mm film grain.")
def clean(only=()):
    import concurrent.futures as cf
    K = os.environ['FAL_KEY']; S = '/tmp/claude-0/s/493982551386/scratchpad'
    def data(p):
        q = S+'/up_'+os.path.basename(p); Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).save(q, quality=93); return 'data:image/jpeg;base64,'+base64.b64encode(open(q, 'rb').read()).decode()
    def call(ep, x):
        r = urllib.request.Request('https://fal.run/'+ep, data=json.dumps(x).encode(), headers={'Authorization': 'Key '+K, 'Content-Type': 'application/json'}); return json.load(urllib.request.urlopen(r, timeout=600))
    rel, src, simf = data(R+'/n16_frontlit3d.jpg'), data(PIC), data(R+'/n16_sim_front.jpg')
    J = {'clean_nbpro': ('fal-ai/nano-banana-pro/edit', dict(prompt=CLEAN, image_urls=[rel], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
         'clean_nb3':   ('google/nano-banana-3/edit', dict(prompt=CLEAN, image_urls=[rel], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
         'clean_seed':  ('bytedance/seedream/v5.5/edit', dict(prompt=CLEAN, image_urls=[rel], image_size=dict(width=2560, height=1440))),
         'clean_qwen3': ('alibaba/qwen-image-3/edit', dict(prompt=CLEAN, image_urls=[rel], enable_prompt_expansion=False, output_format='jpeg')),
         'guide_nbpro': ('fal-ai/nano-banana-pro/edit', dict(prompt=GUIDE, image_urls=[src, simf], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
         'guide_qwen3': ('alibaba/qwen-image-3/edit', dict(prompt=GUIDE, image_urls=[src, simf], enable_prompt_expansion=False, output_format='jpeg'))}
    lr = 'fal-ai/qwen-image-edit-plus-lora-gallery/lighting-restoration'; sz = dict(width=2048, height=1152)
    J.update({                                                          # tools not tried before (found in the catalogue under 'lighting')
         'restore':     (lr, dict(image_urls=[src], output_format='jpeg')),
         'restore3d':   (lr, dict(image_urls=[rel], output_format='jpeg')),
         'apps_front':  ('fal-ai/image-apps-v2/relighting', dict(image_url=src, lighting_style='front_light', aspect_ratio=dict(ratio='16:9'))),
         'gpt_guide':   ('openai/gpt-image-2.6/sunburst/edit', dict(prompt=GUIDE, image_urls=[src, simf], image_size=sz, quality='high', output_format='jpeg')),
         'gpt_clean':   ('openai/gpt-image-2.6/sunburst/edit', dict(prompt=CLEAN, image_urls=[rel], image_size=sz, quality='high', output_format='jpeg')),
         'muse_guide':  ('meta/muse-image-2/edit', dict(prompt=GUIDE, image_urls=[src, simf], aspect_ratio='16:9', output_format='jpeg')),
         'muse_clean':  ('meta/muse-image-2/edit', dict(prompt=CLEAN, image_urls=[rel], aspect_ratio='16:9', output_format='jpeg')),
         'flux_guide':  ('blackforestlabs/flux-3.1/edit-image', dict(prompt=GUIDE, image_urls=[src, simf], aspect_ratio='16:9', resolution='2k', output_format='jpeg')),
         'flux_clean':  ('blackforestlabs/flux-3.1/edit-image', dict(prompt=CLEAN, image_urls=[rel], aspect_ratio='16:9', resolution='2k', output_format='jpeg'))})
    if set(only) & {'muse2', 'muse_ref', 'gpt_ref', 'nbpro_ref'}:           # second round: the two best of the first round, one with the right light, one with the right man
        gg, mg = data(R+'/n16_3d_gpt_guide.jpg'), data(R+'/n16_3d_muse_guide.jpg')
        J.update({'muse2':    ('meta/muse-image-2/edit', dict(prompt=GUIDE, image_urls=[mg, simf], aspect_ratio='16:9', output_format='jpeg')),
                  'muse_ref': ('meta/muse-image-2/edit', dict(prompt=REF, image_urls=[mg, gg], aspect_ratio='16:9', output_format='jpeg')),
                  'nbpro_ref': ('fal-ai/nano-banana-pro/edit', dict(prompt=REF, image_urls=[mg, gg], resolution='2K', aspect_ratio='16:9', output_format='jpeg')),
                  'gpt_ref':  ('openai/gpt-image-2.6/sunburst/edit', dict(prompt=REF2, image_urls=[gg, mg], image_size=sz, quality='high', output_format='jpeg'))})
    def one(k):
        try:
            r = call(*J[k]); u = r['images'][0]['url']; t = S+'/dl_'+k; urllib.request.urlretrieve(u, t); Image.open(t).convert('RGB').save(f'{R}/n16_3d_{k}.jpg', quality=95); return k, Image.open(t).size
        except Exception as e: return k, 'FAILED '+repr(e)[:200]+' '+(e.read().decode()[:400] if hasattr(e, 'read') else '')
    ks = [k for k in J if (k in only if only else k.startswith(('clean_', 'guide_')))]
    with cf.ThreadPoolExecutor(6) as ex:
        for k, v in ex.map(one, ks): print(k, v)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['shape']: shape()
    elif a == ['sim']: sim()
    elif a == ['match']: match()
    elif a == ['match2']: match2()
    elif a == ['final']: final()
    elif a[:1] == ['clean']: clean(a[1:])
    elif a[:1] == ['meter']:
        n = normals(); n = blur(n, 2.5); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        for q in a[1:]: print('%-26s' % q, light_of(R+'/'+q, n))
    else: print(__doc__ or 'usage: shape | sim | match')
