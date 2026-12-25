# Start frames for each shot, built from the locked cast portraits (Seedream edit with reference images).
import json,os,sys,urllib.request,concurrent.futures as cf
sys.argv=[sys.argv[0]]+sys.argv[1:]
S='/tmp/claude-0/s/493982551386/scratchpad'; K=os.environ['FAL_KEY']
OUT='/home/user/misc/storyboard/stills/g'; os.makedirs(OUT,exist_ok=True)
exec(open('/home/user/misc/storyboard/prompts/run_kling9.py').read().split('def req(')[0])
OUT='/home/user/misc/storyboard/stills/g'
REF={k:json.load(open(f'{S}/sw_{k}.res'))['images'][0]['url'] for k in ['father','mother','boy','sister','master','elder']}
CAST={1:['father'],2:['father','mother','boy','sister'],3:['father','boy','mother','sister'],4:['father','boy','mother','sister'],5:['father','boy'],6:['sister','mother','boy'],
10:['master'],11:['boy','elder'],14:['master'],15:['boy','father','mother'],16:['boy'],17:['boy'],18:['boy'],20:['boy'],21:['mother','sister','boy'],22:['father','boy'],23:['boy'],25:['boy'],26:['boy','master','father','mother']}
NAME={'father':'the FATHER','mother':'the MOTHER','boy':'the BOY','sister':'the little SISTER (a toddler)','master':'the MASTER BUILDER','elder':'the old GRANDMOTHER'}
def still_prompt(i):
    p=prompt(i,shots[i-1]).split('\nSOUND:')[0]
    p=p.replace('The camera is always moving. Never eye level, never flat.','Never eye level, never flat.')
    p="A single 16:9 film frame (the first frame of this shot), no text, no panels, no camera or equipment visible.\n"+p
    c=CAST.get(i)
    if c:
        p+="\nCAST (essential): the people are the exact individuals in the reference images, faces identical: "+"; ".join(f"image {n+1} is {NAME[k]}" for n,k in enumerate(c))+". Keep their faces, hair, age and wrinkles exactly; only their pose, framing and setting change."
    return p
def post(ep,d):
    r=urllib.request.Request('https://fal.run/'+ep,data=json.dumps(d).encode(),headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=300))
def run(i):
    p=still_prompt(i); c=CAST.get(i); size={'width':2560,'height':1440}
    for t in range(3):
        try:
            if c: r=post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[REF[k] for k in c],'image_size':size,'num_images':1,'output_format':'jpeg'})
            else: r=post('bytedance/seedream/v5.5/text-to-image',{'prompt':p,'image_size':size,'num_images':1,'output_format':'jpeg'})
            u=r['images'][0]['url']; urllib.request.urlretrieve(u,f'{OUT}/shot{i:02d}.jpg'); return i,u
        except Exception as e: err=str(e)[:200]
    return i,'ERR '+err
ids=[int(a) for a in sys.argv[1:]] or range(1,27)
res={}
if os.path.exists(f'{S}/stills_g.json'): res=json.load(open(f'{S}/stills_g.json'))
with cf.ThreadPoolExecutor(8) as ex:
    for i,u in ex.map(run,ids): res[str(i)]=u; print(i,u[:60],flush=True)
json.dump(res,open(f'{S}/stills_g.json','w'),indent=1)
