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
im = Image.open(f'{R}/p15a.jpg').convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im); rnd = random.Random(7); col = (10, 8, 8)
for x, yb in sorted(ROWS[name], key=lambda p: p[1]):       # far to near, so that nearer people cover farther ones
    h = K*(yb-HORIZON)*H*rnd.uniform(0.95, 1.04); X = x*W; yf = yb*H; yt = yf-h; w = h*0.26
    d.rectangle([X-w*0.42, yf-h*0.47, X-w*0.06, yf], fill=col); d.rectangle([X+w*0.06, yf-h*0.47, X+w*0.42, yf], fill=col)      # legs
    d.rounded_rectangle([X-w/2, yt+h*0.16, X+w/2, yf-h*0.42], radius=w*0.2, fill=col)                                           # body
    d.ellipse([X-h*0.07, yt, X+h*0.07, yt+h*0.15], fill=col)                                                                    # head
    for sgn in (-1, 1):                                                                                                           # both arms raised
        d.line([(X+sgn*w*0.42, yt+h*0.2), (X+sgn*w*rnd.uniform(0.62, 0.85), yt-h*rnd.uniform(0.22, 0.29))], fill=col, width=max(2, int(h*0.055)))
im.save(f'{R}/crowd15_{name}.jpg', quality=95); print('crowd15_'+name, len(ROWS[name]), 'people')
