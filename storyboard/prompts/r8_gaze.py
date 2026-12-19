# The last shot's picture B (stills/r8/l2.jpg): turn the father's eyes to the lens (the user: "in B he is still not looking directly into the camera, he's looking slightly to the left of frame").
# Measured on B: the iris of his sunlit eye sat left of the middle of the eye opening (18 px of white to its left, 48 px to its right); the eye in shadow was already centred.
# Picture edits by the image model did not move his eyes (l4a, l4b, l5a, l5b), so this slides the eyeball sideways inside a hand-drawn outline of the eye opening.
# Nothing outside the outline changes.
#   python3 prompts/r8_gaze.py stills/r8/l2.jpg stills/r8/l6.jpg 13        (13 px centres the iris)
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; D1 = float(sys.argv[3])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = im.copy(); H, W = im.shape[:2]
def eye(poly, full, D):
    # poly: outline of the eye opening. full: (x of the iris's left edge, x of its right edge): between them the slide is complete; it fades to nothing at the corners.
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; x0, x1, y0, y1 = min(xs)-4, max(xs)+4, min(ys)-4, max(ys)+4
    S = 4; m = Image.new('L', ((x1-x0)*S, (y1-y0)*S), 0); ImageDraw.Draw(m).polygon([((x-x0)*S, (y-y0)*S) for x, y in poly], fill=255)
    m = m.resize((x1-x0, y1-y0), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.0)); soft = np.asarray(m).astype(np.float32)/255
    reg = im[y0:y1, x0:x1]; w = x1-x0; X = np.arange(w, dtype=np.float32)+x0
    a, b = min(xs), max(xs); fl, fr = full
    # the slide as a function of where a point ENDS UP: 0 at the corners, D across the iris (which ends up between fl+D and fr+D)
    wgt = np.clip(np.minimum((X-a)/max(1, fl+D-a), (b-X)/max(1, b-(fr+D))), 0, 1); wgt = wgt*wgt*(3-2*wgt)
    sx = X - D*wgt - x0; i0 = np.clip(np.floor(sx).astype(int), 0, w-1); i1 = np.clip(i0+1, 0, w-1); f = (sx-np.floor(sx))[None, :, None]
    warped = reg[:, i0]*(1-f) + reg[:, i1]*f
    out[y0:y1, x0:x1] = reg*(1-soft[..., None]) + warped*soft[..., None]
LIT = [(857,440),(862,432),(870,423),(880,416),(892,411),(905,409),(920,409),(935,412),(950,417),(965,424),(978,431),(986,437),
       (978,441),(965,446),(950,450),(935,453),(920,455),(905,456),(892,453),(880,450),(870,446),(862,443)]     # kept just inside the lower lid, so the wet highlights on its rim stay put
eye(LIT, (874, 932), D1)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst, quality=95, subsampling=0)
