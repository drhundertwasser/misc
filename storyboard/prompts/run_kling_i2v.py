# Kling v3 pro image-to-video from the cast-based start frames (stills/g).
import json,os,sys,time,urllib.request
S='/tmp/claude-0/s/493982551386/scratchpad'
src=open('/home/user/misc/storyboard/prompts/run_kling9.py').read().split('sf=S+')[0]
exec(src)
OUT='/home/user/misc/storyboard/clips/kling_i2v'; os.makedirs(OUT,exist_ok=True)
EP='fal-ai/kling-video/v3/pro/image-to-video'
U=json.load(open(S+'/stills_g.json'))
sf=S+'/kling_i2v_state.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
for i in [int(a) for a in sys.argv[1:]] or range(1,27):
    k=str(i)
    if k in st and st[k]['done'] is not False and st[k]['done']!='error': continue
    x=shots[i-1]; p=prompt(i,x)
    r=req('https://queue.fal.run/'+EP,{'prompt':p,'start_image_url':U[k],'negative_prompt':NEG,'duration':str(max(3,min(15,x['d']))),'generate_audio':True})
    st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',i,flush=True)
while True:
    pend=[k for k in st if st[k]['done'] is False]
    if not pend: break
    for k in pend:
        try: s=req(st[k]['status_url'])['status']
        except Exception as e: print('status err',k,str(e)[:200],flush=True); continue
        if s=='COMPLETED':
            try: r=req(st[k]['response_url']); urllib.request.urlretrieve(r['video']['url'],f"{OUT}/shot{int(k):02d}.mp4"); st[k]['done']=True; print('done',k,flush=True)
            except Exception as e: print('result err',k,str(e)[:300],flush=True); st[k]['done']='error'
            json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',flush=True)
