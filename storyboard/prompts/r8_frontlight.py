# Shot 16, his father, lit from the front (the user: "the light should be hitting his face straight on (unlike now
# where it comes from the right of frame, making the shadow of his nose)").
# The picture model keeps the light of whatever photograph it is given, so asking it to move the sun did nothing.
# This makes a rough guide instead: the shadowed half of his head is lifted until it is as bright and as warm as the
# lit half (compared with its own mirror image), keeping that half's own features. The guide is rough (grainy where
# it was dark); the picture model is then asked only to clean it, in prompts/r8_stills.py (jobs n16s, n16t).
#   python3 prompts/r8_frontlight.py
import numpy as np
from PIL import Image, ImageFilter
R = '/home/user/misc/storyboard/stills/r8'
import sys
SRC, DST = (R+'/'+sys.argv[1], R+'/'+sys.argv[2]) if len(sys.argv) > 2 else (R+'/n16h.jpg', R+'/n16s_guide.jpg')   # a second pass: python3 prompts/r8_frontlight.py n16t.jpg n16u_guide.jpg
X0 = 1200                      # the middle of his face (between the eyes, down the nose), in a 2560-wide picture
def blur(a, s): return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), np.float32)
img = np.asarray(Image.open(SRC).convert('RGB'), np.float32); H, W, _ = img.shape
xs = np.clip(2*X0-np.arange(W), 0, W-1); mirror = img[:, xs]                    # the picture flipped about the middle of his face
S = 22
gain = (blur(mirror, S)+4)/(blur(img, S)+4)                                     # how much brighter the mirror side is, colour by colour, broad strokes only
gain = np.clip(gain, 1, 7)                                                      # only ever lifts; the lit half is left alone
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
m = 1-np.clip((np.sqrt(((xx-X0)/520)**2+((yy-600)/700)**2)-.85)/.3, 0, 1)        # his head and beard, fading out at the edges
m = blur(np.repeat((m*255)[..., None], 3, 2), 12)/255
out = img*(1+m*(gain-1))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(DST, quality=95)
print('wrote', DST)
