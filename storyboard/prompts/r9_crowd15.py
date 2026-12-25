#!/usr/bin/env python3
"""Shot 15, hands raised (round 9). The user: "C is ok but use the wide angle view that's in the film and the people that are in the distance
and closest to the stones are too tiny, the perspective is off."

This draws a crowd of flat black figures, in true perspective and at the wanted size, on the film's own frame with nobody in it
(stills/r9/p15a.jpg, made by r9_stills.py p15a). r9_stills.py t15h then turns the figures into real people, so the stones stay exactly as in the film.

The sizes: the great arch is about two and a half times as tall as a person (a person at its foot reaches two fifths of the way up it).
In the film's frame the horizon (the sun) is at 66 percent of the height, the arch's top at 3.5 percent and its foot at 85 percent, so the camera
is at chest height of such a person, and someone whose feet are at line yb is 1.72 x (yb - 0.66) of the frame tall, wherever they stand.

  python3 -B prompts/r9_crowd15.py [name]      -> stills/r9/crowd15_<name>.jpg
"""
import random, sys
from PIL import Image, ImageDraw
R = '/home/user/misc/storyboard/stills/r9'
name = sys.argv[1] if len(sys.argv) > 1 else 'a'
HORIZON, K = 0.66, 1.72
# (x of the person as a share of the width, line of the feet as a share of the height). A clear lane up the middle keeps the sun in view.
ROWS = {
 'a': [  # two people just beyond the arch, in its gap either side of the sun
        (0.456, 0.790), (0.547, 0.795),
        # right at the foot of the arch, in front of and beside its two uprights
        (0.200, 0.850), (0.310, 0.862), (0.418, 0.848), (0.582, 0.852), (0.692, 0.860), (0.800, 0.846),
        # a loose row nearer to us, standing in the spaces between them
        (0.118, 0.950), (0.256, 0.935), (0.366, 0.962), (0.634, 0.944), (0.746, 0.958), (0.884, 0.940),
        # the nearest, large at the edges of the frame
        (0.020, 1.160), (0.975, 1.190)],
}
ROWS['b'] = [p for p in ROWS['a'] if p[1] > 0.80]   # the same without the two people in the gap
# a fuller crowd: more people beside and just beyond the arch (outside its uprights) and between the rows, so that it reads as a village and not as a line of people
ROWS['c'] = ROWS['a']+[(0.150, 0.800), (0.238, 0.806), (0.768, 0.802), (0.858, 0.806), (0.062, 0.898), (0.160, 0.905), (0.846, 0.900), (0.946, 0.896)]
# 'd' (the user: "everyone looks like an exact twin of each other. We need massive variety"): every figure drawn differently, so that the model has different people to make.
#   (x, line of the feet, kind, arms, height against an average adult, width against average)
#   kind: tunic | cloak (long, widening to the calf) | fur (broad fur shoulders) | hood | child | carry (an adult with a small child on the shoulders)
#   arms: up (both straight up) | wide (a broad V) | bent (elbows bent, hands by the head) | one (one arm up, the other down) | out (both stretched forward and up toward the sun, lower)
ROWS['d'] = [
 (0.452, 0.792, 'cloak', 'bent', 1.00, 1.00), (0.549, 0.797, 'tunic', 'up',   0.93, 0.90),
 (0.146, 0.801, 'hood',  'one',  0.96, 1.05), (0.240, 0.808, 'tunic', 'wide', 1.05, 0.95), (0.770, 0.800, 'fur',  'up',   1.04, 1.20), (0.862, 0.808, 'cloak', 'bent', 0.90, 1.00),
 (0.196, 0.852, 'fur',   'wide', 1.07, 1.25), (0.306, 0.866, 'carry', 'one',  1.00, 1.00), (0.421, 0.846, 'tunic', 'up',   0.90, 0.85),
 (0.585, 0.855, 'cloak', 'wide', 1.02, 1.10), (0.690, 0.862, 'tunic', 'bent', 0.94, 0.90), (0.803, 0.845, 'hood',  'up',   1.06, 1.00),
 (0.060, 0.900, 'tunic', 'out',  0.97, 0.95), (0.158, 0.908, 'child', 'up',   0.66, 0.90), (0.848, 0.902, 'child', 'wide', 0.72, 0.90), (0.948, 0.895, 'cloak', 'one',  1.00, 1.10),
 (0.112, 0.955, 'cloak', 'up',   0.95, 1.05), (0.252, 0.932, 'tunic', 'bent', 1.08, 1.00), (0.372, 0.966, 'hood',  'wide', 0.91, 1.00),
 (0.630, 0.946, 'fur',   'up',   1.08, 1.30), (0.742, 0.962, 'tunic', 'one',  0.88, 0.85), (0.890, 0.938, 'carry', 'bent', 1.02, 1.00),
 (0.455, 1.030, 'child', 'out',  0.62, 0.90),
 (0.018, 1.165, 'fur',   'up',   1.03, 1.20), (0.978, 1.195, 'tunic', 'wide', 0.98, 0.95),
]
# 'e' (the user: "it must not seem like the family in the centre are the main characters of our film ... no family, just individuals throughout"):
# the same crowd with no child on anyone's shoulders and no children; every figure a separate adult, and everyone raises both arms.
ROWS['e'] = [
 (0.452, 0.792, 'cloak', 'bent', 1.00, 1.00), (0.549, 0.797, 'tunic', 'up',   0.93, 0.90),
 (0.146, 0.801, 'hood',  'up',   0.96, 1.05), (0.240, 0.808, 'tunic', 'wide', 1.05, 0.95), (0.770, 0.800, 'fur',  'up',   1.04, 1.20), (0.862, 0.808, 'cloak', 'bent', 0.90, 1.00),
 (0.196, 0.852, 'fur',   'wide', 1.07, 1.25), (0.306, 0.866, 'cloak', 'up',   0.94, 1.05), (0.421, 0.846, 'tunic', 'up',   0.90, 0.85),
 (0.585, 0.855, 'cloak', 'wide', 1.02, 1.10), (0.690, 0.862, 'tunic', 'bent', 0.94, 0.90), (0.803, 0.845, 'hood',  'up',   1.06, 1.00),
 (0.060, 0.900, 'tunic', 'out',  0.97, 0.95), (0.158, 0.908, 'tunic', 'up',   0.87, 0.85), (0.848, 0.902, 'tunic', 'wide', 0.89, 0.85), (0.948, 0.895, 'cloak', 'up',   1.00, 1.10),
 (0.112, 0.955, 'cloak', 'up',   0.95, 1.05), (0.252, 0.932, 'tunic', 'bent', 1.08, 1.00), (0.372, 0.966, 'hood',  'wide', 0.91, 1.00),
 (0.630, 0.946, 'fur',   'up',   1.08, 1.30), (0.742, 0.962, 'tunic', 'wide', 0.88, 0.85), (0.890, 0.938, 'tunic', 'bent', 1.02, 1.00),
 (0.018, 1.165, 'fur',   'up',   1.03, 1.20), (0.978, 1.195, 'tunic', 'wide', 0.98, 0.95),
]
im = Image.open(f'{R}/p15a.jpg').convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im); rnd = random.Random(7); col = (10, 8, 8)
def arm(X, ys, w, h, sgn, style, thick):
    sx = X+sgn*w*0.42
    if style == 'up':     pts = [(sx, ys), (X+sgn*w*rnd.uniform(0.50, 0.66), ys-h*rnd.uniform(0.40, 0.46))]
    elif style == 'wide': pts = [(sx, ys), (X+sgn*w*rnd.uniform(1.25, 1.55), ys-h*rnd.uniform(0.30, 0.37))]
    elif style == 'bent': pts = [(sx, ys), (X+sgn*w*rnd.uniform(0.95, 1.10), ys-h*0.07), (X+sgn*w*rnd.uniform(0.80, 0.95), ys-h*rnd.uniform(0.24, 0.30))]
    elif style == 'out':  pts = [(sx, ys), (X+sgn*w*rnd.uniform(0.70, 0.95), ys-h*rnd.uniform(0.22, 0.27))]
    else:                 pts = [(sx, ys), (X+sgn*w*0.58, ys+h*0.36)]                       # down at the side
    d.line(pts, fill=col, width=thick, joint='curve')
    hx, hy = pts[-1]; r = thick*0.62; d.ellipse([hx-r, hy-r, hx+r, hy+r], fill=col)          # the hand
def person(x, yb, kind='tunic', arms='up', hs=1.0, ws=1.0):
    h = K*(yb-HORIZON)*H*hs; X = x*W; yf = yb*H; yt = yf-h; w = h*0.26*ws; head = h*(0.19 if kind == 'child' else 0.15); ys = yt+head+h*0.05; thick = max(2, int(h*0.055))
    d.rectangle([X-w*0.40, yf-h*0.47, X-w*0.06, yf], fill=col); d.rectangle([X+w*0.06, yf-h*0.47, X+w*0.40, yf], fill=col)                    # legs
    if kind == 'cloak':  d.polygon([(X-w*0.50, ys), (X+w*0.50, ys), (X+w*0.78, yf-h*0.20), (X-w*0.78, yf-h*0.20)], fill=col)                    # a long cloak, widening to the calf
    else:                d.rounded_rectangle([X-w/2, ys, X+w/2, yf-h*(0.36 if kind == 'hood' else 0.42)], radius=w*0.2, fill=col)               # a tunic
    if kind == 'fur':    d.ellipse([X-w*0.78, ys-h*0.03, X+w*0.78, ys+h*0.16], fill=col)                                                        # broad fur shoulders
    d.ellipse([X-head*0.47, yt, X+head*0.47, yt+head], fill=col)                                                                                # head
    if kind == 'hood':   d.polygon([(X-head*0.62, yt+head*1.15), (X, yt-head*0.22), (X+head*0.62, yt+head*1.15)], fill=col)                     # a pointed hood
    if kind == 'carry':                                                                                                                          # a small child sitting on the shoulders, arms up
        ch = h*0.30; cy = yt-ch*0.55; d.rounded_rectangle([X-w*0.30, cy, X+w*0.30, yt+head*0.6], radius=w*0.15, fill=col)
        d.ellipse([X-ch*0.20, cy-ch*0.40, X+ch*0.20, cy], fill=col)
        for sgn in (-1, 1): d.line([(X+sgn*w*0.28, cy+ch*0.10), (X+sgn*w*0.62, cy-ch*0.75)], fill=col, width=max(2, int(thick*0.6)))
        for sgn in (-1, 1): arm(X, ys, w, h, sgn, 'bent' if sgn < 0 else arms, thick)                                                            # one hand steadies the child
        return
    styles = (arms, arms) if arms != 'one' else rnd.choice([('up', 'down'), ('down', 'up')])
    for sgn, st in zip((-1, 1), styles): arm(X, ys, w, h, sgn, st, thick)
if name in ('d', 'e'):
    for q in sorted(ROWS[name], key=lambda q: q[1]): person(*q)
    im.save(f'{R}/crowd15_{name}.jpg', quality=95); print('crowd15_'+name, len(ROWS[name]), 'people'); sys.exit()
for x, yb in sorted(ROWS[name], key=lambda p: p[1]):       # far to near, so that nearer people cover farther ones
    h = K*(yb-HORIZON)*H*rnd.uniform(0.95, 1.04); X = x*W; yf = yb*H; yt = yf-h; w = h*0.26
    d.rectangle([X-w*0.42, yf-h*0.47, X-w*0.06, yf], fill=col); d.rectangle([X+w*0.06, yf-h*0.47, X+w*0.42, yf], fill=col)      # legs
    d.rounded_rectangle([X-w/2, yt+h*0.16, X+w/2, yf-h*0.42], radius=w*0.2, fill=col)                                           # body
    d.ellipse([X-h*0.07, yt, X+h*0.07, yt+h*0.15], fill=col)                                                                    # head
    for sgn in (-1, 1):                                                                                                           # both arms raised
        d.line([(X+sgn*w*0.42, yt+h*0.2), (X+sgn*w*rnd.uniform(0.62, 0.85), yt-h*rnd.uniform(0.22, 0.29))], fill=col, width=max(2, int(h*0.055)))
im.save(f'{R}/crowd15_{name}.jpg', quality=95); print('crowd15_'+name, len(ROWS[name]), 'people')
