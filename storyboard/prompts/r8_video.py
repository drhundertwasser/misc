# Round 8 video renders (Kling v3 Pro image-to-video). Usage: python3 r8_video.py <job> [<job> ...]
# Each job writes clips/kling_l/<out>.mp4 and never overwrites a clip that is in the film.
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'; EP='fal-ai/kling-video/v3/pro/image-to-video'
LOCK=(" STYLE: documentary footage on grainy 16mm. The camera is completely static and locked off for the whole shot: no pan, no tilt, no zoom, no push in, no pull back, no drift, no shake. "
"Real-time natural motion, no slow motion. Neolithic Britain 2500 BC, night. People are weathered, grave and unsmiling, hushed and reverent; nobody looks at the camera; nobody speaks. "
"SOUND: natural only: wind, breathing. No music, no voices, no speech.")
NEG="speech, dialogue, voice, shouting, chatter, moving stones, warping architecture, camera move, zoom, tilt, pan, smiling, laughing, talking, music, text, subtitles, logo, slow motion, modern objects, metal, electric light, face morphing, extra limbs, cartoon"
WIND=("A strong, steady night wind blows across the crowd from left to right without a pause for the whole shot. The long hair of every person streams out to the right like flags in that wind, all in the same direction as the torch flames, "
      "from the first second of the shot to the last: every lock ripples, flutters and whips along its length, the tips flicking, never still for a moment. The hair never drops back to hang down, never rests, and never blows to the left or toward the camera. "
      "The fur on collars and the loose edges of the hide coats flap to the right. The torch flames stream to the right in the same wind, staying about the size they are in the first frame, with sparks and thin smoke racing to the right. "
      "The people stand rooted to the spot, backs to us, heads tipped back, looking up: nobody steps, turns or changes place. "
      "The standing stones tower over the crowd and are completely unlit: flat pure black silhouettes like black cutouts, motionless, visible only because they block out the stars; no torchlight ever reaches them. "
      "Stars glitter in the gaps between them. The camera is on a heavy tripod and never moves.")
NEGWIND=', frozen hair, stiff hair, still hair, helmet hair, static hair, hair hanging down, hair at rest, hair blowing left, freeze frame, still photograph, huge flames, people walking'
EASE="In this moment the gust eases a little: the streaming hair sinks slightly while it keeps rippling and fluttering to the right. "
RISE="In this moment a stronger gust arrives from the left: the hair lifts and streams further out to the right, rippling and whipping. "
DARK=("Deep night, the moment after the torches were drowned in the water. There is no fire, no flame, no ember and no glow anywhere, and nothing relights; the only light is faint cold blue starlight. "
      "The people are crouched in a row at the water's edge in the sudden dark, perfectly still, as if holding their breath. The dead torches lie still in the water where they were dipped: nobody stirs, lifts or moves them, and nothing splashes. "
      "The last ripples die away and the water goes smooth and still like black glass; the last thin smoke drifts off. "
      "Then, very slowly, one person lifts their head from the water and looks up into the darkness. A moment later another does, then another, each in their own time, "
      "until every face in the row is turned up to the stars: eyes wide, lips parted, awed and a little afraid, seeing the full night sky for the first time. Their breath steams faintly in the cold. A child leans closer to the adult beside her. ")
DARKEND="The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unchanged and motionless. The faces and clothes stay exactly as in the first frame. The picture stays as dark as the first frame."
DARKNEG=', stirring, swirling, splashing, moving torches, lifting torches, new flames, glowing embers, relighting, fire, sparks, brightening, daylight, people changing places'
TAIL=("Deep night. There is no fire, no flame, no ember and no glow anywhere; the only light is faint cold blue starlight. The people sit in a row at the water's edge with their faces turned up to the stars, awed and silent, their breath steaming in the cold. "
      "For the first three seconds nobody moves except to breathe: every face stays turned up to the sky. "
      "Then the man in the pale tunic slowly gets to his feet, still looking up at the stars. The others rise after him, one by one, unhurried, leaving the dead torches lying at the water's edge. "
      "They turn away from the water and walk slowly and silently away from the camera toward the black standing stones, their backs to us. "
      "At no time does anyone turn their face toward the camera. Nobody hurries. The dead torches stay where they lie. "
      "The gigantic standing stones stay pure flat black silhouettes against the starry sky, unchanged and motionless. The faces and clothes stay exactly as in the first frame. The picture stays as dark as the first frame.")
TAILNEG=', looking at the camera, eye contact, facing the camera, running, hurrying, picking up torches'
RITE=("Deep night, just after the torches were drowned in the water. There is no fire, no flame, no ember and no glow anywhere, and nothing relights; the only light is faint cold blue starlight. "
      "The people kneel in a row at the water's edge with their heads bowed over the water and their hands on the dead torches, as still as people at prayer. "
      "For the first half of the shot nobody moves at all: not a head, not a hand, not a shoulder. Only the thin smoke drifts and the ripples slowly die away. "
      "Then, all together, in one single slow shared movement, like a congregation, every person lifts their face to the night sky, all at the same moment and the same slow speed, "
      "and holds it there perfectly still: eyes on the stars, mouths closed, grave and solemn. "
      "Their bodies, arms and hands never move: they stay kneeling, leaning forward, holding the torches in the water. Nobody sits back, nobody looks around, nobody shifts or fidgets. "
      "The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unchanged and motionless. The picture stays as dark as the first frame.")
RITENEG=', sitting back, leaning back, standing up, walking, looking around, turning heads sideways, fidgeting, shifting, hands moving, letting go of the torches, open mouths, gaping, people moving one at a time'
RISE9=("Deep night. There is no fire, no flame, no ember and no glow anywhere; the only light is faint cold blue starlight. "
       "The people kneel in a row at the water's edge with their faces lifted to the stars, perfectly still, grave and solemn. For the first two seconds nobody moves at all. "
       "Then all of them rise to their feet together, slowly, in one single shared movement, like a congregation standing up, every person at the same moment and the same unhurried speed, "
       "leaving the dead torches lying with their heads in the water. They stand upright in a row, shoulder to shoulder, arms hanging at their sides, faces still lifted to the night sky, mouths closed, and hold perfectly still. "
       "Nobody looks around, nobody turns, nobody steps away, nobody looks toward the camera. Real-time natural motion. "
       "The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unchanged and motionless. The picture stays as dark as the first frame.")
RISENEG=', walking, stepping, turning around, looking around, looking at the camera, fidgeting, picking up torches, open mouths, people rising one at a time, running'
ONE9=("For the first moments the people hold their burning torches just above the black water. Then, all together in one single shared movement, they lower the torches head-first into the water and hold them under. "
      "The fire goes out the way real fire does in water: the flames shrink and vanish as they go under, with a burst of steam and grey smoke, and the orange light on the faces and the water dies away until only faint blue starlight is left. Realistic, natural, physical. "
      "Then nothing moves for a long time: the people stay exactly as they are, kneeling, heads bowed over the dark water, hands on the dead torches, as still as people at prayer, while the smoke drifts and the ripples die away. Nobody stirs the water and nothing relights. "
      "Only near the end of the shot, all together, in one single slow shared movement, like a congregation, every person lifts their face to the night sky and holds it there perfectly still: eyes on the stars, mouths closed, grave and solemn. "
      "Their bodies, arms and hands never move: nobody sits back, nobody looks around, nobody stands up. The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unchanged and motionless.")
ONENEG="slow motion, moving stones, warping architecture, camera move, zoom, tilt, pan, relighting, new flames, glowing embers, smiling, talking, speech, music, text, modern objects, electric light, stirring, swirling, splashing, sitting back, standing up, walking, looking around, fidgeting, open mouths, face morphing"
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
# the dark after the torches, rebuilt as continuous footage that starts on the exact frame where the first clip is cut (no dissolve into older footage)
# dark09: the whole rest of the shot in one take. dark09a: the stillness only (a rise-and-walk take can follow from its last frame).
'dark09':dict(out='shot09_dark',dur='15',start=B+'/stills/r8/shot09_dark_start.jpg',neg=NEG+DARKNEG,p=DARK+
     "They stay like that for a long time, each one alone with the dark. Only at the very end of the shot do they slowly rise to their feet, one after another, leaving the dead torches in the water, "
     "and begin to walk silently away from the camera toward the black stones. "+DARKEND),
'dark09a':dict(out='shot09_dark_a',dur='10',start=B+'/stills/r8/shot09_dark_start.jpg',neg=NEG+DARKNEG+', standing up, walking',p=DARK+
     "They stay like that, each one alone with the dark, to the end of the shot. Nobody stands up, nobody walks, nobody leaves. "+DARKEND),
# the end of the shot, starting on the exact frame of shot09_dark at 8.5 s (every face turned up): they hold, then rise and walk in among the stones
'tail09':dict(out='shot09_tail',dur='7',start=B+'/stills/r8/shot09_tail_start.jpg',audio=False,neg=NEG+DARKNEG+TAILNEG,p=TAIL),
'tail09b':dict(out='shot09_tail_b',dur='7',start=B+'/stills/r8/shot09_tail_start.jpg',audio=False,cfg=0.7,neg=NEG+DARKNEG+TAILNEG,p=TAIL),
# the reverent version: nobody moves after the plunge, then one shared movement. Starts on the dunk clip's frame at 7.0 s and ends on the key picture k1a (every face lifted, nothing else changed)
'rite09':dict(out='shot09_rite',dur='8',start=B+'/stills/r8/shot09_k0.jpg',end=B+'/stills/r8/k1a.jpg',audio=False,neg=NEG+DARKNEG+RITENEG,p=RITE),
'rite09b':dict(out='shot09_rite_b',dur='8',start=B+'/stills/r8/shot09_k0.jpg',end=B+'/stills/r8/k1a.jpg',audio=False,cfg=0.7,neg=NEG+DARKNEG+RITENEG,p=RITE),
# the end of the reverent version: starts on the last frame of shot09_rite and ends on the key picture k2c (everyone standing, faces still lifted)
'rise09':dict(out='shot09_rise',dur='5',start=B+'/stills/r8/shot09_rite_end.jpg',end=B+'/stills/r8/k2c.jpg',audio=False,neg=NEG+DARKNEG+RISENEG,p=RISE9),
'rise09b':dict(out='shot09_rise_b',dur='5',start=B+'/stills/r8/shot09_rite_end.jpg',end=B+'/stills/r8/k2c.jpg',audio=False,cfg=0.7,neg=NEG+DARKNEG+RISENEG,p=RISE9),
# the whole torch shot as ONE render with no joins: starts on the lit still the dunk clip was made from and ends on the key picture k1a (dark, every face lifted)
'one09':dict(out='shot09_one',dur='15',start=B+'/stills/k/shot13.jpg',end=B+'/stills/r8/k1a.jpg',audio=False,neg=ONENEG,p=ONE9),
'one09b':dict(out='shot09_one_b',dur='15',start=B+'/stills/k/shot13.jpg',end=B+'/stills/r8/k1a.jpg',audio=False,cfg=0.7,neg=ONENEG,p=ONE9),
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
# hair test, fifth try: tests 4 and 5 lost the wind after three seconds. Steady wind for the whole shot, all hair streaming the same way as the flames, stricter prompt following.
# 'f' has no end frame; 'g' ends on a second wind-blown picture so the hair cannot sink back to rest.
'hair08f':dict(out='shot08_r8_hair6',dur='11',start=B+'/stills/r8/h1.jpg',cfg=0.75,neg=NEG+NEGWIND,p=WIND),
'hair08g':dict(out='shot08_r8_hair7',dur='11',start=B+'/stills/r8/h1.jpg',end=B+'/stills/r8/h1b.jpg',cfg=0.75,neg=NEG+NEGWIND,p=WIND),
# hair test, sixth try: the shot built from four linked 3-second segments. Every segment starts and ends on a wind-blown picture (strong -> medium -> peak -> medium -> strong),
# so the hair can never drop back to rest and always streams the same way as the flames. No sound from the model: the film has its own.
'seg1':dict(out='shot08_r8_seg1',dur='3',start=B+'/stills/r8/h1.jpg',end=B+'/stills/r8/h1b.jpg',cfg=0.75,audio=False,neg=NEG+NEGWIND,p=EASE+WIND),
'seg2':dict(out='shot08_r8_seg2',dur='3',start=B+'/stills/r8/h1b.jpg',end=B+'/stills/r8/h_peak.jpg',cfg=0.75,audio=False,neg=NEG+NEGWIND,p=RISE+WIND),
'seg3':dict(out='shot08_r8_seg3',dur='3',start=B+'/stills/r8/h_peak.jpg',end=B+'/stills/r8/h1b.jpg',cfg=0.75,audio=False,neg=NEG+NEGWIND,p=EASE+WIND),
'seg4':dict(out='shot08_r8_seg4',dur='3',start=B+'/stills/r8/h1b.jpg',end=B+'/stills/r8/h1.jpg',cfg=0.75,audio=False,neg=NEG+NEGWIND,p=RISE+WIND),
# seg1 and seg4 came out almost frozen (their start and end pictures were too alike). Two replacements that go through a second, different gust peak:
'seg5':dict(out='shot08_r8_seg5',dur='3',start=B+'/stills/r8/h1b.jpg',end=B+'/stills/r8/h_peak2.jpg',cfg=0.75,audio=False,neg=NEG+NEGWIND,p=RISE+WIND),
'seg6':dict(out='shot08_r8_seg6',dur='3',start=B+'/stills/r8/h_peak2.jpg',end=B+'/stills/r8/h1b.jpg',cfg=0.75,audio=False,neg=NEG+NEGWIND,p=EASE+WIND),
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
    d={'prompt':p,'start_image_url':uri(j['start'],k+'s'),'negative_prompt':j.get('neg',NEG),'duration':j['dur'],'generate_audio':j.get('audio',True)}
    if j.get('end'): d['end_image_url']=uri(j['end'],k+'e')
    if j.get('cfg'): d['cfg_scale']=j['cfg']    # how strictly the model follows the words (default 0.5)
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
