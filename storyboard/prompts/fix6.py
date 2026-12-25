# Round 6 stills: side arches on the sunrise shot; an arms-down close frame to start the final crowd shot from.
import base64,urllib.request,sys,stills_h as H
from concurrent.futures import ThreadPoolExecutor
K='/home/user/misc/storyboard/stills/k'
def d(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
J={
'shot18':("Keep this image exactly: the same central stone doorway with the rising sun and the distant lone stone seen through it, the same crowd with their backs to us, the same light, mist and sky. Change ONLY this: on the left side and on the right side of the frame there are now more of the same great stone arches (two upright stones with a lintel across the top), standing beside the central one as part of the same circle, the same height as the central arch, catching the first orange light on their inner edges. The frame is filled edge to edge by the ring of arches; the central one is no longer alone.",'shot18_r6'),
'shot22_close':("Keep this image exactly: the same stones, the same sun in the central doorway, the same sky, smoke and light, the same crowd seen from behind in the same places. Change ONLY the people's arms: every person now stands still with both arms hanging down at their sides, hands low, nobody raises an arm or a hand. Heads are tipped up toward the light.",'shot22_start'),
}
def run(n):
    p,out=J[n]
    r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[d(f'{K}/{n}.jpg')],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
    urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/{out}.jpg'); return n
with ThreadPoolExecutor(2) as ex:
    for n in ex.map(run,sys.argv[1:] or list(J)): print('ok',n)
