# Round-5 still fixes on stills/k (results written as <name>_r5.jpg for review before they replace the originals).
import base64,urllib.request,sys,stills_h as H
from concurrent.futures import ThreadPoolExecutor
K='/home/user/misc/storyboard/stills/k'
def d(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
BLACK=("The standing stones are now MUCH closer and MUCH bigger: they tower right over the people and fill the upper frame, so huge and so near that their tops run out of the top of the frame and we cannot see where they end. "
"They are in total darkness: pure flat black featureless silhouettes, like black paper cutouts, with no surface detail, no texture and no light on them at all, visible only because they block out the stars. Between the massive black uprights are tall narrow gaps full of bright stars. ")
J={
'shot04':("Keep this image exactly: same framing, same huts, same torches, same light, same father on the right foreground holding the boy's hand, same boy. Change ONLY the other villagers walking ahead on the left and in the middle so that none of them resembles the father: "
 "the nearest one on the left becomes an old stooped woman with long white hair wrapped in a fur cloak, the next a tall thin bald old man leaning on a staff, the others women with long dark plaited hair and hooded children. Only ONE man in the picture has the father's shaggy jaw-length hair and hide coat: the father on the right.",[]),
'shot14':("Keep the crowd exactly as it is: same people seen from behind, same few weak stick-bundle torches, same framing of the people, same darkness. Change ONLY the stones and sky. "+BLACK+"The torchlight does not reach the stones.",[]),
'shot13':("Keep the row of people crouching at the water-filled ditch exactly as it is: same people, same burning stick-bundle torches held over the black water, same reflections, same framing. Change ONLY the stones and sky behind them. "+BLACK+"The firelight does not reach the stones.",[]),
'shot19':("Keep this exact close-up of the same boy: same face, same hair, same framing, same horizontal strip of golden first sunlight across his eyes, same dark blue dawn. Changes: "
 "1) NO tears, no wet eyes, dry cheeks. He is not sad: his face is stunned and full of awe, brow relaxed, eyes wide open, lips slightly parted. "
 "2) The people standing behind him, out of focus, all stand completely still facing the same way as him, mesmerized. The same low sunlight falls on them as a broad soft band of warm matte orange light across the upper half of each face (forehead, eyes, nose and cheeks), exactly like ordinary sunlight on skin, the same brightness as on the boy, never brighter. Their eyes are ordinary dark eyes: nothing glows, no bright spots, no shining eyes. Nobody is walking or turned away. "
 "3) No fires, no flames and no torches anywhere: only thin grey smoke. No glowing eyes.",[]),
'shot21':("Image 1 is a dawn scene; image 2 is a portrait of the father. Keep image 1: the same boy in profile on the left lit by low orange sunlight, the same mother holding the little blonde sister behind, the same sky and smoke. "
 "Change ONLY this: the hand on the boy's shoulder now clearly belongs to his father from image 2, who stands close behind the boy on the right side of the frame: we see the father's forearm, upper arm, shoulder, chest in a sewn hide coat, and his face (same lank matted dark hair and grizzled beard as image 2), lit by the same orange sunlight, looking the same way as the boy, grave, unsmiling. "
 "The mother and little sister stay clearly visible between and behind them. Nothing is cut off as a disembodied hand.",[H.REF['father']]),
'shot23':("Keep this exact close-up: same man, same face, same expression exactly, same hair and beard, same framing, same out-of-focus people and dark blue dawn sky behind. Change ONLY the lighting on his face: the low rising sun is exactly behind the camera, so warm golden sunlight hits him perfectly flat and straight on. "
 "The left half and the right half of his face are identical in brightness: both cheeks, both temples and both sides of his nose are fully lit; there is no shadow on either side of the face, no side light, no modelling shadow, no dark cheek. A small catchlight in the centre of both eyes.",[]),
}
def run(n):
    p,extra=J[n]
    r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[d(f'{K}/{n}.jpg')]+extra,'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
    urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/{n}_r5.jpg'); return n
names=sys.argv[1:] or list(J)
with ThreadPoolExecutor(6) as ex:
    for n in ex.map(run,names): print('ok',n)
