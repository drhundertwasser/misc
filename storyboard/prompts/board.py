#!/usr/bin/env python3
"""The shot board: one page that shows the shots of First Light still in play and what each needs from the user (finished shots are only counted).

  python3 prompts/board.py          -> status/index.html and status/img/*.jpg   (then publish the folder as the artifact)

Edit SHOTS and NEEDS below whenever something changes, run this again, and republish.
The board is the artifact with slug c9949bf4-705d-451d-bf36-cb22c5dd595f (republish everything in status/ to it).
The artifact declares the 'comments' capability: a button on a card sends its sentence to Claude as a comment, which wakes the chat.
"""
import os, subprocess, html
from PIL import Image
B = '/home/user/misc/storyboard'; OUT = B+'/status'; os.makedirs(OUT+'/img', exist_ok=True)
FILM = B+'/First_Light.mp4'; R = B+'/stills/r8'
UPDATED = '20 Dec'

# state: done | working (Claude is on it) | pick (the user chooses a picture) | ok (a paid render needs the user's yes) | check (the user looks at a result)
# (number, time in the film, seconds into the film for the thumbnail, title, state, one line, [(label, picture or .mp4 clip)] shown beside the film frame)
SHOTS = [
 (1, '0:05',   8, 'The boy wakes',              'done', '', []),
 (2, '0:15',  18, 'Out the door',               'done', '', []),
 (3, '0:26',  30, 'The village sets off',       'done', '', []),
 (4, '0:39',  43, 'The boy walks',              'done', '', []),
 (5, '0:51',  54, 'His mother and sister',      'done', 'Left as it is in the film (the user, 20 Dec).', []),
 (6, '1:01',  65, 'On his father\u2019s shoulders', 'done', 'Quiet walking sound is in.', []),
 (7, '1:14',  78, 'He senses it',               'done', '', []),
 (8, '1:25',  89, 'Black shapes',               'done', 'Wind in hair fixed.', []),
 (9, '1:36',  98, 'The torches go out',         'done', 'New torch dunk is in.', []),
 (10,'1:56', 120, 'Cold stone',                 'done', '', []),
 (11,'2:06', 131, 'Father points',              'done', 'Dawn light now where he points.', []),
 (12,'2:19', 144, 'Light in his eyes',          'done', '', []),
 (13,'2:34', 160, 'Sunrise',                    'done', 'Version 9 is in (19 Dec): no flare, a very wide glow, the whole sky brightening.', []),
 (14,'2:49', 173, 'His family in the sun',      'done', 'New family shot is in (19 Dec).', []),
 (15,'3:01', 187, 'He takes it all in',        'done', 'Left as it is in the film (the user, 19 Dec): true-size versions looked no different from this close.', []),
 (16,'3:16', 200, 'His father',                 'ok', '', [('Built in code, version 1: a plan of the movement, not the final look', B+'/clips/kling_l/shot16_puppet_v1.mp4'), ('Draft 4, where the movement was measured', B+'/clips/kling_l/shot16_k45_draftS4.mp4')]),
 (17,'3:26', 211, 'End card',                   'done', '', []),
]
# what the user is asked for: (shot, state, the ask). The board lists these in shot order.
NEEDS = [
 (16, 'ok', 'His father: the movement built in code is on the card. Change it for free (note box), or pick a real render: Motion Control ($1.68) or the reference-video test ($1.26)?'),
]
COMING = [
]
# agreed, but to be done last, when nothing else will change (one line each)
LATER = ['End card: update the credits to name the newer Kling versions used. Waiting until everything else is final, as you asked.']
# what was finished since the user last answered (one line each, shown under the title)
RECENT = ['Shot 16, his father: version B (the sunlight grows) is in the film.', 'Shot 5, his mother: left as it is in the film, as you asked.', 'Shot 13, the sunrise (version 9), is in the film.']
# the last exchange on a card: shot -> [('you' or 'claude', words)]. Updated every time the user clicks a button or sends a note.
LOG = {
 16: [('you', 'Like people create the shot in Blender or even better in the LLM itself. People are doing this a lot with ChatGPT Astra 6.3 now for instance. Look up some examples'),
      ('claude', 'I looked. GPT-6.3 Astra is not a video model: it writes code that moves pictures or a 3D scene. In Simon Willison\u2019s test it made six pictures, then wrote its own animation engine to move them, 30 seconds. For real-looking footage, people have the model write a Blender script for a rough grey 3D scene, and a video model re-renders that clip, keeping the camera move, the action and the timing. Mostly Seedance 2.5, also Kling 4.0. My sources for that step are mostly the tool makers\u2019 own pages; I found no independent test. Those examples are camera moves and body action with grey dummies. Our shot is a face close-up where a tiny smile is everything, and a grey dummy head cannot carry that. So version 1 above is the same method fitted to a face: his real side-lit picture, moved in code, the movement measured from draft 4. It looks a little stiff; it is the plan. Free to change: smile, breath, eyes, amount, timing. For the real render I would try Kling 3.0 Motion Control first ($1.68); it is made for faces. The tool type from the examples is Kling 4.0 reference video: $1.26 for a 720p test, $2.82 at full quality. Seedance 2.5 would be about $2.50 for a draft plus about $13.60 to finish, so I would skip it.')],
}
POSTER = {5: 8.5, 13: 13.5, 14: 6.0, 16: 9.0}   # shot -> seconds into its clip for the still shown before it plays
FILMCLIP = {16: (196.0, 10.0)}   # shot -> (start in the film, seconds): the card's 'In the film' picture plays the whole shot as it is in the film now
AFTER = {16: 14}       # shot -> the shot whose card it follows on the board
# the buttons on a card: shot -> [(what the button says, the exact answer it sends to Claude)]. A paid render names its price in both.
ACTS = {
 16: [('Render it for real: Motion Control ($1.68)', 'Yes, render the code-made movement (version 1) of the father shot (shot 16) for real on Kling 3.0 Motion Control, from the film\u2019s side-lit picture, 10 seconds, $1.68.'),
      ('Test the tool from the examples: Kling 4.0 reference video, 720p ($1.26)', 'Yes, run a 720p test of the father shot (shot 16) on Kling 4.0 Flash reference-to-video: the code-made movement (version 1) as the reference clip, the film\u2019s side-lit picture as the first frame, 10 seconds, $1.26.'),
      ('Keep B, no other version', 'Shot 16, his father: keep version B in the film. No other version.')],
}
# the sunrise versions to choose from. Names come from the script that makes them.
GLOWSHOW = [5, 9]; GLOWFULL = B+'/clips/kling_l/shot13_glow{:02d}.mp4'      # the versions on the card now, and where their full-quality clips are
def glow_names():
    ns = {}; exec(open(B+'/prompts/r8_sunglow.py').read().split("if __name__ != '__main__'")[0], ns); return {n: v[0] for n, v in ns['GLOWS'].items()}
LABEL = {'done': 'Done', 'working': 'Claude is on it', 'pick': 'Your pick', 'ok': 'Needs your yes', 'check': 'Please check'}

# pictures shown as a close-up on the board: the part to show (the large view shows the same part)
LOOKBOX = (500, 160, 1700, 835)
CROPS = {}      # by the picture's label on the card
# LIGHT PAGE (the user is on a slow connection): the card shows a small picture (about 20 KB); the full picture is fetched only when it is opened large.
# Clips are small and nothing of a clip is fetched until Play is pressed. No web fonts.
SMALL = (640, 360); SMALLQ = 60
def thumb(src, name, t=None, crop=None):
    os.makedirs(OUT+'/img/big', exist_ok=True); big = f'{OUT}/img/big/{name}.jpg'
    if t is not None:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'scale=1280:720', '-q:v', '5', big], check=True)
    else:
        im = Image.open(src).convert('RGB')
        if crop: im = im.crop(crop)
        im.resize((1280, 720), Image.LANCZOS).save(big, quality=80, optimize=True, progressive=True)
    Image.open(big).convert('RGB').resize(SMALL, Image.LANCZOS).save(f'{OUT}/img/{name}.jpg', quality=SMALLQ, optimize=True, progressive=True)
    return f'img/{name}.jpg'
def full(src): return src.replace('img/', 'img/big/', 1)

def clip(src, name):
    # a small copy of a clip, to play on the board
    os.makedirs(OUT+'/vid', exist_ok=True); dst = f'{OUT}/vid/{name}.mp4'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-an', '-vf', 'scale=640:-2,crop=640:360', '-c:v', 'libx264', '-crf', '26', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
    return f'vid/{name}.mp4'

def filmclip(n, start, secs):
    # a small copy of one shot cut out of the film, to play on the board
    os.makedirs(OUT+'/vid', exist_ok=True); dst = f'{OUT}/vid/film{n:02d}.mp4'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(FILM):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(start), '-t', str(secs), '-i', FILM, '-an', '-vf', 'scale=640:-2,crop=640:360', '-c:v', 'libx264', '-crf', '26', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
    return f'vid/film{n:02d}.mp4'

e = html.escape
cards = {}
for n, tc, sec, title, state, note, extra in SHOTS:
    if state == 'done': continue   # finished shots stay off the board; only their count is shown
    pics = [('In the film' if extra else '', thumb(FILM, f's{n:02d}', sec), None)]
    if n in FILMCLIP:   # the whole shot as it is in the film now, to play beside the new draft
        st, ln = FILMCLIP[n]; tc2 = lambda x: f'{int(x)//60}:{int(x)%60:02d}'
        pics = [(f'In the film now, {tc2(st)} to {tc2(st+ln)} (small copy, no sound)', pics[0][1], filmclip(n, st, ln))]
    for k, (lab, p) in enumerate(extra):
        if p.endswith('.mp4'):   # a clip: it plays on the board, with a frame from it as the poster
            pics.append((lab, thumb(p, f's{n:02d}_x{k}', POSTER.get(n, 1.0)), clip(p, f'shot{n:02d}'+('' if k == 0 else f'_{k}'))))
        else:
            pics.append((lab, thumb(p, f's{n:02d}_x{k}', crop=CROPS.get(lab)), None))
    def fig(lab, src, vid):
        cap = "<figcaption>"+e(lab)+"</figcaption>" if lab else ""
        name = e(title)+(": "+e(lab) if lab else "")
        if vid:
            return f'<figure><video controls playsinline preload="none" poster="{src}" src="{vid}" width="640" height="360" aria-label="{name}, the clip"></video>{cap}</figure>'
        return f'<figure><button class="zoom" type="button" data-cap="{e(lab) if lab else "In the film"}" aria-label="Enlarge: {name}"><img src="{src}" data-full="{full(src)}" alt="{name}" width="640" height="360" loading="lazy" decoding="async"></button>{cap}</figure>'
    figs = ''.join(fig(*x) for x in pics)
    acts = ''
    if n in ACTS:
        kind = 'alt' if state == 'pick' else 'go'
        acts = '<div class="acts">'+''.join(f'<button class="act {kind}" type="button" data-say="{e(say)}">{e(lab)}</button>' for lab, say in ACTS[n])+'<p class="sent" role="status" aria-live="polite"></p></div>'
    num = 'End' if n == 17 else f'{n}'
    log = ''
    if n in LOG:
        log = '<div class="log">'+''.join(f'<p class="{w}"><b>{"You" if w == "you" else "Claude"}</b>{e(t)}</p>' for w, t in LOG[n])+'</div>'
    if n == 13 and state == 'pick':   # the sunrise versions still in the running: a tile each, with the full shot to play and a button that puts it in the film
        os.makedirs(OUT+'/vid', exist_ok=True); tiles = ''; names = glow_names()
        for g in GLOWSHOW:
            name = names[g]; src = GLOWFULL.format(g); v = f'vid/s13_{g:02d}.mp4'; im = f'img/s13_o{g:02d}.jpg'
            if not os.path.exists(OUT+'/'+v) or os.path.getmtime(OUT+'/'+v) < os.path.getmtime(src):
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-an', '-vf', 'scale=854:-2', '-c:v', 'libx264', '-crf', '25', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT+'/'+v], check=True)
            os.makedirs(OUT+'/img/big', exist_ok=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-sseof', '-0.2', '-i', src, '-frames:v', '1', '-update', '1', '-vf', 'scale=1280:720', '-q:v', '4', OUT+'/'+full(im)], check=True)
            Image.open(OUT+'/'+full(im)).convert('RGB').resize(SMALL, Image.LANCZOS).save(OUT+'/'+im, quality=SMALLQ, optimize=True, progressive=True)
            say = f'Shot 13, sunrise: put version {g} ({name}) in the film.'
            tiles += (f'<div class="opt"><button class="zoom" type="button" data-cap="{g}: {e(name)}, the last frame" aria-label="Enlarge: version {g}, the last frame"><img src="{im}" data-full="{full(im)}" alt="Sunrise version {g}: {e(name)}. The last frame of the shot." width="640" height="360" loading="lazy" decoding="async"></button>'
                      f'<div class="row"><span class="name"><b>{g}</b>{e(name)}</span><button class="play" type="button" data-vid="{v}" data-name="{g}: {e(name)}" aria-label="Play version {g}: {e(name)}">&#9654; Play</button>'
                      f'<button class="act alt mini" type="button" data-say="{e(say)}" aria-label="Put version {g} in the film: {e(name)}">Put {g} in the film</button></div></div>')
        acts = f'<div class="acts opts{" few" if len(GLOWSHOW) < 4 else ""}">{tiles}<p class="sent" role="status" aria-live="polite"></p></div>'
    # a box for a typed note to Claude: open on a card that is waiting on the user, behind a small button on the others
    key = num.lower(); what = 'the end card' if n == 17 else f'shot {n}'; waiting = state in ('pick', 'ok', 'check')
    ask = ('Or tell Claude something else about ' if acts else 'Your note to Claude about ')+what
    more = '' if waiting else f'<button class="more" type="button" aria-expanded="false" aria-controls="sayform-{key}">Note to Claude</button>'
    say = (f'<div class="say">{more}<form class="sayform" id="sayform-{key}" data-where="{e(what.capitalize())} ({e(title)})"{"" if waiting else " hidden"}>'
           f'<label for="note-{key}">{e(ask)}</label><textarea id="note-{key}" rows="2" maxlength="3000"></textarea>'
           f'<button class="act alt send" type="submit" disabled>Send to Claude</button><p class="sent" role="status" aria-live="polite"></p></form></div>')
    grid = n == 13 and state == 'pick'   # a card that is a grid of versions: full width, and no film frame above it
    cards[n] = (f'''<article class="card {state}{' wide' if len(pics) > 1 or grid else ''}" id="shot-{num.lower()}">
  {'' if grid else f'<div class="pics n{len(pics)}">{figs}</div>'}
  <div class="meta"><span class="num">{num}</span><h3>{e(title)}</h3><span class="tc">{tc}</span><span class="chip {state}">{LABEL[state]}</span></div>
  {log}
  {f'<p class="note">{e(note)}</p>' if note else ''}
  {acts}
  {say}
</article>''')
ordered = []
for n in cards:
    if AFTER.get(n) in cards: continue
    ordered.append(cards[n]); ordered += [cards[m] for m in cards if AFTER.get(m) == n]
count = {k: sum(1 for s in SHOTS if s[4] == k) for k in LABEL}
needs = ''.join(f'<li><a href="#shot-{n}"><span class="num">{n}</span><span class="chip {st}">{LABEL[st]}</span><span class="ask">{e(a)}</span></a></li>' for n, st, a in sorted(NEEDS))
coming = ''.join(f'<li><a href="#shot-{n}"><span class="num">{n}</span><span class="chip working">{LABEL["working"]}</span><span class="ask">{e(a)}</span></a></li>' for n, a in COMING)
tally = ''.join(f'<span class="chip {k}">{count[k]} {LABEL[k].lower()}</span>' for k in ('done', 'working', 'pick', 'ok', 'check') if count[k])

# Puts back what was typed in the note boxes when a new version of the board reloads the page (the platform's own snippet, unchanged).
HOT = r"""<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>"""

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>First Light shot board</title>
<meta name="claude:search" content="A status board for the short film First Light. It shows only the shots still being worked on, in film order, each with pictures or a clip to play, its time in the film and a status chip: being worked on, waiting for a picture pick, or waiting for a yes to a render. Finished shots appear only as a count. Click a picture to see it large, and use the left and right arrow keys to flip through the pictures of that shot. A list at the top shows what is waiting on the director, and buttons on those cards send a yes or a pick to Claude. Every card has a box for a typed note to Claude, and one more box takes a note about the whole film. Dark page with picture cards, like a production tracker or shot list.">
<style>
:root {{
  /* one visual world: the film's night sky, with status carried by colour and by words. Layout: what is waiting on you first, then every shot in film order as picture cards. */
  --night: #0f141d; --panel: #171e2a; --line: #2a3446; --ink: #ece7dc; --dim: #98a2b3;
  --gold: #d8b56c;                       /* accent: titles and numbers */
  --done: #74b391; --working: #6ea8dc; --you: #f07f4f;   /* status only */
  --display: Georgia, "Iowan Old Style", "Times New Roman", serif;     /* fonts already on the device: nothing to download */
  --body: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  color-scheme: dark;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ margin: 0; background: var(--night); color: var(--ink); font: 400 16px/1.45 var(--body); }}
main {{ max-width: 1280px; margin: 0 auto; padding: 28px 20px 64px; display: flex; flex-direction: column; gap: 28px; }}
header {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 20px; border-bottom: 1px solid var(--line); padding-bottom: 16px; }}
h1 {{ font: 600 40px/1 var(--display); margin: 0; color: var(--gold); letter-spacing: .01em; }}
header .sub {{ color: var(--dim); font-size: 15px; }}
.tally {{ display: flex; flex-wrap: wrap; gap: 8px; margin-left: auto; }}
h2 {{ font: 600 13px/1 var(--body); letter-spacing: .12em; text-transform: uppercase; color: var(--dim); margin: 0 0 12px; }}
.chip {{ display: inline-flex; align-items: center; gap: 7px; padding: 4px 10px 4px 9px; border-radius: 999px; font: 600 12.5px/1.2 var(--body); white-space: nowrap; border: 1px solid currentColor; }}
.chip::before {{ content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }}
.chip.done {{ color: var(--done); }} .chip.working {{ color: var(--working); }}
.chip.pick, .chip.ok, .chip.check {{ color: var(--night); background: var(--you); border-color: var(--you); }}
.chip.pick::before, .chip.ok::before, .chip.check::before {{ background: var(--night); }}
.lists {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
.lists section {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 18px 18px 10px; }}
.lists section.you {{ border-color: var(--you); }}
.lists section.you h2 {{ color: var(--you); }}
.lists ul {{ list-style: none; margin: 0; padding: 0; }}
.lists li a {{ display: grid; grid-template-columns: 34px auto 1fr; align-items: center; gap: 10px; padding: 10px 0; border-top: 1px solid var(--line); color: inherit; text-decoration: none; }}
.lists li:first-child a {{ border-top: 0; }}
.lists li a:hover .ask, .lists li a:focus-visible .ask {{ text-decoration: underline; }}
.lists .ask {{ font-size: 16px; min-width: 0; }}
.num {{ font: 600 26px/1 var(--display); color: var(--gold); font-variant-numeric: tabular-nums; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }}
.card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; scroll-margin-top: 16px; }}
.card.wide {{ grid-column: 1 / -1; }}
.card.pick, .card.ok, .card.check {{ border-color: var(--you); }}
.card.working {{ border-color: var(--working); }}
.card:target {{ outline: 2px solid var(--gold); outline-offset: 2px; }}
.pics {{ display: grid; gap: 2px; background: var(--night); }}
.pics.n2 {{ grid-template-columns: repeat(2, 1fr); }} .pics.n3 {{ grid-template-columns: repeat(3, 1fr); }} .pics.n4 {{ grid-template-columns: repeat(4, 1fr); }} .pics.n5, .pics.n6 {{ grid-template-columns: repeat(3, 1fr); }}
figure {{ margin: 0; position: relative; min-width: 0; }}
img, video {{ display: block; width: 100%; max-width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; }}
video {{ background: #000; }}
figure:has(video) figcaption {{ pointer-events: none; }}
.zoom {{ display: block; width: 100%; padding: 0; border: 0; background: none; cursor: zoom-in; }}
.zoom:focus-visible {{ outline: 2px solid var(--gold); outline-offset: -2px; }}
#big {{ position: fixed; inset: 0; background: rgba(8, 11, 16, .96); display: none; flex-direction: column; align-items: center; justify-content: center; gap: 12px; padding: 16px; z-index: 10; }}
#big.on {{ display: flex; }}
#big img {{ width: min(100%, calc((100vh - 110px) * 16 / 9)); height: auto; aspect-ratio: 16 / 9; object-fit: contain; border-radius: 6px; cursor: zoom-out; }}
#big.wait #bname::after {{ content: " \00b7  sharper picture loading\2026"; color: var(--dim); }}
#bname {{ min-width: 18ch; text-align: center; font-size: 16px; }}
figcaption {{ position: absolute; left: 8px; top: 8px; background: rgba(15, 20, 29, .82); color: var(--ink); font: 600 12px/1 var(--body); padding: 5px 8px; border-radius: 5px; }}
.meta {{ display: grid; grid-template-columns: auto 1fr auto; align-items: baseline; gap: 4px 12px; padding: 12px 14px 4px; }}
.meta h3 {{ font: 500 17px/1.25 var(--body); margin: 0; text-wrap: balance; min-width: 0; }}
.meta .tc {{ color: var(--dim); font-size: 13px; font-variant-numeric: tabular-nums; }}
.meta .chip {{ grid-column: 2 / -1; justify-self: start; margin: 4px 0 8px; }}
.note {{ margin: 0; padding: 0 14px 14px; color: var(--dim); font-size: 14.5px; }}
.card.pick .note, .card.ok .note, .card.check .note, .card.working .note {{ color: var(--ink); }}
.log {{ margin: 0 14px 14px; padding: 10px 12px; border-left: 3px solid var(--line); background: rgba(255, 255, 255, .035); border-radius: 0 6px 6px 0; display: grid; gap: 6px; font-size: 14.5px; }}
.log p {{ margin: 0; }}
.log b {{ font-weight: 600; margin-right: 8px; }}
.log .you b {{ color: var(--you); }} .log .claude b {{ color: var(--working); }}
.recent {{ flex-basis: 100%; margin: 0; color: var(--done); font-size: 15px; }}
.acts.opts {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px; align-items: start; }}
.opt {{ border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--night); min-width: 0; }}
.opt .row {{ display: flex; align-items: center; gap: 8px; padding: 8px 10px; }}
.opt .name {{ flex: 1; min-width: 0; font-size: 14px; line-height: 1.3; }}
.opt .name b {{ font: 600 22px/1 var(--display); color: var(--gold); margin-right: 8px; }}
.act.mini {{ min-height: 36px; padding: 6px 12px; font-size: 14px; white-space: nowrap; }}
.opts .sent {{ grid-column: 1 / -1; }}
.acts.opts.few {{ grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); }}
.opt .row {{ flex-wrap: wrap; }}
.play {{ font: 600 14px/1.2 var(--body); min-height: 36px; padding: 6px 12px; border-radius: 8px; border: 1.5px solid var(--line); background: none; color: var(--ink); cursor: pointer; white-space: nowrap; }}
.play:hover {{ border-color: var(--dim); }}
.play:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 2px; }}
#bigv {{ position: fixed; inset: 0; z-index: 11; background: rgba(8, 11, 16, .97); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px; padding: 16px; }}
#bigv[hidden] {{ display: none; }}
#bigv video {{ width: min(100%, calc((100vh - 120px) * 16 / 9)); height: auto; border-radius: 6px; object-fit: contain; }}
.vbar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 10px; }}
#vname {{ min-width: 18ch; text-align: center; font-size: 16px; }}
.acts {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding: 0 14px 14px; }}
.act {{ font: 600 15px/1.2 var(--body); min-height: 44px; padding: 10px 18px; border-radius: 8px; border: 1.5px solid var(--you); cursor: pointer; }}
.act.go {{ background: var(--you); color: var(--night); }}
.act.alt {{ background: transparent; color: var(--you); }}
.act:hover:not(:disabled) {{ filter: brightness(1.12); }}
.act.alt:hover:not(:disabled) {{ background: rgba(240, 127, 79, .14); }}
.act:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 2px; }}
.act:disabled {{ cursor: default; opacity: .4; }}
.act.chosen:disabled {{ opacity: 1; background: var(--done); border-color: var(--done); color: var(--night); }}
.sent {{ flex-basis: 100%; margin: 0; font-size: 14.5px; color: var(--done); }}
.say {{ padding: 0 14px 14px; margin-top: auto; }}
.more {{ font: 500 13.5px/1.2 var(--body); min-height: 32px; padding: 6px 12px; border-radius: 999px; border: 1px solid var(--line); background: none; color: var(--dim); cursor: pointer; }}
.more:hover, .more[aria-expanded="true"] {{ color: var(--ink); border-color: var(--dim); }}
.more:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 2px; }}
.sayform {{ display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px 10px; align-items: end; }}
.sayform[hidden] {{ display: none; }}
.more + .sayform {{ margin-top: 10px; }}
.card.wide .sayform, .lists .sayform {{ grid-template-columns: minmax(0, 1fr) auto; }}
.sayform label {{ grid-column: 1 / -1; font-size: 14px; color: var(--dim); }}
.sayform textarea {{ font: 400 15px/1.4 var(--body); color: var(--ink); background: var(--night); border: 1px solid var(--line); border-radius: 8px; padding: 9px 11px; width: 100%; min-height: 44px; resize: vertical; }}
.sayform textarea:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 1px; }}
.sayform .send {{ justify-self: start; }}
.sayform .sent {{ grid-column: 1 / -1; }}
.lists section.tell {{ padding-bottom: 18px; }}
.sent:empty {{ display: none; }}
.sent.copy {{ color: var(--ink); }}
.sent .quote {{ display: block; margin-top: 6px; padding: 8px 10px; border: 1px solid var(--line); border-radius: 6px; background: var(--night); user-select: all; -webkit-user-select: all; }}
a:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 2px; border-radius: 4px; }}
@media (max-width: 620px) {{ h1 {{ font-size: 32px; }} .tally {{ margin-left: 0; }} .pics.n2, .pics.n3, .pics.n4, .pics.n5, .pics.n6 {{ grid-template-columns: 1fr; }} }}   /* phones: one picture or clip per row */
@media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} }}
</style>
</head>
<body>
<main>
<header>
  <h1>First Light</h1><span class="sub">Shot board, updated {UPDATED}. Film runs 3:38.</span>
  <div class="tally">{tally}</div>
  {''.join(f'<p class="recent">Just done: {e(x)}</p>' for x in RECENT)}
</header>
<div class="lists">
  <section class="you"><h2>Waiting on you</h2><ul>{needs}</ul></section>
  {'<section><h2>Coming to you next</h2><ul>'+coming+'</ul></section>' if coming else ''}
  {'<section><h2>Saved for the end</h2><ul>'+''.join(f'<li><span class="ask">{e(x)}</span></li>' for x in LATER)+'</ul></section>' if LATER else ''}
  <section class="tell"><h2>Anything else</h2>
    <form class="sayform" id="sayform-all" data-where="About the whole film"><label for="note-all">A note to Claude about the whole film, or a finished shot</label><textarea id="note-all" rows="2" maxlength="3000"></textarea>
    <button class="act alt send" type="submit" disabled>Send to Claude</button><p class="sent" role="status" aria-live="polite"></p></form>
  </section>
</div>
<section>
  <h2>Still in play</h2>
  <div class="grid">
{chr(10).join(ordered)}
  </div>
</section>
</main>
<div id="big" role="dialog" aria-modal="true" aria-label="A picture, shown large">
  <img alt="">
  <div class="vbar"><button type="button" class="play" id="bprev">&#9664; Previous</button><span id="bname" aria-live="polite"></span><button type="button" class="play" id="bnext">Next &#9654;</button><button type="button" class="play" id="bclose">Close</button></div>
</div>
<div id="bigv" hidden role="dialog" aria-modal="true" aria-label="A sunrise version, playing large">
  <video controls playsinline loop></video>
  <div class="vbar"><button type="button" class="play" id="vprev">&#9664; Previous</button><span id="vname" aria-live="polite"></span><button type="button" class="play" id="vnext">Next &#9654;</button>
  <button type="button" class="act go mini" id="vpick">Put this one in the film</button><button type="button" class="play" id="vclose">Close</button></div>
</div>
<script>
// A click on a picture shows it large. Left and right arrows (or Previous / Next) flip through the pictures of the same card.
const big = document.getElementById('big'), bimg = big.querySelector('img'), $b = i => document.getElementById(i); let from = null, pics = [], bi = 0;
const showPic = i => {{
  bi = (i + pics.length) % pics.length; const im = pics[bi].querySelector('img'); bimg.src = im.src; bimg.alt = im.alt;
  const f = im.dataset.full; big.classList.toggle('wait', !!f);
  if (f) {{ const pre = new Image(); pre.onload = () => {{ if (pics[bi].querySelector('img') === im) {{ bimg.src = f; big.classList.remove('wait'); }} }}; pre.onerror = () => big.classList.remove('wait'); pre.src = f; }}
  $b('bname').textContent = (pics[bi].dataset.cap || '') + (pics.length > 1 ? ' (' + (bi + 1) + ' of ' + pics.length + ')' : '');
  $b('bprev').hidden = $b('bnext').hidden = pics.length < 2;
}};
document.querySelectorAll('.zoom').forEach(b => b.addEventListener('click', () => {{
  from = b; pics = [...(b.closest('.card') || document).querySelectorAll('.zoom')]; big.classList.add('on'); showPic(pics.indexOf(b)); $b('bclose').focus();
}}));
const shut = () => {{ big.classList.remove('on'); if (from) from.focus(); }};
$b('bprev').addEventListener('click', () => showPic(bi - 1)); $b('bnext').addEventListener('click', () => showPic(bi + 1)); $b('bclose').addEventListener('click', shut);
big.addEventListener('click', e => {{ if (e.target === big || e.target === bimg) shut(); }});
addEventListener('keydown', e => {{
  if (!big.classList.contains('on')) return;
  if (e.key === 'Escape') shut(); else if (e.key === 'ArrowLeft') {{ e.preventDefault(); showPic(bi - 1); }} else if (e.key === 'ArrowRight') {{ e.preventDefault(); showPic(bi + 1); }}
}});

let tx = null, ty = 0;   // phones: swipe left or right in the large view to flip through the pictures
big.addEventListener('touchstart', e => {{ tx = e.touches.length === 1 ? e.touches[0].clientX : null; ty = e.touches[0].clientY; }}, {{ passive: true }});
big.addEventListener('touchend', e => {{
  if (tx === null || pics.length < 2) return; const dx = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty; tx = null;
  if (Math.abs(dx) > 45 && Math.abs(dx) > 1.5 * Math.abs(dy)) {{ e.preventDefault(); showPic(bi + (dx < 0 ? 1 : -1)); }}
}});

// The versions of a shot play large, one at a time. Previous and Next (or the arrow keys) swap versions at the same moment in the shot, to compare them.
const bigv = document.getElementById('bigv'), vv = bigv.querySelector('video'), plays = [...document.querySelectorAll('.play[data-vid]')], $v = i => document.getElementById(i); let vi = -1, vfrom = null;
const pickOf = b => b.parentElement.querySelector('.act');
const show = (i, keep) => {{
  const t = keep ? vv.currentTime : 0; vi = (i + plays.length) % plays.length; const b = plays[vi];
  vv.src = b.dataset.vid; $v('vname').textContent = b.dataset.name; $v('vpick').disabled = pickOf(b).disabled;
  vv.addEventListener('loadedmetadata', () => {{ if (t) vv.currentTime = Math.min(t, Math.max(0, vv.duration - .2)); vv.play().catch(() => {{}}); }}, {{ once: true }});
}};
const vshut = () => {{ vv.pause(); vv.removeAttribute('src'); vv.load(); bigv.hidden = true; if (vfrom) vfrom.focus(); }};
plays.forEach((b, i) => b.addEventListener('click', () => {{ vfrom = b; bigv.hidden = false; show(i, false); $v('vclose').focus(); }}));
$v('vprev').addEventListener('click', () => show(vi - 1, true)); $v('vnext').addEventListener('click', () => show(vi + 1, true)); $v('vclose').addEventListener('click', vshut);
$v('vpick').addEventListener('click', () => {{ const b = pickOf(plays[vi]); vshut(); b.click(); b.scrollIntoView({{ block: 'center' }}); }});
bigv.addEventListener('click', e => {{ if (e.target === bigv) vshut(); }});
addEventListener('keydown', e => {{ if (bigv.hidden) return; if (e.key === 'Escape') vshut(); else if (e.key === 'ArrowLeft') show(vi - 1, true); else if (e.key === 'ArrowRight') show(vi + 1, true); }});

// The answer buttons. A click sends the button's sentence to Claude as a comment on its card, which wakes the chat.
// Where that is not possible in this view, the sentence is copied instead, to paste in the chat.
let comments;   // undefined until we know; null where commenting from the page is not offered
if (window.claude && typeof window.claude.use === 'function') window.claude.use('comments').then(c => {{ comments = c; }}, () => {{ comments = null; }});
const tell = (row, msg, quote) => {{
  const o = row.querySelector('.sent'); o.textContent = msg; o.classList.toggle('copy', !!quote);
  if (quote) {{ const q = document.createElement('span'); q.className = 'quote'; q.textContent = quote; o.append(q); }}
}};
const send = async (el, text) => {{   // true once the sentence has gone to Claude
  if (!comments) return false;
  try {{
    if ((await comments.canSendToClaude()) !== 'available') return false;
    const anchor = await comments.anchorFor(el);
    await comments.sendToClaude({{ anchor, text }});
    return true;
  }} catch (err) {{ return false; }}
}};
const copyOut = async (row, text) => {{   // the way out when sending is not possible here
  let copied = false;
  try {{ await navigator.clipboard.writeText(text); copied = true; }} catch (err) {{ copied = false; }}
  tell(row, copied ? 'Copied. Paste it in the chat:' : 'Could not send from here. Copy this into the chat:', text);
}};
// Once an answer has gone, its card says so at once: the words appear on the card and its label changes. Claude then updates the card itself.
const echo = (card, text) => {{
  if (!card || !card.classList.contains('card')) return;
  let log = card.querySelector('.log');
  if (!log) {{ log = document.createElement('div'); log.className = 'log'; card.querySelector('.meta').after(log); }}
  const line = (cls, who, words) => {{ const p = document.createElement('p'), b = document.createElement('b'); p.className = cls; b.textContent = who; p.append(b, words); log.append(p); }};
  line('you', 'You, just now', text); line('claude', 'Claude', 'Got it. This card will update shortly.');
  const set = c => {{ if (c) {{ c.className = 'chip working'; c.textContent = 'Sent to Claude'; }} }};
  set(card.querySelector('.meta .chip')); card.classList.remove('pick', 'ok', 'check'); card.classList.add('working');
  const row = document.querySelector('.lists a[href="#' + card.id + '"]'); if (row) set(row.querySelector('.chip'));
}};
document.querySelectorAll('.acts .act').forEach(b => b.addEventListener('click', async () => {{
  const row = b.closest('.acts'), all = [...row.querySelectorAll('.act')], text = b.dataset.say;
  all.forEach(x => {{ x.disabled = true; }}); tell(row, 'Sending…');
  if (await send(b.closest('.card'), text)) {{ b.classList.add('chosen'); tell(row, 'Sent to Claude.'); echo(b.closest('.card'), text); return; }}
  all.forEach(x => {{ x.disabled = false; }});
  copyOut(row, text);
}}));

// The note boxes: the user's own typed words, sent the same way.
const openForm = f => {{ f.hidden = false; const m = document.querySelector('.more[aria-controls="' + f.id + '"]'); if (m) m.setAttribute('aria-expanded', 'true'); }};
document.querySelectorAll('.more').forEach(m => m.addEventListener('click', () => {{
  const f = document.getElementById(m.getAttribute('aria-controls'));
  if (f.hidden) {{ openForm(f); f.querySelector('textarea').focus(); }} else {{ f.hidden = true; m.setAttribute('aria-expanded', 'false'); }}
}}));
document.querySelectorAll('.sayform').forEach(f => {{
  const ta = f.querySelector('textarea'), go = f.querySelector('.send'); let busy = false;
  const sync = () => {{ go.disabled = busy || !ta.value.trim(); if (ta.value && f.hidden) openForm(f); }};
  ta.addEventListener('input', sync); ta.addEventListener('change', sync); sync();
  ta.addEventListener('keydown', e => {{ if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {{ e.preventDefault(); f.requestSubmit(); }} }});
  f.addEventListener('submit', async e => {{
    e.preventDefault(); const text = ta.value.trim(); if (!text || busy) return;
    busy = true; ta.readOnly = true; sync(); tell(f, 'Sending…');
    const ok = await send(f.closest('.card') || f.closest('section'), text);
    busy = false; ta.readOnly = false;
    if (ok) {{ ta.value = ''; ta.dispatchEvent(new Event('input', {{ bubbles: true }})); tell(f, 'Sent to Claude.'); echo(f.closest('.card'), text); return; }}
    sync(); copyOut(f, f.dataset.where + ': ' + text);
  }});
}});
</script>
{HOT}
</body>
</html>
'''
open(OUT+'/index.html', 'w').write(page)
print('wrote', OUT+'/index.html', len(page), 'bytes;', len(os.listdir(OUT+'/img')), 'pictures')
