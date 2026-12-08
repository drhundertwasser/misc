# Round 7 stills (written as *_r7.jpg / named outputs for review).
import base64,urllib.request,sys,stills_h as H
from concurrent.futures import ThreadPoolExecutor
K='/home/user/misc/storyboard/stills/k'
def d(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
ARMS=("Keep this exact close-up of the man: the same face, the same expression exactly, the same hair, beard, clothes, framing and warm frontal sunlight. Change ONLY the out-of-focus people standing behind him: every one of them now holds both arms raised high above their head toward the sun, hands open, like a crowd in worship; they stay blurred and in the background. The man in the foreground does NOT raise his arms.")
J={
'shot06':("Keep this image exactly: same framing, same night, same torchlight, the same mother walking ahead and glancing back at us with the sleeping little girl on her back. Change ONLY the mother's expression: she is not sad. She looks back at her son with a serious, steady, proud and encouraging look: chin slightly lifted, eyes warm and sure, brow calm, mouth closed and firm with no smile, as if to say 'come on, you can do this'. Strong, reassuring, unafraid.",'shot06_r7'),
'shot13':("Keep this image exactly the same frame: the same row of people crouching at the water-filled ditch, the same gigantic pure black standing stones behind them with stars in the gaps. Change ONLY this: every torch has just been pushed under the water and is completely out. There is no fire, no flame, no ember, no glow and no reflection of fire anywhere. The people and the water are now lit only by faint blue starlight: very dark, dim blue-grey shapes, just visible. The people still hold the dead torch handles down in the water. Thin grey smoke and steam rise from the water where the torches went in. The people look down and then up, calm and reverent.",'shot13_dark'),
'shot19':("Keep this exact close-up of the same boy: same face, same hair, same framing, same horizontal strip of golden sunlight across his eyes, same people behind him with the same light on their faces, same dark blue dawn. Change ONLY his eyes and expression: he looks DIRECTLY into the camera lens, straight at the viewer, both irises centred, perfect eye contact. His face is stunned and in awe: brow relaxed and smooth, eyes wide open, lips slightly parted. No tears, no frown.",'shot19_r7'),
'shot23_fa':(ARMS,'shot23_start'),
'shot23_fb':(ARMS,'shot23_end'),
}
def run(n):
    p,out=J[n]
    r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[d(f'{K}/{n}.jpg')],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
    urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/{out}.jpg'); return n
with ThreadPoolExecutor(5) as ex:
    for n in ex.map(run,sys.argv[1:] or list(J)): print('ok',n)
