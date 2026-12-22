#!/usr/bin/env python3
"""The shot board: one page that shows the shots of First Light still in play and what each needs from the user (finished shots are only counted).

  python3 prompts/board.py          -> status/index.html and status/img/*.jpg   (then publish the folder as the artifact)

Edit SHOTS and NEEDS below whenever something changes, run this again, and republish.
The board is the artifact with slug c9949bf4-705d-451d-bf36-cb22c5dd595f (republish everything in status/ to it).
The artifact declares the 'comments' capability: a button on a card sends its sentence to Claude as a comment, which wakes the chat.
"""
import shutil, os, subprocess, html
from PIL import Image
B = '/home/user/misc/storyboard'; OUT = B+'/status'; os.makedirs(OUT+'/img', exist_ok=True)
FILM = B+'/First_Light.mp4'; R = B+'/stills/r8'; R9 = B+'/stills/r9'; CL = B+'/clips/kling_l'
import time, json
os.environ['TZ'] = 'America/New_York'; time.tzset()
UPDATED = time.strftime('%-d %b, %-I:%M %p') + ' EST'
BUILD = time.strftime('%Y%m%d-%H%M%S')
# The user, 21 Dec, 6:34 PM EST: "don't play a sound notification if there's nothing for me to check. only play it when there's something new for me to check."
# So the chime no longer follows the build. Each card that is waiting on him gets a token made from what it shows; the sound plays only when a token appears that his browser has not seen.
import hashlib
WAITING = []
def waits(*parts): WAITING.append(hashlib.md5('|'.join(str(x) for x in parts).encode()).hexdigest()[:12])
def _sz(src):
    f = src[0] if isinstance(src, tuple) else src
    return os.path.getsize(f) if isinstance(f, str) and os.path.exists(f) else 0

# state: done | working (Claude is on it) | pick (the user chooses a picture) | ok (a paid render needs the user's yes) | check (the user looks at a result)
# (number, time in the film, seconds into the film for the thumbnail, title, state, one line, [(label, picture or .mp4 clip)] shown beside the film frame)
SHOTS = [
 (1, '0:05',   8, 'The boy wakes',              'done', '', []),
 (2, '0:15',  18, 'Out the door',               'done', '', []),
 (3, '0:26',  30, 'The village sets off',       'done', '', []),
 (4, '0:39',  43, 'The boy walks',              'done', '', []),
 (5, '0:51',  54, 'His mother and sister',      'done', 'New shot is in (21 Dec): one continuous take in place of the mother shot and the march shot: their feet in the crowd, his mother\u2019s arm round him, the rise, the wide view, the zoom.',
     []),
 (6, '1:01',  65, 'On his father\u2019s shoulders', 'done', 'Now the second half of shot 5\u2019s one take (21 Dec). Quiet walking sound is in.', []),
 (7, '1:14',  78, 'He senses it',               'done', '', []),
 (8, '1:25',  89, 'Black shapes',               'done', 'Wind in hair fixed.', []),
 (9, '1:36',  98, 'The torches go out',         'done', 'New torch dunk is in.', []),
 (10,'1:56', 120, 'Cold stone',                 'done', '', []),
 (11,'2:06', 131, 'Father points',              'done', 'Dawn light at half brightness is in.', []),
 (12,'2:19', 153.5, 'Light in his eyes',        'done', 'New shot is in (21 Dec): the light on his face from the first frame, two blinks, his pupils narrowing as the light grows.',
     []),
 (13,'2:34', 165, 'Sunrise',                    'done', 'New shot is in (21 Dec): four people shift their weight; the same sun and glow, without the line round the stones.',
     []),
 (14,'2:49', 173, 'His family in the sun',      'done', 'New family shot is in (19 Dec).', []),
 (15,'3:01', 187, 'Hands raised',              'done', 'New shot is in (20 Dec): arms rise from the sides into a wide V, with their faint shadows in the haze.', []),
 (16,'3:16', 200, 'His father',                 'done', 'New take is in (20 Dec): draft 4\u2019s movement and smile on the film\u2019s side-lit picture, steadied, the light growing.', []),
 (17,'3:26', 211, 'End card',                   'done', 'Credits updated (20 Dec): Kling 3.0, 4.0 & 4.5 Preview.', []),
]
# what the user is asked for: (shot, state, the ask). The board lists these in shot order.
# The latest cut of the film always plays from the top of the board (the user: "if you could always provide a link to the latest version of the film"): republish after every rebuild of the film.
NEEDS = [
]
COMING = [
]
# agreed, but to be done last, when nothing else will change (one line each)
LATER = []
# what was finished since the user last answered (one line each, shown under the title)
RECENT = []
CUTCOMING = []
# the money (the user, 21 Dec: "add ... a 'total spent' stat somewhere. it can be a small font."). An ESTIMATE: fal does not report what it charges. Worked out on 21 Dec from the record of
# video jobs (61 Kling 4.0 / 4.5 jobs with their lengths and prices, plus the edit passes, the motion-control take and the relight test), the lengths of the earlier clips on disk at
# their price per second, and the number of stills at about $0.03. Add every new paid render to the fix-round figure.
SPENT = [('this round of fixes, since 17 Dec', 108.92), ('the first cut, 7 to 17 Dec', 213.0), ('stills', 22.5)]
# the last exchange on a card: shot -> [('you' or 'claude', words)]. Updated every time the user clicks a button or sends a note.
LOG = {
 5:  [('you', 'Put the finished 23-second take in the film.'), ('claude', 'Done: it is in the film.')],
 12: [('you', 'Put the one with the pupils reacting in the film.'), ('claude', 'Done: it is in the film.')],
 13: [('you', 'It is right. Put it in the film.'), ('claude', 'Done: it is in the film.')],
 15: [('you', 'That was too many shadows when we included the stones, but let\u2019s go with the shadows from the arms.'), ('claude', 'Done: it is in the film. No new render was needed.')],
}
POSTER = {5: 14.0, 15: 12.0}   # (card 5's last clip is the march shot: its poster is taken at 8 s too)   # shot -> seconds into its clip for the still shown before it plays
FILMCLIP = {}   # shot -> (start in the film, seconds): the card's 'In the film' picture plays the whole shot as it is in the film now
AFTER = {}       # shot -> the shot whose card it follows on the board
# the buttons on a card: shot -> [(what the button says, the exact answer it sends to Claude)]. A paid render names its price in both.
ACTS = {
#5:  [('Run the 23-second draft, $1.13', 'Yes, run a 23-second draft of the mother shot (shot 5) as one take that replaces the mother shot and the march shot: feet, tilt up, the embrace and the look, the rise over the family, the very wide view, then the zoom in ending on the film\u2019s own last frame, on Kling 4.5 Preview, $1.13.'), ('Finish the corrected draft 4 instead, $2.96', 'Yes, the corrected mother draft (shot 5), draft 4 again with his father close and fully in frame, is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 12:21 AM EST
#5:  [('Run 4 again, corrected, $0.74', 'Yes, run a new 15-second draft of the mother shot (shot 5): draft 4 again with his father close and fully in frame, everybody walking to the last frame, and the mother and the boy looking as in draft 1, on Kling 4.5 Preview, $0.74.'), ('Also keep draft 1: finish it, $2.96', 'Yes, finish the mother draft 1 (shot 5), where the family sinks to the bottom edge, at full quality so that it is kept, $2.96.'), ('Draft 1 made longer instead: a 20-second take, $0.98', 'Yes, run a 20-second draft of the mother shot (shot 5): draft 1\u2019s wording, then the camera keeps rising until they drop out of the frame and zooms slightly toward the distant marchers, on Kling 4.5 Preview, $0.98.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#13: [('This is enough: finish it, $2.96', 'Yes, the sunrise draft (shot 13) to the new end picture, with four people shifting, is right. Finish it at full quality, $2.96.'), ('One more try: start picture only, $0.74', 'Yes, run a 15-second draft of the sunrise shot (shot 13) from the start picture only, with no end picture, so that the people are free to move, on Kling 4.5 Preview, $0.74.'), ('Leave the sunrise as it is', 'Shot 13, sunrise: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 1:07 AM EST
#5:  [('Finish this take and add the ending, $4.97', 'Yes, finish the 23-second mother take (shot 5) at full quality, $4.53, and then run a 9-second draft of the longer ending from its last frame (the zoom carrying on at the film\u2019s speed and panning left to the farthest torch in the centre of the frame), on Kling 4.5 Preview, $0.44: $4.97 in all.'), ('One new 32-second take instead, $1.57', 'Yes, run a new 32-second draft of the mother shot (shot 5) as one take: the same as the 23-second take, then the zoom carries on at the film\u2019s speed and pans left, ending with the farthest torch in the centre of the frame, on Kling 4.5 Preview, $1.57.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 1:24 AM EST
#5:  [('This is right: finish the ending, $1.77', 'Yes, the 32-second mother shot (shot 5) with the longer ending is right. Finish the 9-second ending at full quality, $1.77.'), ('Try the ending again, $0.44', 'Yes, run a new 9-second draft of the longer ending of the mother shot (shot 5) from the same last frame to the same end picture, on Kling 4.5 Preview, $0.44.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # dropped 21 Dec, 2:07 AM EST: the user wants the film's own ending
#5:  [('Put it in the film', 'Shot 5, his mother: put the 23-second full-quality take in the film, in place of the mother shot and the march shot.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # set aside 21 Dec, 2:13 AM EST: the user's note (the gap to the crowd; is it identical to the film?)
#5:  [('A: run the corrected draft, $1.13', 'Yes, run a new 23-second draft of the mother shot (shot 5): the same take from the new first frame with the family in the thick of the crowd, no empty ground when the camera rises, the wide view held, and the zoom starting 7 seconds before the end as in the film, on Kling 4.5 Preview, $1.13.'), ('B: put this version in the film', 'Shot 5, his mother: put version B in the film: the new take up to the look ahead (12 seconds), then a cut to the film\u2019s own march shot, untouched.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # 21 Dec, 3:06 AM EST: the user does not want the cut (B)
#5:  [('Run the corrected draft, $1.13', 'Yes, run a new 23-second draft of the mother shot (shot 5): the same take from the new first frame with the family in the thick of the crowd, no empty ground when the camera rises, the wide view held, and the zoom starting 7 seconds before the end as in the film, on Kling 4.5 Preview, $1.13.'), ('Use the take we have, as it is', 'Shot 5, his mother: put the 23-second full-quality take we have in the film as it is, in place of the mother shot and the march shot.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 3:08 AM EST
#5:  [('This draft is right: finish it, $4.53', 'Yes, the corrected 23-second mother draft (shot 5), with the family in the thick of the crowd, is right. Finish it at full quality, $4.53.'), ('Again, without her smile, $1.13', 'Yes, run a new 23-second draft of the mother shot (shot 5): the same again, with his mother not smiling and the zoom starting a second earlier, on Kling 4.5 Preview, $1.13.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 3:16 AM EST
#5:  [('Put it in the film', 'Shot 5, his mother: put the finished 23-second take, with the family in the thick of the crowd, in the film, in place of the mother shot and the march shot.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 3:26 AM EST
#12: [('Put the one with the pupils reacting in the film', 'Shot 12, light in his eyes: put the full-quality shot with the pupils reacting to the light in the film.'), ('Put it in the film as rendered', 'Shot 12, light in his eyes: put the full-quality shot in the film as rendered, without the pupil change.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 2:09 AM EST
#13: [('Put it in the film', 'Shot 13, sunrise: the full-quality shot with four people shifting, with the film\u2019s sun and glow and the line round the stones gone, is right. Put it in the film.'), ('Keep the film\u2019s shot, without the line', 'Shot 13, sunrise: keep the shot that is in the film, and take the line round the stones off it too.'), ('Keep the film as it is', 'Shot 13, sunrise: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 2:10 AM EST
#5:  [('Finish the take with this ending, $4.53', 'Yes, the 23-second mother take (shot 5) is right, with the zoom turning left at the end added in the edit. Finish the take at full quality, $4.53.'), ('A new draft with the move in it, $1.13', 'Yes, run a new 23-second draft of the mother shot (shot 5): the same take again, with the zoom turning left near the end toward the far end of the path, on Kling 4.5 Preview, $1.13.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#12: [('This draft is right: finish it, $2.96', 'Yes, the light-in-his-eyes draft (shot 12) with the light on his face from the first frame and two blinks is right. Finish it at full quality, $2.96.'), ('Run it again, $0.74', 'Yes, run a new 15-second draft of the light-in-his-eyes shot (shot 12): the same again, the light from the first frame and two blinks, on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 1:06 AM EST
#12: [('Run a draft with the light from the start, $0.74', 'Yes, run a new 15-second draft of the light-in-his-eyes shot (shot 12): the light already faintly on his face in the first frame and growing from the first second, as in the film, with two blinks at about 3 and 13 seconds, on Kling 4.5 Preview, $0.74.'), ('Finish the two-blink draft as it is, $2.96', 'Yes, the light-in-his-eyes draft (shot 12) with two blinks, at about 5 and 13 seconds, is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 12:46 AM EST
#13: [('Run a draft to the new end picture, $0.74', 'Yes, run a 15-second draft of the sunrise shot (shot 13) ending on the new end picture in which the people have shifted, on Kling 4.5 Preview, $0.74.'), ('Leave the sunrise as it is', 'Shot 13, sunrise: keep the shot as it is in the film.')],   # the first was clicked 21 Dec, 12:30 AM EST
#12: [('Run it again with two blinks, $0.74', 'Yes, run a new 15-second draft of the light-in-his-eyes shot (shot 12): the same as the last draft, with the boy blinking only twice, at about 3 and 13 seconds as in the film, on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],   # clicked 21 Dec, 12:23 AM EST
#12: [('Run it again without the red rings, $0.74', 'Yes, run a new 15-second draft of the light-in-his-eyes shot (shot 12) with the first warmth spread evenly over his brow and cheeks instead of red rings round his eyes, on Kling 4.5 Preview, $0.74.'), ('This draft is right: finish it, $2.96', 'Yes, the light-in-his-eyes draft (shot 12) with the soft light growing from deep red to gold is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],
#5:  [('Draft is right: finish it, $2.96', 'Yes, the mother draft N (shot 5), opening on his walking feet, is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#12: [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the light-in-his-eyes shot (shot 12) from the new start and end pictures (no warm light at first, then a thin line of sun widening into the band), on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],
#15: [('Run a draft with stone shadows, $0.74', 'Yes, run a 15-second draft of the hands-raised shot (shot 15) with the stones casting shadows in the haze too, on Kling 4.5 Preview, $0.74.'), ('Arms only is right: put it in the film', 'Shot 15, hands raised: the full-quality shot with the shadows in the haze is right. Put it in the film.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
#5:  [('Run the corrected draft, $0.74', 'Yes, run a corrected 15-second draft of the mother shot (shot 5): storyboard O with one mother only (the woman whose feet we see stays beside him, nobody enters the frame), on Kling 4.5 Preview, $0.74.'), ('This draft is fine: finish it, $2.96', 'Yes, the mother draft O (shot 5), opening on three pairs of walking feet, is right as it is. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#12: [('Run a draft to picture A, $0.74', 'Yes, run a 15-second draft of the light-in-his-eyes shot (shot 12) ending on picture A (softer edge), the light growing from deep red to gold on every face, on Kling 4.5 Preview, $0.74.'), ('Run a draft to picture B, $0.74', 'Yes, run a 15-second draft of the light-in-his-eyes shot (shot 12) ending on picture B (softest, no edge), the light growing from deep red to gold on every face, on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],
#15: [('It is right: put it in the film', 'Shot 15, hands raised: the full-quality shot with the shadows in the haze is right. Put it in the film.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
#5:  [('Run a new 15-second draft, $0.74', 'Yes, run a new 15-second draft of the mother shot (shot 5) following storyboard O (opening on three pairs of walking feet, his mother\u2019s too, tilting up to her), on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#12: [('Draft is right: finish it, $2.96', 'Yes, the light-in-his-eyes draft (shot 12), with the sun arriving as a thin line and widening into the band, is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],
#15: [('Finish the draft with shadows, $2.96', 'Yes, the hands-raised draft (shot 15) with the shadows of the arms in the haze is right. Finish it at full quality, $2.96.'), ('Finish the draft without shadows, $2.96', 'Yes, the hands-raised draft (shot 15) with the arms rising out from the sides is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
#5:  [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the mother shot (shot 5) following storyboard N (opening on his walking feet, tilting up to his mother joining them), on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#13: [('Leave the film as it is', 'Shot 13, sunrise: keep the shot as it is in the film, without the new render.'), ('Use the new render anyway', 'Shot 13, sunrise: put the new full-quality render in the film.')],
#5:  [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the mother shot (shot 5) following storyboard M (tighter, they look ahead, the camera rises), on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#15: [('Run the new draft, $0.74', 'Yes, run a new 15-second draft of the hands-raised shot (shot 15) with the arms rising out from the sides into a high wide V and staying there, on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
#5:  [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the mother shot (shot 5) following storyboard L (the family centred and closer, she comes to him, the camera rises), on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
#13: [('It feels right: put it in the film', 'Shot 13, sunrise: the full-quality render feels right. Put it in the film.'), ('Leave the film as it is', 'Shot 13, sunrise: keep the shot as it is in the film, without the new render.')],
#15: [('Draft is right: finish it, $2.96', 'Yes, the fixed hands-raised draft (shot 15) is right. Finish it at full quality, $2.96.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
#5:  [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the mother shot (shot 5) following storyboard K (the reverse of the shot before, she comes to him, the camera rises), on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
# 5:  [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the mother shot (shot 5) following storyboard J (she comes to him in the march, the camera rises), on Kling 4.5 Preview, $0.74.'), ('Storyboard it with the lift', 'Shot 5: storyboard J again with his father lifting him onto his shoulders as the camera rises.'), ('Keep the film as it is', 'Shot 5, his mother: keep the shot as it is in the film.')],
# 15: [('Run the fixed draft, $0.74', 'Yes, run a new 15-second draft of the hands-raised shot (shot 15) with the arms rising once to full stretch and staying there, on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
# 5:  [('E is right: finish it, $1.97', 'Yes, the mother draft E (shot 5) is right. Finish it at full quality, $1.97.'), ('E again: a new draft, $0.49', 'Yes, run a new 10-second draft of the mother shot (shot 5) following storyboard E, on Kling 4.5 Preview, $0.49.'), ('F: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) following storyboard F (she kisses his hair in mid-stride), on Kling 4.5 Preview, $0.49.'), ('G: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) following storyboard G (walking toward us, her fear shows over his head and she puts it away), on Kling 4.5 Preview, $0.49.'), ('H: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) following storyboard H (wide, she takes his hand and they come nearer), on Kling 4.5 Preview, $0.49.')],   # E was clicked on 20 Dec (its draft is running); the 'all four' button went with it
# 5:  [('Run both drafts, $0.98', 'Yes, run two 10-second drafts of the mother shot (shot 5), one from picture B (she kneels and ties his tunic) and one from picture D (she holds him and her fear shows), on Kling 4.5 Preview, $0.98 in all.'), ('Run B only, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) from picture B (she kneels and ties his tunic), on Kling 4.5 Preview, $0.49.'), ('Run D only, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) from picture D (she holds him and her fear shows), on Kling 4.5 Preview, $0.49.')],   # set aside while the walking options are made
# 5:  [('E: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) from picture E (seen from behind, her arm round his shoulders as they walk), on Kling 4.5 Preview, $0.49.'), ('F: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) from picture F (she kisses his hair in mid-stride), on Kling 4.5 Preview, $0.49.'), ('G: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) from picture G (walking toward us, her fear shows over his head), on Kling 4.5 Preview, $0.49.'), ('H: run a draft, $0.49', 'Yes, run a 10-second draft of the mother shot (shot 5) from picture H (wide, she takes his hand as they walk), on Kling 4.5 Preview, $0.49.')],
# 15: [('Run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the hands-raised shot (shot 15) from picture D with individuals only, on Kling 4.5 Preview, $0.74.'), ('Keep the film as it is', 'Shot 15, hands raised: keep the shot as it is in the film.')],
# 13: [('Whole shot at full quality, $4.23 to $4.71', 'Yes, run one pass of the whole sunrise shot (shot 13) on Kling 4.0 Video Editing to give the dark people and stones a hint of moonlit shape, 15 seconds at full quality, $4.23 to $4.71.'), ('Leave the shot as it is', 'Shot 13, sunrise: no moonlight, keep the shot as it is in the film.')],
# 12: [('Put it in the film', 'Shot 12, light in his eyes: put the version with the band spreading on the boy and on the people behind him in the film.'), ('Boy only: put that in the film', 'Shot 12, light in his eyes: put the version with the band spreading on the boy only in the film.'), ('Keep the film as it is', 'Shot 12, light in his eyes: keep the shot as it is in the film.')],   # answered: the first button
# 15: [('A: run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the hands-raised shot (shot 15) from picture A (the great arch three times the height of a person), on Kling 4.5 Preview, $0.74.'), ('B: run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the hands-raised shot (shot 15) from picture B (the great arch two and a half times the height of a person), on Kling 4.5 Preview, $0.74.'), ('C: run a 15-second draft, $0.74', 'Yes, run a 15-second draft of the hands-raised shot (shot 15) from picture C (picture B with the gap between the uprights as wide as in the film), on Kling 4.5 Preview, $0.74.')],
}
# versions of a shot to choose from, each with a still, a small moving copy and a button: shot -> [(number or '', name, still, small clip, what the button says, the exact answer it sends)]
# Shot 13: the moonlight laid on the whole moving shot in code (prompts/r9_grades.py moonmove). The small clips are made in the session scratch folder and copied to the board.
MOONSMALL = '/tmp/claude-0/s/493982551386/scratchpad/r9c/small'
TILES_MOON = {13: [('', 'The film as it is', R9+'/moon13_now.jpg', MOONSMALL+'/moon_h00.mp4', 'Keep the film as it is', 'Shot 13, sunrise: no moonlight, keep the shot as it is in the film.')]
            +[(str(3*a+b+1), f'{look}, {how}', R9+f'/moon13_{k}{st}.jpg', MOONSMALL+f'/moon_{k}{st}.mp4', f'Put {3*a+b+1} in the film', f'Shot 13, sunrise: put moonlight {3*a+b+1} ({look}, {how}) in the film.')
              for a, (k, look) in enumerate([('g', 'edge light from the left'), ('h', 'soft from behind us'), ('i', 'from above')]) for b, (st, how) in enumerate([('08', 'barely there'), ('16', 'a hint'), ('30', 'a little more')])]}
TILES = {}   # the nine moonlight options (TILES_MOON) were answered: the user picked 8
LABEL = {'done': 'Done', 'working': 'Claude is on it', 'pick': 'Your pick', 'ok': 'Needs your yes', 'check': 'Please check'}

# pictures shown as a close-up on the board: the part to show (the large view shows the same part)
LOOKBOX = (500, 160, 1700, 835)
CROPS = {}      # by the picture's label on the card
# LIGHT PAGE (the user is on a slow connection): the card shows a small picture (about 20 KB); the full picture is fetched only when it is opened large.
# Clips are small and nothing of a clip is fetched until Play is pressed. No web fonts.
HI = True   # the user is at home on a fast connection (20 Dec): sharp pictures and clips. Set to False for the light page again.
SMALL = (1280, 720) if HI else (640, 360); SMALLQ = 82 if HI else 60
BIGW, BIGH = (1920, 1080) if HI else (1280, 720)
def thumb(src, name, t=None, crop=None):
    os.makedirs(OUT+'/img/big', exist_ok=True); big = f'{OUT}/img/big/{name}.jpg'
    if t is not None:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', f'scale={BIGW}:{BIGH}', '-q:v', '2' if HI else '5', big], check=True)
    else:
        im = Image.open(src).convert('RGB')
        if crop: im = im.crop(crop)
        if abs(im.width/im.height-16/9) > 0.02:
            im.resize((2400, round(2400*im.height/im.width)), Image.LANCZOS).save(big, quality=85, optimize=True, progressive=True)
            sm = Image.new('RGB', SMALL, (0, 0, 0)); t = im.resize((SMALL[0], round(SMALL[0]*im.height/im.width)), Image.LANCZOS); sm.paste(t, (0, (SMALL[1]-t.height)//2))
            sm.save(f'{OUT}/img/{name}.jpg', quality=SMALLQ+10, optimize=True, progressive=True); return f'img/{name}.jpg'
        im.resize((2560, 1440) if HI and im.width >= 2560 else (BIGW, BIGH), Image.LANCZOS).save(big, quality=90 if HI else 80, optimize=True, progressive=True)
    Image.open(big).convert('RGB').resize(SMALL, Image.LANCZOS).save(f'{OUT}/img/{name}.jpg', quality=SMALLQ, optimize=True, progressive=True)
    return f'img/{name}.jpg'
def full(src): return src.replace('img/', 'img/big/', 1)

FINECLIPS = ['shot13_moon_i16']
def clip(src, name):
    # a small copy of a clip, to play on the board
    os.makedirs(OUT+'/vid', exist_ok=True); dst = f'{OUT}/vid/{name}.mp4'
    # which clip each copy was made from is remembered, so a copy is made again when its place on a card goes to another clip
    memo = os.path.dirname(os.path.abspath(__file__))+'/board_clips.json'; made = json.load(open(memo)) if os.path.exists(memo) else {}
    stale = made.get(name) != os.path.basename(src); made[name] = os.path.basename(src); json.dump(made, open(memo, 'w'), indent=0, sort_keys=True)
    if stale or not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        codec = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,pix_fmt', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
        if HI and codec == 'h264,yuv420p':   # the clip itself, untouched (only its sound left off): nothing is lost
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-an', '-c:v', 'copy', '-movflags', '+faststart', dst], check=True)
            if os.path.getsize(dst) > 30*2**20:   # the board takes files up to 32 MiB: a long clip is packed again at its own size, a little smaller
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
            return f'vid/{name}.mp4'
        fine = HI or any(k in src for k in FINECLIPS)   # a clip where a small fault (a flicker) is what is being checked: a sharper copy, about 1.5 MB
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-an', '-vf', 'scale=1280:-2,crop=1280:720' if fine else 'scale=640:-2,crop=640:360', '-c:v', 'libx264', '-crf', '21' if fine else '26', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
    return f'vid/{name}.mp4'

def filmclip(n, start, secs):
    # a small copy of one shot cut out of the film, to play on the board
    os.makedirs(OUT+'/vid', exist_ok=True); dst = f'{OUT}/vid/film{n:02d}.mp4'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(FILM):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(start), '-t', str(secs), '-i', FILM, '-an', '-vf', 'scale=1920:1080' if HI else 'scale=640:-2,crop=640:360', '-c:v', 'libx264', '-crf', '18' if HI else '26', '-preset', 'medium' if HI else 'slow',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], check=True)
    return f'vid/film{n:02d}.mp4'

def filmcopy():
    # the latest cut of the whole film, small (960x540, with sound), to play from the top of the board. Made again whenever the film is newer.
    dst = OUT+'/film.mp4'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(FILM):
        if HI:   # 1280x720 in two passes at the largest size the board takes for one file (32 MiB). Measured on the torch march: at this size 720p keeps more than 1080p does.
            log = '/tmp/claude-0/s/493982551386/scratchpad/plf'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', FILM, '-an', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-b:v', '1060k', '-preset', 'slow', '-pass', '1', '-passlogfile', log, '-f', 'null', '/dev/null'], check=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', FILM, '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-b:v', '1060k', '-preset', 'slow', '-pass', '2', '-passlogfile', log, '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', dst], check=True)
        else:
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', FILM, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '27', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', dst], check=True)
    when = subprocess.run(['git', '-C', B, 'log', '-1', '--format=%cd', '--date=format-local:%-d %b, %-I:%M %p', '--', 'First_Light.mp4'], capture_output=True, text=True,
                          env={**os.environ, 'TZ': 'America/New_York'}).stdout.strip()
    return 'film.mp4', thumb(FILM, 'film', 167), when, os.path.getsize(dst)/1e6
FILMSRC, FILMPOSTER, FILMWHEN, FILMMB = filmcopy()

e = html.escape
cards = {}
for n, tc, sec, title, state, note, extra in SHOTS:
    if state == 'done': continue   # finished shots stay off the board; only their count is shown
    pics = [('In the film' if extra else '', thumb(FILM, f's{n:02d}', sec), None)]
    if n in FILMCLIP:   # the whole shot as it is in the film now, to play beside the new draft
        st, ln = FILMCLIP[n]; tc2 = lambda x: f'{int(x)//60}:{int(x)%60:02d}'
        pics = [(f'In the film now, {tc2(st)} to {tc2(st+ln)} ({"" if HI else "small copy, "}no sound)', pics[0][1], filmclip(n, st, ln))]
    for k, (lab, p) in enumerate(extra):
        if p.endswith('.mp4'):   # a clip: it plays on the board, with a frame from it as the poster
            pics.append((lab, thumb(p, f's{n:02d}_x{k}', POSTER.get(n, 1.0)), clip(p, f'shot{n:02d}'+('' if k == 0 else f'_{k}'))))
        else:
            pics.append((lab, thumb(p, f's{n:02d}_x{k}', crop=CROPS.get(lab)), None))
    def fig(lab, src, vid):
        cap = "<figcaption>"+e(lab)+"</figcaption>" if lab else ""
        name = e(title)+(": "+e(lab) if lab else "")
        if vid:
            # a clip is shown as its poster with a play mark: a click opens it in the large view and plays it there from the start (the user: the small players were too tiny to watch)
            return f'<figure><button class="vopen" type="button" data-vid="{vid}" data-name="{e(lab) if lab else "In the film"}" aria-label="Play large: {name}"><img src="{src}" alt="{name}" width="640" height="360" loading="lazy" decoding="async"><span class="tri" aria-hidden="true"></span></button>{cap}</figure>'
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
    if n in TILES:   # versions of the shot to choose from: a tile each, with its still to open large, the moving version to play, and its button
        os.makedirs(OUT+'/vid', exist_ok=True); tiles = ''
        for k, (tn, tname, tstill, tsrc, tlab, tsay) in enumerate(TILES[n]):
            v = f'vid/s{n:02d}_t{k}.mp4'; im = thumb(tstill, f's{n:02d}_t{k}')
            if os.path.exists(tsrc) and (not os.path.exists(OUT+'/'+v) or os.path.getmtime(OUT+'/'+v) < os.path.getmtime(tsrc)): shutil.copyfile(tsrc, OUT+'/'+v)   # already board size
            assert os.path.exists(OUT+'/'+v), v
            tag = f'{tn}: {tname}' if tn else tname
            tiles += (f'<div class="opt{"" if tn else " first"}"><button class="zoom" type="button" data-cap="{e(tag)}" aria-label="Enlarge: {e(tag)}"><img src="{im}" data-full="{full(im)}" alt="{e(title)}: {e(tag)}" width="640" height="360" loading="lazy" decoding="async"></button>'
                      f'<div class="row"><span class="name">{f"<b>{tn}</b>" if tn else ""}{e(tname)}</span><button class="play" type="button" data-vid="{v}" data-name="{e(tag)}" aria-label="Play: {e(tag)}">&#9654; Play</button>'
                      f'<button class="act alt mini" type="button" data-say="{e(tsay)}">{e(tlab)}</button></div></div>')
        acts = f'<div class="acts opts three">{tiles}<p class="sent" role="status" aria-live="polite"></p></div>'
    # a box for a typed note to Claude: open on a card that is waiting on the user, behind a small button on the others
    key = num.lower(); what = 'the end card' if n == 17 else f'shot {n}'; waiting = state in ('pick', 'ok', 'check')
    if waiting: waits('shot', n, state, note, acts)
    ask = ('Or tell Claude something else about ' if acts else 'Your note to Claude about ')+what
    more = '' if waiting else f'<button class="more" type="button" aria-expanded="false" aria-controls="sayform-{key}">Note to Claude</button>'
    say = (f'<div class="say">{more}<form class="sayform" id="sayform-{key}" data-where="{e(what.capitalize())} ({e(title)})"{"" if waiting else " hidden"}>'
           f'<label for="note-{key}">{e(ask)}</label><textarea id="note-{key}" rows="2" maxlength="3000"></textarea>'
           f'<button class="act alt send" type="submit" disabled>Send to Claude</button><p class="sent" role="status" aria-live="polite"></p></form></div>')
    grid = n in TILES   # a card that is a grid of versions: full width, and no film frame above it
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
# ---- THE CUT REVIEW (21 Dec). The user: "Check every cut and note which one's seem badly discontinuous and suggest fixes by showing the current ending frame of the outgoing shot,
# and your suggested NEW incoming frame for the incoming shot." Every cut is listed with a verdict; the weak ones link to a fix card (A, B, C) with the frames and its buttons.
# (time of the cut, the two shots, verdict: fine | small | weak, a few words, the fix card it links to)
CUTLIST = [
 ('0:15', 'He wakes \u2192 out the door', 'fine', 'His look, then what he sees.', None),
 ('0:26', 'Out the door \u2192 the village', 'kept', 'Stays as it is: your call (the new shot 3 is dropped).', None),
 ('0:39', 'The village \u2192 the boy walks', 'kept', 'Stays as it is: your call. His torch appears here without our seeing him get it; it reads as time passing.', None),
 ('0:51', 'The boy walks \u2192 his mother', 'fine', 'Mended: his parents now walk beside him all through shot 4, so the cut to their feet from behind follows.', None),
 ('1:14', 'The march \u2192 he senses it', 'fine', 'Wide to close.', None),
 ('1:25', 'He senses it \u2192 black shapes', 'fine', 'His look, then what he sees.', None),
 ('1:36', 'Black shapes \u2192 the torches go out', 'small', 'They stand, then already kneel at the water. A small jump in time. I would leave it.', None),
 ('1:56', 'The torches go out \u2192 cold stone', 'fine', '', None),
 ('2:06', 'Cold stone \u2192 father points', 'fine', '', None),
 ('2:19', 'Father points \u2192 sunrise', 'fine', 'Mended by the swap: he points at the glow, and the sun rises.', None),
 ('2:34', 'Sunrise \u2192 light in his eyes', 'fine', 'Mended by the swap: the sun is up, and its light reaches his face.', None),
 ('2:49', 'Light in his eyes \u2192 his family in the sun', 'fine', '', None),
 ('3:01', 'His family \u2192 he takes it all in', 'fine', '', None),
 ('3:16', 'He takes it all in \u2192 his father', 'fine', '', None),
 ('3:26', 'His father \u2192 the credits', 'weak', 'Too abrupt as a hard cut: your call. Two dips to choose from.', 'g'),
]
CUTWORD = {'fine': 'Fine', 'small': 'Small', 'weak': 'Weak', 'kept': 'Kept'}
# a fix card: (letter, title, where in the film, state, the note, [(label, picture, or (poster source, seconds, clip))], [(button, the exact answer it sends)], the last exchange)
CUTFIX = [
 # 21 Dec, 4:48 PM EST, the user on the step-in draft (card D, now gone): "it's a little weird actually seeing them walk in like that at the start of the shot, it feels like they're
 # intimidating him. let's try changing the previous shot instead, the low angle shot of the boy walking with the stars above him. Have his father and mother slightly behind him so that
 # ... we are still fully focussed on him, but his parents are there just a little behind him, so that when we cut to the rear low angle shot of all their feet it doesn't seem odd."
 ('f', 'The mother take: his father\u2019s look, her hint of a smile', '0:51 to 1:14', 'ok',
  'Still to mend in the take that is in the film: his father\u2019s white hair and fur cape, and her smile, which you want as the barest hint. The take opens on the three pairs of feet, as now. '
  'The wording uses what the last two drafts taught: his father in long sleeves with darker hair, her smile only a softening. A new draft is a new take, so small things may shift. '
  'Draft $1.13; finishing it would be $4.53 more.',
  [('1:00. In the film now: white hair, fur cape', R9+'/cut_father_5.jpg'), ('2:49. Shot 14: how he should look', R9+'/cut_father_14.jpg'), ('The last draft: her smile was more than a hint', R9+'/join_smile.jpg')],
  [('Run a 23-second draft, $1.13', 'Yes, run a new 23-second draft of the mother take (shot 5), opening on the three pairs of feet as in the film, with his father in the plain long-sleeved tunic and darker hair, and his mother giving only the barest hint of a smile, on Kling 4.5 Preview, $1.13.')],
  []),
 # 22 Dec, 10:40 AM EST, the user in chat: "on retrospect, i think the cut from the last shot to the credits card is too abrupt. Show it to me as a dip to black and a dip to color
 # (and the color should be the same color of the sunlight that's shining on the father's face in the last shot). Show me a 2 second dip to black and a 2 second dip to color and I'll chose."
 # Made by prompts/ending_dip.py from the film itself: the dip is centred on the cut (his last second fades out, the card's first second comes up). Sunlight colour measured on his face: #ecb984.
 ('g', 'The ending: the last shot into the credits', '3:26', 'pick',
  'Two endings to choose from, each playing the whole last shot, the dip, then the whole credits card. Both dips last 2 seconds and sit across the cut, as an editor\u2019s dip does: '
  'his last second fades out, the card\u2019s first second comes up. The colour is measured from the brightest sunlit skin on his face in that last second: a warm gold. '
  'The film\u2019s length and sound stay the same. One thing to weigh: his smile forms at about 3:24, so it holds for a second and then fades with the dip. '
  'If you want it held longer, or the dip longer or shorter, say so in the box.',
  [('The two dips, frame by frame: black above, the sunlight colour below', R9+'/ending_dips.jpg'),
   ('Dip to black, 2 seconds', (B+'/clips/ctx/ending_dip_black.mp4', 9.6)), ('Dip to the sunlight colour, 2 seconds', (B+'/clips/ctx/ending_dip_sunlight.mp4', 9.6))],
  [('Use the dip to black', 'Ending: use the 2-second dip to black between the last shot and the credits, and rebuild the film. Free.'),
   ('Use the dip to colour', 'Ending: use the 2-second dip to the sunlight colour between the last shot and the credits, and rebuild the film. Free.')],
  [('you', 'The cut from the last shot to the credits card is too abrupt. Show me a 2 second dip to black and a 2 second dip to color and I\u2019ll choose.'), ('claude', 'Both are above.')]),
]
def cutfig(k, j, lab, src):
    cap = f'<figcaption>{e(lab)}</figcaption>'
    if isinstance(src, tuple):   # a clip with its sound: it opens in the large view and plays there
        cs, t = src; os.makedirs(OUT+'/vid', exist_ok=True); v = f'vid/cuts_{k}{j}.mp4'
        if not os.path.exists(OUT+'/'+v) or os.path.getmtime(OUT+'/'+v) < os.path.getmtime(cs): shutil.copyfile(cs, OUT+'/'+v)
        im = thumb(cs, f'cuts_{k}{j}', t)
        return f'<figure><button class="vopen" type="button" data-vid="{v}" data-name="{e(lab)}" aria-label="Play large: {e(lab)}"><img src="{im}" alt="{e(lab)}" width="640" height="360" loading="lazy" decoding="async"><span class="tri" aria-hidden="true"></span></button>{cap}</figure>'
    im = thumb(src, f'cuts_{k}{j}')
    return f'<figure><button class="zoom" type="button" data-cap="{e(lab)}" aria-label="Enlarge: {e(lab)}"><img src="{im}" data-full="{full(im)}" alt="{e(lab)}" width="640" height="360" loading="lazy" decoding="async"></button>{cap}</figure>'
# where each fix stands now: letter -> the fields of its card that have changed since it was first shown (state, note, figs, acts, log). Updated every time the user answers.
CUTNOW = {
 # 21 Dec, 4:55 PM EST, the user on the new frames of shot 4: "There should be a lot of people not just them. And the mother shouldn't be turned in the wrong direction", then
 # "Oh and the closer option is definitely better" (a pick, not a yes to a render: the closer frames are now the card's frames, with one draft button).
 # 5:00 PM EST: "In the first frame in the foreground there are people walking the wrong way. Remember we're in a march"
 # 5:18 PM EST: "the people shouldn't be so far behind him, and the parents should be evenly on either side of him and behind him, as they are in the last frame."
 # 5:35 PM EST, the user: "they're ridiculously close to him and the shot is so darn boring. why is the camera so far from him and not the great shot we already had. the size and position and angle of
 # the boy should be *identical* to how he is in the first frame of the current film. in that first frame ... there are two people on either side of him but they're walking or facing the wrong way.
 # simply make those the feet of the father (left) and mother (right) and we're done. we don't see the faces of the parents, and the continuity problem at the end of the shot will be solved *as long as*
 # those two pairs of feet on either side of the boy and close to the camera *stay in the shot* throughout. show me 4 versions of first frame and last frame of this new idea."
 # 5:50 PM EST: four versions shown (first frames s5b_s_1..4 = the best of eight edits of the film's frame, lined up on the film's boy; last frames s5b_e_1a, 2a, 3a, 4a).
 # 5:51 PM EST, the user on the four versions: "in the first frame of all versions someone is walking the wrong way. all feet should be walking the same direction as the boy is walking"
 # 5:58 PM EST: new first frames (s5c -> s5d, both parents from the front, the small villagers facing us) and their last frames; the four draft jobs point at them.
 # 6:03 PM EST: the user clicked card E's button for version 1 (verified: owner, from the page, the button's exact words): the 12-second draft, $0.59 (job boyR9n1).
 # 6:08 PM EST: draft N1 landed. Measured: no cut; the boy walks 1.4 to 1.7 steps a second (the film's shot 1.4 to 1.6), his parents 1.4 to 1.5; first frame = its picture (diff 2.5), last frame = its picture (2.9);
 # everyone walks toward the camera for the whole shot. Its record: finishable until 7:06 PM EST.
 # 6:13 PM EST, the user on draft N1: "lets see how it looks if the mom & dad's legs are in line with the boy (aka they are all walking side by side). the boy should be in the exact position he is already in,
 # simply move the parents legs so they are beside him instead of ahead. that will make a cleaner match to the next shot of the legs from behind." (He asked to see it: by his standing rule that is the yes for a draft.)
 # 6:23 PM EST: draft N5 (parents in line with him) landed. Measured: no cut (max change 8.6); first frame = its picture (diff 2.5), last frame = its picture (2.9);
 # pace readings unsteady, mostly 1.3 to 1.5 steps a second (the film's shot 1.4 to 1.6). Seen in the frames: the three abreast to the last frame, everyone walking toward the camera,
 # the feet in frame until about 7 s, no faces of the parents. Its record: finishable until 7:22 PM EST (draft N1 until 7:06 PM EST).
 # 6:32 PM EST: the user clicked "Finish draft 2 (side by side), $2.36" (verified: owner, from the page, the button's exact words). The finish starts when the mother drafts' run ends: two runs cannot share the state file.
 # 6:42 PM EST: the full-quality shot landed (shot04_r9_draftN5_full, 1888x1072, 289 frames). Against its draft: mean difference 2.3, max 2.6 (it follows the draft closely); no cut; first frame vs its picture 1.9, last 2.5.
 # 6:50 PM EST: shot 4 (his parents in line with him, shot04_r9_draftN5_full) is in the film. Card E is finished and off the board.
 # 21 Dec, 4:56 PM EST: the user clicked card F's button (twice; one draft): the 23-second draft, $1.13. Draft ZG landed 5:02 PM EST.
 # 5:20 PM EST, the user on draft ZG: "it's in slow motion for some reason, which is wrong. also mom and dad are waaaaaay tooooooo happpppy"
 # 5:35 PM EST: the user clicked card F's button: a new 23-second draft at a normal walking pace, both parents solemn, $1.13 (job motherR9zh). Draft ZH landed 5:40 PM EST.
 # 5:38 PM EST, the user in chat: "whenever you show me drafts of a shot, always include the shot before and the shot after as well because we need to see the new shot in context"
 # Measured on ZH: no cut; pace 1.45 to 1.55 steps a second (film 1.5 to 1.6; ZG 1.3); zoom starts about a second earlier than the film; last frame = the film's (diff 2.51); both parents solemn.
 # 5:51 PM EST, the user on draft ZH: "mom now has no smile, give her just a little bit more"; 5:52 PM EST: "give me 4 versions to choose from so we don't have to keep running these slow tests".
 # Notes, not a yes to spend: four drafts are prepared (jobs motherR9zi1..4) behind ONE button that names the price ($4.52).
 # 6:04 PM EST, the user (owner, from the page): "if i ask you to make something, like \"give me 4 versions...\" you should go ahead and run those without asking for permission because i gave you the
 # permission with that request." STANDING RULE from now on: when the user himself asks for something to be made, that request is the yes; run it and say what it costs as it starts.
 # (Things the user has not asked for, such as my own suggestions, still get a button with the price.)
 # 6:04 PM EST: the user clicked card F's button (verified: owner, from the page, the button's exact words): the four drafts, $4.52 (jobs motherR9zi1..4).
 # 6:15 PM EST: the four drafts ZI1 to ZI4 landed. Measured on each: no cut; family 1.57 to 1.62 steps a second, the march 1.41 to 1.62 (the film 1.5 to 1.6); last frame = the film's (diff 2.5, scale 0.9997).
 # Seen in the frames: 1 = mouth closed, the faintest softening; 2, 3 and 4 = a clear closed-mouth smile each (4 the broadest). His father solemn in all four. Their records: finishable until 7:10 PM EST.
 # 6:26 PM EST, the user on the four drafts: "we want more than 1 but less than the others (2, 3 and 4 are WAY too big a smile)". He states what he wants made: by his standing rule that is the yes.
 # Four new drafts between 1 and 2, worded without the word smile (every mention of a smile has given a clear one).
 # 6:38 PM EST: the four drafts ZJ1 to ZJ4 (A to D) landed. Measured on each: no cut; family 1.43 to 1.55 steps a second, the march 1.48 to 1.55 (the film 1.5 to 1.6); last frame = the film's (diff 2.5).
 # Seen in the frames: A = a small closed-mouth smile for about a second, clearly less than ZI2; B, C and D = as big as ZI2 to ZI4. His father solemn in all four. Records: finishable until 7:33 PM EST.
 # 6:49 PM EST, the user on the eight smile drafts: "Nothing really works. Let\u2019s skip the problem. Have the mom put her arm around the boy without looking at him."
 # He asks for it to be made: by his standing rule that is the yes. Two drafts ZK1 and ZK2, $1.13 each.
 # 7:04 PM EST: drafts ZK1 and ZK2 landed. Measured on each: no cut; family 1.55 to 1.64 steps a second, the march about 1.5 to 1.6 (the film 1.5 to 1.6); last frame = the film's (diff 2.5).
 # Seen in the frames: in both her arm comes round him at about 6.5 s and her head stays to the front (the back of her head, her braid). ZK1: the boy leans in; his father glances across, 8.5 to 9.5 s.
 # ZK2: the boy looks up at her, 7.5 to 8.5 s; his father looks ahead throughout. Their records: finishable until 8:03 PM EST.
 # 7:10 PM EST, the user: "Finish draft 1 but before you do I just want to check: does the boy\u2019s outfit match between the end of the previous shot and the start of this shot?"
 # Checked, and it does not quite: so draft 1 is NOT finished yet (his yes hung on the check). Two buttons: a new draft with the tunic matched (job motherR9zl1, prepared), or finish as it is.
 # 7:14 PM EST: he clicked "New draft, tunic matched, $1.13" (verified: owner, from the page, the button's exact words). Draft ZL1 started.
 # 7:20 PM EST: draft ZL1 landed. Measured: no cut (max change 7.1); family 1.57 steps a second, the march 1.5 to 1.64 (the film 1.5 to 1.6); last frame = the film's (diff 2.48).
 # Seen in the frames: his tunic now has the darker leather over his shoulders and the pale cord belt, as in shot 4; her arm comes round him at about 6.5 s, her head stays to the front;
 # his father glances across at about 9 s, then looks ahead. Its record: finishable until 8:19 PM EST.
 # 9:09 PM EST: he clicked "Finish the new draft, $4.53" (verified: owner, from the page, the button's exact words). The draft's own deadline was 8:19 PM: the model refused the finish
 # ("The provided id does not exist"). Nothing rendered, nothing added to SPENT. Lesson: a draft is gone after one hour; never quote the 14 days again.
 # 22 Dec, 10:34 AM EST: he clicked "Run again and finish if it passes, $5.66" (verified: owner, from the page, the button's exact words). Draft ZL2 started.
 # 22 Dec, 10:38 AM EST: draft ZL2 landed and passed every check named in his click: no cut (max change 7.8); family 1.57 steps a second, the march 1.48 to 1.57 (the film 1.5 to 1.6);
 # last frame = the film's (diff 2.49); his tunic with the darker leather yoke and pale cord belt; her arm round him from about 6 s, the back of her head to us throughout;
 # his father glances across at 7.5 to 8.5 s, solemn. So the finish was started at 10:42 AM ($4.53), well inside the draft's hour (until 11:37 AM).
 # 22 Dec, 10:44 AM EST: the full-quality take landed (shot05_r9_draftZL2_full.mp4, 1888x1072, 553 frames). Measured: no cut (max change 7.7); family 1.57 to 1.59 steps a second;
 # against its draft mean difference 2.7 (it follows the draft); first frame = the start picture (1.98). Seen in the frames: clean, as the draft. Waiting for his yes before it goes in the film.
 'f': dict(state='check', title='The mother take: her arm round him, her eyes ahead',
           note='The full-quality take, in context: the new shot 4, then the take, then shot 7. It follows the draft that passed: his tunic matches shot 4 (the darker leather over his shoulders, the pale cord belt), '
                'her arm comes round him about 6 seconds in (0:18 in the clip), her eyes stay on the way ahead, he leans against her, and his father glances across for a second, solemn. '
                'Then the rise over the family, the wide view and the slow zoom, as in the film now. Checked at full quality: no cut, the film\u2019s walking pace, sharp and clean. '
                'It is the same 23 seconds, so the film\u2019s length and sound stay the same. It is not in the film yet: that waits for your yes.',
           figs=[('His outfit and her arm, at full quality: shot 4 ends, then the new take', R9+'/zl2_full_outfit.jpg'),
                 ('The new take at full quality, in context', (B+'/clips/ctx/shot05_ZL2_full_in_context.mp4', 20.0))],
           acts=[('Put it in the film', 'Shot 5, his mother: put the full-quality take (her arm round him, her eyes ahead, his tunic matched to shot 4) in the film, in place of the take that is there now.')],
           log=[('you', 'Clicked: run again and finish if it passes, $5.66.'), ('claude', 'The draft passed; finished at full quality. The take is above.')]),
}
_F = ('k', 'title', 'tc', 'state', 'note', 'figs', 'acts', 'log')
CUTFIX = [tuple({**dict(zip(_F, c)), **CUTNOW.get(c[0], {})}[f] for f in _F) for c in CUTFIX]
waits('film', os.path.getsize(B+'/First_Light.mp4'))   # a new cut of the film is something new for the user to watch
cutcards = []
for k, title, tc, state, note, figs, acts, log in CUTFIX:
    K = k.upper(); waiting = state in ('pick', 'ok', 'check')
    if waiting: waits('cut', k, state, note, acts, [(lab, src, _sz(src)) for lab, src in figs])
    fg = ''.join(cutfig(k, j, lab, src) for j, (lab, src) in enumerate(figs))
    lg = '<div class="log">'+''.join(f'<p class="{w}"><b>{"You" if w == "you" else "Claude"}</b>{e(t)}</p>' for w, t in log)+'</div>' if log else ''
    ac = ('<div class="acts">'+''.join(f'<button class="act {"go" if j == 0 else "alt"}" type="button" data-say="{e(say)}">{e(lab)}</button>' for j, (lab, say) in enumerate(acts))
          +'<p class="sent" role="status" aria-live="polite"></p></div>') if acts else ''
    more = '' if waiting else f'<button class="more" type="button" aria-expanded="false" aria-controls="sayform-cuts{k}">Note to Claude</button>'
    say = (f'<div class="say">{more}<form class="sayform" id="sayform-cuts{k}" data-where="Cuts, fix {K} ({e(title)})"{"" if waiting else " hidden"}>'
           f'<label for="note-cuts{k}">{"Or tell Claude something else about fix " if acts else "Your note to Claude about fix "}{K}</label><textarea id="note-cuts{k}" rows="2" maxlength="3000"></textarea>'
           f'<button class="act alt send" type="submit" disabled>Send to Claude</button><p class="sent" role="status" aria-live="polite"></p></form></div>')
    cutcards.append(f'<article class="card {state} wide" id="cuts-{k}">\n  <div class="pics n{len(figs)}">{fg}</div>\n'
                    f'  <div class="meta"><span class="num">{K}</span><h3>{e(title)}</h3><span class="tc">{tc}</span><span class="chip {state}">{LABEL[state]}</span></div>\n'
                    f'  {lg}\n  <p class="note">{e(note)}</p>\n  {ac}\n  {say}\n</article>')
def cutrow(tc, names, verdict, words, fix):
    inner = f'<span class="num">{tc}</span><span class="chip {verdict}">{CUTWORD[verdict]}</span><span class="ask"><b>{e(names)}.</b> {e(words)}</span>'
    return f'<li><a href="#cuts-{fix}">{inner}</a></li>' if fix else f'<li><a class="plain">{inner}</a></li>'
cutlist = ''.join(cutrow(*c) for c in CUTLIST)
cutneeds = ''.join(f'<li><a href="#cuts-{k}"><span class="num">{k.upper()}</span><span class="chip {state}">{LABEL[state]}</span><span class="ask">Cuts: {e(title)} ({tc}).</span></a></li>'
                   for k, title, tc, state, note, figs, acts, log in CUTFIX if state in ('pick', 'ok', 'check'))
needs = ''.join(f'<li><a href="#shot-{"end" if n == 17 else n}"><span class="num">{"End" if n == 17 else n}</span><span class="chip {st}">{LABEL[st]}</span><span class="ask">{e(a)}</span></a></li>' for n, st, a in sorted(NEEDS))
coming = ''.join(f'<li><a href="#{"cuts" if n == "cuts" else "shot-end" if n == 17 else f"shot-{n}"}"><span class="num">{"Cuts" if n == "cuts" else "End" if n == 17 else n}</span><span class="chip working">{LABEL["working"]}</span><span class="ask">{e(a)}</span></a></li>' for n, a in COMING)
coming += ''.join(f'<li><a href="#cuts-{k}"><span class="num">{k.upper()}</span><span class="chip working">{LABEL["working"]}</span><span class="ask">{e(a)}</span></a></li>' for k, a in CUTCOMING)
tally = ''.join(f'<span class="chip {k}">{count[k]} {LABEL[k].lower()}</span>' for k in ('done', 'working', 'pick', 'ok', 'check') if count[k])

# Puts back what was typed in the note boxes when a new version of the board reloads the page (the platform's own snippet, unchanged).
# Three soft notes play only when a card has something new for the user to check (he asked: no sound when there is nothing to check).
# (A browser may refuse sound until the page has been clicked. Nothing else depends on this.)
CHIME = r"""<script>
(() => {
  const NOW = __WAITING__, KEY = 'first-light-board-waiting';   // one token per card that is waiting on you
  let seen = [];
  try { seen = JSON.parse(localStorage.getItem(KEY) || '[]'); localStorage.setItem(KEY, JSON.stringify(NOW)); } catch (e) {}
  const fresh = NOW.some(x => !seen.includes(x));   // something to check that this browser has not shown yet
  document.documentElement.dataset.newToCheck = String(fresh);
  if (!fresh) return;                              // nothing new for you to check: no sound
  try {
    const A = new (window.AudioContext || window.webkitAudioContext)();
    const ring = () => [[880, 0], [1174.66, 0.2], [1318.5, 0.4]].forEach(([f, t]) => {
      const o = A.createOscillator(), g = A.createGain(), t0 = A.currentTime + t;
      o.type = 'sine'; o.frequency.value = f;
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.2, t0 + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.9);
      o.connect(g); g.connect(A.destination); o.start(t0); o.stop(t0 + 1);
    });
    if (A.state === 'running') ring();
    else { let late = false; setTimeout(() => { late = true; if (A.state !== 'running') A.close(); }, 2500); A.resume().then(() => { if (!late) ring(); }, () => {}); }
  } catch (e) {}
})();
</script>""".replace('__WAITING__', json.dumps(WAITING))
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
.chip.fine {{ color: var(--done); }} .chip.small, .chip.kept {{ color: var(--dim); }} .chip.weak {{ color: var(--night); background: var(--you); border-color: var(--you); }} .chip.weak::before {{ background: var(--night); }}
.cutsec {{ display: block; margin-top: 20px; }} .cutlist ul {{ columns: 2 420px; column-gap: 32px; }} .cutlist li {{ break-inside: avoid; }}
.cutlist li a {{ grid-template-columns: 46px 62px 1fr; align-items: start; border-top: 1px solid var(--line); }} .lists .cutlist li:first-child a {{ border-top: 1px solid var(--line); }}
.cutlist .num {{ font-size: 19px; padding-top: 3px; }} .cutlist .ask {{ font-size: 15px; }} .cutlist .ask b {{ font-weight: 600; }} .cutlist .chip {{ justify-self: start; }}
.lists li a.plain:hover .ask {{ text-decoration: none; }}
.num {{ font: 600 26px/1 var(--display); color: var(--gold); font-variant-numeric: tabular-nums; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }}
.card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; scroll-margin-top: 16px; }}
.card.wide {{ grid-column: 1 / -1; }}
.card.pick, .card.ok, .card.check {{ border-color: var(--you); }}
.card.working {{ border-color: var(--working); }}
.card:target {{ outline: 2px solid var(--gold); outline-offset: 2px; }}
.pics {{ display: grid; gap: 2px; background: var(--night); }}
.pics.n2 {{ grid-template-columns: repeat(2, 1fr); }} .pics.n3 {{ grid-template-columns: repeat(3, 1fr); }} .pics.n4 {{ grid-template-columns: repeat(4, 1fr); }} .pics.n5, .pics.n6, .pics.n7, .pics.n8, .pics.n9 {{ grid-template-columns: repeat(3, 1fr); }}
#cuts-f .pics.n5 {{ grid-template-columns: repeat(2, 1fr); }} #cuts-f .pics.n5 figure:first-child {{ grid-column: span 2; }} #cuts-f .pics.n3 {{ grid-template-columns: repeat(2, 1fr); }} #cuts-f .pics.n3 figure:first-child {{ grid-column: span 2; }} #cuts-f .pics.n2 {{ grid-template-columns: 1fr; }} #cuts-g .pics.n3 {{ grid-template-columns: repeat(2, 1fr); }} #cuts-g .pics.n3 figure:first-child {{ grid-column: span 2; }}   /* the comparison picture on top, then the four drafts two by two */
.pics.n10 {{ grid-template-columns: repeat(4, 1fr); }} .pics.n10 figure:nth-child(-n+2) {{ grid-column: span 2; }}   /* the frame before and the frame after on top, then two rows of four */
.pics.n11 {{ grid-template-columns: repeat(6, 1fr); }} .pics.n11 figure {{ grid-column: span 2; }} .pics.n11 figure:nth-child(-n+2) {{ grid-column: span 3; }}   /* two on top, then three rows of three */
figure {{ margin: 0; position: relative; min-width: 0; }}
img, video {{ display: block; width: 100%; max-width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; }}
video {{ background: #000; }}
figure:has(.vopen) figcaption {{ pointer-events: none; }}
.vopen {{ position: relative; display: block; width: 100%; padding: 0; border: 0; background: none; cursor: pointer; }}
.vopen:focus-visible {{ outline: 2px solid var(--gold); outline-offset: -2px; }}
.vopen .tri {{ position: absolute; left: 50%; top: 50%; width: 56px; height: 56px; margin: -28px 0 0 -28px; border-radius: 50%; background: rgba(15, 20, 29, .78); border: 1.5px solid rgba(255, 255, 255, .75); }}
.vopen .tri::after {{ content: ""; position: absolute; left: 21px; top: 15px; border-style: solid; border-width: 12px 0 12px 19px; border-color: transparent transparent transparent #fff; }}
.vopen:hover .tri {{ background: rgba(15, 20, 29, .95); }}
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
.spent {{ flex-basis: 100%; margin: 0; color: var(--dim); font-size: 12.5px; }}
.acts.opts {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px; align-items: start; }}
.opt {{ border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--night); min-width: 0; }}
.opt .row {{ display: flex; align-items: center; gap: 8px; padding: 8px 10px; }}
.opt .name {{ flex: 1; min-width: 0; font-size: 14px; line-height: 1.3; }}
.opt .name b {{ font: 600 22px/1 var(--display); color: var(--gold); margin-right: 8px; }}
.act.mini {{ min-height: 36px; padding: 6px 12px; font-size: 14px; white-space: nowrap; }}
.opts .sent {{ grid-column: 1 / -1; }}
.acts.opts.few {{ grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); }}
.acts.opts.three {{ grid-template-columns: repeat(3, 1fr); }} .opts.three .opt.first {{ grid-column: 2; }} .opts.three .opt.first + .opt {{ grid-column: 1; }}   /* the film as it is on top, then three rows of three */
@media (max-width: 620px) {{ .acts.opts.three {{ grid-template-columns: 1fr; }} .opts.three .opt.first, .opts.three .opt.first + .opt {{ grid-column: auto; }} }}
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
.lists section.film {{ padding-bottom: 14px; }} .lists section.film figure {{ margin: 0; border-radius: 6px; overflow: hidden; }} .lists section.film p {{ margin: 10px 0 0; color: var(--dim); font-size: 14px; }}
.sent:empty {{ display: none; }}
.sent.copy {{ color: var(--ink); }}
.sent .quote {{ display: block; margin-top: 6px; padding: 8px 10px; border: 1px solid var(--line); border-radius: 6px; background: var(--night); user-select: all; -webkit-user-select: all; }}
a:focus-visible {{ outline: 2px solid var(--gold); outline-offset: 2px; border-radius: 4px; }}
@media (max-width: 620px) {{ h1 {{ font-size: 32px; }} .tally {{ margin-left: 0; }} .pics.n2, .pics.n3, .pics.n4, .pics.n5, .pics.n6, .pics.n7, .pics.n8, .pics.n9, .pics.n10, .pics.n11 {{ grid-template-columns: 1fr; }} .pics.n11 figure, .pics.n11 figure:nth-child(-n+2), .pics.n10 figure:nth-child(-n+2) {{ grid-column: auto; }} #cuts-f .pics.n5, #cuts-f .pics.n3, #cuts-g .pics.n3 {{ grid-template-columns: 1fr; }} #cuts-f .pics.n5 figure:first-child, #cuts-f .pics.n3 figure:first-child, #cuts-g .pics.n3 figure:first-child {{ grid-column: auto; }} }}   /* phones: one picture or clip per row */
@media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} }}
</style>
</head>
<body>
<main>
<header>
  <h1>First Light</h1><span class="sub">Shot board, updated {UPDATED}. Film runs 3:38.</span>
  <div class="tally">{tally}</div>
  {''.join(f'<p class="recent">Just done: {e(x)}</p>' for x in RECENT)}
  <p class="spent">Spent so far: about ${round(sum(v for _, v in SPENT), -1):.0f}. My estimate: {', '.join(f'${v:.0f} on {e(k)}' for k, v in SPENT)}. Your fal.ai billing page has the exact figure.</p>
</header>
<div class="lists">
  <section class="film"><h2>The film, latest cut</h2>
    <figure><button class="vopen" type="button" data-vid="{FILMSRC}" data-name="First Light, the latest cut" aria-label="Play large: First Light, the latest cut of the whole film"><img src="{FILMPOSTER}" alt="First Light, the latest cut of the whole film" width="640" height="360"><span class="tri" aria-hidden="true"></span></button></figure>
    <p>Cut of {e(FILMWHEN)} EST. 3:38, with sound. {'720p' if HI else 'Small copy'}, {FILMMB:.0f} MB{', the largest the board can hold; the full-quality film is the file First_Light.mp4 in the project' if HI else ''}: nothing loads until you press Play. It opens large and starts from the beginning.</p>
  </section>
  <section class="you"><h2>Waiting on you</h2><ul>{cutneeds}{needs or ('' if cutneeds else '<li><span class="ask">Nothing right now. Claude is working on the shots below.</span></li>' if coming else '<li><span class="ask">Nothing. Every shot is in the film.</span></li>')}</ul></section>
  {'<section><h2>Coming to you next</h2><ul>'+coming+'</ul></section>' if coming else ''}
  {'<section><h2>Saved for the end</h2><ul>'+''.join(f'<li><span class="ask">{e(x)}</span></li>' for x in LATER)+'</ul></section>' if LATER else ''}
</div>
<section class="lists cutsec" id="cuts"><section class="cutlist"><h2>Every cut, checked</h2><ul>{cutlist}</ul></section></section>
<section>
  <h2>The fixes</h2>
  <div class="grid">
{chr(10).join(cutcards)}
  </div>
</section>
<section>
  {'<h2>Still in play</h2>' if cards else ''}
  <div class="grid">
{chr(10).join(ordered)}
  </div>
</section>
</main>
<div id="big" role="dialog" aria-modal="true" aria-label="A picture, shown large">
  <img alt="">
  <div class="vbar"><button type="button" class="play" id="bprev">&#9664; Previous</button><span id="bname" aria-live="polite"></span><button type="button" class="play" id="bnext">Next &#9654;</button><button type="button" class="play" id="bclose">Close</button></div>
</div>
<div id="bigv" hidden role="dialog" aria-modal="true" aria-label="A version of the shot, playing large">
  <video controls playsinline loop></video>
  <div class="vbar"><button type="button" class="play" id="vprev">&#9664; Previous</button><span id="vname" aria-live="polite"></span><button type="button" class="play" id="vnext">Next &#9654;</button>
  <button type="button" class="act go mini" id="vpick">Put this one in the film</button><button type="button" class="play" id="vfull">Full screen</button><button type="button" class="play" id="vclose">Close</button></div>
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
const bigv = document.getElementById('bigv'), vv = bigv.querySelector('video'), plays = [...document.querySelectorAll('.play[data-vid], .vopen[data-vid]')], $v = i => document.getElementById(i); let vi = -1, vfrom = null, grp = [];
// .vopen: a clip on a card, or the film. It opens here and plays from the start; Previous and Next go through the clips of the same card, each from its beginning.
const isClip = b => b.classList.contains('vopen'), pickOf = b => isClip(b) ? null : b.parentElement.querySelector('.act');
const show = (i, keep) => {{
  const t = keep ? vv.currentTime : 0; vi = (i + grp.length) % grp.length; const b = grp[vi], pk = pickOf(b);
  vv.src = b.dataset.vid; vv.loop = !b.closest('section.film'); $v('vname').textContent = b.dataset.name + (grp.length > 1 ? ' (' + (vi + 1) + ' of ' + grp.length + ')' : '');
  $v('vpick').hidden = !pk; if (pk) {{ $v('vpick').disabled = pk.disabled; $v('vpick').textContent = pk.textContent; }}
  $v('vprev').hidden = $v('vnext').hidden = grp.length < 2;
  vv.addEventListener('loadedmetadata', () => {{ if (t) vv.currentTime = Math.min(t, Math.max(0, vv.duration - .2)); vv.play().catch(() => {{}}); }}, {{ once: true }});
}};
const vshut = () => {{ if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {{}}); vv.pause(); vv.removeAttribute('src'); vv.load(); bigv.hidden = true; if (vfrom) vfrom.focus(); }};
const home = b => b.closest('.card, section.film'), same = () => !isClip(grp[0]);   // the versions of a shot swap at the same moment; clips start at their beginning
plays.forEach(b => b.addEventListener('click', () => {{
  vfrom = b; grp = isClip(b) ? plays.filter(x => isClip(x) && home(x) === home(b)) : plays.filter(x => !isClip(x));
  bigv.hidden = false; show(grp.indexOf(b), false); $v('vclose').focus();
}}));
$v('vprev').addEventListener('click', () => show(vi - 1, same())); $v('vnext').addEventListener('click', () => show(vi + 1, same())); $v('vclose').addEventListener('click', vshut);
$v('vpick').addEventListener('click', () => {{ const b = pickOf(grp[vi]); if (!b) return; vshut(); b.click(); b.scrollIntoView({{ block: 'center' }}); }});
$v('vfull').addEventListener('click', () => {{   // the whole screen, available before and during play
  const f = vv.requestFullscreen || vv.webkitRequestFullscreen;
  try {{ if (f) {{ const r = f.call(vv); if (r && r.catch) r.catch(() => {{}}); }} else if (vv.webkitEnterFullscreen) vv.webkitEnterFullscreen(); }} catch (err) {{}}
}});
bigv.addEventListener('click', e => {{ if (e.target === bigv) vshut(); }});
addEventListener('keydown', e => {{ if (bigv.hidden) return; if (e.key === 'Escape') vshut(); else if (grp.length < 2) return; else if (e.key === 'ArrowLeft') show(vi - 1, same()); else if (e.key === 'ArrowRight') show(vi + 1, same()); }});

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
{CHIME}
{HOT}
</body>
</html>
'''
open(OUT+'/index.html', 'w').write(page)
print('wrote', OUT+'/index.html', len(page), 'bytes;', len(os.listdir(OUT+'/img')), 'pictures')
