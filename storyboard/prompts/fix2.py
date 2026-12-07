# Second round of still fixes in stills/k. Usage: python3 fix2.py [4 19 22 23]
#  4  The village sets off (new start frame: one clear direction, seen through the boy's eyes, holding his father's hand)
# 19  Light in his eyes: remove the raised arm (end frame), and make a matching start frame with NO sunlight yet (shot19_start.jpg)
# 22  Final shot: nobody unrealistically taller than the rest
# 23  NEW last shot: close-up of the father in the first sunlight, grave (the smile only comes in the video)
import base64,urllib.request,shutil,os,sys,concurrent.futures as cf,stills_h as H
K='/home/user/misc/storyboard/stills/k'; SZ={'width':2560,'height':1440}
def uri(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def bak(n,name):
    if not os.path.exists(f'{K}/{name}'): shutil.copy(f'{K}/shot{n:02d}.jpg',f'{K}/{name}')
def edit(prompt,imgs,out):
    r=H.post('bytedance/seedream/v5.5/edit',{'prompt':prompt,'image_urls':imgs,'image_size':SZ,'num_images':1,'output_format':'jpeg'})
    urllib.request.urlretrieve(r['images'][0]['url'],out)
def s4():
    bak(4,'shot04_vague.jpg')
    p=H.NIGHT+H.RAW+("SHOT: the boy's own eyes, hand-held at a small child's height, walking along the muddy path between the round thatched huts of his village. At the bottom of the frame, close, our own small dirty child's hand is held inside our father's big scarred hand; the father walks half a step ahead on the right, seen from behind and below, his torch raised, not looking back. The whole village is leaving TOGETHER: ahead of us a single line of neighbours, men, women carrying babies, children, old people, all walk AWAY from us in the SAME direction down the path into the darkness, backs to us, each with a burning stick-bundle torch. On the left a woman ducks out of a low hut doorway and steps into the line; just ahead a man tips his unlit torch into a neighbour's flame to light it as they walk. Nobody stands still, nobody faces us, nobody stares. Every door stands open and dark behind them. Purposeful, quiet, grave."+H.NOSTONE)
    p+="\nCAST (essential): reference image 1 is "+H.NAME['father']+". Keep his hair, build and clothes exactly; he is seen from behind. He appears once only."
    open(f'{K}/shot04.txt','w').write(p); edit(p,[H.REF['father']],f'{K}/shot04.jpg')
def s19():
    bak(19,'shot19_with_arm.jpg')
    edit("Keep this photograph exactly: the same boy, the same face, expression, hair, dirt, tear, the same strip of warm sunlight across his eyes, the same dark blue smoky background. Change ONLY this: remove the dark raised arm and elbow on the left side of the frame completely; where it was there is only the same dark blue smoky background and dim out-of-focus people. Nobody's arm is raised anywhere in the picture.",[uri(f'{K}/shot19_with_arm.jpg')],f'{K}/shot19.jpg')
    edit("Keep this photograph exactly: the same boy, same face, hair, dirt, framing and the same dark blue smoky background. Change ONLY the light on his face: the sun has NOT risen yet, so there is NO strip of sunlight and no warm light anywhere. His whole face is in the same dim cold blue pre-dawn shadow as the background, evenly dark, eyes open wide and waiting, looking ahead, no tear yet, not squinting. Underexposed, grainy.",[uri(f'{K}/shot19.jpg')],f'{K}/shot19_start.jpg')
def s22():
    bak(22,'shot22_tallguy.jpg')
    edit("Keep this photograph exactly: the same stones, the same centred arch at full height, the same sun in the centre, the same light, sky, birds and smoke. Change ONLY the crowd: every person is an ordinary human height, all about the same size as their neighbours at the same distance; nobody is a giant, nobody towers above the others, no oversized figure at the left or anywhere. The crowd stands with their backs to us facing the sun, arms at their sides or only just beginning to lift. The small child at the bottom centre stays.",[uri(f'{K}/shot22_tallguy.jpg')],f'{K}/shot22.jpg')
def s23():
    p=H.DAWN+H.RAW.replace("HARSH light: one hard flame close by,","HARSH low sunlight from one side,")+("SHOT: hand-held, seen from a small child's height looking UP at the father, a tight close-up of his face filling the frame from forehead to chin. The sun is out of frame to the LEFT, barely risen: strong low orange-gold light rakes across the left side of his face, catching every line, his matted hair and beard; the right side falls into cold blue shadow. He is looking away to the left, into the light, eyes narrowed, mouth CLOSED and level, grave, completely unsmiling, exhausted, breath steaming. Behind him only dark blue sky and drifting smoke glowing gold where the light passes through it. No torches, no stones in frame.")
    p+="\nCAST (essential): reference image 1 is "+H.NAME['father']+". Keep his face, hair, beard, age and wrinkles exactly; only pose, framing, lighting and setting change."
    open(f'{K}/shot23.txt','w').write(p); edit(p,[H.REF['father']],f'{K}/shot23.jpg')
F={4:s4,19:s19,22:s22,23:s23}
ids=[int(a) for a in sys.argv[1:]] or list(F)
with cf.ThreadPoolExecutor(4) as ex:
    for n,_ in zip(ids,ex.map(lambda n:F[n](),ids)): print('ok',n,flush=True)
