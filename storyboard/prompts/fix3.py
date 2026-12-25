# Third round of still fixes in stills/k. Stones at REALISTIC height everywhere (outer uprights about two and a half times a standing adult).
# 14 Black shapes: unlit stone silhouettes that only show because they block the stars; nobody oversized
# 13 Torches: the same ditch row, with stars and black stone silhouettes above them
# 15 Cold stone: dry stone   17 Father points / 18 Sunrise / 22 Final: stones lowered to realistic height
import base64,urllib.request,shutil,os,sys,concurrent.futures as cf,stills_h as H
K='/home/user/misc/storyboard/stills/k'; SZ={'width':2560,'height':1440}
REAL="REAL SCALE (essential): the standing stones are only about two and a half times the height of a standing adult, with a stone beam across their tops; they are big but not gigantic, the way Stonehenge really is. Every person is an ordinary human height. "
def uri(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def bak(n,tag):
    b=f'{K}/shot{n:02d}_{tag}.jpg'
    if not os.path.exists(b): shutil.copy(f'{K}/shot{n:02d}.jpg',b)
    return b
def gen(p,out,imgs=None):
    ep='bytedance/seedream/v5.5/edit' if imgs else 'bytedance/seedream/v5.5/text-to-image'; d={'prompt':p,'image_size':SZ,'num_images':1,'output_format':'jpeg'}
    if imgs: d['image_urls']=imgs
    urllib.request.urlretrieve(H.post(ep,d)['images'][0]['url'],out)
def s14():
    bak(14,'smoke'); p=H.NIGHT+H.RAW+REAL+("SHOT: the boy's own eyes, hand-held at a small child's height at the back of a halted crowd. EVERY person has their BACK to us and faces away, toward the stones: the lower third of the frame is only the dark backs of heads and hide-coated shoulders, heads tipped back, a few weak hand-held stick-bundle torches among them, all the people the same ordinary size, nobody taller than the rest, no faces. No bonfire, no fire on the ground. The upper two thirds: a huge clear night sky crowded with stars, and against it, beyond the crowd, the pure BLACK silhouettes of a ring of standing stones with beams across their tops. The stones are completely UNLIT: no torchlight reaches them, no detail, no texture, no grey, just flat black shapes that we can only see because they blot out the stars behind them. No smoke cloud, no glow on the stones.")
    open(f'{K}/shot14.txt','w').write(p); gen(p,f'{K}/shot14.jpg')
def s13():
    b=bak(13,'ditch_only'); p=(REAL+"Keep this photograph: the same row of people kneeling at the edge of the black water, EVERY one of them holding a burning stick-bundle torch just above the water, the same faces, the same reflections, the same darkness. Change ONLY this: the camera is tilted up a little so the people and water fill the lower half of the frame, and the upper half is clear night sky crowded with stars. Standing just behind the row of people, against the stars, are the pure BLACK silhouettes of several standing stones with beams across their tops: completely unlit, no detail, no texture, flat black shapes visible only because they blot out the stars.")
    open(f'{K}/shot13.txt','a').write('\nEDIT: '+p); gen(p,f'{K}/shot13.jpg',[uri(b)])
def s15():
    b=bak(15,'dewy'); gen("Keep this photograph exactly: the same small child's hand pressed flat on the same rough grey stone, same framing, same dim cold blue light. Change ONLY the surface of the stone: it is completely DRY and matt, with no dew, no water drops, no wet sheen, no sparkle, no streaks; just dry rough pitted stone with faint tool marks.",f'{K}/shot15.jpg',[uri(b)])
def s17():
    b=bak(17,'tall'); gen(REAL+"Keep this photograph: the same kneeling man pointing and the small boy beside him as black shapes seen from behind, the same dark blue pre-dawn sky with stars, the thin dull red line on the horizon and the mist; still almost entirely black. Change ONLY the stones: the two black stone uprights that frame them left and right are now lower, about two and a half times the height of a standing man, and their tops are visible inside the frame with a black stone beam lying across them, so the two figures are framed inside one dark stone doorway with dark sky and a few stars visible above the beam.",f'{K}/shot17.jpg',[uri(b)])
def s18():
    b=bak(18,'tall'); gen(REAL+"Keep this photograph: the same people seen from behind in the foreground, the same low orange sun just risen beside the same lone dark stone on the horizon, the same deep blue sky, mist and smoke. Change ONLY the two pale stone pillars: they are now lower, about two and a half times the height of the people standing near them, and their tops are visible inside the frame with a pale stone beam lying across them, forming one complete stone doorway through which we see the sun and the lone stone. Clear sky above the beam.",f'{K}/shot18.jpg',[uri(b)])
def s22():
    b=bak(22,'giant'); gen(REAL+"Keep this photograph: the same centred, symmetrical view, the same sun in the middle of the central arch, the same light, colour, sky, birds, smoke, and the crowd with their backs to us. Change ONLY the scale: the people are larger in the frame and the stones are smaller relative to them, so the central arch is LOW: its stone beam is only a little more than TWICE the height of the people standing directly under it (a tall man could almost touch halfway up a pillar), and the arches to the left and right are the same modest size. The crowd fills the lower half of the frame. The whole central arch is still visible at full height with sky above it. Nobody in the crowd is taller than the others.",f'{K}/shot22.jpg',[uri(b)])
F={13:s13,14:s14,15:s15,17:s17,18:s18,22:s22}
ids=[int(a) for a in sys.argv[1:]] or list(F)
with cf.ThreadPoolExecutor(6) as ex:
    for n,_ in zip(ids,ex.map(lambda n:F[n](),ids)): print('ok',n,flush=True)
