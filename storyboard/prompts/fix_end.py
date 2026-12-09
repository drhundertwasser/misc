# Ending fixes on stills/k: 22 (final shot) centred with full-height arches and the sun centred; 21 (family) with the first low sun actually hitting them.
import base64,urllib.request,shutil,os,sys,concurrent.futures as cf,stills_h as H
K='/home/user/misc/storyboard/stills/k'
def uri(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
J={
22:("Use this photograph as the reference for style, colour, light, stones, people and mood, and keep all of that the same. Change ONLY the framing: the view is now CENTRED and symmetrical. We stand a little further back at a small child's height inside the stone circle, looking slightly up, straight at one great arch of two colossal pale stone pillars carrying a stone beam, placed dead centre in the frame and visible at its FULL HEIGHT from the grass at its feet to the top of the beam, with clear sky above it. More arches of the circle stand at full height to the left and right, balanced on both sides, upright and vertical, not leaning, not cut off by the top of the frame. The rising SUN sits exactly in the centre of the frame, low, inside the central arch, blazing through smoke. Across the bottom, close, the dark backs of the crowd facing the sun, arms lifting, rimmed in orange, steam and smoke rising; a small child's hand reaches up at bottom centre. Deep blue sky, birds. No flames, no fire on the ground.",'shot22_offcentre.jpg'),
21:("Keep this photograph exactly: the same boy in profile, the same mother holding the same toddler, the same hand on his shoulder, the same framing, smoke and dark blue sky. Change ONLY the light: the barely risen sun, out of frame to the left and very low, is now clearly HITTING them. Strong warm orange-gold sunlight rakes in horizontally from the left onto the boy's whole face, his hair and shoulder, onto the mother's and the little girl's faces and clothes, onto the seated people behind and the tops of the grass, with long shadows stretching to the right and the smoke glowing gold where the light passes through it. Their far sides stay in cold blue shadow. The sky stays dark blue; no sun disc in frame.",'shot21_dim.jpg'),
}
def run(n):
    p,bak=J[n]; src=f'{K}/shot{n:02d}.jpg'
    if not os.path.exists(f'{K}/{bak}'): shutil.copy(src,f'{K}/{bak}')
    r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[uri(f'{K}/{bak}')],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
    urllib.request.urlretrieve(r['images'][0]['url'],src); open(f'{K}/shot{n:02d}.txt','a').write('\nEDIT: '+p); return n
ids=[int(a) for a in sys.argv[1:]] or [22,21]
with cf.ThreadPoolExecutor(2) as ex: print(list(ex.map(run,ids)))
