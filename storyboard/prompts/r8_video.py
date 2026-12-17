# Round 8 video renders (Kling v3 Pro image-to-video). Usage: python3 r8_video.py <job> [<job> ...]
# Each job writes clips/kling_l/<out>.mp4 and never overwrites a clip that is in the film.
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'; EP='fal-ai/kling-video/v3/pro/image-to-video'
LOCK=(" STYLE: documentary footage on grainy 16mm. The camera is completely static and locked off for the whole shot: no pan, no tilt, no zoom, no push in, no pull back, no drift, no shake. "
"Real-time natural motion, no slow motion. Neolithic Britain 2500 BC, night. People are weathered, grave and unsmiling, hushed and reverent; nobody looks at the camera; nobody speaks. "
"SOUND: natural only: wind, breathing. No music, no voices, no speech.")
NEG="speech, dialogue, voice, shouting, chatter, moving stones, warping architecture, camera move, zoom, tilt, pan, smiling, laughing, talking, music, text, subtitles, logo, slow motion, modern objects, metal, electric light, face morphing, extra limbs, cartoon"
J={
# hair test on "Black shapes": same locked-off frame, the wind that bends the flames now also moves the hair
'hair08':dict(out='shot08_r8_hair',dur='11',start=B+'/stills/l/shot08.jpg',end=B+'/stills/l/shot08.jpg',neg=NEG+', frozen hair, stiff hair, helmet hair',
  p=("The camera does not move at all. The crowd, backs to us, has stopped dead and stands still, heads tipped back, looking up. "
     "A steady night wind blows across the frame from left to right for the whole shot. It drags every torch flame and its sparks and smoke to the right, and it blows everyone's hair the same way: "
     "loose strands and matted locks lift, stream and flutter to the right, settle and lift again, on every head in the crowd; the fur trim and loose edges of the hide coats ruffle. "
     "The hair movement is natural and moderate, a firm breeze on an open plain, not a gale: clearly visible but never wild. "
     "The standing stones tower over the crowd and are completely unlit: flat pure black silhouettes like black cutouts, motionless, with no detail, visible only because they block out the stars; no torchlight ever reaches them. "
     "Stars glitter in the gaps between them. The framing in the last frame is identical to the first frame.")),
# the stillness between the dunk and the people standing up: nobody stirs the water
'still09':dict(out='shot09m',dur='6',start=B+'/stills/r8/shot09_m_start.jpg',end=B+'/stills/r8/shot09_m_end.jpg',neg=NEG+', stirring, swirling, splashing, moving torches, lifting torches, ripples, new flames, glowing embers, relighting, standing up, walking',
  p=("Deep night, a moment after the torches were put out in the water. There is no fire, no flame, no ember and no glow anywhere, and nothing relights; only faint blue starlight. "
     "Nobody moves their arms or hands. The dead torches rest completely still in the water exactly where they were dipped: nobody stirs, swirls, lifts, pushes or pulls them, and nothing splashes. "
     "The ripples die away and the water becomes smooth and still like black glass. "
     "The people stay crouched at the water's edge, still and silent, only breathing. One by one, slowly, each of them lifts their eyes from the water and looks out into the darkness and up at the stars, "
     "each one alone with it, feeling the dark for the first time. Nobody stands up, nobody walks. "
     "The last thin grey smoke drifts away and thins. The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unchanged and motionless.")),
# hair test, second try: the first one left the hair rock steady because the start picture showed still hair. This one starts from a picture where the wind is already in the hair.
'hair08b':dict(out='shot08_r8_hair2',dur='11',start=B+'/stills/r8/h1.jpg',end=B+'/stills/r8/h1.jpg',neg=NEG+', frozen hair, stiff hair, still hair, helmet hair',
  p=("The camera does not move at all. The crowd, backs to us, stands still, heads tipped back, looking up. "
     "A steady night wind blows across the frame from left to right for the whole shot, and everything loose moves in it all the time: every torch flame, its sparks and its smoke stream to the right; "
     "everyone's hair keeps blowing to the right, the locks and loose strands lifting, whipping, fluttering and settling again and again in the gusts, never frozen, on every head; the fur on collars and the loose edges of the hide coats ripple. "
     "It is a firm, natural breeze on an open plain, not a storm. "
     "The standing stones tower over the crowd and are completely unlit: flat pure black silhouettes like black cutouts, motionless, visible only because they block out the stars; no torchlight ever reaches them. "
     "Stars glitter in the gaps between them. The framing in the last frame is identical to the first frame.")),
# hair test, third try: test 2 gave the hair a wind-blown shape but it hardly fluttered (same first and last frame holds everything still). This one has no end frame, so the hair is free to move.
'hair08c':dict(out='shot08_r8_hair3',dur='11',start=B+'/stills/r8/h1.jpg',neg=NEG+', frozen hair, stiff hair, still hair, helmet hair, static hair, freeze frame, still photograph',
  p=("Gusty wind. The main movement in this shot is hair blowing in the wind. Strong gusts sweep across the crowd from left to right, again and again: on every head the long loose hair is thrown sideways, whips, flutters and streams out to the right, "
     "drops back when the gust eases, then is caught and flung out again by the next gust; single strands flick and dance against the firelight. The fur on collars ripples and the loose edges of hide coats flap. "
     "The torch flames are torn sideways to the right by the same gusts, roaring and guttering, with sparks and smoke racing to the right. "
     "The people themselves stand still, backs to us, heads tipped back, looking up; they do not walk. "
     "The standing stones tower over the crowd and are completely unlit: flat pure black silhouettes like black cutouts, motionless, visible only because they block out the stars; no torchlight ever reaches them. "
     "Stars glitter in the gaps between them. The camera is on a heavy tripod and never moves.")),
# hair test, fourth try: between test 2 (frozen) and test 3 (strong), closer to 3. No end frame. 'd' starts from the wind-blown picture, 'e' from the film's own first frame.
'hair08d':dict(out='shot08_r8_hair4',dur='11',start=B+'/stills/r8/h1.jpg',neg=NEG+', frozen hair, stiff hair, still hair, helmet hair, static hair, freeze frame, still photograph, huge flames, roaring fire, people walking',
  p=("A fresh, steady night breeze blows across the crowd from left to right, with a soft gust now and then. Hair is the thing that moves in this shot: on every head the long loose hair keeps moving the whole time, lifting off the shoulders, drifting and fluttering out to the right, sinking back, then lifting again with the next soft gust; loose strands flick in the firelight. It never freezes and it never whips wildly: a firm breeze on an open plain, not a storm. The fur on collars stirs. The torch flames lean to the right and flicker steadily in the same breeze, with a few sparks and thin smoke drifting right; the flames stay the same modest size, they do not roar, flare up or get torn about. The people stand rooted to the spot, backs to us, heads tipped back, looking up: nobody steps, turns or changes place. The standing stones tower over the crowd and are completely unlit: flat pure black silhouettes like black cutouts, motionless, visible only because they block out the stars; no torchlight ever reaches them. Stars glitter in the gaps between them. The camera is on a heavy tripod and never moves.")),
'hair08e':dict(out='shot08_r8_hair5',dur='11',start=B+'/stills/l/shot08.jpg',neg=NEG+', frozen hair, stiff hair, still hair, helmet hair, static hair, freeze frame, still photograph, huge flames, roaring fire, people walking',
  p=("A fresh, steady night breeze blows across the crowd from left to right, with a soft gust now and then. Hair is the thing that moves in this shot: on every head the long loose hair keeps moving the whole time, lifting off the shoulders, drifting and fluttering out to the right, sinking back, then lifting again with the next soft gust; loose strands flick in the firelight. It never freezes and it never whips wildly: a firm breeze on an open plain, not a storm. The fur on collars stirs. The torch flames lean to the right and flicker steadily in the same breeze, with a few sparks and thin smoke drifting right; the flames stay the same modest size, they do not roar, flare up or get torn about. The people stand rooted to the spot, backs to us, heads tipped back, looking up: nobody steps, turns or changes place. The standing stones tower over the crowd and are completely unlit: flat pure black silhouettes like black cutouts, motionless, visible only because they block out the stars; no torchlight ever reaches them. Stars glitter in the gaps between them. The camera is on a heavy tripod and never moves.")),
}
def req(url,d=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
def uri(p,tag):
    t=f'{S}/r8v_{tag}.jpg'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf','scale=1920:1080','-q:v','2',t],check=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode()
sf=S+'/r8_video_state.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
for k in sys.argv[1:]:
    j=J[k]
    if k in st and st[k]['done'] in (False,True): continue
    p=j['p']+j.get('style',LOCK); assert len(p)<2500,(k,len(p)); open(f"{B}/clips/kling_l/{j['out']}.txt",'w').write(p)
    d={'prompt':p,'start_image_url':uri(j['start'],k+'s'),'negative_prompt':j.get('neg',NEG),'duration':j['dur'],'generate_audio':True}
    if j.get('end'): d['end_image_url']=uri(j['end'],k+'e')
    r=req('https://queue.fal.run/'+EP,d); st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',k,flush=True)
while any(st[k]['done'] is False for k in sys.argv[1:]):
    for k in sys.argv[1:]:
        if st[k]['done'] is not False: continue
        try:
            s=req(st[k]['status_url'])['status']
            if s=='COMPLETED':
                r=req(st[k]['response_url']); urllib.request.urlretrieve(r['video']['url'],f"{B}/clips/kling_l/{J[k]['out']}.mp4"); st[k]['done']=True; json.dump(st,open(sf,'w')); print('done',k,flush=True)
        except Exception as e:
            m=str(e)[:300]; print('err',k,m,flush=True)
            if '422' in m or '400' in m: st[k]['done']='error'; json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',{k:st[k]['done'] for k in sys.argv[1:]},flush=True)
