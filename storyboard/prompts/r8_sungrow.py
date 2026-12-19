#!/usr/bin/env python3
"""The last shot: what the father's picture looks like BEFORE the sun is fully on him (the user: "he MUST HAVE sunshine subtly growing on his face").

  python3 prompts/r8_sungrow.py stills/r8/l6.jpg stills/r8/l6_start.jpg [0.5]

Only what the low sun lights (warm, bright skin, hair and cloth) is held back and cooled; shadows, sky and everything else are untouched.
It is the same recipe as the film's shot 12 ("Light in his eyes"), where the sunlit skin is held back at first and released over the shot.
The number is how much of the sunlight is there at the start (0.5 = half).
"""
import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32)
sm = np.asarray(im.resize((640, 360), Image.LANCZOS)).astype(np.float32); r, b = sm[..., 0], sm[..., 2]
m = np.clip((r-b-22)/40, 0, 1)*np.clip((r-80)/60, 0, 1)      # where the sun falls: warm and bright
m = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BICUBIC)
m = np.asarray(m).astype(np.float32)[..., None]/255
dim = a*np.array((k, k+0.05, k+0.16), np.float32)             # less of it, and cooler
Image.fromarray(np.clip(a*(1-m)+dim*m, 0, 255).astype(np.uint8)).save(dst, quality=95, subsampling=0)
