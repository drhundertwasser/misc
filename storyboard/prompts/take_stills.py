# Turn the first and last previs frames of the Shot Finder take into real stills (Seedream edit).
import json,os,sys,base64,urllib.request,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(__file__)); import stills_h as H
T='/tmp/claude-0/s/493982551386/scratchpad/take'; OUT='/home/user/misc/storyboard/previs'
def uri(p): return 'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
BASE=H.NIGHT+("Reference image 1 is a rough 3D previs render: copy its CAMERA exactly: same wide lens, same framing, same position and size of the head and shoulders in the frame, same head angle (three-quarter view turned to the left of frame, seen from slightly below), same black empty background. Replace the grey dummy with a real man: reference image 2 is the FATHER; keep his face, hair, beard, age and wrinkles exactly. He wears a coat of sewn hide panels. His eyes are open, looking down and to the left, grave. Pure black night behind him, no stones, no other people. ")
J={'start':('first.png',"His face and chest are lit warm orange from BELOW and to the left by a burning torch that is still out of sight below the bottom left edge of the frame: only the tip of its flame and glow are just entering the bottom left corner. No torch is visible higher in the frame."),
   'end':('last.png',"He now holds a burning torch upright in his right hand at the LEFT side of the frame, exactly where the tall flame is in reference image 1: a torch made of a bundle of bound sticks, the flame tall and wind-torn, reaching from the bottom of the frame up to the top, close to the lens and partly blown out. His fist on the torch is at the very bottom edge. The flame lights his face hard from the left side; the far side of his face falls into black.")}
def run(k):
    f,p=J[k]
    for t in range(3):
        try:
            r=H.post('bytedance/seedream/v5.5/edit',{'prompt':BASE+p,'image_urls':[uri(f'{T}/{f}'),H.REF['father']],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
            urllib.request.urlretrieve(r['images'][0]['url'],f'{OUT}/shot01_take_{k}.jpg'); return k,'ok'
        except Exception as e: err=str(e)[:200]
    return k,err
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(run,sys.argv[1:] or list(J)): print(r,flush=True)
