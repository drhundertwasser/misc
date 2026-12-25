"""Shot 1 (the boy wakes) through Topaz Starlight 2.7 once more, at a softer setting, to lose the hard ring that the first Starlight run drew round his lower eye.
The user's button on card I, 23 Dec, 3:44 PM EST: "Yes, run shot 1 (the boy wakes) through Starlight again at a softer setting (sharpness 2 of 5) to try to lose the ring
round his eye, 10 seconds, $2.60."  PAID: $2.60 (10 seconds at 4K). The state file makes sure it is never paid for twice.
  python3 -B prompts/r10_soft01.py            submit (once), wait, download to <scratch>/m4k/s_01_soft.mp4
The source is the same nearly lossless 1920x1080 shot the first run used (<scratch>/m4k/hq/v01.mp4). sharpness: 1 (softer, more natural) to 5 (sharpest, Topaz's default)."""
import os, sys, json, time, subprocess, urllib.request, urllib.error
S='/tmp/claude-0/s/493982551386/scratchpad'; M=S+'/m4k'; K=os.environ['FAL_KEY']; SRC=M+'/hq/v01.mp4'; OUT=M+'/s_01_soft.mp4'; SF=M+'/state_soft01.json'
SHARP=2
def req(url,d=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
def up(path,ctype='video/mp4'):
    r=req('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3',{'file_name':os.path.basename(path),'content_type':ctype})
    urllib.request.urlopen(urllib.request.Request(r['upload_url'],data=open(path,'rb').read(),method='PUT',headers={'Content-Type':ctype}),timeout=900)
    return r['file_url']
def nframes(f): return int(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
st=json.load(open(SF)) if os.path.exists(SF) else {}
assert nframes(SRC)==240, nframes(SRC)
if 'job' not in st:
    st['url']=st.get('url') or up(SRC); json.dump(st,open(SF,'w'))
    r=req('https://queue.fal.run/topaz/upscale/video/generative',{'video_url':st['url'],'model':'Starlight 2.7','upscale_factor':2,'sharpness':SHARP})
    st['job']={'status_url':r['status_url'],'response_url':r['response_url'],'done':False,'sharpness':SHARP}; json.dump(st,open(SF,'w')); print('submitted',flush=True)
while st['job']['done'] is False:
    try:
        s=req(st['job']['status_url'])['status']
        if s=='COMPLETED':
            r=req(st['job']['response_url'])
            if 'video' not in r: print('failed',json.dumps(r)[:800],flush=True); st['job']['done']='error'
            else: urllib.request.urlretrieve(r['video']['url'],OUT); st['job']['done']=True; print('done',nframes(OUT),'frames',os.path.getsize(OUT),'bytes',flush=True)
            json.dump(st,open(SF,'w')); break
    except urllib.error.HTTPError as e:
        body=e.read().decode(errors='ignore')[:800]; print('error',e.code,body,flush=True)
        if e.code in (400,404,422): st['job']['done']='error'; json.dump(st,open(SF,'w')); break
    except Exception as e: print('retry',repr(e)[:200],flush=True)
    time.sleep(15)
print('state',st['job']['done'],flush=True)
