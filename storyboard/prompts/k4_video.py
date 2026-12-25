# Renders on the newer video model (Kling 4.0 image-to-video), which makes ONE take of up to 30 seconds
# and accepts a start picture, an end picture and pictures in between.
# Usage: python3 k4_video.py <job> [<job> ...]
#        python3 k4_video.py finish <draft job>     (turns an approved cheap draft into the full-quality clip)
# A job marked draft=True runs on Kling 4.5 Preview in its cheap low-resolution Draft Mode (start and end picture only, no pictures in between).
# The draft comes back with a draft id, kept in the session scratch folder (not in the project); 'finish' sends that id back and gets the same take at full quality.
# The documentation says a draft can be finished within 14 days, but the first draft came back stamped to expire ONE HOUR after it was made, so finish promptly.
# A job with edit=<clip> does not make a new take: it sends an existing clip to the video-editing model (Kling 4.0 Video Editing), which changes only what the words ask for.
# Each job writes clips/kling_l/<out>.mp4 (and the words used as <out>.txt). It never touches a clip that is in the film.
# This model has no "negative prompt" and no sound switch, so everything it must not do is written into the words.
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'; EP='kling/v4/image-to-video'; EP45='kling/v4.5-preview/image-to-video'; FIN='kling/v4.5-preview/draft-to-video'; EPE='kling/v4/video-to-video/edit'
EPR='kling/v4/flash/reference-to-video'   # Kling 4.0 Flash, 720p: a reference clip gives the movement, a start picture gives the first frame ($0.063 a second of reference plus result)
EPM='fal-ai/kling-video/v3/pro/motion-control'   # Kling 3.0 Motion Control: the picture gives the man, the light and the frame; a reference clip gives the movement ($0.168 a second)
STYLE=(" STYLE: documentary footage on grainy 16mm film. One single continuous unbroken take with no cut. The camera is on a heavy tripod, completely static and locked off for the whole shot: "
       "no pan, no tilt, no zoom, no push in, no pull back, no drift, no shake. Real-time natural motion, never slow motion and never sped up. Neolithic Britain 2500 BC, deep night. "
       "The people are weathered, grave and unsmiling, hushed and reverent, like a congregation at a rite. Nobody speaks, nobody smiles, nobody looks at the camera. "
       "The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unlit, unchanged and motionless from the first frame to the last. "
       "Faces, hair and hide clothes stay the same people throughout. No music, no voices, no text.")
# The torch shot as one take: the dunk, the darkness, the shared lift of the faces, the shared rise.
TORCH=("The people kneel in a row at the edge of the black water, holding their burning torches just above it. For the first moments they hold perfectly still. "
       "Then, all together in one single shared movement, they lower the torches head-first into the water and hold them under. "
       "The fire goes out the way real fire does in water: the flames shrink and vanish as they go under, with a burst of steam and grey smoke, and the orange light on the faces and the water dies away "
       "until only faint cold blue starlight is left. Realistic, natural, physical. After that there is no fire, no flame, no ember and no glow anywhere, and nothing relights. "
       "Then nothing moves for a long time: the people stay exactly as they are, kneeling, heads bowed over the dark water, hands on the dead torches, as still as people at prayer, "
       "while the last smoke drifts away and the ripples die and the water goes smooth like black glass. Nobody stirs the water, nobody lifts or moves a torch, nobody sits back, nobody shifts or fidgets. "
       "About halfway through the shot, all together, in one single slow shared movement, every person lifts their face to the night sky, all at the same moment and the same slow speed, "
       "and holds it there perfectly still: eyes on the stars, mouths closed, grave and solemn. Their bodies, arms and hands do not move while their faces lift. They stay like that, motionless, for several seconds. "
       "Then, in the last part of the shot, all together, in one single slow shared movement, everyone rises to their feet at the same moment and the same unhurried speed, "
       "leaving the dead torches lying in the water, their faces still lifted to the stars. They stand upright in their row, arms at their sides, perfectly still, looking up, until the end of the shot. "
       "Nobody walks, nobody steps away, nobody turns, nobody looks around, nobody looks toward the camera. Once the fire is out the picture stays dark, lit only by starlight.")
# The torch shot as one take that ends the way the original shot did: they rise and walk away toward the stones.
# The times are written into the words because this model places the in-between pictures where it likes (in the first take the faces lifted at 8 seconds, not halfway).
TORCHWALK=("One unbroken 30-second take. "
       "0 to 3 seconds: the people kneel in a row at the edge of the black water, holding their burning torches just above it, perfectly still; then, all together in one single shared movement, they lower the torches head-first into the water and hold them under. "
       "3 to 6 seconds: the fire goes out the way real fire does in water: the flames shrink and vanish as they go under, with a burst of steam and grey smoke, and the orange light on the faces and the water dies away "
       "until only faint cold blue starlight is left. Realistic, natural, physical. From then on there is no fire, no flame, no ember and no glow anywhere, and nothing relights. "
       "6 to 13 seconds: nothing moves. For seven full seconds the people stay exactly as they are, kneeling, heads bowed over the dark water, hands resting on the dead torches, as still as people at prayer, "
       "while the last smoke drifts away and the ripples die and the water goes smooth like black glass. Nobody stirs the water, nobody lifts or moves a torch, nobody raises their head, nobody sits back, nobody shifts or fidgets. "
       "13 to 15 seconds: all together, in one single slow shared movement, every person lifts their face to the night sky, all at the same moment and the same slow speed. Their bodies, arms and hands do not move while their faces lift. "
       "15 to 19 seconds: they hold perfectly still, kneeling, hands still on the torches, eyes on the stars, mouths closed, grave and solemn. No other movement at all. "
       "19 to 23 seconds: all together, in one single slow shared movement, everyone rises to their feet at the same moment and the same unhurried speed, leaving the dead torches lying where they are with their heads in the water. "
       "23 to 30 seconds: all together they turn away from the water and walk slowly and silently away from the camera toward the black standing stones, like a procession, their backs to us. "
       "Nobody hurries, nobody looks back, nobody looks toward the camera, nobody picks up a torch. They are still walking away when the shot ends. Once the fire is out the picture stays dark, lit only by starlight.")
# The torch shot "as it was", as one take: the same natural behaviour as the original two-part shot (dunk, a few quiet moments, they rise one after
# another and walk to the stones), with one change only: the dead torches rest still in the water and nobody stirs them. No unison, no frozen stillness.
TORCHNAT=("One unbroken 20-second take. "
       "0 to 3 seconds: the people crouch in a row at the edge of the black water, holding their burning torches just above it. Then they lower the torches head-first into the water and hold them under. "
       "3 to 7 seconds: the fire goes out the way real fire does in water: the flames shrink and vanish as they go under, with a burst of steam and grey smoke, and the orange light on the faces and the water dies away "
       "until only faint blue starlight is left. Realistic, natural, physical. From then on there is no fire, no flame, no ember and no glow anywhere, and nothing relights. "
       "7 to 12 seconds: the villagers are natural and alive, not frozen and not posed: for a few moments they stay crouched at the water, calm, breathing, watching the dark water, some of them looking up at the stars. "
       "The dead torches rest completely still in the water exactly where they were dipped: nobody stirs, swirls, lifts, pushes or pulls a torch, and nothing splashes. The ripples die away. Thin grey smoke and steam drift up from the water and slowly thin. "
       "12 to 20 seconds: then, one after another, unhurried, each in their own time, they let go of the dead torches and leave them lying with their heads in the water, rise to their feet, turn away from us "
       "and walk slowly away from the camera toward the great black standing stones, dark figures moving in among the stones; a mother takes a child's hand as they go. "
       "They are hushed and reverent: they have put out their fire on purpose, to meet the raw night unprotected. Nobody hurries, nobody looks back, nobody looks toward the camera, nobody picks up a torch. "
       "They are still walking away when the shot ends. Once the fire is out the picture stays dark, lit only by starlight.")
STYLENAT=(" STYLE: documentary footage on grainy 16mm film. One single continuous unbroken take with no cut. The camera is on a heavy tripod, completely static and locked off for the whole shot: "
       "no pan, no tilt, no zoom, no push in, no pull back, no drift, no shake. Real-time natural motion, never slow motion and never sped up. Neolithic Britain 2500 BC, deep night. "
       "The people are weathered, grave and unsmiling, hushed and reverent. They behave like real people, each a little different, never in step with each other. Nobody speaks, nobody smiles, nobody looks at the camera. "
       "The gigantic standing stones behind them stay pure flat black silhouettes against the starry sky, unlit, unchanged and motionless from the first frame to the last. "
       "Faces, hair and hide clothes stay the same people throughout. No music, no voices, no text.")
PINS=" The shot begins exactly as @image_1 and ends exactly as @image_2."
# The sunrise wide shot from the true-scale picture (real height, width and gaps; rugged stones): the sun does NOT rise during the shot, the breath is barely there,
# and the camera edges forward a little (the end picture is the start picture 15 percent closer, so the sun is pinned to the same place at both ends).
SUNRISE=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the ring of great standing stones, facing the sunrise. "
       "Through the narrow middle gap between two uprights the sun sits on the horizon beside a lone distant stone. "
       "The people stand utterly still, hushed and in awe, all looking at the sun: only tiny natural movements, a slight sway, breathing, hair stirring in a light breeze. Nobody raises their arms, nobody walks, nobody turns round, nobody speaks. "
       "THE SUN DOES NOT MOVE: it stays exactly where it is in @image_1 for the whole shot, at the same height on the horizon and the same size. It does not rise, climb, grow or brighten, and the light and the colours do not change. "
       "BREATH: it is a cool dawn. Now and then the faintest thin wisp of breath shows near someone's mouth and is gone at once, barely visible. There are no clouds or plumes of vapour, no smoke, no dust, and no mist rolling in. "
       "CAMERA: the hand-held camera edges very slowly and steadily forward between the shoulders, a small move, so that by the end everything is slightly larger in the frame, exactly as in @image_2.")
STYLESUN=(" STYLE: documentary footage on grainy 16mm film. One single continuous unbroken take with no cut. Hand-held camera with a very slight natural breathing drift, never locked off and never shaky. "
       "Real-time natural motion, never slow motion and never sped up. Neolithic Britain 2500 BC, midsummer sunrise, magic hour, dark and rich with strong contrast. "
       "The people are weathered, grave and unsmiling, hushed and reverent; nobody looks at the camera. "
       "The standing stones are solid rock: they never move, bend, grow, shrink or change shape, and they keep exactly the height, the width and the narrow gaps they have in @image_1. "
       "Hair and hide clothes stay the same people throughout. No music, no voices, no text.")
# The sunrise wide shot, second version (the user's notes on the first draft): the sun is lower, half risen and sitting on the horizon, under a night-dark sky;
# a thin level lens-flare streak through the sun grows slowly longer for the whole shot; and the people, who feared the sun might never come back,
# show relief and awe in small ways, with a faint wisp of breath. The sun still does not rise during the shot.
SUNRISE2=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the ring of great standing stones, facing the sunrise. "
       "Through the narrow middle gap between two uprights the sun has just broken over the horizon beside a lone distant stone: half of its disc shows, sitting on the edge of the land. The sky is still night-dark, with a low band of deep red along the horizon. "
       "THE PEOPLE: all through the long night they feared the sun might never come back. Now it has. They are flooded with relief, and with awe at the hidden gods who have made it rise. It shows only in small, unhurried, human things, each person in their own time and never together. "
       "At about 2 seconds the man standing at the left lets out one long slow breath and his shoulders sink. At about 6 seconds the person at the far left edge slowly bows their head. At about 10 seconds the long-haired person at the right lifts their head a little higher toward the light. "
       "Between these moments they stand rooted, watching the sun, with only a slight sway, breathing, and hair stirring in a light breeze. Nobody raises their arms, nobody kneels, nobody walks, nobody turns round, nobody speaks, nobody smiles. "
       "BREATH: it is a cold dawn. With the man's long breath out, one thin faint wisp of breath shows in the air beyond his head, lit red by the sun, and is gone within a second. Once or twice more in the shot a wisp just as faint shows near someone else. They are small and thin, barely there. There are no clouds or plumes of vapour, no smoke, no dust, and no mist. "
       "THE SUN DOES NOT MOVE: the half disc stays exactly where it is in @image_1 for the whole shot, sitting on the horizon, the same size. It does not rise, climb or grow, and the sky does not get lighter: it stays night-dark, with the same low red band. "
       "THE LENS FLARE: one thin, level streak of warm orange light runs out from the sun to both sides, an effect of the camera lens, lying over the stones and the people. It stays perfectly straight, level, thin and centred on the sun. "
       "Through the whole shot it grows slowly and steadily longer, from its length in @image_1 at 0 seconds to its length in @image_2 at 15 seconds, never jumping, flickering or pulsing, and never getting thicker. No other flare, star or ghost spots appear. "
       "CAMERA: the hand-held camera edges very slowly and steadily forward between the shoulders, a small move, so that by the end everything is slightly larger in the frame, exactly as in @image_2.")
STYLESUN2=STYLESUN.replace("midsummer sunrise, magic hour, dark and rich with strong contrast","the first moment of midsummer sunrise, the sky still night-dark, deep blacks and strong contrast")
# The sunrise wide shot, third version (the user's note on the second draft): the shot is the moment the sun first cracks the horizon.
# It starts with the sun still below the horizon, the first bead of sun appears with no flare, a little more rises and the flare grows.
# Only a sliver of the sun is ever seen, and it never moves fast. The shot is about the glow of dawn, not the sun.
SUNRISE3=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the ring of great standing stones, facing the place where the sun will rise. "
       "0 TO 3 SECONDS: the sun has NOT risen. There is no sun in the picture, only the low red glow of dawn along the horizon, brightest in the narrow middle gap between two uprights, beside a lone distant stone. The sky overhead is night-dark. The stones and the people are dark shapes, nearly silhouettes. The people wait, tense and perfectly quiet. "
       "AT ABOUT 3 SECONDS: the very top edge of the sun breaks the horizon in the middle gap, just left of the lone distant stone: a tiny bright sliver of its disc on the edge of the land. There is no lens flare yet. "
       "3 TO 15 SECONDS: the sun creeps upward extremely slowly, at its true natural pace. It never slides, jumps or visibly races. By 15 seconds only a thin, low sliver of its top edge shows above the horizon, exactly as in @image_2. No more of the sun than that is ever seen in this shot. "
       "THE GLOW: this shot is about the glow of dawn, not about the sun. As the sun cracks the horizon the light blooms slowly outward from that point. The red on the horizon warms to orange and gold around the sun; warm light finds the edges of the stones beside it; a thin gold rim grows on the people's hair and shoulders; "
       "the long shadows of the stones slowly appear on the grass, reaching toward the camera, and a strip of warm light opens on the ground in the middle gap. All of this arrives gradually and evenly, with no flash and no flicker. The sky overhead stays dark night-blue. "
       "THE LENS FLARE: from about 6 seconds a thin, level streak of warm orange light appears through the sun, an effect of the camera lens, at first very short. It grows slowly and steadily longer until at 15 seconds it is exactly as long as in @image_2. "
       "It is always perfectly straight, level, thin and centred on the sun, running exactly through the middle of the sliver of sun, and it lies over the stones and the people. It never jumps, flickers or pulses and never gets thicker. No other flare, star or ghost spots appear. "
       "THE SUN IS ALWAYS BRIGHTER THAN THE FLARE and is never hidden by it: from the moment it appears, the sun is a clear, sharp-edged, white-gold segment of a disc sitting on the horizon line, flat along the bottom where the land cuts it off, and the streak is a softer, dimmer orange line passing behind it. There is no white blob, no big glare and no starburst on the sun. "
       "THE PEOPLE: all through the long night they feared the sun might never come back. When the first bead of sun appears they are flooded with relief, and with awe at the hidden gods who have made it rise. It shows only in small, unhurried, human things, each person in their own time and never together. "
       "At about 4 seconds the man standing at the left lets out one long slow breath and his shoulders sink. At about 8 seconds the person at the far left edge slowly bows their head. At about 11 seconds the long-haired person at the right lifts their head a little higher toward the light. "
       "Between these moments they stand rooted, watching, with only a slight sway, breathing, and hair stirring in a light breeze. Nobody raises their arms, nobody kneels, nobody walks, nobody turns round, nobody speaks, nobody smiles. "
       "BREATH: it is a cold dawn. With the man's long breath out, one thin faint wisp of breath shows in the air beyond his head and is gone within a second or two. Once more, later in the shot, a wisp just as faint shows near someone else. They are small and thin, barely there. There are no clouds or plumes of vapour, no smoke, no dust, and no mist. "
       "CAMERA: the hand-held camera edges very slowly and steadily forward between the shoulders, a small move, so that by the end everything is slightly larger in the frame, exactly as in @image_2.")
# The sunrise wide shot, fourth version (the user's notes on the third draft): no exhaling and no visible breath at all (it was distracting);
# the sun comes up a little faster (it breaks the horizon at about 1 second and a little more of it shows by the end); the flare starts at about 3 seconds.
# It still starts with the sun below the horizon.
SUNRISE4=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the ring of great standing stones, facing the place where the sun will rise. "
       "0 TO 1 SECOND: the sun has NOT risen. There is no sun in the picture, only the low red glow of dawn along the horizon, brightest in the narrow middle gap between two uprights, beside a lone distant stone. The sky overhead is night-dark. The stones and the people are dark shapes, nearly silhouettes. The people wait, perfectly quiet. "
       "AT ABOUT 1 SECOND: the very top edge of the sun breaks the horizon in the middle gap, just left of the lone distant stone: a tiny bright sliver of its disc on the edge of the land. There is no lens flare yet. By 3 seconds it is a small, clear, bright segment of a disc. "
       "1 TO 15 SECONDS: the sun rises slowly and steadily the whole time, at a calm natural pace. It never slides, jumps or visibly races. By 15 seconds a low segment of its disc, a little less than half of it, shows above the horizon, exactly as in @image_2. No more of the sun than that is ever seen in this shot. "
       "THE GLOW: this shot is about the glow of dawn, not about the sun. As the sun cracks the horizon the light blooms slowly outward from that point. The red on the horizon warms to orange and gold around the sun; warm light finds the edges of the stones beside it; a thin gold rim grows on the people's hair and shoulders; "
       "the long shadows of the stones slowly appear on the grass, reaching toward the camera, and a strip of warm light opens on the ground in the middle gap. All of this arrives gradually and evenly, with no flash and no flicker. The sky overhead stays dark night-blue. "
       "THE LENS FLARE: at about 3 seconds a thin, level streak of warm orange light appears through the sun, an effect of the camera lens, at first very short. It grows slowly and steadily longer for the rest of the shot until at 15 seconds it is exactly as long as in @image_2. "
       "It is always perfectly straight, level, thin and centred on the sun, running exactly through the middle of the visible segment of sun, and it lies over the stones and the people. It never jumps, flickers or pulses and never gets thicker. No other flare, star or ghost spots appear. "
       "THE SUN IS ALWAYS BRIGHTER THAN THE FLARE and is never hidden by it: from the moment it appears, the sun is a clear, sharp-edged, white-gold segment of a disc sitting on the horizon line, flat along the bottom where the land cuts it off, and the streak is a softer, dimmer orange line passing behind it. There is no white blob, no big glare and no starburst on the sun. "
       "THE PEOPLE: all through the long night they feared the sun might never come back. Now they watch it return, in awe. They stand rooted and silent, with only a slight natural sway and hair stirring in a light breeze. At about 6 seconds the person at the far left edge slowly bows their head a little. At about 10 seconds the long-haired person at the right lifts their head a little higher toward the light. "
       "Nobody sighs, heaves, or breathes out visibly; no shoulders rise or fall. Nobody raises their arms, nobody kneels, nobody walks, nobody turns round, nobody speaks, nobody smiles. "
       "NO BREATH: there is no visible breath anywhere in the shot: no vapour, no wisps, no puffs or clouds from anyone's mouth, and no smoke, dust or mist. The air is perfectly clear. "
       "CAMERA: the hand-held camera edges very slowly and steadily forward between the shoulders, a small move, so that by the end everything is slightly larger in the frame, exactly as in @image_2.")
# The sunrise wide shot, fifth version: the fourth draft took out the breath but ignored the clock (sun at about 4 seconds, flare at about 6.5),
# because the model fills in gradually between its two pictures. So this version has NO sun and NO flare of its own: only the people, the stones,
# the camera move and the growing glow of dawn. The sun and the flare are added afterwards, with exact timing, by prompts/r8_sunfx.py.
SUNRISE5=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the ring of great standing stones, facing the place where the sun is about to rise. "
       "THE SUN IS NEVER SEEN IN THIS SHOT. It stays just below the horizon the whole time. There is no sun disc, no bright bead or sliver on the horizon, no glare, no rays, no starburst and no lens flare or streak of any kind, from the first frame to the last. "
       "THE GLOW: this shot is about the glow of dawn. A low red glow lies along the horizon, brightest in the narrow middle gap between two uprights, just left of a lone distant stone. Through the shot the light blooms slowly outward from that point, as if the sun were about to break the horizon there. "
       "The red on the horizon warms to orange and gold; warm light finds the edges of the stones beside it; a thin gold rim grows on the people's hair and shoulders; "
       "the long shadows of the stones slowly appear on the grass, reaching toward the camera, and a strip of warm light opens on the ground in the middle gap, until at 15 seconds everything is exactly as in @image_2. "
       "All of this arrives gradually and evenly from the first second to the last, with no flash and no flicker. The sky overhead stays dark night-blue. "
       "THE PEOPLE: all through the long night they feared the sun might never come back. Now they watch the light return, in awe. They stand rooted and silent, with only a slight natural sway and hair stirring in a light breeze. At about 6 seconds the person at the far left edge slowly bows their head a little. At about 10 seconds the long-haired person at the right lifts their head a little higher toward the light. "
       "Nobody sighs, heaves, or breathes out visibly; no shoulders rise or fall. Nobody raises their arms, nobody kneels, nobody walks, nobody turns round, nobody speaks, nobody smiles. "
       "NO BREATH: there is no visible breath anywhere in the shot: no vapour, no wisps, no puffs or clouds from anyone's mouth, and no smoke, dust or mist. The air is perfectly clear. "
       "CAMERA: the hand-held camera edges very slowly and steadily forward between the shoulders, a small move, so that by the end everything is slightly larger in the frame, exactly as in @image_2.")
# Father points: the shot in the film is KEPT (same performance, same camera move); the video-editing model changes only the light on the horizon,
# so that the first light of dawn is where the father is pointing. The approved still (B3 fixed) is given as the first frame.
POINTS=("Keep @Video1 exactly as it is: the same two huge dark standing stones, the same kneeling man in black silhouette holding his arm stretched out and pointing to the right for the whole shot, "
       "the same small boy sitting beside him seen from behind, the same slow steady push-in of the camera, the same timing and the same movements, the same drifting ground mist, the same stars, the same darkness and the same film grain. "
       "Change ONLY the light on the horizon. Remove the red line of light that runs along the horizon in front of the man and the boy: that part of the horizon is now dark, only the dark line of distant land under the dark blue night sky. "
       "Instead, the first light of dawn is at the far right, exactly where the man is pointing: a small thin line of pale gold light lying directly ON the horizon, touching the dark land, "
       "between the boy's head and the right-hand stone and partly hidden behind that stone, with a soft rose-pink haze just above it that fades into the dark blue sky, exactly as in the first frame picture. "
       "It stays fixed to that spot on the horizon beside the right-hand stone for the whole shot as the camera moves in, and it grows only very slightly brighter. There is never a sun disc. "
       "It is still night: the very first crack of dawn. Nothing else changes. No music, no voices, no text.")
# Second pass: in the first edit the light grew into a blazing sunrise by the end, so the last frame is pinned too and the words forbid any growth.
POINTS2=(POINTS.replace("It stays fixed to that spot on the horizon beside the right-hand stone for the whole shot as the camera moves in, and it grows only very slightly brighter. There is never a sun disc. ",
       "It stays fixed to that spot on the horizon beside the right-hand stone for the whole shot as the camera moves in. The light does NOT grow, spread, bloom or brighten: from the first frame to the last it stays exactly as small, "
       "as thin and as dim as in the first frame picture, and the shot ends exactly as the last frame picture. The sun does not rise in this shot. There is never a sun disc, never a glare, never rays, never a halo. "
       "The sky does not get lighter. The standing stones, the man and the boy stay black unlit silhouettes with no rim of light on them. "))
assert POINTS2!=POINTS
# His family in the sun, from the approved picture (14B: the father a touch further over so the little sister and the mother both show). Same performance as the shot in the film.
FAMILY=("0 to 12 seconds, one continuous shot, exactly the people and the framing of @image_1: the small boy in profile at the left, close to the camera; his father close behind him at the right with his hand resting on the boy's shoulder; between and behind them his mother holding his little blond sister. "
       "The barely risen sun, out of frame to the left, hits them: strong low orange-gold light rakes across the boy's face and across the others, and it slowly grows a little brighter and warmer through the shot. "
       "Everyone stands still, staring the same way into the light, breathing. The father's hand stays on the boy's shoulder the whole time and tightens gently once; his arm and body stay in frame. The little sister, awake in her mother's arms, looks toward the light too and barely moves. "
       "Nobody smiles, nobody speaks, nobody cries, nobody looks at the camera. A light breeze stirs their hair. Smoke drifts through the light and glows gold; a bird crosses the dark blue sky. The faces stay exactly as in @image_1 from the first frame to the last. "
       "CAMERA: hand-held, with a slight natural breathing drift; it pushes in very slowly and only a little.")
# The last shot, from picture B with his eyes turned to the lens (stills/r8/l6.jpg). The user: "the father needs to be looking directly into the lens and he MUST HAVE sunshine subtly growing on his face,
# that's the whole point. (and at the end he gives the most subtle of smiles, as illustrated currently in the film)". The render is made in full sun; the growing light is put on in the edit, as in shot 12.
FATHERC=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: a big close-up of the father from the front, lit by the low warm sunlight from the left. "
         "He looks straight INTO THE CAMERA LENS, into the viewer's eyes, and holds that eye contact for the entire shot: his eyes never leave the lens, never glance aside, never look past the camera. He blinks once or twice, naturally. "
         "At the bottom right corner, close to the camera and soft, is the top of his young son's head, rim-lit by the same sun; the boy barely moves. Behind them, out of focus, the villagers keep both arms raised high toward the sun for the entire shot; their raised arms sway very slightly and never come down. The father does not raise his arms. "
         "His mouth stays closed for the entire shot: he never opens his lips, never speaks, never shows teeth. "
         "0 TO 6 SECONDS: he looks into the lens, grave and deeply moved, breathing slowly; his eyes shine. "
         "6 TO 10 SECONDS: very slowly the lines around his eyes soften and the corners of his closed mouth lift by the smallest amount: the faintest, most subtle trace of a smile, of quiet relief and hope, barely there, his eyes still on the lens. It never becomes a broad smile. "
         "A light breeze stirs his hair. His face stays exactly the face in @image_1 from the first frame to the last. CAMERA: hand-held and almost still, with a slight natural breathing drift.")
# the last shot, lit from the front (the user: the sun "is really rising directly behind us"): from stills/r8/l7c.jpg (first red light) to l8e.jpg (brighter, golden, the trace of a smile)
FATHERD=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: a big close-up of the father from the front. The rising sun is directly BEHIND THE CAMERA, so its warm light falls flat and full on the front of his face, on both cheeks and in both eyes; there is never a dark side to his face. "
         "THE LIGHT GROWS: at the start it is the first deep red-orange light of sunrise; slowly and steadily, over the whole shot, with no jump, it becomes brighter, clearer and more golden on his skin, his beard and his hair, as the sun climbs behind us. The villagers behind him brighten in the same way. "
         "He looks straight INTO THE CAMERA LENS, into the viewer's eyes, and holds that eye contact for the entire shot: his eyes never leave the lens, never glance aside, never look past the camera. He blinks once or twice, naturally. "
         "At the bottom right corner, close to the camera and soft, is the top of his young son's head; the boy barely moves. Behind them, out of focus, the villagers keep both arms raised high toward the sun for the entire shot; their raised arms sway very slightly and never come down. The father does not raise his arms. "
         "His mouth stays closed for the entire shot: he never opens his lips, never speaks, never shows teeth. "
         "0 TO 6 SECONDS: he looks into the lens, grave and deeply moved, breathing slowly; his eyes shine. "
         "6 TO 10 SECONDS: very slowly the lines around his eyes soften and the corners of his closed mouth lift by the smallest amount: the faintest, most subtle trace of a smile, of quiet relief and hope, barely there, his eyes still on the lens. It never becomes a broad smile. "
         "A light breeze stirs his hair. His face stays exactly the face in @image_1 from the first frame to the last. CAMERA: hand-held and almost still, with a slight natural breathing drift.")
STYLEFAM=(" STYLE: raw hand-held documentary footage on grainy 16mm film, one single continuous unbroken take with no cut. Real-time natural motion, no slow motion. Neolithic Britain 2500 BC, just after midsummer sunrise: low warm sunlight from the left, deep blue sky. "
          "People are weathered, grave and unsmiling, in awe of their gods. No visible breath, no vapour. Nothing modern. SOUND: natural only: a light wind, distant birds, quiet breathing. No music, no voices, no speech, no text.")
# His mother and sister, from the approved picture (5C: the boy's own view, she leans down to him as they walk). The user: she is close and comforting and gives him
# courage; she is afraid the sun may not rise and hides it from him with an effort; she is enduring the weight of her daughter too.
MOTHERPOV=("0 to 10 seconds, one continuous shot, seen through the eyes of her ten-year-old son, exactly as @image_1. It is night. We walk at our mother's side through wet grass, looking up at her. She walks the whole time, leaning down toward us, her face close, "
       "her small daughter asleep on her back in a hide sling, her forearm reaching down to us where her hand rests on our shoulder below the frame. Her body rises and falls with every step. Beside us a hand-held torch burns, its flame blown sideways by the wind, and her hair blows the same way. Other villagers with torches walk in the dark beyond her. "
       "0 TO 4 SECONDS: she looks down into our eyes, warm and steady, giving her son courage. She gives one slow, small nod. "
       "4 TO 7 SECONDS: still walking, she lifts her eyes away from us and looks ahead into the dark where everyone is going. With her face turned from her son, the fear she is hiding shows for a moment: her brow draws together, she swallows, her lips press tight. With a small heave of her shoulder she shifts the heavy sleeping child higher on her back. "
       "7 TO 10 SECONDS: she masters herself, looks back down into our eyes, calm and tender again, and holds our gaze as she walks on. "
       "She never smiles and never speaks; her mouth stays closed. The child sleeps the whole time and never wakes. Her face stays exactly the face in @image_1 from the first frame to the last. "
       "CAMERA: hand-held at a child's eye height, walking beside her and keeping pace, with the slight natural bob of walking. She stays the same size in the frame.")
# the mother shot again, now plainly a walk in the torch-lit column (the user: "she is walking beside the boy and father and everyone else")
MBEATS=("0 TO 4 SECONDS: she looks down into her son's eyes, warm and steady, giving him courage. She gives one slow, small nod. "
        "4 TO 7 SECONDS: still walking, she lifts her eyes away from him and looks ahead into the dark where everyone is going. With her face turned from her son, the fear she is hiding shows for a moment: her brow draws together, she swallows, her lips press tight. With a small heave of her shoulder she shifts the heavy sleeping child higher on her back. "
        "7 TO 10 SECONDS: she masters herself, looks back down into his eyes, calm and tender again, and holds his gaze as she walks on. "
        "She never smiles and never speaks; her mouth stays closed. The child on her back sleeps the whole time and never wakes. Her face stays exactly the face in @image_1 from the first frame to the last. ")
MWALK=("It is night and the whole village is walking across open grassland in a long torch-lit column. EVERYONE walks, the whole time, at the same steady pace: nobody stops, nobody stands still. The torches bob with their carriers' steps, the flames blown sideways by the wind. ")
MOTHERPOV2=("0 to 10 seconds, one continuous shot, seen through the eyes of her ten-year-old son, exactly as @image_1. "+MWALK+
       "We walk at our mother's side, looking up at her. She strides along upright, in step with her husband, the bearded man carrying a torch on her far side; close behind them the column of villagers follows. "
       "Her small daughter is asleep on her back in a hide sling; her near arm reaches down to us, her hand resting on our shoulder below the frame. Her body rises and falls with every step and her hair blows in the wind. Our own torch burns just below the frame. "
       +MBEATS+
       "CAMERA: hand-held at a child's eye height, walking beside her and keeping pace, with the clear natural bob of a child's steps. She stays the same size in the frame; the walkers behind her keep their distance; the dark grass slides past.")
# the same, for the pictures made from the boy's true eye height (m8a, m8d). The user: "The pov MUST BE OF THE BOY... THROUGH THE BOY'S EYES", and of the earlier pictures: "she is looking straight at us as if we are her height".
MOTHERPOV3=(MOTHERPOV2.replace("We walk at our mother's side, looking up at her.","We are a small boy walking at our mother's side: our eyes are no higher than her shoulder, so for the whole shot we look UP at her from below and she looks DOWN at us. The camera never rises to her eye level.")
            .replace("CAMERA: hand-held at a child's eye height,","CAMERA: hand-held at a small child's eye height, well below her face and tilted up at her,"))
MOTHERPOV3H=MOTHERPOV3.replace("She strides along upright, in step with her husband, the bearded man carrying a torch on her far side; close behind them the column of villagers follows.","She strides along upright; close behind her the column of ordinary villagers follows with their torches.").replace("Our own torch burns just below the frame.","Our own small fist holds our burning torch up at the bottom right corner of the frame, close to the lens and out of focus; it bobs with our steps. The whole column, our mother included, walks toward frame right, and we walk with them.")
MOTHERTWO=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1. "+MWALK+
       "The mother and her ten-year-old son walk toward us side by side, her arm around his shoulders, her small daughter asleep on her back in a hide sling; the boy carries a small burning torch. His father walks at his other side, a torch held up in his fist; close behind them the column of villagers follows. "
       "The boy looks up at his mother, unsure. "
       +MBEATS.replace("still walking, she lifts her eyes away from him","the boy, reassured, turns his face forward to the dark ahead; still walking, she lifts her eyes away from him")+
       "CAMERA: hand-held at a child's chest height, moving backward just ahead of them and keeping pace, with the slight natural bob of walking. They stay the same size in the frame; the dark grass slides past.")
# the last shot, from the picked picture B (stills/r8/l2.jpg): the father from the front, his son's head soft in the corner. The same slow turn as the shot it replaces.
FATHERB=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: a big close-up of the father from the front, lit by the low warm sunlight from the left, looking just past the camera into the sun. "
         "At the bottom right corner, close to the camera and soft, is the top of his young son's head, rim-lit by the same sun; the boy barely moves. Behind them, out of focus, the villagers keep both arms raised high toward the sun for the entire shot; their raised arms sway very slightly and never come down. The father does not raise his arms. "
         "His mouth stays closed for the entire shot: he never opens his lips, never speaks, never shows teeth. "
         "0 TO 5 SECONDS: he stares into the light, grave and moved, breathing slowly; his eyes shine. "
         "5 TO 10 SECONDS: very slowly and evenly the lines around his eyes soften and the corners of his mouth lift into a faint, closed-mouth smile of quiet relief and hope, which grows gently until the last frame. "
         "A light breeze stirs his hair. His face stays exactly the face in @image_1 from the first frame to the last. CAMERA: hand-held and almost still, with a slight natural breathing drift.")
# shot 5 as it is framed in the film (the user: "the camera is behind him a bit lower than his height"; "4 versions of the shot so we can see which one, if any, has a good
# supportive look from the mother that is the climax of the shot"). All four begin on stills/r8/m10a.jpg (she walks facing ahead) and each ends on its own picture of the look.
def MBACK(turn, look):
    return ("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1. "+MWALK+
       "The camera walks close behind a ten-year-old boy, a little lower than his head, keeping pace with him: the dark, soft shape of his shoulder and hair stays at the right edge of the frame, close to the lens, for the whole shot; we never see his face. "
       "The burning torch of bound sticks at the lower right is carried along with us and bobs with each step; it is never planted in the ground. "
       "Just ahead of the boy walks his MOTHER, her small blond daughter asleep on her back in a hide sling. She walks the entire time, her body rising and falling with each step, and she stays close, about the same size in the frame: she never walks away from us. "
       "0 TO 4 SECONDS: she walks facing ahead, away from us, into the dark where everyone is going; her hair blows in the wind; with a small heave of her shoulder she shifts the heavy sleeping child higher on her back. "
       "4 TO 7 SECONDS: still walking, "+turn+" "
       "7 TO 10 SECONDS, THE HEART OF THE SHOT: she finds her son's eyes and holds them, exactly as in @image_2: "+look+" She holds this look on him, still and sure, to the very last frame. "
       "She never speaks: her mouth stays closed for the entire shot. The child on her back sleeps the whole time and never wakes. From the moment we see her face it is exactly the woman's face in @image_2. "
       "CAMERA: hand-held behind the boy, below his head, moving forward with him, with the slight natural bob of walking.")
MTURNROUND="she slows half a step and turns round toward her son, so that we see her face almost from the front."
MTURNHEAD="she turns only her head, back over her shoulder, and looks down for her son."
STYLENIGHT=(" STYLE: raw hand-held documentary footage on grainy 16mm film, one single continuous unbroken take with no cut. Real-time natural motion, no slow motion. Neolithic Britain 2500 BC, deep night, lit only by torches: hard warm orange light, black shadows, stars, sparks and thin woodsmoke blown sideways. "
            "People are weathered, grave and unsmiling. No visible breath or vapour. Nothing modern. SOUND: natural only: wind, a crackling torch, soft footsteps in wet grass. No music, no voices, no speech, no text.")
# The last shot once more. The user: "he looks bored. let's go back to the original framing with him in the center. basically keep the 'in the film' shot exactly the same, but use the newer
# slightly more narrow face of the father which is more consistent with the rest of the film". So: the recipe of the shot in the film (first frame + the same words), where the first frame is the
# film's own first frame with only the face changed (stills/r8/n16a.jpg or n16b.jpg). The smile's timing, which the film gets by retiming its clip, is written into the words instead.
FATHERG=("0 to 10 seconds, one continuous shot, exactly the framing of @image_1: a held close-up of the father's face in the centre of the frame, lit by the first low sunlight. He looks straight into the camera lens for the whole shot. "
         "Behind him, out of focus, the people keep both arms raised high toward the sun for the entire shot; their raised arms sway very slightly and never come down. The father does not raise his arms. "
         "His mouth stays closed for the entire shot: he never opens his lips, never speaks, never shows teeth. "
         "0 TO 3 SECONDS: he is grave and deeply moved, his eyes alive and shining; he breathes; the wind stirs his hair. "
         "3 TO 10 SECONDS: very slowly and evenly, the corners of his mouth lift and the lines around his eyes soften into a faint, closed-mouth smile of quiet joy and hope that grows gently until the last frame. "
         "Smoke drifts behind him. His face stays exactly the face in @image_1 from the first frame to the last: the same lean, narrow face, the same eyes, nose, hair and beard. The camera is almost still: hand-held, breathing, never locked off, never moving closer.")
# Round 9, hands raised (shot 15). The film's shot: arms down at first, they rise over the first seconds and stay up to the cut, while the camera eases back.
HANDS15=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height inside the stone circle, among the villagers, who stand with their backs to us facing the great central stone arch; the low rising sun burns in the middle of it. "
         "0 TO 2 SECONDS: everyone stands still, arms down at their sides, heads tipped up toward the light. "
         "2 TO 6 SECONDS: slowly, in awe, the people raise both arms toward the sun: first a few near the arch, then more, then everyone, arms rising all the way from their sides to high above their heads, palms open to the light. "
         "6 TO 15 SECONDS: EVERY ARM STAYS UP. For nine full seconds the whole crowd holds both arms high above their heads, swaying very slightly; no arm comes down, drops, bends or lowers before the last frame. "
         "Nobody walks or steps: all feet stay planted, nobody moves forward or backward, nobody turns round, nobody kneels, nobody speaks, nobody cheers. "
         "CAMERA: hand-held, it eases very slowly and steadily backward a short way through the whole shot, so a little more of the crowd comes into view at the edges. No zoom, no pan, no tilt. "
         "THE STONES are solid rock, heavy and completely motionless: they never move, bend, tilt, grow, shrink or change shape, and they keep exactly the height, the width and the gap between the uprights that they have in @image_1. "
         "They do NOT get bigger compared with the people: the people stay as tall against the stones as they are in @image_1. "
         "LIGHT: the sun stays where it is, low in the gap of the arch, and brightens only a little; thin smoke drifts through its light and glows gold; one or two birds cross the sky. No fire, no flames, no torches.")
HANDS15B=(HANDS15.replace("2 TO 6 SECONDS: slowly, in awe, the people raise both arms toward the sun: first a few near the arch, then more, then everyone, arms rising all the way from their sides to high above their heads, palms open to the light. ",
                          "2 TO 7 SECONDS: slowly, in awe, the people raise both arms toward the sun: first a few near the arch, then more, then everyone, arms rising from their sides to high above their heads, palms open to the light. "
                          "The arms go UP ONLY, in one single movement that never turns back. ")
          .replace("6 TO 15 SECONDS: EVERY ARM STAYS UP. For nine full seconds the whole crowd holds both arms high above their heads, swaying very slightly; no arm comes down, drops, bends or lowers before the last frame. ",
                   "7 TO 15 SECONDS: EVERY ARM STAYS AT THE TOP AND KEEPS REACHING. The whole crowd holds both arms stretched straight up as high as they can go, and through these eight seconds they strain a little HIGHER still, fingers spreading, "
                   "until at the very last frame every arm is at its absolute highest, exactly as in @image_2. The feeling only grows. At no moment does any arm sink, relax, bend, spread out to the side or come down, not even by a hand's width: "
                   "nobody stretches up and then settles back. "))
assert "KEEPS REACHING" in HANDS15B and "UP ONLY" in HANDS15B
# draft D3: the arms rise OUT FROM THE SIDES (the user on D2: "they need to raise their arms from the side as before. in the current draft they are raising their arms forward which makes them look like zombies").
# D2's last frame had the arms straight up and close together, and the take bent the elbows and reached forward to get there. The new last frame (t15n3_v2) has every arm in a high wide V.
HANDS15C=(HANDS15.replace("2 TO 6 SECONDS: slowly, in awe, the people raise both arms toward the sun: first a few near the arch, then more, then everyone, arms rising all the way from their sides to high above their heads, palms open to the light. ",
                          "2 TO 8 SECONDS: slowly, in awe, the people raise both arms: first a few near the arch, then more, then everyone. THE ARMS RISE OUT TO THE SIDES: each person's arms lift away from their sides like wings opening, "
                          "straight at the elbow, sweeping outward and upward in one wide, slow arc. We see the people from behind, so each person's two hands move apart, one to the LEFT and one to the RIGHT of the frame: "
                          "first the arms hang down, then they are level with the shoulders with the hands as far apart as they can be, then they go on up into a high, wide V above the head, palms open to the light. "
                          "No hand is ever held out in front of the body; no arm reaches forward toward the arch; no elbow bends. The arms go UP ONLY, in one single movement that never turns back. ")
          .replace("6 TO 15 SECONDS: EVERY ARM STAYS UP. For nine full seconds the whole crowd holds both arms high above their heads, swaying very slightly; no arm comes down, drops, bends or lowers before the last frame. ",
                   "8 TO 15 SECONDS: EVERY ARM STAYS AT THE TOP AND KEEPS REACHING. The whole crowd holds both arms in the high, wide V, straight and stretched, and through these seven seconds they strain a little higher still, fingers spreading, "
                   "until at the very last frame every arm is at its absolute highest, exactly as in @image_2. The feeling only grows. At no moment does any arm sink, relax, bend, swing forward, close in above the head or come down, not even by a hand's width: "
                   "nobody stretches up and then settles back. "))
assert "OUT TO THE SIDES" in HANDS15C and "KEEPS REACHING" in HANDS15C and "reaches forward" in HANDS15C
# draft D4 = D3 with faint shadows of the raised arms in the sunlit haze (the user: "could the arms be casting shadows in the air in the sunlight, just a little bit, very subtle, but maybe as a way to even further make the sunlight present in the scene?").
# Last frame t15n3_vol.jpg: t15n3_v2 mixed half and half with the same picture given shafts of light and shadow (the two are the same picture pixel for pixel outside the shafts), so the shafts are faint.
_l15="LIGHT: the sun stays where it is, low in the gap of the arch, and brightens only a little; thin smoke drifts through its light and glows gold; one or two birds cross the sky. No fire, no flames, no torches."
assert _l15 in HANDS15C
HANDS15D=HANDS15C.replace(_l15,_l15[:-len(" No fire, no flames, no torches.")]+" AS THE ARMS RISE ABOVE THE SHOULDERS THEY CUT INTO THE SUNLIGHT: each raised arm and each head casts a long, soft shaft of shadow through the golden haze, "
          "with faint shafts of light between them, fanning out from the sun toward the camera like the spokes of a wheel. The shafts are FAINT and soft-edged, like sunbeams in morning mist, never strong; they are not there while the arms are down; "
          "they shift gently as the arms and the smoke move, and they are there to the last frame, exactly as in @image_2. No fire, no flames, no torches.")
assert "CUT INTO THE SUNLIGHT" in HANDS15D and HANDS15D.count("No fire, no flames, no torches.")==1
# Round 9, light in his eyes (shot 12). The user: the band "really looks fake... like he's already got light there, and then new light appears on top of it, and the way it expands looks fake... I like the shape of the light".
# The film's band was laid in code over a take that has a warm patch on his face from frame 0. A real render: no warm light at the start (l12_start_a), a thin line of sun that widens into the band (l12_end_a).
LIGHT12=("0 to 15 seconds, one continuous shot. Close-up of a ten-year-old boy in the crowd before sunrise. He looks DIRECTLY into the lens of the camera, straight at the viewer, for the entire shot: perfect eye contact from the first frame to the last. "
         "His eyes never move off the lens: no glance left, right, up or down; he hardly blinks. His head is still. He is mesmerized, stunned, in awe: brow relaxed and smooth, eyes wide, lips slightly parted; no frown, no squint, no sadness, no tears. "
         "The people behind him stand completely still, out of focus, staring the same way; nobody walks, turns or crosses the frame. Only thin smoke drifts and breath steams. The camera does not move. "
         "0 TO 4 SECONDS: exactly @image_1. Before sunrise: his whole face is in cool, soft blue-grey shade. There is NO warm light anywhere on him or on anyone. "
         "4 TO 6 SECONDS: THE SUN COMES UP IN FRONT OF HIM. The first sunlight reaches his face as one hair-thin horizontal line of warm gold light across the bridge of his nose and the inner corners of his eyes. It is hard, real sunlight with crisp edges. "
         "6 TO 12 SECONDS: the line slowly WIDENS into a band, steadily, without a flicker or a jump: its edges move up his brow, down the top of his cheeks and outward toward his temples, following the shape of his face. "
         "As it reaches his eyes his irises begin to glow, one tiny point of reflected sun appears in each eye and his pupils shrink. Where the band has not reached, his face stays in cool blue shade: the sunlight is never laid over other light, and nothing fades in. "
         "As the band grows on him, the same band of sun opens across the eyes of the people behind him. "
         "12 TO 15 SECONDS: the band reaches from temple to temple and catches the hair at both sides of his face, exactly as @image_2, and holds there, steady, to the last frame. He does not squint, blink hard or look away.")
STYLE12=(" STYLE: documentary footage on grainy 16mm film, one single continuous take with no cut. The camera is completely static and locked off for the whole shot: no pan, no tilt, no zoom, no push in, no pull back, no drift, no shake. "
         "Real-time natural motion, no slow motion. Neolithic Britain 2500 BC, the moment of the midsummer sunrise: cool blue light before dawn, then the first hard gold sunlight. Thin woodsmoke, steaming breath in the cold. "
         "People are weathered, grave and unsmiling, in awe; nobody speaks. Faces stay exactly as in the first frame. SOUND: natural only: wind, breathing, distant birds. No music, no voices, no speech.")
# draft A read as "a door opening or even a little bit electronic" (the user): hard edges, a slit that widens, and the man at the left got no light.
# LIGHT12B: the same shot, but the light has no edge and grows in strength and colour (deep red, orange, gold) where it is, on every face.
LIGHT12B=(LIGHT12[:LIGHT12.index("0 TO 4 SECONDS:")]+
         "0 TO 4 SECONDS: exactly @image_1. Before sunrise: his whole face is in cool, soft blue-grey shade. There is NO warm light anywhere on him or on anyone. "
         "4 TO 8 SECONDS: THE SUN BEGINS TO RISE IN FRONT OF HIM. The faintest warmth begins to show across his eyes and the bridge of his nose: at first a dim, deep red-orange light, barely there, with no edge at all, like the first colour of dawn. "
         "At the same moment the same faint warmth begins on the upper face of EVERY person behind him: all of them together, the bearded man at the left as well, nobody left out. "
         "8 TO 13 SECONDS: THE SUN CLIMBS. The light slowly grows stronger and its colour turns from deep red to orange to gold, steadily, with no flicker and no jump, the way daylight grows. As it strengthens it reaches gently outward toward his temples. "
         "Its edges stay soft and feathered the whole time. His irises catch it, one tiny point of reflected sun appears in each eye and his pupils shrink. The light on the people behind him grows with it, at the same rate. "
         "13 TO 15 SECONDS: exactly as @image_2, and it holds there, steady, to the last frame. He does not squint, blink hard or look away. "
         "THE LIGHT IS A SUNRISE, NOT A LAMP AND NOT A DOOR OPENING: it never appears as a line, a slit, a bar or a beam; it has no hard edge at any time; it never opens, slides, sweeps or wipes across a face; it never glows like a screen or an ember. "
         "It only grows brighter and warmer where it falls. Everywhere else the faces stay in the cool blue shade.")
assert "0 TO 4 SECONDS:" in LIGHT12 and "hair-thin" not in LIGHT12B and LIGHT12B.count("SECONDS:")==4
# The finished draft C is close to a still picture: measured, the people move a third as much as in the film's shot (the user: "The people seem completely frozen"). LIFE12 writes the life in.
LIFE12=(" THE PEOPLE ARE ALIVE FOR THE WHOLE SHOT: this is living film of real people and never a freeze-frame or a photograph. The boy breathes, his chest and shoulders rising and falling slowly; "
        "he blinks naturally three or four times; his eyes move a little as he searches the horizon; his lips part slightly as the light comes; a light dawn breeze keeps stirring the loose strands of his hair. "
        "The people behind him breathe and blink too, sway and shift their weight from foot to foot, and one of them slowly lifts his chin toward the light; their hair and the fur at their collars stir in the same breeze. "
        "All of it is small, slow and reverent: nobody speaks, smiles, turns away or raises a hand.")

# Draft E is alive, but the boy blinks seven times, about every two seconds (counted). In the film's shot he blinks twice, at about 3.1 s and 12.9 s (the user: "they should basically match exactly when he blinks in the film").
_b0="he blinks naturally three or four times; "
assert LIFE12.count(_b0)==1
# Shot 12, the user (21 Dec, of the two-blink draft): "in the film, the light is already beginning to shine on the boy's face in this close-up. I think we should do that too,
# as opposed to this current draft, where the light doesn't show up until very long into the shot." Measured: in the film's shot the warmth is there in the first frame, grows gently
# for 4 seconds, fast from 5 to 10 and is full by 11; in the draft nothing showed before 6 seconds. So: a start picture with the first faint warmth already there
# (stills/r9/l12_first_soft.jpg: the no-light start picture with 35 % of a 'first red light' picture mixed in), and a light that grows from the first second.
LIGHT12E=(LIGHT12[:LIGHT12.index("0 TO 4 SECONDS:")].replace("in the crowd before sunrise","in the crowd as the sun begins to rise")+
          "THE LIGHT IS ALREADY THERE IN THE FIRST FRAME AND IT GROWS FROM THE FIRST SECOND TO THE LAST: it never waits and never holds still until the end. "
          "0 TO 4 SECONDS: the shot begins exactly as @image_1. The sun has just begun to rise in front of him: the faintest deep red-orange warmth already lies across his eyes and the bridge of his nose, barely there, with no edge at all, "
          "and the same faint warmth is on the upper face of EVERY person behind him, the bearded man at the left as well. From the very first second it is slowly growing: by 4 seconds it is clearly stronger than in the first frame, a soft deep red-orange glow across his eyes. "
          "4 TO 11 SECONDS: THE SUN CLIMBS. The light grows steadily stronger and its colour turns from deep red to orange to gold, with no flicker and no jump, the way daylight grows. As it strengthens it reaches gently outward toward his temples. Its edges stay soft and feathered the whole time. "
          "His irises catch it, one tiny point of reflected sun appears in each eye and his pupils shrink. The light on the people behind him grows with it, at the same rate. "
          "11 TO 15 SECONDS: exactly as @image_2, and it holds there, steady, to the last frame. He does not squint, blink hard or look away. "
          +LIGHT12B[LIGHT12B.index("THE LIGHT IS A SUNRISE, NOT A LAMP"):])

LIFE12B=(LIFE12.replace(_b0,"")+" HIS BLINKS: the boy blinks exactly TWICE in the whole shot and no more. The first blink is at about 3 seconds: one quick, natural blink. The second is at about 13 seconds: one quick, natural blink. "
         "At every other moment his eyes stay open, steady and unblinking, fixed on the horizon: from 0 to 3 seconds, and for the whole long stretch from 3 to 13 seconds while the light grows, he does not blink, flutter or half-close his eyes even once. "
         "The people behind him may blink now and then, slowly.")
# draft C (LIGHT12B) has no line and no hard edge, but from 5 to 8 s the first warmth sits in red rings round his eyes. LIGHT12C spreads it evenly over the upper face.
_c0="The faintest warmth begins to show across his eyes and the bridge of his nose: at first a dim, deep red-orange light, barely there, with no edge at all, like the first colour of dawn. "
assert _c0 in LIGHT12B
LIGHT12C=LIGHT12B.replace(_c0,"The faintest warmth begins to show on his skin, lying evenly over the whole upper part of his face from his eyebrows down to his cheekbones: on his brow, the bridge of his nose and the tops of his cheeks just as much as round his eyes. "
         "At first it is a dim, deep red-orange light, barely there, with no edge at all, like the first colour of dawn. It is light FALLING ON his face from in front of him: his eye sockets do not glow, his eyelids and the rims of his eyes do not turn red, "
         "and there are no rings or patches of colour round his eyes. ")
assert "no rings or patches" in LIGHT12C and LIGHT12C.count("SECONDS:")==4
_s12="then the first hard gold sunlight"
assert _s12 in STYLE12
STYLE12B=STYLE12.replace(_s12,"then the first soft, warm sunlight of the day, deep red turning to gold")
# shot 15 with the stones casting shadows in the haze as well (the user: "maybe the stones themselves should also be casting volumetric shadows. Let's just take a look at that before we choose").
# The stones do not move, so their shafts are there from the first frame: both pictures have them.
HANDS15E=HANDS15D+(" THE STONES CAST SHADOWS TOO, from the first frame to the last: behind each upright stone and behind the lintel of the great arch a broad, soft-edged band of shadow reaches through the golden haze toward the camera, "
                   "fanning out from the sun, and between them shafts of sunlight pour through the opening of the arch and the gaps between the stones, exactly as in @image_1 and @image_2. These shafts are steady: they do not move, flicker, sweep or grow. "
                   "They stay gentle, like sunlight through morning mist, and there are no rays in the clear sky above the stones.")
STYLEHANDS=STYLEFAM.replace('low warm sunlight from the left, deep blue sky','the low sun is straight ahead, seen through the great stone arch, so the people are dark shapes rimmed with gold against it, under a deep blue sky')
STYLEFATHER=STYLEFAM.replace('People are weathered, grave and unsmiling, in awe of their gods.','People are weathered and grave, in awe of their gods; only the father looks at the camera.')
# The mother shot with NO ZOOM (the user: "is there a zoom in the middle? we don't want a zoom"): the last picture (m11a) is the first picture (m10a) with only her head turned, so the camera, her size and the boy's shoulder are identical at both ends.
MTURNBACK="without stopping, she turns her head and shoulders back toward her son, so that we see her face in three-quarter view over her shoulder."
ONETORCH=(" TORCHES: there is exactly ONE torch near the camera for the whole shot, the one at the lower right that is carried along with us; it is there in every frame and is the only flame in the foreground. "
          "No other torch ever appears beside the mother or between her and the camera, and no torch or stake ever stands in the ground. The other villagers' torches are far behind her, small and out of focus, each held up in the hand of a walking person; their number does not change.")
STEADY0="The burning torch of bound sticks at the lower right is carried along with us and bobs with each step; it is never planted in the ground. "
STEADY1=("The burning torch of bound sticks at the lower right is carried along with us and HELD STEADY: it stays low, at the same place and the same height in the frame, for the whole shot. "
         "It never lifts, dips, swings or waves; only its flame flickers and streams sideways in the wind. It is never planted in the ground. ")
STEADY2=("The burning torch of bound sticks in the foreground is CARRIED BY THE BOY: his small hand, reaching in from the right, grips the bundle for the whole shot and never lets go. "
         "He holds it up in front of him as he walks, so it travels forward with him and with the camera and stays in about the same place in the frame, swaying only a little, gently, with his steps. "
         "He does not pump it up and down and does not wave it. It never touches the ground and is never planted in the ground; his hand is always on it. ")
ONETORCH2=ONETORCH.replace("the one at the lower right that is carried along with us","the one in the boy's hand")
NOZOOM=" The camera NEVER zooms and NEVER moves closer to her: it keeps exactly the same distance behind the boy, and she is exactly the same size and in the same place in the frame in the last frame as in the first."
# The mother shot from nearer to her, with NO torch, hand or arm in the foreground (the user: "we're getting further and further away from our goal of being closer to the mother.
# The hand and arm shown is totally disembodied and bizarre."). The shot is her face: worried and looking ahead, then her warm look at her son.
def MNEAR(shot):
    return ("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1. "+MWALK+
       "The camera walks close beside a ten-year-old boy, a little lower than his head, keeping pace with him: the dark, soft shape of his head and shoulder stays at the right edge of the frame, close to the lens, for the whole shot; we never see his face. "
       "Close beside him walks his MOTHER, "+shot+", her small blond daughter asleep on her back in a hide sling. She walks the entire time, her head and shoulders rising and falling gently with each step, and she stays exactly the same size in the frame. "
       "0 TO 4 SECONDS: she walks with her face in profile, looking ahead into the dark where everyone is going. She is worried and tense: her brows are drawn and her lips pressed shut; she swallows; her hair stirs in the wind. "
       "4 TO 6 SECONDS: still walking, she feels her son watching her. She turns her head toward him, and as she turns she hides her fear: her brow softens. "
       "6 TO 10 SECONDS: still walking, she holds his eyes. Her eyes are bright on him with deep, quiet encouragement and pride, and the corners of her closed mouth lift in a small, loving smile. She keeps looking at him until the end. The child sleeps on throughout. "
       "LIGHT: warm, flickering torchlight on her face from low on the right, from the boy's torch, which is BELOW THE FRAME and is never seen. There is NO torch, NO flame, NO hand and NO arm in the foreground at any time, and nothing ever passes between her and the camera. "
       "The other villagers' torches are far behind her, small and out of focus, each held up by a walking person; their number does not change.")
# Round 9, the mother shot rethought (the user: "she feels too cold and distant. I think we need to rethink the shot / moment"; then, of four pictures, "Let's see B and D").
# Both are close, and the warmth is in what she does. No torch is near the lens in either first frame (torches near the lens went wrong in every earlier draft of this shot).
NOFIRE=(" There is NO torch, NO stick, NO flame and no extra hand or arm in the foreground at any time, and nothing passes between them and the camera. "
        "The villagers' torches far behind are small and out of focus, each carried by a walking person; their number does not change.")
MKNEEL=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: a close two-shot in profile at night. A mother kneels on one knee in front of her ten-year-old son, her face level with his and close to it; "
        "her small blond daughter sleeps on her back in a hide sling. Far behind them, small and out of focus, other villagers walk slowly past carrying torches. "
        "0 TO 4 SECONDS: with both hands she finishes tying the cord of his hide tunic at his throat: she draws the knot tight, unhurried and sure, her eyes on her hands. The boy stands still and watches her face. "
        "4 TO 7 SECONDS: the knot is done. She smooths the tunic flat on his chest with one palm and lifts her eyes to his. She is afraid for this night and hides it from him: her brow smooths, and her eyes are warm, steady and sure. She lays her hand along the side of his face. "
        "7 TO 10 SECONDS: her hand still on his cheek, she gives one small, slow nod: you are ready. The boy, grave, gives the smallest nod back. They hold each other's eyes until the end. At most the corners of her closed mouth soften. The child sleeps on throughout. "
        "CAMERA: the same close two-shot for the whole shot; the camera does not zoom, does not move closer and does not turn; both faces stay the same size and in the same place. "
        "LIGHT: warm, flickering torchlight on both faces from below and from the right, from the boy's torch, which is BELOW THE FRAME and is never seen."+NOFIRE)
MHOLD=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: a close-up at night. A mother stands holding her ten-year-old son tight against her with both arms: his face is pressed into the fur of her coat, "
       "so we see only the top and back of his tousled head, and he cannot see her face. Her hand is spread on the back of his head. Her small blond daughter sleeps on her back, her head at the left edge of the frame. "
       "Far behind, small and out of focus, other villagers walk on with torches. "
       "0 TO 4 SECONDS: over her son's head she stares out at the black horizon ahead. Here, where he cannot see it, her fear shows: the sun may not come back. Her brows are drawn together, her eyes wide and wet, her lips pressed tight; she swallows. "
       "Her arms tighten round him, and her thumb strokes his hair once. "
       "4 TO 7 SECONDS: she closes her eyes and lowers her cheek onto the top of his head. She breathes in slowly, and out. Her face stills. "
       "7 TO 10 SECONDS: she opens her eyes, and they are calm and steady now: the fear is put away. She loosens her arms a little and bows her head to look down at him, warm and sure, as his head begins to lift toward her. We still do not see his face. "
       "She does not cry and she does not smile. The child sleeps on throughout. "
       "CAMERA: the same close-up for the whole shot; no zoom, no move closer; her face stays the same size and in the same place. "
       "LIGHT: warm, flickering torchlight on her face from the right, from a torch that is OUT OF FRAME and is never seen."+NOFIRE)
# round 9, the mother again (the user: "Show me some options that don't involve stopping walking"): four moments in which she comforts him in mid-stride. Nobody stops at any time.
WALKON=(" THE WALK NEVER STOPS: for all ten seconds both of them keep walking at the same steady, unhurried pace, step after step, and the camera travels with them at that pace. Nobody stops, slows to a halt, kneels or turns round. "
        "She does not cry and she does not smile. The child on her back sleeps on throughout. ")
TORCHSTEADY=(" The boy carries his torch in his outer hand at the same height for the whole shot: it does not swing, bounce or come toward the camera, and it is the only torch near them. "
             "The other villagers' torches are far off, small and out of focus, each carried by a walking person; their number does not change.")
# Shot 13, the sunrise: a real render of the hint of moonlight (the user: "The moonlight looks terrible, it suddenly looks like a painted illustration. I don't think any of your 'free fixes'
# really work ... I think they need to be full video model renders, yeah?" and then "is a draft render an option?"). The editing model has no draft mode, so the cheap look is a
# 5-second piece at 720p; the first and last pictures are frames of the code-made version, only as a guide to how faint the light is.
MOON13=("Keep @Video1 exactly as it is: the same ring of great standing stones and lintels, the same villagers standing still with their backs to us, the same dark blue sky before dawn, the same band of red and orange light low on the horizon "
        "between the stones, growing exactly as it grows now, the same slow camera move, the same timing, the same film grain. It is real documentary film footage and it stays that: photographic, never painted, never smoothed. "
        "Change ONLY the light that lies on the dark people and on the dark stones: add a very, very faint, cool, blue-silver moonlight from straight above, like the glow of a moonlit sky, as in the first frame picture. "
        "It just catches the tops of the people's heads, the tops of their shoulders and the upper folds of their hide clothes, and the top edges of the lintels and the upper parts of the standing stones; lower down it fades away. "
        "It gives them a little roundness and shape, so that they are no longer flat black cut-outs. It is barely there: the people and the stones stay dark, and it is still night, just before dawn. "
        "There is NO moon in the picture, no new glow, beam or haze anywhere in the sky; the grass stays as dark as it is. The moonlight does not flicker or move. Nothing else changes. No music, no voices, no text.")
# Shot 5, the mother, the user's new idea, storyboard J (the user: "have E tighter behind the boy. The father is on the right. They are in the huge march, but the camera stays low so we don't see the
# full extent of the march yet. At the start, the mother is not touching the boy ... she is coming over to the boy. She comforts the boy and she and the father share a look of connection.
# The camera RISES UP like a drone shot as the march continues and as the camera rises the view becomes that of the massive march into the distance that is already in the film")
MWALKJ=("0 to 15 seconds, one continuous shot with no cut. Deep night. A great crowd of Neolithic villagers walks away from us across dark grassland, many of them carrying burning torches. Everybody walks for the whole shot: nobody stops, nobody turns round. "
        "We are close behind a ten-year-old boy in a pale hide tunic, the camera LOW, at the height of the middle of his back. He carries one burning torch of bound sticks in his LEFT hand. His tall father, in a heavy coat of hide and fur, "
        "walks on his RIGHT and holds the boy's right hand in his big left hand for the whole shot. Other walkers are close all round and hide the view ahead. "
        "0 TO 3 SECONDS: exactly @image_1. The camera follows low and close behind the boy. From the left his mother, her small blond daughter asleep in a hide sling on her back, makes her way through the walkers toward his side. She is not touching him yet; her eyes are on him. The boy looks ahead. "
        "3 TO 7 SECONDS: she reaches him and, without breaking her stride, lays her right arm round his shoulders and draws him against her side. She looks down at him and he turns his face up to her: we see both faces in profile in the torchlight. "
        "She is afraid for this night and hides it from him: her eyes are warm, steady and sure. She does not smile. "
        "7 TO 10 SECONDS: the boy, grave, faces forward again. Over his head his mother looks up at his father, and his father turns his head and looks down at her: their eyes meet and hold for a moment, a quiet, steady look of trust between a husband and a wife. "
        "Neither of them smiles. Then both look ahead again. Her arm stays round the boy. "
        "10 TO 15 SECONDS: THE CAMERA RISES straight up, smoothly and steadily, like a drone lifting off: it climbs from the boy's back to high above everyone's heads and tilts down a little, while the three of them walk on below and grow smaller at the bottom of the frame. "
        "As it rises the view ahead opens out: hundreds of villagers and hundreds of torches, a long, dense procession walking away across the dark plain to the black horizon under the stars. The shot ends high above the march, exactly as @image_2. "
        "THROUGHOUT: the boy holds one torch only, in his left hand, in the air, and it never touches the ground. His father never lets go of his hand. Nobody talks and nobody smiles: every mouth is closed. The sleeping child does not wake.")
# storyboard K: J rebuilt from the cut. The shot before ends on the boy from the front, very low, under the stars, torch in his left hand, his right hand free, his eyes lifted up to his right: this shot opens on the reverse of that frame
# (the same low camera, stars, torch and smoke) with his father's back where the boy was looking. Start m5k_1x, end m5k_4b (the high view of the shot after, the torch in the boy's left hand as everywhere else).
MWALKK=("0 to 15 seconds, one continuous shot with no cut. Deep night under a blue-black sky crowded with stars. A great crowd of Neolithic villagers walks away from us across dark open grassland, many of them carrying burning torches. Everybody walks for the whole shot: nobody stops, nobody turns round to face us. "
        "0 TO 3 SECONDS: exactly @image_1. The camera is VERY LOW, at the height of the boy's knees, close behind him and looking up, so the starry sky fills the top of the frame; it follows him at walking pace. "
        "The ten-year-old boy, in a pale hide tunic, walks away from us right of centre. He carries one burning torch of bound sticks in his LEFT hand, its flame streaming to the left; his right hand swings free. "
        "His tall father, long grey hair, a heavy coat of hide and fur, walks one step ahead of him on his RIGHT with his back to us, and the boy looks up at him. "
        "A few steps ahead at the left walks his mother, her small blond daughter asleep in a hide sling on her back. She has looked back over her shoulder at the boy: now she shortens her stride and lets him catch up, drifting across toward his left side. She is not touching him yet. "
        "3 TO 7 SECONDS: she is beside him on his LEFT. Without breaking her stride she lays her right arm round his shoulders and draws him against her side. She looks down at him and he turns his face up to her: we see both faces in profile, warm in the torchlight. "
        "She is afraid for this night and hides it from him: her eyes are warm, steady and sure. She does not smile. "
        "7 TO 10 SECONDS: the boy, grave, faces forward again. His father shortens his stride until he is beside the boy on the right, turns his head back over his left shoulder and looks at the mother; she lifts her eyes to him: over the boy's head their eyes meet and hold for a moment, "
        "a quiet, steady look of trust between a husband and a wife. Neither of them smiles. His father takes the boy's right hand in his big left hand. Then all three look ahead again. Her arm stays round the boy. "
        "10 TO 15 SECONDS: THE CAMERA RISES straight up, smoothly and steadily, like a drone lifting off: it climbs from behind the boy's knees to high above everyone's heads and tilts down a little, while the three of them walk on below and grow smaller at the bottom of the frame. "
        "As it rises the view ahead opens out: the walkers and torches we saw low in the distance become hundreds of villagers and hundreds of torches, a long, dense procession walking away across the dark plain to the black horizon under the stars. The shot ends high above the march, exactly as @image_2. "
        "THROUGHOUT: the boy holds one torch only, in his left hand, in the air, and it never touches the ground. The flames and the smoke always stream the same way. Nobody talks and nobody smiles: every mouth is closed. The sleeping child does not wake.")
# storyboard L = K with the family centred and the camera closer (the user: "the boy and the family should be perfectly centered, not off to the right side, and I think the camera should be closer to their backs so they fill the frame more. The low angle is nice.")
MWALKL=(MWALKK.replace("close behind him and looking up","CLOSE behind his back and looking up, so he and his parents fill the frame")
        .replace("walks away from us right of centre","walks away from us IN THE EXACT CENTRE OF THE FRAME")
        .replace("A few steps ahead at the left walks his mother","Two steps ahead on his LEFT, filling the left third of the frame, walks his mother")
        .replace("THROUGHOUT: ","THROUGHOUT: the boy stays in the exact centre of the frame from the first frame to the last, his mother on his left and his father on his right, and until the camera rises the three of them fill the frame. "))
assert MWALKL.count("EXACT CENTRE OF THE FRAME")==1 and "CLOSE behind his back" in MWALKL and "Two steps ahead on his LEFT" in MWALKL and "stays in the exact centre" in MWALKL
# storyboard M = L tighter still, with a look ahead before the rise (the user: "we don't want all that empty space on the left, so the shot can be even tighter. also after mom & dad connect with a look, they should then look ahead.
# also remember *they are walking this whole time*. their look ahead is what motivates the rise in the drone shot"). Five beats: she comes over, comfort, the look, they look ahead, the rise.
MWALKM=("0 to 15 seconds, one continuous shot with no cut. Deep night under a blue-black sky crowded with stars. A great crowd of Neolithic villagers walks away from us across dark open grassland, many of them carrying burning torches. "
        "EVERYBODY WALKS FOR THE WHOLE SHOT, at the same steady pace from the first frame to the last: heads and shoulders rise and fall with every step, hair and clothes swing. Nobody ever stops, stands still or turns round to face us. "
        "0 TO 3 SECONDS: exactly @image_1. The camera is VERY LOW, at the height of the boy's knees, CLOSE behind his back and looking up, so the starry sky fills the top of the frame; it follows him at walking pace. "
        "The ten-year-old boy, in a pale hide tunic, walks away from us IN THE EXACT CENTRE OF THE FRAME. He carries one burning torch of bound sticks in his LEFT hand, its flame streaming to the left; his right hand swings free. "
        "His tall father, long grey hair, a heavy coat of hide and fur, walks one step ahead of him on his RIGHT with his back to us, and the boy looks up at him. "
        "Two steps ahead on his LEFT walks his mother, her small blond daughter asleep in a hide sling on her back. She has looked back over her shoulder at the boy: now she shortens her stride and lets him catch up, coming close to his left side. She is not touching him yet. "
        "As she comes to him THE CAMERA EASES FORWARD, closer to their backs, until the three of them, seen from the waist up, fill the frame from the left edge to the right edge: her shoulder at the left edge, his father's shoulder at the right edge, "
        "no empty sky or empty space beside them. It stays that close until the camera rises. "
        "3 TO 6 SECONDS: walking close beside him on his LEFT, she lays her right arm round his shoulders and draws him against her side without breaking her stride. She looks down at him and he turns his face up to her: we see both faces in profile, warm in the torchlight. "
        "She is afraid for this night and hides it from him: her eyes are warm, steady and sure. She does not smile. "
        "6 TO 9 SECONDS: the boy, grave, faces forward again. His father, still walking, shortens his stride until he is shoulder to shoulder with the boy on the right, turns his head back over his left shoulder and looks down at the mother; she lifts her eyes to him: "
        "over the boy's head their eyes meet and hold, a quiet, steady look of trust between a husband and a wife. Neither of them smiles. His father takes the boy's right hand in his big left hand. "
        "9 TO 11 SECONDS: the look ends. Together, the father and the mother turn their heads to the front and LOOK AHEAD, chins lifted a little, at something far in front of them; the boy looks ahead too. "
        "For two seconds we see only the backs of their three heads against the stars, still walking, all three looking the same way. Her arm stays round the boy. "
        "11 TO 15 SECONDS: as if to see what they are looking at, THE CAMERA RISES straight up, smoothly and steadily, like a drone lifting off: it climbs from behind their backs to high above everyone's heads and tilts down a little, "
        "while the three of them walk on below and grow smaller at the bottom centre of the frame. "
        "As it rises the view ahead opens out: hundreds of villagers and hundreds of torches, a long, dense procession walking away across the dark plain to the black horizon under the stars. The shot ends high above the march, exactly as @image_2. "
        "THROUGHOUT: the boy stays in the exact centre of the frame from the first frame to the last, his mother on his left and his father on his right. The boy holds one torch only, in his left hand, in the air, and it never touches the ground. "
        "The flames and the smoke always stream the same way. Nobody talks and nobody smiles: every mouth is closed. The sleeping child does not wake.")
# storyboard N = M opening on the boy's walking feet, tilting up to reveal his mother joining them (the user: "start the shot on the boys walking feet and tilt up to reveal the mother is joining them").
_m0=MWALKM.index("0 TO 3 SECONDS:"); _m1=MWALKM.index("3 TO 6 SECONDS:")
MWALKN=(MWALKM[:_m0]+
        "0 TO 2 SECONDS: exactly @image_1. The camera is just above the grass, close behind the ten-year-old boy, looking at his FEET: his two feet in soft hide boots with cuffs of pale fur walk away from us in the exact centre of the frame, step after step, "
        "on dark trampled grass lit by the torch he carries; at the right, one step ahead, his father's bigger boots walk too. The camera follows them at walking pace. "
        "2 TO 4 SECONDS: without a cut THE CAMERA TILTS UP, smoothly, from his feet up his back. It stays very low and close behind him and ends looking up at the three of them from the waist up, with the starry sky filling the top of the frame. "
        "The tilt shows the boy in his pale hide tunic IN THE EXACT CENTRE OF THE FRAME, carrying one burning torch of bound sticks in his LEFT hand, its flame streaming to the left, his right hand swinging free; "
        "his tall father, long grey hair, a heavy coat of hide and fur, walking one step ahead on his RIGHT with his back to us; and, the surprise of the tilt, HIS MOTHER on his LEFT, her small blond daughter asleep in a hide sling on her back. "
        "She has dropped back from a step ahead and is coming to his side, looking back over her shoulder at him. She is not touching him yet. "
        "The three of them fill the frame from the left edge to the right edge: her shoulder at the left edge, his father's shoulder at the right edge, no empty sky or empty space beside them. The camera stays that close until it rises. "
        +MWALKM[_m1:].replace("3 TO 6 SECONDS:","4 TO 7 SECONDS:").replace("6 TO 9 SECONDS:","7 TO 10 SECONDS:").replace("9 TO 11 SECONDS:","10 TO 12 SECONDS:").replace("11 TO 15 SECONDS:","12 TO 15 SECONDS:"))
assert MWALKN.count("SECONDS:")==6 and "12 TO 15 SECONDS: as if to see" in MWALKN and "TILTS UP" in MWALKN and "0 TO 3 SECONDS" not in MWALKN
# storyboard O = N with the mother's feet in the opening frame too (the user: "The mother's feet obviously need to be present in the first shot of the feet on the ground.").
_n0="at the right, one step ahead, his father's bigger boots walk too. The camera follows them at walking pace. "
_n1="and, the surprise of the tilt, HIS MOTHER on his LEFT, her small blond daughter asleep in a hide sling on her back. She has dropped back from a step ahead and is coming to his side, looking back over her shoulder at him. She is not touching him yet. "
assert _n0 in MWALKN and _n1 in MWALKN
MWALKO=(MWALKN.replace(_n0,"at the right, one step ahead, his father's bigger boots walk too; and at the left, close beside him and half a step ahead, HIS MOTHER'S FEET walk in step with his: hide boots bound with thongs, dark leggings, "
                           "the ragged fur-edged hem of her long tan hide coat swinging at her knees. Three pairs of feet, hers, his and his father's, walk on side by side; hers drift a little closer to his. The camera follows them at walking pace. ")
               .replace(_n1,"and close on his LEFT, half a step ahead, the woman whose feet we have been watching: HIS MOTHER, in her long tan hide coat, her small blond daughter asleep in a hide sling on her back. "
                            "She is looking back over her shoulder at him and letting him come level with her. She is not touching him yet. "))
assert "HIS MOTHER'S FEET" in MWALKO and "whose feet we have been watching" in MWALKO and MWALKO.count("SECONDS:")==6
# draft O brought a SECOND woman in from the left edge at 4 s to do the embrace (two mothers for a second), and hid his torch from 4.5 to 8 s.
# Same pictures, firmer wording: she is level with him from the first frame, she is the only woman, nobody enters the frame, the torch stays in view.
_p0="at the left, close beside him and half a step ahead, HIS MOTHER'S FEET"
_p1="and close on his LEFT, half a step ahead, the woman whose feet we have been watching: HIS MOTHER, in her long tan hide coat, her small blond daughter asleep in a hide sling on her back. She is looking back over her shoulder at him and letting him come level with her. She is not touching him yet. "
_p2="4 TO 7 SECONDS: walking close beside him on his LEFT, she lays her right arm round his shoulders"
_p3="The boy holds one torch only, in his left hand, in the air, and it never touches the ground."
assert all(x in MWALKO for x in (_p0,_p1,_p2,_p3))
MWALKP=(MWALKO.replace(_p0,"at the left, close beside him and level with him, HIS MOTHER'S FEET")
               .replace(_p1,"and close on his LEFT, shoulder to shoulder with him, the woman whose feet we have been watching: HIS MOTHER, in her long tan hide coat, her small blond daughter asleep in a hide sling on her back. "
                            "She has been beside him all along. She walks level with him, so close that her coat brushes his arm, her face turned down toward him. She is not touching him yet. ")
               .replace(_p2,"4 TO 7 SECONDS: the same woman, still walking close beside him on his LEFT, lays her right arm round his shoulders")
               .replace(_p3,"There is only ONE woman beside the boy in this shot: his mother, the woman whose feet walk at his left in the first frame. She stays at his left side from the first frame to the last and is never out of the frame once the camera has tilted up. "
                            "NOBODY ENTERS THE FRAME FROM ITS LEFT OR RIGHT EDGE at any time: no arm, hand or shoulder ever reaches in from outside the frame, and nobody walks between the boy and his mother. "
                            "The boy holds one torch only, upright in his left hand, a little out in front of him, so that its flame burns in front of them both and stays in view; it is never hidden behind her, and it never touches the ground."))
assert "level with him, HIS MOTHER'S FEET" in MWALKP and "NOBODY ENTERS THE FRAME" in MWALKP and "the same woman" in MWALKP and MWALKP.count("SECONDS:")==6
# The user on draft O: "Yes, we obviously need a corrected draft. Also, the drone should not fall behind them. It should go straight up and stay above them, and they may even fall out of the bottom of the frame.
# It might be that the drone moves slightly ahead of them, or it zooms in on the distance a little bit, I think. I'd render four drafts. Let's take a look at different things and see what we get."
# Four versions of the rise on the corrected wording (one mother only). The rise now starts at 11 s (in draft O it began at about 10.5 s anyway).
_q0="10 TO 12 SECONDS: "; _q1="For two seconds we see"; _q2="THROUGHOUT: the boy stays in the exact centre of the frame from the first frame to the last, his mother on his left and his father on his right."
assert all(x in MWALKP for x in (_q0,_q1,_q2,"12 TO 15 SECONDS:","THROUGHOUT:"))
_base=MWALKP.replace(_q0,"10 TO 11 SECONDS: ").replace(_q1,"For a moment we see").replace(_q2,"UNTIL THE CAMERA RISES the boy stays in the exact centre of the frame, his mother on his left and his father on his right.")
_head=_base[:_base.index("12 TO 15 SECONDS:")]; _tail=_base[_base.index("UNTIL THE CAMERA RISES"):]
_rise=("11 TO 15 SECONDS: as if to see what they are looking at, THE CAMERA RISES STRAIGHT UP, smoothly and steadily, like a drone lifting off from just behind their shoulders. IT NEVER FALLS BEHIND THEM: "
       "as it climbs it keeps travelling forward at their walking pace, so it stays directly above their heads, and it keeps looking ahead toward the horizon, not down at them. The three of them do not shrink into the distance: "
       "they stay the same size and sink toward the bottom edge of the frame as the camera lifts over them. As it rises the view ahead opens out: hundreds of villagers and hundreds of torches, a long, dense procession walking away "
       "across the dark plain to the black horizon under the stars. ")
_ends={'1':"At the last frame only their heads and shoulders are left along the very bottom edge of the frame: the sleeping child, his mother's head, the flame of his torch, his head and his father's fur shoulders, with the whole march ahead of them, exactly as @image_2. ",
       '2':"They slide out of the bottom of the frame and are gone. The camera goes on climbing straight up, still keeping pace with the walkers below, and the shot ends high above the heads and torches of the march, looking along it to the horizon, exactly as @image_2. ",
       '3':"They slide out of the bottom of the frame and are gone. Still rising, the camera now DRIFTS FORWARD, a little faster than the walkers, gliding over the heads and torches of the people in front, and the shot ends high over the middle of the march, looking along it to the horizon, exactly as @image_2. ",
       '4':"They slide out of the bottom of the frame and are gone. Then, holding its height, the camera slowly PUSHES IN toward the far head of the procession: the distant line of torches grows larger and nearer, and the shot ends close on the marchers and their torches, exactly as @image_2. "}
_q3="She stays at his left side from the first frame to the last and is never out of the frame once the camera has tilted up."
assert _q3 in _tail
_tail=_tail.replace(_q3,"She stays at his left side for the whole shot, and from the tilt up until the camera rises over them she is always in the frame.")
MWALKQ={k:_head+_rise+e+_tail for k,e in _ends.items()}
assert all(v.count("SECONDS:")==6 and "IT NEVER FALLS BEHIND THEM" in v and "grow smaller at the bottom centre" not in v and "NOBODY ENTERS THE FRAME" in v for v in MWALKQ.values())
# Drafts Q2 to Q4 have no family in their end picture, so the model made up their looks: the mother came out with long loose hair (red-brown, blond, dark) and the boy with a longer bob.
# MWALKR: version 2 (they drop out of the frame) with their looks pinned in words, as in draft Q1 and in the film.
MWALKR=(MWALKQ['2']+" THEIR LOOKS, from the moment the camera tilts up: his mother has dark brown hair TIED BACK at the nape of her neck, never loose and never blond; she is about thirty-five, weathered and grave. "
        "The boy has SHORT, tousled, reddish-brown hair cut above his ears, never a long bob. The little girl asleep in the sling on her mother's back is about two years old, small, with fair hair. "
        "His father has long grey-brown hair and a heavy fur collar. Nobody's hair or face changes during the shot.")
assert "TIED BACK" in MWALKR and MWALKR.count("SECONDS:")==6
# The user on the four drafts: "The timing of everything and the framing of everything in draft number 1 ... is perfect. ... use number 1, but simply continue the move a little bit longer so that they drop out of the frame
# and we see longer into the distance. ... a little bit of a zoom towards the distance, towards the marchers in the distance. ... It's also okay if this shot ends up being longer."
# Two ways. MWALKS: one new 20-second take, draft 1's wording to 15 s and then the move goes on (no join, but a new roll of the dice).
# MWALKX: a 5-second continuation that starts on the last frame of the finished draft 1 (keeps draft 1 exactly; joined at 15 s, where the rise in draft 1 has come to rest).
_s0="0 to 15 seconds, one continuous shot with no cut."; _s1=_ends['1']
assert MWALKQ['1'].startswith(_s0) and MWALKQ['1'].count(_s1)==1
_looks=(" THEIR LOOKS, from the moment the camera tilts up: his mother has dark brown hair TIED BACK in a braid at the nape of her neck, never loose and never blond; she is about thirty-five, weathered and grave. "
        "The boy has SHORT, tousled brown hair cut above his ears, never a long bob. The little girl asleep in the sling on her mother's back is about two years old, small, with fair hair. "
        "His father has long grey hair and a heavy fur collar. Nobody's hair or face changes during the shot.")
MWALKS=(MWALKQ['1'].replace(_s0,"0 to 20 seconds, one continuous shot with no cut.").replace(_s1,
        "By 15 seconds only their heads and shoulders are left along the very bottom edge of the frame: the sleeping child, his mother's head, the flame of his torch, his head and his father's fur shoulders, with the whole march ahead of them. "
        "15 TO 18 SECONDS: THE CAMERA KEEPS RISING, without a pause, at the same steady speed, still keeping pace with the walkers and still looking ahead: the family slides down out of the bottom of the frame and is gone, "
        "and the walkers in front of them, seen from a little above, fill the bottom of the frame. We see further and further along the procession toward the horizon. "
        "18 TO 20 SECONDS: as the rise comes gently to rest THE CAMERA ZOOMS IN A LITTLE, slowly, toward the distant marchers and their torches far ahead: only a slight zoom. The shot ends exactly as @image_2. ")+_looks)
MWALKS+=(" THE WHOLE PROCESSION IS WALKING, TO THE VERY LAST FRAME, in the high view and during the zoom as well: every person strides on at the same steady pace, legs scissoring, heads and shoulders bobbing with each step, "
         "torches swaying with the stride. Nobody ever stops, stands, slows or waits; the last frame is a moment caught in mid-stride.")
assert MWALKS.count("SECONDS:")==8 and "0 to 15 seconds" not in MWALKS and "TIED BACK" in MWALKS
MWALKX=("0 to 5 seconds, one continuous shot with no cut: the last five seconds of a longer take, so everybody is ALREADY WALKING in the first frame. Deep night under a blue-black sky with stars. "
        "A great torch-lit procession of Neolithic villagers walks away from us across dark open grassland to the black horizon. EVERYBODY WALKS FOR THE WHOLE SHOT at the same steady pace: heads and shoulders rise and fall with every step. Nobody stops, stands still or turns round. "
        "The shot begins exactly as @image_1: the camera is high, close behind a family seen from behind along the very bottom edge of the frame: a small fair-haired child asleep in a sling on her mother's back, the mother with her arm round her ten-year-old son, "
        "the flame of the torch he carries, and his grey-haired father in a heavy fur collar, with the whole march ahead of them. "
        "0 TO 3 SECONDS: THE CAMERA RISES STRAIGHT UP, smoothly and slowly, starting gently, still travelling forward at the walkers' pace and looking ahead toward the horizon, not down. The family does not shrink into the distance: "
        "they slide down out of the bottom of the frame and are gone, and the walkers in front of them, seen from a little above, fill the bottom of the frame. We see further along the procession. "
        "3 TO 5 SECONDS: as the rise comes gently to rest THE CAMERA ZOOMS IN A LITTLE, slowly, toward the distant marchers and their torches far ahead: only a slight zoom. The shot ends exactly as @image_2. "
        "As they leave the frame the family keep walking and keep looking ahead: nobody turns, nobody looks at the camera, and the mother's arm stays round the boy. The flames and the smoke always stream the same way. "
        "Nobody talks. No cut, no fade, no flash, and no change of light, colour or grain at any time.")
assert MWALKX.count("SECONDS:")==2
# The user on draft 4: "Number 4 is really great, except the father begins a little bit out of frame to the right. He's not as close as he is in the others. Let's make sure he's close.
# Otherwise, the movement of everything is fantastic, but the people aren't walking. They're standing still, which is very weird, so obviously, we want the people walking."
# (In draft 4 the marchers in the high view keep their places and postures from 12 s on.) MWALKT: draft 4's wording with the father close, the whole march walking to the last frame, and the looks pinned.
# and, after seeing draft 4 again: "the father, near the end or in the middle of the shot, kind of moves away to the right, which isn't as strong. Keep him, keep them both close together.
# The move up, drone up, and zoom forward is all great, but the people have to be walking. Very important."
_t0="Then, holding its height, the camera slowly PUSHES IN toward the far head of the procession: "
assert MWALKQ['4'].count(_t0)==1
MWALKT=(MWALKQ['4'].replace(_t0,"Below the camera THE MARCH KEEPS WALKING: we look down on hundreds of people striding away from us, legs scissoring, feet lifting from the grass, shoulders rocking from side to side with every step. "
        "Then, holding its height, the camera slowly PUSHES IN toward the far head of the procession, gaining on the walkers only slowly because they are walking the same way: ")
        +" HIS FATHER STAYS CLOSE: from the moment the camera tilts up until it rises over them his whole head and both his shoulders are inside the frame, right beside the boy on the right, their arms almost touching. "
        "Through the embrace and through the look between the parents he stays there, as close to the boy as the mother is on the other side: the three of them walk as one tight group. "
        "He is never cut off by the right edge of the frame and he never drifts away to the right. "
        "THE WHOLE PROCESSION IS WALKING, TO THE VERY LAST FRAME, in the high view as well: every marcher strides forward away from us, legs stepping, heads and shoulders bobbing with each step, cloaks swinging, "
        "torches swaying and moving forward with the people who carry them. People overtake one another and fall behind a little, and the whole column visibly advances across the grass. "
        "Nobody stands still, the crowd never freezes into a still picture while the camera moves over it, and the last frame is a moment caught in mid-stride."+_looks)
assert MWALKT.count("SECONDS:")==6 and "PUSHES IN" in MWALKT and "TIED BACK" in MWALKT and "THE MARCH KEEPS WALKING" in MWALKT
MWALKE=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: at night we follow close behind a mother and her ten-year-old son as they walk away from us across dark grass, side by side, seen from the knees up. "
        "At the start she walks close beside him without touching him. Her small blond daughter sleeps on her back in a hide sling, her face toward us. Far ahead the procession walks toward the black horizon with small torches. "
        "0 TO 2.5 SECONDS: they walk side by side with the others, she close at his side, both facing the way ahead. "
        "2.5 TO 5 SECONDS: still walking, she lays her arm along his shoulders and closes her hand on his far shoulder. She looks down at him and he looks up at her: we see both faces in profile. She is afraid for this night and hides it from him: her eyes are warm, steady and sure. "
        "5 TO 7.5 SECONDS: the boy, grave, turns his face forward again and walks a little taller. She keeps watching him for two more steps. "
        "7.5 TO 10 SECONDS: she faces forward too and draws him close against her side. They walk on together toward the distant torches, their backs to us. "
        "CAMERA: follows behind them at the same distance and the same height for the whole shot; no zoom; it does not pass them or swing round."+WALKON+TORCHSTEADY)
MWALKF=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: at night the camera walks beside a mother and her ten-year-old son and sees them from the side, from the waist up, both walking toward the right. "
        "The boy is nearer the camera; she walks close at his far side with ONE arm round his shoulders, that one hand resting on his chest; her other arm is never seen. Her small blond daughter sleeps on her back in a hide sling. Far behind them other villagers walk with torches. "
        "0 TO 2.5 SECONDS: as they walk she looks down at the side of his face, worried and tender. The boy walks on, his eyes ahead. "
        "2.5 TO 5 SECONDS: without breaking her stride she bends her head and presses her mouth and nose into the top of his hair for two steps, her eyes closed. "
        "5 TO 7.5 SECONDS: she lifts her head. He looks up at her. She is afraid for this night and hides it from him: she holds his eyes, warm, steady and sure. "
        "7.5 TO 10 SECONDS: he looks ahead again and walks a little taller. She looks ahead too, her arm still round his shoulders, and they walk on side by side. "
        "CAMERA: travels beside them in profile at the same distance for the whole shot; no zoom; both faces stay the same size."+WALKON+TORCHSTEADY)
MWALKG=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: at night a mother and her ten-year-old son walk side by side toward the camera, seen from the hips up, as the camera moves backward ahead of them. "
        "She has ONE hand cupped round the side of his head; her other arm hangs at her side. Her small blond daughter sleeps on her back in a hide sling. Far behind them other villagers walk with torches. "
        "0 TO 2.5 SECONDS: they walk; she looks down at him tenderly. The boy walks with his eyes on the ground ahead of his feet. "
        "2.5 TO 5 SECONDS: she lifts her eyes and stares out past the camera at the black horizon, and here, where he cannot see it, her fear shows: the sun may not come back. Her brows are drawn together, her eyes wide, her lips pressed tight; she swallows. The boy still looks down. "
        "5 TO 7.5 SECONDS: he lifts his face and looks up at her. In the same moment she puts the fear away: her brow smooths and she looks down at him with warm, steady, sure eyes. "
        "7.5 TO 10 SECONDS: he looks ahead and walks a little taller. She looks ahead too, calm and composed now, her hand still on his head. "
        "CAMERA: moves backward ahead of them at their pace, the same framing for the whole shot; no zoom; her face stays the same size. "
        "LIGHT: warm, flickering torchlight on both faces from below and from the right, from the boy's torch, which is BELOW THE FRAME and is never seen."+WALKON+NOFIRE)
MWALKH=("0 to 10 seconds, one continuous shot, exactly the people and the framing of @image_1: at night, a wide shot from low in the grass: a mother and her ten-year-old son walk side by side toward the camera, full figures under a black sky full of stars. "
        "Her small blond daughter sleeps on her back in a hide sling. The boy carries a torch in his outer hand. Far behind them other villagers walk with torches. "
        "0 TO 2.5 SECONDS: they walk toward us. Without slowing she reaches her hand down toward his and closes her big hand round his small one. "
        "2.5 TO 5 SECONDS: hand in hand, she looks down at him and he looks up at her. She is afraid for this night and hides it from him: her eyes are warm, steady and sure. "
        "5 TO 7.5 SECONDS: nearer to us now, the boy, grave, looks ahead and walks a little taller. She keeps watching him. "
        "7.5 TO 10 SECONDS: she looks ahead too. They walk on hand in hand, nearer still, and we see them from the waist up. "
        "CAMERA: low, moving backward ahead of them a little more slowly than they walk, so that they come steadily nearer during the shot; no zoom and no cut."+WALKON+TORCHSTEADY)
# Shot 13 again, with the people alive. Measured (21 Dec): with the slow move in taken out, the people in the film's sunrise shot move about a fifth as much as in its first draft:
# each round of "no breath, slower sun" also made them stiller, until the shot is close to a still picture with a zoom on it (the user: "more like a still than they were before").
_p13a=("They stand rooted and silent, with only a slight natural sway and hair stirring in a light breeze. At about 6 seconds the person at the far left edge slowly bows their head a little. "
       "At about 10 seconds the long-haired person at the right lifts their head a little higher toward the light. Nobody sighs, heaves, or breathes out visibly; no shoulders rise or fall.")
_p13b=("They are living people, watching: this is never a freeze-frame or a photograph. For the whole shot every one of them keeps moving a little, each in their own time: they shift their weight from one foot to the other; "
       "heads tilt, lift and turn a little, toward the light and toward a neighbour; shoulders rise and fall slowly as they breathe; their hair, the fur at their collars and the edges of their hide cloaks keep stirring in the dawn breeze. "
       "At about 6 seconds the person at the far left edge slowly bows their head a little. At about 10 seconds the long-haired person at the right lifts their head a little higher toward the light. "
       "At about 12 seconds two people near the middle lean their heads toward each other for a moment. All of it is small, slow and reverent.")
assert SUNRISE4.count(_p13a)==1
SUNRISE5=SUNRISE4.replace(_p13a,_p13b)
# MWALKU (21 Dec): ONE take of 23 seconds that replaces the mother shot AND the march shot that follows it (0:51 to 1:14 in the film). The user: "It'll begin low, it'll rise above the parents,
# and they fall out of frame. We'll be looking at a very wide shot of the march going off into the distance, and then the camera will zoom in, just the way it does in the film right now."
# (First run refused by the model's content checker, HTTP 422 model_moderated, nothing came back: the new sentences were reworded without 'march' beside the torches.)
# The end picture is the film's own last frame of that zoom (stills/r9/m5u_end.jpg, film frame 1775), so the shot ends exactly where the film's march shot ends and the cut to the boy's face stays.
_u0="11 TO 15 SECONDS:"; _u1=" UNTIL THE CAMERA RISES the boy stays"
assert MWALKT.count(_u0)==1 and MWALKT.count(_u1)==1 and MWALKT.startswith("0 to 15 seconds, one continuous shot with no cut.")
MWALKU=("0 to 23 seconds, one continuous shot with no cut."+MWALKT[len("0 to 15 seconds, one continuous shot with no cut."):MWALKT.index(_u0)]+
        "11 TO 14 SECONDS: as if to see what they are looking at, THE CAMERA RISES STRAIGHT UP, smoothly and steadily, like a drone lifting off from just behind their shoulders. IT NEVER FALLS BEHIND THEM: as it climbs it keeps travelling forward "
        "at their walking pace, so it stays directly above their heads, and it keeps looking ahead toward the horizon, not down at them. The three of them do not shrink into the distance: they stay the same size and sink toward the bottom edge "
        "of the frame as the camera lifts over them, then slide out of the bottom of the frame and are gone. "
        "14 TO 16 SECONDS: THE VERY WIDE VIEW. The camera has stopped rising, a few metres above the heads of the walkers, still travelling forward at walking pace. We look along the whole procession from behind and above: "
        "hundreds and hundreds of villagers walking away from us across the dark open plain on their way to the midsummer sunrise, each family carrying a torch to light the path, the procession stretching away in one long curve to the black horizon under the stars, with dark empty grassland on either side of it. "
        "A good amount of pale woodsmoke rises from all the torches and hangs and drifts above the crowd, lit orange from below. "
        "Below the camera EVERYBODY KEEPS WALKING: we look down on people striding away from us, legs scissoring, feet lifting from the grass, shoulders rocking from side to side with every step. "
        "16 TO 23 SECONDS: THE ZOOM IN. Holding its height, the camera glides slowly and steadily forward over the heads of the walkers and zooms in toward the distant walkers at the far head of the procession. "
        "It gains on the walkers only slowly, because they are walking the same way. The far-off line of torches grows larger and nearer until the torches and the walkers under them fill the frame from edge to edge; "
        "the smoke rising from the torches thickens in the picture; the nearest walkers slide away under the bottom edge one after another. The move is smooth and even, it never stops or hesitates, "
        "and the shot ends exactly as @image_2: the torchlit backs of the villagers, seen from just above their heads, the procession curving away to the horizon."
        +MWALKT[MWALKT.index(_u1):])
assert MWALKU.count("SECONDS:")==8 and "0 to 15 seconds" not in MWALKU and "TIED BACK" in MWALKU and "HIS FATHER STAYS CLOSE" in MWALKU and "THE WHOLE PROCESSION IS WALKING" in MWALKU
# Shot 5, the user (21 Dec, of the 23-second take with my added push): "the zoom is much too radical, much too fast, and it doesn't pan to the left enough. It should end with the
# very last torch in the line, the farthest one away, in the center of the frame. Let it take as long as it needs to do that while moving at the same speed as it does in the original film."
# Measured: the take's own zoom runs at the film's speed (10.5 % closer a second against 10.2); my added push doubled it. Centring the last torch needs 2.4 times more zoom and a pan left,
# which cannot be had by enlarging the take. MCONT is a second clip that carries the move on from the finished take's last frame to the far torch (stills/r9/m5w_far_a.jpg): 2.4 times in 9 seconds = 10.2 % a second.
MCONT=("0 to 9 seconds, one continuous shot with no cut: the continuation of a camera move that is already under way. Night, 2500 BC. From high above and behind, we look along a great procession of Neolithic villagers "
       "walking away from us across dark open grassland on their way to the midsummer sunrise, each family carrying a burning torch to light the path. The procession winds away to the left toward the black horizon, thinning to single tiny points of flame; smoke rises from the torches. "
       "THE CAMERA IS ALREADY MOVING IN THE VERY FIRST FRAME: it is zooming in, steadily and unhurriedly, and it never stops, pauses, speeds up or jerks. From the first frame it keeps zooming in at the same calm speed, about one tenth closer every second, "
       "and while it zooms it PANS SLOWLY AND SMOOTHLY TO THE LEFT, following the line of torches toward its far end. The walkers in the foreground slide out of the bottom and the right of the frame as the view closes in on the distance. "
       "7 TO 9 SECONDS: the move eases gently to rest exactly as @image_2: the last, farthest torch of the procession is in the exact centre of the frame; left of it there is only dark empty grassland, the low black ridge of the horizon and the night sky; the line of torches leads in from the lower right. "
       "EVERYBODY KEEPS WALKING for the whole shot: small figures striding away from us, shoulders rocking with each step; the flames stream and flicker and the smoke drifts. Nobody stops, turns round or looks at the camera. "
       "No new torch or fire appears, and nothing lights up in the dark land on the left.")
# MWALKZ (21 Dec): the 23-second take again, with the family IN THE THICK OF THE CROWD and the ending timed like the film's march shot. The user: "there's a huge gap between
# the family and the line itself. they should be in with the thick crowd, not far behind it. also, are you sure that the wide shot of the march and the timing of when the zoom starts,
# and the timing of how fast it zooms in, and the position of the last frame is all identical, exactly, to what's in the film now?" Measured against the film's march shot: only the
# last frame was identical; the film's zoom starts 7 s before the end from a held view (12 to 15 % a second), the take's crept in from the rise; and the take's wide view was over empty
# grass because the family walked alone, ten metres behind the back row, from the first frame. New start picture: stills/r9/m5z_c.jpg (the same feet, a packed crowd two paces ahead).
_z0="at the same steady pace from the first frame to the last: heads and shoulders rise and fall with every step, hair and clothes swing."
_z1="Three pairs of feet, hers, his and his father's, walk on side by side; hers drift a little closer to his."
_z2="with the starry sky filling the top of the frame."
_z3="then slide out of the bottom of the frame and are gone."
_z4="We look along the whole procession from behind and above:"
_z5="with dark empty grassland on either side of it."
_z6="16 TO 23 SECONDS: THE ZOOM IN. Holding its height,"
for _z in (_z0,_z1,_z2,_z3,_z4,_z5,_z6): assert MWALKU.count(_z)==1, _z
MWALKZ=(MWALKU.replace(_z0,_z0+" THE BOY AND HIS PARENTS WALK IN THE THICK OF THIS CROWD, in the middle of it, for the whole shot: other villagers walk two paces in front of them, beside them and behind them. They are never behind the crowd, and there is never open ground between them and the walkers ahead of them.")
 .replace(_z1,_z1+" Beyond their feet, only two or three paces ahead and right across the background, walk the legs and boots of many other villagers, row behind row, lit by their torches: the three walk in the thick of the procession.")
 .replace(_z2,_z2+" Just ahead of them, seen between and beyond their shoulders, are the torch-lit backs and heads of the villagers who walk in front of them, close, an arm's length away, and their torches.")
 .replace(_z3,_z3+" As the camera lifts over their heads it finds the procession PACKED CLOSE IN FRONT OF THEM: the backs, heads and torches of other walkers begin an arm's length ahead of the family and fill the lower part of the frame from edge to edge, row upon row, without a break, all the way to the far torches. There is NO GAP and no empty grass between the family and the people ahead of them: the family was walking in the middle of the crowd.")
 .replace(_z4,"We look along the whole procession from inside it and above it: the nearest walkers are directly under the camera, and their heads, shoulders and torches fill the bottom of the frame right down to its bottom edge, with no empty grass at the bottom of the frame;")
 .replace(_z5,"with dark empty grassland only at the far left and the far right, beside the procession. From 14 to 16 seconds the camera HOLDS this very wide view: it does not rise any more and it does NOT zoom yet.")
 .replace(_z6,"16 TO 23 SECONDS: THE ZOOM IN. The zoom begins at 16 seconds, not before, out of the held wide view, and from its first moment to the last frame it runs at ONE EVEN SPEED for all seven seconds. Holding its height,"))
assert "TIED BACK" in MWALKZ and "HIS FATHER STAYS CLOSE" in MWALKZ and MWALKZ.count("SECONDS:")==8 and "IN THE THICK OF THIS CROWD" in MWALKZ and "ONE EVEN SPEED" in MWALKZ
# MWALKZ2 (21 Dec): MWALKZ again, prepared for a retry (runs only on the user's yes): in draft Z the gap was closed, but his mother smiled at the boy (7 to 10 s) and the zoom
# began about a second later than the film's (6 s before the end instead of 7).
_z7="She does not smile."
_z8="The zoom begins at 16 seconds, not before,"
assert MWALKZ.count(_z7)==1 and MWALKZ.count(_z8)==1
MWALKZ2=(MWALKZ.replace(_z7,"SHE DOES NOT SMILE, not even faintly: her mouth stays closed and level, its corners never lift, her cheeks never rise; the warmth is only in her eyes and in her arm round him. When she looks up at his father her face is just as grave.")
 .replace(_z8,"The zoom begins at 16 seconds exactly, not before and not later, and it is already at its full speed by 17 seconds;"))
# MWALKY (21 Dec): the same take as MWALKU, but ONE take of 32 seconds, with no join: the zoom carries on at the film's speed and pans left to end on the farthest torch (stills/r9/m5w_far_a.jpg).
# From the very wide view to that picture is about 5.3 times closer in 16 seconds = 10.4 % a second, the film's speed (10.2). Prepared for the board's second button; not run.
_y0="16 TO 23 SECONDS: THE ZOOM IN."; _y1=" UNTIL THE CAMERA RISES the boy stays"
assert MWALKU.count(_y0)==1 and MWALKU.count(_y1)==1
MWALKY=("0 to 32 seconds, one continuous shot with no cut."+MWALKU[len("0 to 23 seconds, one continuous shot with no cut."):MWALKU.index(_y0)]+
        "16 TO 32 SECONDS: THE LONG ZOOM IN. Holding its height, the camera glides slowly and steadily forward over the heads of the walkers and zooms in toward the distant walkers at the far head of the procession. "
        "There is no hurry: it zooms at one calm, even speed from start to finish, about one tenth closer every second, and never speeds up. It gains on the walkers only slowly, because they are walking the same way. "
        "The far-off line of torches grows larger and nearer; the smoke rising from the torches thickens in the picture; the nearest walkers slide away under the bottom edge one after another. "
        "FROM ABOUT 22 SECONDS, still zooming at the same speed, THE CAMERA ALSO PANS SLOWLY AND SMOOTHLY TO THE LEFT, following the line of torches where the procession curves away to the left toward the horizon, "
        "closing in on the far end of the line where it thins to single tiny points of flame. The walkers in the foreground slide out of the bottom and the right of the frame. "
        "The move is smooth and even, it never stops, hesitates or jerks, and in the last two seconds it eases gently to rest exactly as @image_2: the last, farthest torch of the procession is in the exact centre of the frame; "
        "left of it there is only dark empty grassland, the low black ridge of the horizon and the night sky; the line of torches leads in from the right. No new torch or fire appears, and nothing lights up in the dark land on the left."
        +MWALKU[MWALKU.index(_y1):])
assert MWALKY.count("SECONDS:")==8 and "0 to 23 seconds" not in MWALKY and "16 TO 23" not in MWALKY and "HIS FATHER STAYS CLOSE" in MWALKY and "THE WHOLE PROCESSION IS WALKING" in MWALKY
# ---- 21 Dec, the cut review ("work on the logic / continuity of the cuts"). Two jobs PREPARED here; each runs only on the user's own yes. ----
# V3LIGHT: a new shot 3. Cut 2>3 was a jump (the father seen from behind twice, open grass then suddenly a village street) and cut 3>4 gave the boy a burning torch from nowhere.
# The new shot is seen from the side at the edge of the village: his father lights the boy's own torch, the boy walks on with it, the village streams out behind them.
V3LIGHT=("0 to 13 seconds, one continuous shot with no cut. Deep night at the edge of a Neolithic village of low round huts with shaggy thatched roofs. The only light is the orange light of burning torches of bound reeds. "
 "A weathered father of about forty-five (tangled shoulder-length brown hair going grey, a grey-brown beard, a plain worn brown hide tunic, no fur) and his ten-year-old son (tousled light-brown hair, a pale tan hide tunic, fur-cuffed boots). Nobody smiles and nobody speaks: every mouth stays closed. "
 "0 TO 1 SECOND: exactly @image_1. The father bends toward his son and holds the burning head of his torch against the head of the boy's own small torch, which the boy holds up to it with both hands. The boy watches the flame, solemn, his eyes wide. "
 "In the background villagers with torches walk toward us along the path between the huts, at an unhurried walking pace, for the whole shot. "
 "1 TO 4 SECONDS: THE BOY'S TORCH CATCHES. A small flame creeps over its reeds, grows, and stands up on its own, and the light on the boy's face grows brighter. The father lifts his own torch away and slowly straightens to his full height, looking down at his son. "
 "The boy looks from the new flame up to his father's face for one beat, grave and proud, then takes his torch in his LEFT hand alone and lifts it. "
 "4 TO 8 SECONDS: the boy turns to the RIGHT and sets off walking toward the right side of the frame, at a steady pace, holding his burning torch up in his left hand, looking ahead into the dark. "
 "His father watches him go for one step, then walks after him, one step behind, his own torch upright in his right hand. The camera drifts slowly to the right with them, keeping them in the frame. "
 "Behind them the villagers from the path arrive, and more men and women in hide coats, hoods and furs come out of the dark doorways of the huts carrying torches and fall in behind them. "
 "8 TO 13 SECONDS: father and son walk on, in profile, the boy at the right third of the frame and his father in the middle, and the whole village now streams after them: twenty or more people fill the path and the grass between the huts, "
 "all walking the same way, from left to right, at the same quiet pace, every second or third one holding up a burning torch, their faces grave. Heads and shoulders rise and fall with every step; flames stream back; smoke drifts over the thatch. "
 "The boy's torch burns steadily in his left hand to the last frame. Nobody stops, nobody runs, nobody looks at the camera.")
# MWALKF: the approved 23-second mother take (MWALKZ) with ONE change: the father looks as he does in the rest of the film. The old wording itself asked for "long grey hair, a heavy coat of hide and fur",
# and the take gave him long white hair and a fur cape, unlike shots 2, 3, 14 and 16 (brown hair going grey, a grey-brown beard, a plain hide tunic).
_f1="his tall father, long grey hair, a heavy coat of hide and fur, walking"; _f2="His father has long grey hair and a heavy fur collar."
assert MWALKZ.count(_f1)==1 and MWALKZ.count(_f2)==1
MWALKF=(MWALKZ.replace(_f1,"his tall father, a man of about forty-five with tangled shoulder-length BROWN hair going grey at the temples, a grey-brown beard and a plain worn brown hide tunic tied at the waist with a thong, walking")
 .replace(_f2,"His father is about forty-five: tangled shoulder-length brown hair going grey at the temples, a grey-brown beard, a plain worn brown hide tunic with bare hide shoulders.")
 .replace("a man's big hide boots and fur-trimmed coat at the right","a man's big hide boots, dark leggings and the plain hem of his brown hide tunic at the right"))      # (the last replace is a no-op unless that phrase is in the wording)

# MWALKJOIN (21 Dec): the user on the cut at 0:51: "mom & dad suddenly appear beside him (he was alone in the previous shot). I suggest that at the beginning ... the camera stay the same but we see
# the mom & dad's feet stepping toward the boy from their respective sides and then the shot continues as it is". The take (with the father's look put right, MWALKF) gains a new opening:
# the boy's feet ALONE (stills/r9/m5s_a.jpg), his parents' feet step in from the left and the right, and from there the take is the same, two seconds later throughout: 25 seconds.
import re as _re
_s0=MWALKF.index("0 TO 2 SECONDS: exactly @image_1."); _s1=MWALKF.index("2 TO 4 SECONDS: without a cut THE CAMERA")
def _plus2(t):
    t=_re.sub(r'(\d+) TO (\d+) SECONDS',lambda m:f"{int(m.group(1))+2} TO {int(m.group(2))+2} SECONDS",t)
    t=_re.sub(r'From (\d+) to (\d+) seconds',lambda m:f"From {int(m.group(1))+2} to {int(m.group(2))+2} seconds",t)
    return _re.sub(r'begins at (\d+) seconds',lambda m:f"begins at {int(m.group(1))+2} seconds",t)
_j0="for the whole shot: other villagers walk"; assert MWALKF[:_s0].count(_j0)==1 and MWALKF[:_s0].count("0 to 23 seconds")==1
MWALKJOIN=(MWALKF[:_s0].replace("0 to 23 seconds","0 to 25 seconds").replace(_j0,"from the moment his parents reach him, three seconds into the shot, to its end: other villagers walk")
 +"0 TO 1 SECOND: exactly @image_1. The camera is just above the grass, close behind the ten-year-old boy, looking at his FEET: his two feet in soft hide boots with cuffs of pale fur walk away from us "
 "in the exact centre of the frame, step after step, on dark trampled grass lit by the torch he carries. HE WALKS ALONE: nobody walks beside him; on his left and on his right there is only trampled grass. "
 "Two or three paces ahead, right across the background, walk the legs and boots of many other villagers, row behind row, lit by their torches. The camera follows him at walking pace, low and steady. "
 "1 TO 3 SECONDS: THE CAMERA STAYS EXACTLY AS IT IS, still looking at his feet, and HIS PARENTS COME TO HIM. From the LEFT edge of the frame HIS MOTHER'S FEET walk into the picture and, in three or four steps, "
 "come diagonally across the grass to his side: hide boots bound with thongs, dark leggings, the ragged fur-edged hem of her long tan hide coat swinging at her knees. "
 "At the same time, from the RIGHT edge of the frame, HIS FATHER'S bigger hide boots walk into the picture, dark leggings and the plain ragged hem of his brown hide tunic, and come across to his other side. "
 "All three keep walking forward the whole time; the boy's feet never break their step and never turn. "
 "3 TO 4 SECONDS: three pairs of feet now walk on side by side, close together: his mother's at the left, level with him and in step with him; his in the centre; his father's at the right, one step ahead. "
 "Beyond their feet, only two or three paces ahead, walk the legs of the crowd: the three walk in the thick of the procession. The camera follows them at walking pace. "
 +_plus2(MWALKF[_s1:]))
assert "4 TO 6 SECONDS: without a cut THE CAMERA" in MWALKJOIN and "18 TO 25 SECONDS: THE ZOOM IN" in MWALKJOIN and "begins at 18 seconds" in MWALKJOIN and "From 16 to 18 seconds" in MWALKJOIN
# 21 Dec, 4:12 PM EST, the user on the draft with the father's look, in which his mother did not smile: "i agree the mom not smiling isn't great. although remember
# i like just the barest hint of a smile, a 'serious smile' if that makes sense." So in this take she gives him the barest hint of a closed-mouth smile at the embrace
# (8 to 9 s); the look between the parents stays grave. Said positively: "does not smile" has given both a warm smile (draft Z) and none at all (draft ZF).
_m1="her eyes are warm, steady and sure. She does not smile. "
_m2=("her eyes are warm, steady and sure, and as he looks up at her the corners of her closed mouth soften and lift by the smallest amount: the barest hint of a smile, "
     "a grave, serious smile that lives more in her eyes than on her lips, so slight that it could be missed. Her lips stay closed and her face stays calm and composed. ")
_m3="Nobody talks and nobody smiles: every mouth is closed. "
assert MWALKJOIN.count(_m1)==1 and MWALKJOIN.count(_m3)==1
MWALKJOIN=MWALKJOIN.replace(_m1,_m2).replace(_m3,"Nobody talks: every mouth is closed. ")
STYLEJOIN=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')
assert STYLEJOIN!=STYLENIGHT
# MWALKJOIN2 (21 Dec, prepared; runs only on the user's yes). Draft JOIN: the opening works (he walks alone for two seconds, then his parents' legs come in from each side), but his
# mother's smile is a clear, warm one from 9 to 11 s, more than "the barest hint", and his father, in the plain tunic now, has short sleeves and lighter, wavier hair than in shots 2, 3
# and 14. So: the word "smile" is left out (naming it gives a full one), and his father gets long sleeves and darker, straighter hair.
_m4=("her eyes are warm, steady and sure. Her face stays grave and composed; as he looks up at her, her closed lips ease for a moment, their corners lifting by a hair's breadth, "
     "a softening so slight that it is felt more than seen, and it lives in her eyes. Then her face is grave again. ")
_f3="a man of about forty-five with tangled shoulder-length BROWN hair going grey at the temples, a grey-brown beard and a plain worn brown hide tunic tied at the waist with a thong"
_f4=("a man of about forty-five with straight, tangled, shoulder-length DARK brown hair streaked with grey, a short grey-brown beard and a plain worn brown hide tunic "
     "with LONG SLEEVES down to his wrists, tied at the waist with a thong")
_f5="His father is about forty-five: tangled shoulder-length brown hair going grey at the temples, a grey-brown beard, a plain worn brown hide tunic with bare hide shoulders."
_f6=("His father is about forty-five: straight, tangled, shoulder-length DARK brown hair streaked with grey, which stays dark where the torchlight catches it, a short grey-brown beard, "
     "and a plain worn brown hide tunic with LONG SLEEVES that cover his arms to the wrists.")
assert MWALKJOIN.count(_m2)==1 and MWALKJOIN.count(_f3)==1 and MWALKJOIN.count(_f5)==1
MWALKJOIN2=MWALKJOIN.replace(_m2,_m4).replace(_f3,_f4).replace(_f5,_f6)
# MWALKG (21 Dec, 4:48 PM EST; prepared, runs only on the user's yes). The user on draft JOIN: "it's a little weird actually seeing them walk in like that at the start of the shot,
# it feels like they're intimidating him. let's try changing the previous shot instead". So the take opens on the three pairs of feet again, as in the film (23 s, as draft ZF), with
# what the two drafts taught: her smile only a softening (the word "smile" left out), his father in long sleeves with darker, straighter hair.
assert MWALKF.count(_m1)==1 and MWALKF.count(_m3)==1 and MWALKF.count(_f3)==1 and MWALKF.count(_f5)==1
MWALKG=MWALKF.replace(_m1,_m4).replace(_m3,"Nobody talks: every mouth is closed. ").replace(_f3,_f4).replace(_f5,_f6)

# BOYP (21 Dec, 4:48 PM EST; prepared, runs only on the user's yes). The user on the cut at 0:51: "let's try changing the previous shot instead, the low angle shot of the boy walking with
# the stars above him. Have his father and mother slightly behind him so that ... we are still fully focussed on him, but his parents are there just a little behind him, so that when
# we cut to the rear low angle shot of all their feet it doesn't seem odd." A new shot 4, 12 seconds, the film's own move (low in the grass ahead of him, legs passing, then up to him
# against the stars), from the film's first and last frames with his parents added (stills s4p_*). Seen from the front his father is at screen left and his mother at screen right.
def BOYP(back,size):
    return ("0 to 12 seconds, one continuous shot with no cut. Deep night under a blue-black sky crowded with stars. 0 TO 1 SECOND: exactly @image_1. The camera is right down in the grass, "
    "moving backwards just ahead of a ten-year-old boy who walks straight toward us in the centre of the frame: tousled brown hair, a pale tan hide tunic tied with a thong, dark leggings, "
    "soft hide boots with cuffs of pale fur. In his left hand, at the right of the frame, he carries one burning torch of bound sticks; its flame, smoke and sparks stream sideways in the wind. "
    "Close to the camera the huge, dark, blurred legs of other villagers stride past at the left and right edges of the frame. "
    "BEHIND THE BOY, "+back+", walk his two parents, "+size+": behind his right shoulder, at the left of the frame, HIS FATHER, a man of about forty-five with tangled shoulder-length dark brown hair "
    "streaked with grey, a grey-brown beard and a plain worn long-sleeved brown hide tunic, his hands empty at his sides; behind his left shoulder, at the right of the frame, HIS MOTHER, "
    "about thirty-five, dark brown hair tied back, in a long tan hide coat, her small blond daughter of two asleep in a hide sling on her back, the child's head resting at her shoulder; she faces us and walks straight toward us, as the boy does. "
    "BEHIND AND BESIDE THE THREE OF THEM WALKS THE WHOLE VILLAGE, toward us, row behind row across the width of the frame: dozens of men, women and old people in hide tunics and coats, many carrying burning torches, "
    "dimmer and softer than the parents, a moving scatter of small flames, half-lit faces and drifting smoke. "
    "THEY STAY BEHIND HIM FOR THE WHOLE SHOT, "+back+", one at each side, walking at his pace: they follow him, and he leads. They look ahead over his head, grave, mouths closed. "
    "1 TO 6 SECONDS: everybody keeps walking toward us at the same steady pace, step after step, heads and shoulders rising and falling; the camera keeps retreating just ahead of the boy, low in the grass. "
    "The last dark legs stride out of the frame at its edges and are gone, leaving the boy in front, his parents behind him, the village behind them and the stars above. "
    "6 TO 12 SECONDS: still retreating at his pace, the camera slowly RISES out of the grass and lets him come nearer, until it looks up at him from the waist up, exactly as @image_2: "
    "the boy large in the centre of the frame, his torch burning at the right, his father behind him at the left and his mother behind him at the right, the heads and torches of the village low along the bottom of the frame, the sky crowded with stars above them all. "
    "The boy looks ahead and a little up, grave, eyes wide, taking in the night; he blinks once or twice; his mouth stays closed. "
    "THE BOY IS THE SUBJECT from the first frame to the last: he is always the nearest, the sharpest and the brightest figure, lit by his own torch; his parents are dimmer and a little soft behind him. "
    "Everybody walks the whole time, to the last frame, the crowd as well: heads and shoulders bob with every step, their torches sway and move forward with them; hair stirs, the tunic and the coat swing, the flame streams and flickers, sparks fly, thin smoke drifts across the stars, "
    "the sleeping child's head rocks gently with her mother's steps. His parents carry no torch: the boy's torch is the only one near the camera, and the villagers behind carry theirs. Nobody talks; every mouth is closed. Nobody looks into the camera.")

# 21 Dec, 5:00 PM EST, the user on the new first frame of shot 4: "In the first frame in the foreground there are people walking the wrong way. Remember we're in a march".
# The new first frame (s4w_s_d) has nobody between the camera and the boy, and every villager faces us. The wording drops the legs striding past the camera.
_b1="Close to the camera the huge, dark, blurred legs of other villagers stride past at the left and right edges of the frame. "
_b2="The last dark legs stride out of the frame at its edges and are gone, leaving the boy in front, his parents behind him, the village behind them and the stars above. "
_bp=BOYP("one step back","each partly hidden behind his shoulder or his torch")
assert _bp.count(_b1)==1 and _bp.count(_b2)==1
BOYR=_bp.replace(_b1,"THIS IS ONE MARCH AND EVERYBODY IN IT WALKS THE SAME WAY, TOWARD THE CAMERA: every face and every chest is turned to us, the boy's, his parents' and each villager's. The dark grass between the camera and the boy is open. ").replace(_b2,"The boy stays in front, his parents behind him, the village behind them and the stars above, all coming toward us together. ")
# the same, for a first frame that keeps two marchers close to the camera, seen from the front
BOYS=_bp.replace(_b1,"THIS IS ONE MARCH AND EVERYBODY IN IT WALKS THE SAME WAY, TOWARD THE CAMERA: every face and every chest is turned to us. Very close to the camera, at the left and right edges of the frame, two marchers a few steps ahead of the boy "
    "walk toward us too, seen from the front from the hips down, huge, dark and out of focus: knees and the toes of their hide boots coming at the lens. ").replace(_b2,"Within the first two seconds those two near marchers stride toward the lens and pass out of the frame at its left and right edges, "
    "leaving the boy in front, his parents behind him, the village behind them and the stars above, all coming toward us together. ")

# 5:18 PM EST, the user: "the people shouldn't be so far behind him, and the parents should be evenly on either side of him and behind him, as they are in the last frame."
# New first frame s4y_s_c (parents one at each shoulder, the village two steps behind) and last frame s4z_e_a (the same family, the village close behind).
_b3="BEHIND AND BESIDE THE THREE OF THEM WALKS THE WHOLE VILLAGE, toward us, row behind row across the width of the frame"
_b4="the heads and torches of the village low along the bottom of the frame"
_b5="THEY STAY BEHIND HIM FOR THE WHOLE SHOT, one step back, one at each side, walking at his pace"
assert BOYR.count(_b3)==1 and BOYR.count(_b4)==1 and BOYR.count(_b5)==1
BOYT=(BOYR.replace(_b3,"CLOSE BEHIND AND BESIDE THE THREE OF THEM, ONLY TWO OR THREE STEPS BACK, WALKS THE WHOLE VILLAGE, toward us, shoulder to shoulder, row behind row across the width of the frame")
          .replace(_b4,"the heads, shoulders and torches of the village close behind them across the lower third of the frame")
          .replace(_b5,"THEY STAY BEHIND HIM FOR THE WHOLE SHOT, one step back, ONE AT EACH SHOULDER, EVENLY, a matched pair, walking at his pace, and the village stays close behind them the whole time, never falling back"))
# 21 Dec, 5:20 PM EST, the user on draft ZG: "it's in slow motion for some reason, which is wrong. also mom and dad are waaaaaay tooooooo happpppy".
# Measured: ZG walks about 1.3 steps a second (1.1 in the opening feet); the take in the film walks 1.5 to 1.6. The pace wording was the same in both, so the next wording sets the pace outright.
# Each wording that asked for a hint of a smile gave a real one, so this one asks for solemn faces, described without the word, and puts the comfort in her arm, her eyes and a nod.
_p1="at the same steady pace from the first frame to the last"
_h1=("we see both faces in profile, warm in the torchlight. She is afraid for this night and hides it from him: "+_m4)   # _m4 itself begins "her eyes are warm, steady and sure."
_h2="their eyes meet and hold, a quiet, steady look of trust between a husband and a wife. Neither of them smiles. "
assert MWALKG.count(_p1)==1 and MWALKG.count(_h1)==1 and MWALKG.count(_h2)==1
MWALKH=(MWALKG.replace(_p1,"at the same brisk, purposeful walking pace from the first frame to the last, two steps every second, in real time")
    .replace(_h1,"we see both faces in profile, lit by the torch. HER FACE IS SOLEMN AND CAREWORN: she is afraid for this night and hides it from him behind a calm, stern face, her brows a little drawn, her lips pressed together in a straight line. "
                 "She holds his eyes, steady and sure, and gives him one small nod of courage. Her face stays solemn the whole time. ")
    .replace(_h2,"their eyes meet and hold: a grave, steady look between a husband and a wife on a night they both fear. Both faces are solemn and still, brows heavy, mouths closed in straight lines. "))
_s1='Real-time natural motion, no slow motion.'; _s2='People are weathered, grave and unsmiling.'
assert STYLENIGHT.count(_s1)==1 and STYLENIGHT.count(_s2)==1
STYLEGRAVE=STYLENIGHT.replace(_s1,'Real-time motion at normal playback speed: people walk briskly.').replace(_s2,'People are weathered, solemn and stern.')

# 21 Dec, 5:51 PM EST, the user on draft ZH: "mom now has no smile, give her just a little bit more", then "give me 4 versions to choose from so we don't have to keep running these slow tests".
# Four wordings between ZH (no smile) and ZG ("way too happy"), all on the quiet side because the model jumps from none to a clear smile; his father stays solemn in all; the pace as in ZH.
_i0=("we see both faces in profile, lit by the torch. HER FACE IS SOLEMN AND CAREWORN: she is afraid for this night and hides it from him behind a calm, stern face, her brows a little drawn, her lips pressed together in a straight line. "
     "She holds his eyes, steady and sure, and gives him one small nod of courage. Her face stays solemn the whole time. ")
assert MWALKH.count(_i0)==1
_iA="we see both faces in profile, lit by the torch. She is afraid for this night and hides it from him. "
MSMILE={1:_iA+("HER FACE IS GRAVE, AND HER EYES ARE KIND: as she looks down at him her brow eases and her eyes soften and warm for him, while her mouth stays closed and still. She holds his eyes, steady and sure, and gives him one small nod of courage. "
               "The warmth is all in her eyes. As she lifts her head her face is solemn again. "),
        2:_iA+("HER FACE IS SOLEMN AND CAREWORN, her brows a little drawn, her lips closed. She holds his eyes, steady and sure, and gives him one small nod of courage; with the nod her face softens for one second, her eyes warm and the corners of her closed lips ease, barely, "
               "the ghost of a smile that is gone at once. Then her face is solemn again. "),
        3:_iA+("HER FACE IS GRAVE AND TIRED, BUT TENDER FOR HIM: her brows stay a little drawn, her eyes are soft, her lips are closed and their corners are lifted only a little, a serious, quiet half-smile meant to give him courage, the smile of a worried mother. "
               "She holds his eyes and gives him one small nod. As she lifts her head from him her face is solemn again. "),
        4:_iA+("She holds his eyes and gives him a small, closed-mouth smile of courage with one small nod: a mother's brave little smile, with the worry still in her eyes and her brows. It lasts two seconds and fades as she lifts her head; then her face is solemn again. ")}
MWALKI={k:MWALKH.replace(_i0,v) for k,v in MSMILE.items()}

# BOYN (21 Dec, 5:35 PM EST; prepared, runs only on the user's yes). The user on shot 4: "why is the camera so far from him and not the great shot we already had. the size and position and angle
# of the boy should be *identical* to how he is in the first frame of the current film. in that first frame ... there are two people on either side of him but they're walking or facing the wrong
# way. simply make those the feet of the father (left) and mother (right) and we're done. we don't see the faces of the parents, and the continuity problem at the end of the shot will be solved
# *as long as* those two pairs of feet on either side of the boy and close to the camera *stay in the shot* throughout." Four versions (stills s5b_*): the first frame is the film's frame with the
# two pairs of legs made his parents', walking his way; the ending is 'rise' (to him, waist up, as in the film), 'knee' (the camera rises to knee height) or 'low' (it stays in the grass).
def BOYN(end):
    a=("0 to 12 seconds, one continuous shot with no cut. Deep night under a blue-black sky crowded with stars. 0 TO 1 SECOND: exactly @image_1. The camera is right down in the grass, travelling backwards at walking pace, "
    "just ahead of three people who walk straight toward us side by side: a ten-year-old boy in the centre and his two parents, one at each side of him and a step nearer the camera than he is. "
    "THE BOY: tousled brown hair, a pale tan hide tunic tied with a thong, dark leggings, soft hide boots with cuffs of pale fur. In his left hand, at the right of the frame, he carries one burning torch of bound sticks; "
    "its flame, smoke and sparks stream sideways in the wind. We see him whole, from his boots to his head, sharp and bright in his own torchlight. "
    "HIS FATHER walks at the LEFT edge of the frame and HIS MOTHER at the RIGHT edge, so near the camera that we see them only from the hips down, huge and a little soft, BOTH FROM THE FRONT, as the boy is: kneecaps, shins and the toes of their boots toward the lens: his father's dark leggings and laced hide boots "
    "under the frayed hem of a plain brown hide tunic, his big hand hanging beside his thigh; his mother's long tan hide coat with its ragged fur-edged hem, her dark leggings and hide boots. "
    "Their heads and faces are above the top of the frame for the whole shot. "
    "BOTH PARENTS WALK THE SAME WAY AS THE BOY, TOWARD THE CAMERA, at his pace: knee after knee swings forward toward the lens, each boot comes down toe first toward us in the grass, and the camera keeps backing away just in front of them, "
    "so that the two pairs of legs stay in their places at the left and right edges of the frame. They are his family and they walk WITH him: the three keep the same order and the same distance from one another the whole time. "
    "Far behind them a few dim villagers with torches follow, walking toward us as well. ")
    walk="the three of them keep walking toward us at the same brisk, steady pace, two steps every second, in real time, and the camera keeps retreating low in the grass just ahead of them. "
    if end=='low':
        b=("1 TO 12 SECONDS: "+walk+"Very slowly the boy gains on the camera and comes a little nearer between his parents' legs, until the frame is exactly @image_2: both pairs of his parents' legs still striding at the left and right edges, "
           "their boots in the grass along the bottom of the frame, the boy a little larger between them, his head high against the stars. THE TWO PAIRS OF FEET ARE IN THE FRAME FROM THE FIRST FRAME TO THE LAST. ")
    elif end=='knee':
        b=("1 TO 6 SECONDS: "+walk+"6 TO 12 SECONDS: still retreating at their pace, the camera slowly RISES out of the grass to knee height and lets the boy come nearer, until it looks up at him from the knees up, exactly as @image_2: "
           "the boy large in the centre under the stars, his torch burning at the right; his parents still walking beside him at the two edges of the frame, at the left the frayed hem of his father's tunic, his thigh and his hanging hand, "
           "at the right his mother's long coat with its fur-edged hem and her hand; their feet are now just below the bottom of the frame and their heads above the top. HIS PARENTS ARE IN THE FRAME FROM THE FIRST FRAME TO THE LAST. ")
    else:
        b=("1 TO 6 SECONDS: "+walk+"6 TO 12 SECONDS: still retreating at their pace, the camera slowly RISES out of the grass, up past their boots and knees, and lets the boy come nearer, until it looks up at him from the waist up, exactly as @image_2: "
           "the boy large in the centre under the stars, his torch burning at the right; his parents still walking beside him at the two edges of the frame, now seen from hip to chest: at the left his father's tunic, arm and hanging hand, "
           "at the right his mother's coat, arm and hand, dark and soft; their heads stay above the top of the frame. HIS PARENTS ARE IN THE FRAME FROM THE FIRST FRAME TO THE LAST. ")
    c=("The boy looks ahead and a little up, grave, eyes wide, taking in the night; he blinks once or twice; his mouth stays closed. THE BOY IS THE SUBJECT from the first frame to the last: the sharpest and the brightest figure, lit by his own torch. "
       "Everybody walks the whole time, to the last frame: the boy's head and shoulders rise and fall with every step, his parents' knees and boots swing, the hems of the tunic and the coat sway, his father's hand swings a little at his side; "
       "the flame streams and flickers, sparks fly, thin smoke drifts across the stars. His parents carry no torch: the boy's torch is the only one near the camera. Nobody talks. Nobody looks into the camera.")
    return a+b+c

# 21 Dec, 6:13 PM EST, the user on draft N1: "lets see how it looks if the mom & dad's legs are in line with the boy (aka they are all walking side by side). the boy should be in the exact position he is already in,
# simply move the parents legs so they are beside him instead of ahead. that will make a cleaner match to the next shot of the legs from behind."
def BOYS(end):
    t=BOYN(end)
    for a,b in (("one at each side of him and a step nearer the camera than he is. ",
                 "one at each side of him and IN LINE WITH HIM: the three walk abreast, shoulder to shoulder, in one row, all three the same distance from the camera. "),
                ("so near the camera that we see them only from the hips down, huge and a little soft, BOTH FROM THE FRONT, as the boy is:",
                 "exactly as far from the camera as the boy is, in the same scale and the same sharp focus as he is; they are taller than he is, so the top of the frame cuts them off at the shoulders. We see them BOTH FROM THE FRONT, as the boy is:"),
                ("so that the two pairs of legs stay in their places at the left and right edges of the frame.",
                 "so that the two pairs of legs stay in their places on either side of the boy, their boots coming down in the grass on the same line as his boots; nobody is nearer the camera than the boy, and the grass in front of the three stays open."),
                ("his parents still walking beside him at the two edges of the frame, now seen from hip to chest: at the left his father's tunic, arm and hanging hand, at the right his mother's coat, arm and hand, dark and soft;",
                 "his parents still walking shoulder to shoulder with him, in line with him, now seen from hip to chest: at the left his father's tunic, belt, arm and hanging hand, at the right his mother's coat, arm and hand, lit warmly by his torch;")):
        assert t.count(a)==1, a[:40]; t=t.replace(a,b)
    return t
# 21 Dec, 6:26 PM EST, the user on the four ZI drafts: "we want more than 1 but less than the others (2, 3 and 4 are WAY too big a smile)".
# Lesson from ZI: draft 1 (no word "smile") gave the faintest softening; drafts 2 to 4 (each names a smile, however small) gave a clear one. So these four name only what her face does, and never the word.
_jB="HER FACE IS GRAVE, AND HER EYES ARE KIND: as she looks down at him her brow eases and her eyes soften and warm for him. She holds his eyes, steady and sure, and gives him one small nod of courage; "
_jE="Her lips stay together the whole time and her cheeks stay still. As she lifts her head her face is solemn again. "
MSOFT={1:_iA+_jB+"with the nod the corners of her closed lips ease, barely, for one second; then her mouth is level again. "+_jE,
       2:_iA+_jB+"with the nod ONE corner of her closed mouth, the corner nearest him, lifts a little for one second, a small wry tightening, while the rest of her face stays grave and her brows stay a little drawn; then her mouth is level again. "+_jE,
       3:_iA+_jB+"with the nod her eyes narrow a little with warmth, fine creases at their outer corners, and her closed lips press together and widen by a hair: the look of a mother who is proud of her son and holds her feelings in. "+_jE,
       4:_iA+_jB+"with the nod the corners of her closed lips lift slightly, only a few millimetres, and stay there for one second, her brows still a little drawn with worry; then her mouth is level again. "+_jE}
MWALKSOFT={k:MWALKH.replace(_i0,v) for k,v in MSOFT.items()}
# 21 Dec, 6:49 PM EST, the user on the eight smile drafts: "Nothing really works. Let's skip the problem. Have the mom put her arm around the boy without looking at him."
# So the look down, the nod and the look between the parents all go: her arm comes round him while her eyes stay on the way ahead. Described positively (where her eyes ARE), since negations backfire.
def MARM(boy):
    t=MWALKH
    reps=((" She walks level with him, so close that her coat brushes his arm, her face turned down toward him. She is not touching him yet.",
           " She walks level with him, so close that her coat brushes his arm, her head up and turned to the front like everyone in the march: from behind we see the back of her head and her long dark braid. Her arm hangs at her side."),
          (t[t.index("4 TO 7 SECONDS: the same woman"):t.index("11 TO 14 SECONDS: as if to see what they are looking at,")],
           "4 TO 8 SECONDS: the same woman, still walking close beside him on his LEFT, lays her right arm round his shoulders and draws him against her side without breaking her stride. "
           "HER EYES STAY ON THE WAY AHEAD THE WHOLE TIME: her head stays up and turned to the front, toward the torches of the walkers ahead, and from behind we go on seeing the back of her head, her braid and the sleeping child on her back. "
           "Her hand closes on his far shoulder and holds him there, firm and sure; it is all in her arm. "+boy+
           "8 TO 11 SECONDS: his father, still walking, shortens his stride until he is shoulder to shoulder with the boy on the right, and takes the boy's right hand in his big left hand; his head too stays turned to the front. "
           "The three walk on, held together, her arm round his shoulders and his hand in his father's, and all three lift their chins a little toward something far in front of them. "
           "We see the backs of their three heads against the stars, still walking, all three looking the same way. Her arm stays round the boy. "))
    reps+=(("Through the embrace and through the look between the parents he stays there,","Through the embrace he stays there,"),)
    for a,b in reps:
        assert t.count(a)==1, a[:50]; t=t.replace(a,b)
    return t
MARMBOY={1:"The boy keeps walking with his face to the front and leans his head against her side for a moment. ",
         2:"The boy turns his face up toward her for a moment, grave, his eyes wide; her eyes stay ahead and her hand gives his shoulder one small squeeze; he faces the front again and leans against her side. "}
# 21 Dec, 7:10 PM EST, the user: "Finish draft 1 but before you do I just want to check: does the boy's outfit match between the end of the previous shot and the start of this shot?"
# Checked: boots, leggings, hair and torch hand match; the tunic does not. Shot 4: warm tan hide with a darker brown leather piece over both shoulders and a pale cord belt.
# The mother take (the one in the film and every draft): a plain paler tunic with a thin dark belt. MARMFIT = the same take with his tunic described as shot 4 shows it, seen from behind.
BOYTUNIC=("a warm tan hide tunic with a YOKE OF DARKER BROWN LEATHER sewn across both his shoulders and the top of his back, down to his shoulder blades, "
          "and a belt of PALE TWISTED CORD round his waist")
def MARMFIT(boy):
    t=MARM(boy)
    reps=(("The tilt shows the boy in his pale hide tunic IN THE EXACT CENTRE OF THE FRAME,",
           "The tilt shows the boy IN THE EXACT CENTRE OF THE FRAME, from behind, in "+BOYTUNIC+": the darker leather lies over his shoulders like a short cape, and the tunic below it is warm tan,"),
          ("The boy has SHORT, tousled brown hair cut above his ears, never a long bob.",
           "The boy has SHORT, tousled sandy-brown hair cut above his ears, never a long bob. HE WEARS "+BOYTUNIC+", with dark leggings and hide boots with cuffs of pale fur: "
           "his shoulders and the top of his back stay darker brown leather for the whole shot, the tunic below them warm tan, his belt pale cord."))
    for a,b in reps:
        assert t.count(a)==1, a[:50]; t=t.replace(a,b)
    return t
# 22 Dec, about 10:55 AM EST, the user in chat on the take now in the film (ZL2): "in the shot of the mother hugging the boy, can the camera stay lower so that we don't see the crowd
# that is in front of them UNTIL the camera rises after the hug? the big surprise was great and we've lost that surprise."
# In ZL2 the camera sat at shoulder height after the tilt, so the line of torches ahead showed from 5 s on. MARMLOW = the same take with the camera held low and looking up until the rise:
# their three backs against the stars hide what is ahead; the crowd is revealed only as the camera lifts over them. Said positively (what fills the frame), not as "no crowd".
def MARMLOW(k):
    t=MARMFIT(MARMBOY[1])
    low={1:("THE CAMERA STAYS LOW, AT THE HEIGHT OF THE BOY'S WAIST, close behind the three of them, and ends LOOKING STEEPLY UP at them: their backs, shoulders and heads tower over us "
            "against the night sky, and the sky full of stars fills the whole top half of the frame, above their heads and in the gaps between them. "),
         2:("THE CAMERA STAYS VERY LOW, AT THE HEIGHT OF THE BOY'S KNEES, almost in the grass and close behind the three of them, and ends LOOKING STEEPLY UP at them: seen from below, "
            "their backs, shoulders and heads tower over us like three dark giants against the night sky, and the sky full of stars fills two thirds of the frame, above their heads and in the gaps between them. ")}[k]
    reps=(("It stays very low and close behind him and ends looking up at the three of them from the waist up, with the starry sky filling the top of the frame. Just ahead of them, seen between and beyond their shoulders, "
           "are the torch-lit backs and heads of the villagers who walk in front of them, close, an arm's length away, and their torches.",
           low+"Their three bodies, shoulder to shoulder, are a wall across the bottom of the frame from its left edge to its right edge, and THEY HIDE EVERYTHING THAT IS IN FRONT OF THEM: "
           "behind and between them we see only the stars, the smoke and the glow of the boy's own torch. THE CAMERA KEEPS THIS LOW, UPWARD ANGLE, travelling at their walking pace, until 11 seconds: "
           "all through the embrace we look up at their backs against the stars."),
          ("The camera stays that close until it rises.","The camera stays that close and that low until it rises."),
          ("her head stays up and turned to the front, toward the torches of the walkers ahead, and from behind we go on seeing the back of her head, her braid and the sleeping child on her back.",
           "her head stays up and turned to the front, and from behind and below we go on seeing the back of her head and her braid against the stars."),
          ("We see the backs of their three heads against the stars, still walking, all three looking the same way.",
           "We see the backs of their three heads against the stars, still walking, all three looking the same way at something we cannot see yet."),
          ("As the camera lifts over their heads it finds the procession PACKED CLOSE IN FRONT OF THEM:",
           "THIS IS THE REVEAL: only as the camera lifts over their shoulders and heads does it show, for the first time in the shot, what they have been looking at: the procession PACKED CLOSE IN FRONT OF THEM:"))
    for a,b in reps:
        assert t.count(a)==1, a[:60]; t=t.replace(a,b)
    return t
# 23 Dec, the user on the first sling pictures: "That sling isn't anything like what she wears elsewhere. Be more careful. Study in depth all the other shots. Make no mistakes."
# In the film (the mother take, from behind) the child rides on her BACK in a big sack of pale stitched hide slung from her RIGHT shoulder. From the front only its band shows.
SLING10=(" HIS MOTHER CARRIES HER SMALL DAUGHTER ON HER BACK, in a sack of pale hide slung from her right shoulder. The sack and the sleeping child are BEHIND her, hidden by her own body, and are never seen in this shot. "
         "All that shows of it from the front is exactly what @image_1 shows: one broad, soft band of pale grey-tan hide with a dark whip-stitched seam, bunched in a knot on top of her right shoulder "
         "(the left side of her in the picture, the side nearer the boy) and crossing her chest diagonally, over her coat and its belt, down to her left hip. The band stays on her, in the same place, for the whole shot: "
         "it does not slip, swing loose, change shape, or turn into a bag. No bag, no bundle and no child ever appears in front of her or at her side.")
NODUST10=(" THE AIR NEAR THE GROUND IS CLEAN: nothing is kicked up by anybody's feet. NO dust, NO dirt, NO crumbs of earth, NO bits of grass, NO debris, NO sparks and NO embers fly up from the ground or hang in the air "
          "around the legs and feet; the grass is damp and the boots tread it quietly. The only sparks in the whole shot are the few that leave the torch's own flame, level with the boy's hand, and drift away sideways.")
# (the user, 23 Dec: "it should be a little to the right of the sun": from the middle of the circle the midsummer sun comes up just to the left of the Heel Stone)
HEEL15=(" THE HEEL STONE: far away beyond the arch, a little to the RIGHT of the sun, stands one lone rough standing stone, small and hazy in the glare, exactly as in @image_1 and @image_2: its left side touches the sun's glare "
        "and the sun stands at its upper left shoulder. It is solid rock: it never moves, grows, shrinks, fades or changes shape, and it keeps its place just right of the sun for the whole shot. "
        "The sun does not move behind it or over it. Nobody stands or walks in front of it, and no other new stone appears.")
# 23 Dec, the user: the film is the WINTER solstice sunrise, the sun rising in the great trilithon; NO Heel Stone in any shot. New wording must say midwinter, never midsummer,
# and must never put a lone standing stone on the horizon. (Older style texts below still say midsummer: change the ones a new job uses.)
J={
# cheap draft of the mother shot, 10 seconds like the shot in the film
'motherD10d':dict(out='shot05_k45_draftD',dur=10,draft=True,start=B+'/stills/r8/m6d.jpg',p=MOTHERPOV2,style=STYLENIGHT),
'motherE10d':dict(out='shot05_k45_draftE',dur=10,draft=True,start=B+'/stills/r8/m6a.jpg',p=MOTHERPOV2,style=STYLENIGHT),
'motherF10d':dict(out='shot05_k45_draftF',dur=10,draft=True,start=B+'/stills/r8/m6c.jpg',p=MOTHERTWO,style=STYLENIGHT),
'motherG10d':dict(out='shot05_k45_draftG',dur=10,draft=True,start=B+'/stills/r8/m8a.jpg',p=MOTHERPOV3,style=STYLENIGHT),
'motherK1':dict(out='shot05_k45_draftK1',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m10f.jpg',p=MBACK(MTURNROUND,"her eyes are lowered to him, her face full of quiet tenderness; grave, gentle, unsmiling.")+PINS,style=STYLENIGHT),
'motherK2':dict(out='shot05_k45_draftK2',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m10h.jpg',p=MBACK(MTURNROUND,"her eyes are open and steady on him, calm, sure and warm: 'you can do this; I am with you'. Her chin is a little lifted; she does not smile.")+PINS,style=STYLENIGHT),
'motherK3':dict(out='shot05_k45_draftK3',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m10i.jpg',p=MBACK(MTURNROUND,"her eyes are bright on him with deep, quiet encouragement and pride, and the corners of her closed mouth lift in a small, loving smile.")+PINS,style=STYLENIGHT),
'motherK4':dict(out='shot05_k45_draftK4',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m10j.jpg',p=MBACK(MTURNHEAD,"over her shoulder her eyes are warm and steady on him, her head a little inclined toward him, the corners of her closed mouth just lifted.")+PINS,style=STYLENIGHT),
'motherH10d':dict(out='shot05_k45_draftH',dur=10,draft=True,start=B+'/stills/r8/m9a.jpg',p=MOTHERPOV3H,style=STYLENIGHT),
# cheap draft of the family shot, 12 seconds like the shot in the film
# the film's own framing with the narrower face: A = only the face changed (n16b); B = his greyer hair and beard of the newer shots too (n16a). First frame only, as the shot in the film was made.
'fatherA10d':dict(out='shot16_k45_draftA2',dur=10,draft=True,start=B+'/stills/r8/n16b.jpg',p=FATHERG,style=STYLEFATHER),
'fatherB10d':dict(out='shot16_k45_draftB2',dur=10,draft=True,start=B+'/stills/r8/n16a.jpg',p=FATHERG,style=STYLEFATHER),
# the user's pick after seeing A and B: the narrow face of A with the greyer hair of B (stills/r8/n16g.jpg, a blend of two aligned pictures)
'fatherC10d':dict(out='shot16_k45_draftC2',dur=10,draft=True,start=B+'/stills/r8/n16g.jpg',p=FATHERG,style=STYLEFATHER),
# the first no-zoom draft (motherL3) was right in framing and look, but two extra torches appeared beside her in the middle and vanished again: the same with the torches pinned down
'motherL3b':dict(out='shot05_k45_draftL3b',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m11a.jpg',p=MBACK(MTURNBACK,"her eyes are bright on him with deep, quiet encouragement and pride, and the corners of her closed mouth lift in a small, loving smile.")+NOZOOM+ONETORCH+PINS,style=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')),
# in motherL3b the torches were right (one beside us, none appearing), but our torch lifted and dipped about every two seconds: the same with the torch held steady
'motherL3c':dict(out='shot05_k45_draftL3c',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m11a.jpg',p=MBACK(MTURNBACK,"her eyes are bright on him with deep, quiet encouragement and pride, and the corners of her closed mouth lift in a small, loving smile.").replace(STEADY0,STEADY1)+NOZOOM+ONETORCH+PINS,style=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')),
# in motherL3c the torch stood still with no hand on it, so it looked planted (the user: "the torch is simply stuck in the ground and looks crazy"): new pictures with the boy's hand gripping it
# the father shot once more, from a start picture lit from straight in front (stills/r8/n16_frontlit.jpg, made by prompts/r8_relight2.py). The user: "the light should be hitting
# his face straight on (unlike now where it comes from the right of frame, making the shadow of his nose)". The same directions as the approved take (fatherD10d).
# The start picture is now stills/r8/n16_front3d.jpg: checked against a 3D simulation of his face lit from straight ahead (prompts/r8_sim3d.py), as the user suggested.
'fatherG10d':dict(out='shot16_k45_draftG',dur=10,draft=True,start=B+'/stills/r8/n16_front3d.jpg',
  p=FATHERG.replace("lit by the first low sunlight","lit from straight in front by the first low sunlight: the sun is directly behind the camera, so both sides of his face are lit, with no dark side and no shadow beside his nose at any time")
    +" The sunlight on his face grows very slowly a little brighter and warmer during the shot, as the sun climbs. His skin is unbroken: there is no blood, no cut, no scratch and no wound anywhere on his face or lips at any time.",
  style=STYLEFATHER.replace('low warm sunlight from the left','the low warm sun directly behind the camera')),
# fatherG10d came out front-lit as asked, but the smile at the end is broader than "the most subtle of smiles". The user: "show me 4 more draft runs,
# let's see what variations we can get in the smile." Four drafts, the same front-lit start picture and directions, only the smile differs.
**{f'fatherS{i}':dict(out=f'shot16_k45_draftS{i}',dur=10,draft=True,start=B+'/stills/r8/n16_front3d.jpg',
  p=FATHERG.replace("lit by the first low sunlight","lit from straight in front by the first low sunlight: the sun is directly behind the camera, so both sides of his face are lit, with no dark side and no shadow beside his nose at any time")
    .replace("3 TO 10 SECONDS: very slowly and evenly, the corners of his mouth lift and the lines around his eyes soften into a faint, closed-mouth smile of quiet joy and hope that grows gently until the last frame. ",sm)
    +" The sunlight on his face grows very slowly a little brighter and warmer during the shot, as the sun climbs. His skin is unbroken: there is no blood, no cut, no scratch and no wound anywhere on his face or lips at any time.",
  style=STYLEFATHER.replace('low warm sunlight from the left','the low warm sun directly behind the camera')) for i,sm in enumerate((
    # 1 barely there
    "3 TO 7 SECONDS: he stays grave and still, his eyes alive and shining. 7 TO 10 SECONDS: only the very corners of his closed mouth lift, barely, into the faintest hint of a smile, so slight that it could be missed; his cheeks do not rise, his eyes do not narrow or crinkle, and he does not grin. ",
    # 2 in his eyes only
    "3 TO 10 SECONDS: his mouth does not move at all: it stays closed, level and grave to the last frame. The smile is only in his eyes: very slowly they soften and warm, the tension between his brows eases, and the small lines at the outer corners of his eyes deepen a little, as when a man smiles inwardly. His cheeks do not rise and he does not grin. ",
    # 3 gentle, held back
    "3 TO 6 SECONDS: he stays grave. 6 TO 10 SECONDS: slowly, the corners of his closed mouth lift a little and his eyes soften: a small, restrained, closed-mouth smile of quiet relief, half-formed, the smile of a reserved man who rarely smiles. It stays small: his cheeks barely rise, his eyes do not crinkle shut, and he never grins or beams. ",
    # 4 after a breath
    "3 TO 6 SECONDS: he stays grave. At 6 seconds he draws one slow, deep breath in through his nose, his chest and shoulders rising; as he lets it out, the tension leaves his brow and jaw, and by 8 seconds a small, tired, grateful closed-mouth smile has come to his lips. He holds it, small and still, to the last frame; he never grins. ",
  ),1)},
# The user picked the movement of smile draft 4 (fatherS4) but wants the light of the shot in the film: "I'd like the lighting of the shot currently in the film,
# with the movement of this shot 4." My own 3D relight of the draft looked bad to the user, so two real re-renders are offered instead.
# a) movement transfer: draft 4 is the movement reference, the film's side-lit start picture is the look
'fatherMC':dict(out='shot16_mc_v2',motion=B+'/clips/kling_l/shot16_puppet_v2.mp4',   # the movement reference is the clip built in code (prompts/r8_puppet.py), as the user asked
  start=B+'/stills/r8/n16h.jpg',style='',
  p="A held close-up of a weathered Neolithic man's face at sunrise, with exactly the framing, face, grey hair, beard, hide clothing, background and lighting of the reference image: low warm sunlight falls on his face from one side and the other side of his face stays in soft shadow. He performs exactly the movements and the expression of the reference video: he looks straight into the camera lens and stays grave; then he draws one slow, deep breath in through his nose, and as he lets it out the tension leaves his brow and jaw and a small, tired, grateful closed-mouth smile comes to his lips. He holds it, small and still; he never grins and never opens his mouth. The side the light comes from never changes; the sunlight on his face grows very slowly a little brighter and warmer. His skin is unbroken: no blood, no cut, no scratch. The camera does not move. Photorealistic, natural, filmic."),
# c) the same code-made clip given to a reference-video model, the way the published "previs, then a video model" examples work: a 720p test
'fatherREF':dict(out='shot16_ref_v2',ref=B+'/clips/kling_l/shot16_puppet_v2.mp4',start=B+'/stills/r8/n16h.jpg',dur=10,style='',
  p="Follow @Video1 exactly, frame for frame: the same framing, the same small movements of the head, the same slow deep breath with the shoulders rising, the same timing, and the same small, tired, grateful closed-mouth smile that comes near the end and is held. Do not add any other movement or expression; he never grins and never opens his mouth; he looks straight into the camera lens. Render it as real, natural film footage of the man in the first frame: living skin that creases naturally as he smiles, natural eyes, hair and beard stirring very slightly in a light breeze, the people behind him out of focus with their arms raised. The lighting stays exactly as in the first frame: low warm sunlight from one side, the other side of his face in soft shadow; the sunlight grows very slowly a little brighter and warmer. The camera does not move. His skin is unbroken: no blood, no cut, no scratch. No music, no speech."),
# b) a new draft with the directions of smile 4, from the film's side-lit start picture: a similar movement, not the identical one
'fatherS4side':dict(out='shot16_k45_draftS4side',dur=10,draft=True,start=B+'/stills/r8/n16h.jpg',
  p=FATHERG.replace("3 TO 10 SECONDS: very slowly and evenly, the corners of his mouth lift and the lines around his eyes soften into a faint, closed-mouth smile of quiet joy and hope that grows gently until the last frame. ",
     "3 TO 6 SECONDS: he stays grave. At 6 seconds he draws one slow, deep breath in through his nose, his chest and shoulders rising; as he lets it out, the tension leaves his brow and jaw, and by 8 seconds a small, tired, grateful closed-mouth smile has come to his lips. He holds it, small and still, to the last frame; he never grins. ")
    +" The sunlight on his face grows very slowly a little brighter and warmer during the shot, as the sun climbs. His skin is unbroken: there is no blood, no cut, no scratch and no wound anywhere on his face or lips at any time.",
  style=STYLEFATHER),
'motherN1':dict(out='shot05_k45_draftN1',dur=10,draft=True,start=B+'/stills/r8/m15a.jpg',end=B+'/stills/r8/m14c.jpg',p=MNEAR("seen from the waist up")+NOZOOM+PINS,style=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')),
'motherN2':dict(out='shot05_k45_draftN2',dur=10,draft=True,start=B+'/stills/r8/m15d.jpg',end=B+'/stills/r8/m14d.jpg',p=MNEAR("in a close-up of her head and shoulders")+NOZOOM+PINS,style=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')),
'motherL4':dict(out='shot05_k45_draftL4',dur=10,draft=True,start=B+'/stills/r8/m12a.jpg',end=B+'/stills/r8/m13a.jpg',p=MBACK(MTURNBACK,"her eyes are bright on him with deep, quiet encouragement and pride, and the corners of her closed mouth lift in a small, loving smile.").replace(STEADY0,STEADY2)+NOZOOM+ONETORCH2+PINS,style=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')),
# the same, from the start picture without the cut on his lip and the scratch on his nose (the user: "Why does he have streaks of blood on his mustache and upper lip")
'fatherD10d':dict(out='shot16_k45_draftD2',dur=10,draft=True,start=B+'/stills/r8/n16h.jpg',p=FATHERG+" His skin is unbroken: there is no blood, no cut, no scratch and no wound anywhere on his face or lips at any time.",style=STYLEFATHER),
# the mother shot ending on look 3, with the same framing at both ends (no zoom)
'motherL3':dict(out='shot05_k45_draftL3',dur=10,draft=True,start=B+'/stills/r8/m10a.jpg',end=B+'/stills/r8/m11a.jpg',p=MBACK(MTURNBACK,"her eyes are bright on him with deep, quiet encouragement and pride, and the corners of her closed mouth lift in a small, loving smile.")+NOZOOM+PINS,style=STYLENIGHT.replace('People are weathered, grave and unsmiling.','People are weathered and grave.')),
'fatherF10d':dict(out='shot16_k45_draftF',dur=10,draft=True,start=B+'/stills/r8/l7c.jpg',end=B+'/stills/r8/l8e.jpg',p=FATHERD,style=STYLEFAM.replace('low warm sunlight from the left','the low warm sun directly behind the camera').replace('Everyone','The father').replace('People are weathered, grave and unsmiling, in awe of their gods.','People are weathered and grave, in awe of their gods.')),
'father10d':dict(out='shot16_k45_draft',dur=10,draft=True,start=B+'/stills/r8/l6.jpg',p=FATHERC,style=STYLEFAM.replace('Everyone','The father').replace('People are weathered, grave and unsmiling, in awe of their gods.','People are weathered and grave, in awe of their gods.')),
'family12d':dict(out='shot14_k45_draft',dur=12,draft=True,start=B+'/stills/r8/f2.jpg',p=FAMILY,style=STYLEFAM),
# cheap draft of the sunrise wide shot, 15 seconds like the shot in the film
'sunrise15h':dict(out='shot13_k45_draft5',dur=15,draft=True,start=B+'/stills/r8/s2dawn_first.jpg',end=B+'/stills/r8/s2dawn_plate_last.jpg',p=SUNRISE5+PINS,style=STYLESUN2),
'sunrise15g':dict(out='shot13_k45_draft4',dur=15,draft=True,start=B+'/stills/r8/s2dawn_first.jpg',end=B+'/stills/r8/s2dawn_last.jpg',p=SUNRISE4+PINS,style=STYLESUN2),
'sunrise15f':dict(out='shot13_k45_draft3',dur=15,draft=True,start=B+'/stills/r8/s2dawn_first.jpg',end=B+'/stills/r8/s2dawn_last.jpg',p=SUNRISE3+PINS,style=STYLESUN2),
'sunrise15e':dict(out='shot13_k45_draft2',dur=15,draft=True,start=B+'/stills/r8/s2Af2_level.jpg',end=B+'/stills/r8/s2Af2_level_end.jpg',p=SUNRISE2+PINS,style=STYLESUN2),
'sunrise15d':dict(out='shot13_k45_draft',dur=15,draft=True,start=B+'/stills/r8/s2rdark.jpg',end=B+'/stills/r8/s2rdark_end.jpg',p=SUNRISE+PINS,style=STYLESUN),
# the film's own shot, edited: only the horizon light changes (first frame = the approved still)
'points_edit2':dict(out='shot11_k4edit2',edit=B+'/clips/kling_l/shot11.mp4',start=B+'/stills/r8/p2e.jpg',end=B+'/stills/r8/p2e_end3.jpg',p=POINTS2,style=''),
'points_edit':dict(out='shot11_k4edit',edit=B+'/clips/kling_l/shot11.mp4',start=B+'/stills/r8/p2e.jpg',p=POINTS,style=''),
# cheap draft of the natural version, 20 seconds like the original shot (start: torches lit; end: the frame the original shot ended on in the film, everyone walking to the stones)
'torch20d':dict(out='shot09_k45_nat_draft',dur=20,draft=True,start=B+'/stills/k/shot13.jpg',end=B+'/stills/r8/shot09_walk_end20.jpg',p=TORCHNAT+PINS,style=STYLENAT),
# cheap draft of the same 30-second take (start: torches lit; end: the last frame of the original shot, everyone walking away toward the stones)
'torch30d':dict(out='shot09_k45_draft',dur=30,draft=True,start=B+'/stills/k/shot13.jpg',end=B+'/stills/r8/shot09_walk_end.jpg',p=TORCHWALK+PINS),
# start: torches lit; in between: bowed in the dark, then every face lifted; end: the last frame of the original shot, everyone walking away toward the stones
'torch30':dict(out='shot09_k4_walk',dur=30,start=B+'/stills/k/shot13.jpg',mid=[B+'/stills/r8/shot09_k0.jpg',B+'/stills/r8/k1a.jpg'],end=B+'/stills/r8/shot09_walk_end.jpg',p=TORCHWALK),
# start: torches lit; in between: every face lifted (still kneeling); end: everyone standing, faces up
'torch25':dict(out='shot09_k4',dur=25,start=B+'/stills/k/shot13.jpg',mid=[B+'/stills/r8/k1a.jpg'],end=B+'/stills/r8/k2c.jpg',p=TORCH),
# round 9, hands raised with people nearer the size of the stones (the user: "the people seem comically small"): cheap drafts (15 seconds, 480p, $0.74 each).
# start: the picture with every arm down, 6 percent closer; end: the picture itself (A: the arch three times a person; B: two and a half times; C: B with the film's wide gap)
# picture D (the user: "use the wide angle view that's in the film ... the people closest to the stones are too tiny" and "make the lintel twice as thick"): the film's own stones, a larger crowd (r9_crowd15.py, r9_stills.py t15j2)
# draft D2 (the user, of draft D: "the arms go up but then at the very top they go back down a bit. they should only go to the top and stay there. we don't want the intensity dropping even a little bit"):
# the last frame now has every arm at full stretch (t15n3_high), and the words make the rise one single movement that never turns back
'eyesR9b':dict(out='shot12_r9_draftB',dur=15,draft=True,start=B+'/stills/r9/l12_start_a.jpg',end=B+'/stills/r9/l12_soft_h.jpg',p=LIGHT12B+PINS,style=STYLE12B),   # picture A: softer edge, everyone lit (not run: needs the user's yes)
'eyesR9c':dict(out='shot12_r9_draftC',dur=15,draft=True,start=B+'/stills/r9/l12_start_a.jpg',end=B+'/stills/r9/l12_soft_fh.jpg',p=LIGHT12B+PINS,style=STYLE12B),  # picture B: softest, no edge (not run: needs the user's yes)
'eyesR9a':dict(out='shot12_r9_draftA',dur=15,draft=True,start=B+'/stills/r9/l12_start_a.jpg',end=B+'/stills/r9/l12_end_a.jpg',p=LIGHT12+PINS,style=STYLE12),   # a real render of the sun arriving on his face (not run: needs the user's yes)
'handsR9s':dict(out='shot15_r9_draftD5',dur=15,draft=True,start=B+'/stills/r9/t15n3_start_vs_a.jpg',end=B+'/stills/r9/t15n3_vs_a.jpg',p=HANDS15E+PINS,style=STYLEHANDS),   # D4 with the stones casting shadows in the haze too (not run: needs the user's yes)
'handsR9z':dict(out='shot15_r9_draftD4',dur=15,draft=True,start=B+'/stills/r9/t15n3_start.jpg',end=B+'/stills/r9/t15n3_vol.jpg',p=HANDS15D+PINS,style=STYLEHANDS),   # D3 with faint shadow shafts in the haze (not run: needs the user's yes)
'handsR9y':dict(out='shot15_r9_draftD3',dur=15,draft=True,start=B+'/stills/r9/t15n3_start.jpg',end=B+'/stills/r9/t15n3_v2.jpg',p=HANDS15C+PINS,style=STYLEHANDS),   # the arms rise out from the sides into a high wide V (not run: needs the user's yes)
'handsR9x':dict(out='shot15_r9_draftD2',dur=15,draft=True,start=B+'/stills/r9/t15n3_start.jpg',end=B+'/stills/r9/t15n3_high.jpg',p=HANDS15B+PINS,style=STYLEHANDS),
'handsR9w':dict(out='shot15_r9_draftD',dur=15,draft=True,start=B+'/stills/r9/t15n3_start.jpg',end=B+'/stills/r9/t15n3.jpg',p=HANDS15+PINS,style=STYLEHANDS),   # t15n3: individuals only, no family (the user: "let's not have a family, just individuals throughout"); before it t15m2: the varied crowd (the user: "everyone looks like an exact twin of each other. We need massive variety")
**{'handsR9'+k:dict(out='shot15_r9_draft'+k.upper(),dur=15,draft=True,start=B+f'/stills/r9/t15{f}_start.jpg',end=B+f'/stills/r9/t15{f}.jpg',p=HANDS15+PINS,style=STYLEHANDS) for k,f in (('a','a'),('b','b'),('c','d'))},
# round 9: two new moments for the mother, cheap drafts (10 seconds, 480p, $0.49 each)
'motherR9b':dict(out='shot05_r9_draftB',dur=10,draft=True,start=B+'/stills/r9/m5b2.jpg',p=MKNEEL,style=STYLENIGHT),
'motherR9d':dict(out='shot05_r9_draftD',dur=10,draft=True,start=B+'/stills/r9/m5d.jpg',p=MHOLD,style=STYLENIGHT),
# round 9: four walking moments for the mother, cheap drafts (10 seconds, 480p, $0.49 each)
'motherR9q1':dict(out='shot05_r9_draftQ1',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_1.jpg',p=MWALKQ['1']+PINS,style=STYLENIGHT),      # straight up, the family sinks to the bottom edge
'motherR9q2':dict(out='shot05_r9_draftQ2',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_3a.jpg',p=MWALKQ['2']+PINS,style=STYLENIGHT),      # straight up, they drop out of the frame
'motherR9q3':dict(out='shot05_r9_draftQ3',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_3b.jpg',p=MWALKQ['3']+PINS,style=STYLENIGHT),      # up and drifting ahead of them
'motherR9q4':dict(out='shot05_r9_draftQ4',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_4b.jpg',p=MWALKQ['4']+PINS,style=STYLENIGHT),      # up, then pushing in on the far torches
'motherR9r':dict(out='shot05_r9_draftR',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_3a.jpg',p=MWALKR+PINS,style=STYLENIGHT),      # version 2's rise, the family's looks pinned (not run: needs the user's yes)
'motherR9t':dict(out='shot05_r9_draftT',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_4b.jpg',p=MWALKT+PINS,style=STYLENIGHT),      # draft 4 again: father close, everybody walking to the last frame, looks pinned (not run: needs the user's yes)
'motherR9z2':dict(out='shot05_r9_draftZ2',dur=23,draft=True,start=B+'/stills/r9/m5z_c.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKZ2+PINS,style=STYLENIGHT),      # draft Z again without the mother's smile, the zoom a second earlier (prepared 21 Dec; runs only on the user's yes)
'villageR9b':dict(out='shot03_r9_draftB',dur=13,draft=True,start=B+'/stills/r9/c3_f.jpg',end=B+'/stills/r9/c3_out_e.jpg',p=V3LIGHT.replace('a pale tan hide tunic, fur-cuffed boots','a pale tan hide tunic with a short shoulder piece, bare-headed, fur-cuffed boots; his clothes stay exactly the same from the first frame to the last')+PINS,style=STYLENIGHT),      # draft A again with the boy's tunic the same to the end (prepared 21 Dec; runs only on the user's yes)
'villageR9a':dict(out='shot03_r9_draftA',dur=13,draft=True,start=B+'/stills/r9/c3_f.jpg',end=B+'/stills/r9/c3_out_c.jpg',p=V3LIGHT+PINS,style=STYLENIGHT),      # the new shot 3: his father lights the boy's torch, the village streams out (prepared 21 Dec; runs only on the user's yes)
'motherR9zf':dict(out='shot05_r9_draftZF',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKF+PINS,style=STYLENIGHT),      # the mother take with the father as in the rest of the film (prepared 21 Dec; runs only on the user's yes)
'boyR9p':dict(out='shot04_r9_draftP',dur=12,draft=True,start=B+'/stills/r9/s4q_s_b.jpg',end=B+'/stills/r9/s4r_e_b.jpg',p=BOYP("three steps back","clearly smaller in the picture than he is")+PINS,style=STYLENIGHT),      # new shot 4: his parents a few steps behind him (prepared 21 Dec; runs only on the user's yes)
'boyR9q':dict(out='shot04_r9_draftQ',dur=12,draft=True,start=B+'/stills/r9/s4q_s_n.jpg',end=B+'/stills/r9/s4r_e_d.jpg',p=BOYP("one step back","each partly hidden behind his shoulder or his torch")+PINS,style=STYLENIGHT),      # new shot 4: his parents close behind him (prepared 21 Dec; runs only on the user's yes)
'boyR9n1':dict(out='shot04_r9_draftN1',dur=12,draft=True,start=B+'/stills/r9/s5d_s_4.jpg',end=B+'/stills/r9/s5d_e_1a.jpg',p=BOYN('rise')+PINS,style=STYLEGRAVE),      # shot 4, version 1 (rise): prepared 21 Dec; runs only on the user's yes
'boyR9n5':dict(out='shot04_r9_draftN5',dur=12,draft=True,start=B+'/stills/r9/s5g_s_3.jpg',end=B+'/stills/r9/s5g_e_1.jpg',p=BOYS('rise')+PINS,style=STYLEGRAVE),      # shot 4, parents in line with the boy: the user asked to see it, 6:13 PM EST
'boyR9n2':dict(out='shot04_r9_draftN2',dur=12,draft=True,start=B+'/stills/r9/s5d_s_2.jpg',end=B+'/stills/r9/s5d_e_2a.jpg',p=BOYN('low')+PINS,style=STYLEGRAVE),      # shot 4, version 2 (low): prepared 21 Dec; runs only on the user's yes
'boyR9n3':dict(out='shot04_r9_draftN3',dur=12,draft=True,start=B+'/stills/r9/s5d_s_3.jpg',end=B+'/stills/r9/s5d_e_3a.jpg',p=BOYN('knee')+PINS,style=STYLEGRAVE),      # shot 4, version 3 (knee): prepared 21 Dec; runs only on the user's yes
'boyR9n4':dict(out='shot04_r9_draftN4',dur=12,draft=True,start=B+'/stills/r9/s5d_s_1fix.jpg',end=B+'/stills/r9/s5d_e_4c.jpg',p=BOYN('low')+PINS,style=STYLEGRAVE),      # shot 4, version 4 (low): prepared 21 Dec; runs only on the user's yes
'boyR9t':dict(out='shot04_r9_draftT',dur=12,draft=True,start=B+'/stills/r9/s4y_s_c.jpg',end=B+'/stills/r9/s4z_e_a.jpg',p=BOYT,style=STYLENIGHT),
# 21 Dec, 9:09 PM EST: he clicked to finish draft ZL1, 50 minutes after its own deadline (8:19 PM). Refused: "The provided id does not exist". So a draft really is gone after ONE HOUR;
# the 14 days on the model's page does not apply. ZL2 = the same job again (same pictures, same words): a very similar take, not the identical one. PREPARED, NOT RUN: needs the user's yes.
'motherR9zl2':dict(out='shot05_r9_draftZL2',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MARMFIT(MARMBOY[1])+PINS,style=STYLEGRAVE),
'motherR9zm1':dict(out='shot05_r9_draftZM1',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MARMLOW(1)+PINS,style=STYLEGRAVE),      # the mother take with the camera held low until the rise (the reveal), version 1 of 2: the user asked, 22 Dec
'motherR9zm2':dict(out='shot05_r9_draftZM2',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MARMLOW(2)+PINS,style=STYLEGRAVE),      # the mother take with the camera held low until the rise (the reveal), version 2 of 2: the user asked, 22 Dec
'motherR9zl1':dict(out='shot05_r9_draftZL1',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MARMFIT(MARMBOY[1])+PINS,style=STYLEGRAVE),      # draft ZK1 again with the boy's tunic as in shot 4. PREPARED, NOT RUN: needs the user's yes ($1.13)
'motherR9zk1':dict(out='shot05_r9_draftZK1',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MARM(MARMBOY[1])+PINS,style=STYLEGRAVE),      # the mother take: her arm round him, her eyes ahead, version 1 of 2: the user asked, 6:49 PM EST
'motherR9zk2':dict(out='shot05_r9_draftZK2',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MARM(MARMBOY[2])+PINS,style=STYLEGRAVE),      # the mother take: her arm round him, her eyes ahead, version 2 of 2: the user asked, 6:49 PM EST
'motherR9zj1':dict(out='shot05_r9_draftZJ1',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKSOFT[1]+PINS,style=STYLEGRAVE),      # the mother take, between ZI1 and ZI2, wording 1 of 4: the user asked, 6:26 PM EST
'motherR9zj2':dict(out='shot05_r9_draftZJ2',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKSOFT[2]+PINS,style=STYLEGRAVE),      # the mother take, between ZI1 and ZI2, wording 2 of 4: the user asked, 6:26 PM EST
'motherR9zj3':dict(out='shot05_r9_draftZJ3',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKSOFT[3]+PINS,style=STYLEGRAVE),      # the mother take, between ZI1 and ZI2, wording 3 of 4: the user asked, 6:26 PM EST
'motherR9zj4':dict(out='shot05_r9_draftZJ4',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKSOFT[4]+PINS,style=STYLEGRAVE),      # the mother take, between ZI1 and ZI2, wording 4 of 4: the user asked, 6:26 PM EST
'motherR9zi1':dict(out='shot05_r9_draftZI1',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKI[1]+PINS,style=STYLEGRAVE),      # the mother take with smile amount 1 of 4: prepared 21 Dec; runs only on the user's yes
'motherR9zi2':dict(out='shot05_r9_draftZI2',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKI[2]+PINS,style=STYLEGRAVE),      # the mother take with smile amount 2 of 4: prepared 21 Dec; runs only on the user's yes
'motherR9zi3':dict(out='shot05_r9_draftZI3',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKI[3]+PINS,style=STYLEGRAVE),      # the mother take with smile amount 3 of 4: prepared 21 Dec; runs only on the user's yes
'motherR9zi4':dict(out='shot05_r9_draftZI4',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKI[4]+PINS,style=STYLEGRAVE),      # the mother take with smile amount 4 of 4: prepared 21 Dec; runs only on the user's yes
'motherR9zh':dict(out='shot05_r9_draftZH',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKH+PINS,style=STYLEGRAVE),
'motherR9zg':dict(out='shot05_r9_draftZG',dur=23,draft=True,start=B+'/stills/r9/m5zf_start.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKG+PINS,style=STYLEJOIN),      # the film's take again (three pairs of feet): father in long sleeves with darker hair, her smile only a softening (prepared 21 Dec; runs only on the user's yes)
'motherR9join2':dict(out='shot05_r9_draftJOIN2',dur=25,draft=True,start=B+'/stills/r9/m5s_a.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKJOIN2+PINS,style=STYLEJOIN),      # draft JOIN again: her smile only a softening, his father in long sleeves with darker hair (prepared 21 Dec; runs only on the user's yes)
'motherR9join':dict(out='shot05_r9_draftJOIN',dur=25,draft=True,start=B+'/stills/r9/m5s_a.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKJOIN+PINS,style=STYLEJOIN),      # the mother take opening on the boy's feet alone, his parents' feet stepping in, his mother with the barest hint of a smile (the user's yes: 21 Dec, 4:13 PM EST)
'motherR9z':dict(out='shot05_r9_draftZ',dur=23,draft=True,start=B+'/stills/r9/m5z_c.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKZ+PINS,style=STYLENIGHT),      # the 23-second take again with the family in the thick of the crowd and the zoom held until 16 s (prepared 21 Dec; runs only on the user's yes)
'motherR9u':dict(out='shot05_r9_draftU',dur=23,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5u_end.jpg',p=MWALKU+PINS,style=STYLENIGHT),      # one 23-second take replacing the mother shot and the march shot; ends on the film's own last frame of the zoom (not run: needs the user's yes)
'motherR9s':dict(out='shot05_r9_draftS',dur=20,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5p_5c.jpg',p=MWALKS+PINS,style=STYLENIGHT),      # one new 20-second take: draft 1's wording, then they drop out and a slight zoom (not run: needs the user's yes)
'motherR9x':dict(out='shot05_r9_draftX',dur=5,draft=True,start=B+'/stills/r9/m5q1_last.jpg',end=B+'/stills/r9/m5p_5c.jpg',p=MWALKX+PINS,style=STYLENIGHT),      # the extra move as a continuation from the last frame of the finished draft 1 (not run: needs the user's yes, and draft 1 finished first)
'eyesR9f':dict(out='shot12_r9_draftF',dur=15,draft=True,start=B+'/stills/r9/l12_start_a.jpg',end=B+'/stills/r9/l12_soft_fh.jpg',p=LIGHT12B+LIFE12B+PINS,style=STYLE12B),  # draft E again, with the boy blinking only twice, at 3 s and 13 s as in the film (not run: needs the user's yes)
'motherR9y':dict(out='shot05_r9_draftY',dur=32,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5w_far_a.jpg',p=MWALKY+PINS,style=STYLENIGHT),     # ONE 32-second take ending on the farthest torch (prepared, not run)
'motherR9x':dict(out='shot05_r9_draftX',dur=9,draft=True,start=B+'/stills/r9/m5x_start.jpg',end=B+'/stills/r9/m5w_far_a.jpg',p=MCONT+PINS,style=STYLENIGHT),     # the longer ending, from the finished take's last frame (prepared, not run)
'eyesR9g':dict(out='shot12_r9_draftG',dur=15,draft=True,start=B+'/stills/r9/l12_first_soft.jpg',end=B+'/stills/r9/l12_soft_fh.jpg',p=LIGHT12E+LIFE12B+PINS,style=STYLE12B),     # the light there from the first frame (prepared, not run)
'eyesR9e':dict(out='shot12_r9_draftE',dur=15,draft=True,start=B+'/stills/r9/l12_start_a.jpg',end=B+'/stills/r9/l12_soft_fh.jpg',p=LIGHT12B+LIFE12+PINS,style=STYLE12B),  # draft C's light, with the people breathing, blinking and stirring (not run: needs the user's yes)
'eyesR9d':dict(out='shot12_r9_draftD',dur=15,draft=True,start=B+'/stills/r9/l12_start_a.jpg',end=B+'/stills/r9/l12_soft_fh.jpg',p=LIGHT12C+PINS,style=STYLE12B),  # picture B, the first warmth without red rings (not run: needs the user's yes)
'motherR9p':dict(out='shot05_r9_draftP',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5l_4.jpg',p=MWALKP+PINS,style=STYLENIGHT),      # O again with one mother only (not run: needs the user's yes)
'motherR9o':dict(out='shot05_r9_draftO',dur=15,draft=True,start=B+'/stills/r9/m5o_2a.jpg',end=B+'/stills/r9/m5l_4.jpg',p=MWALKO+PINS,style=STYLENIGHT),      # storyboard O: N with the mother's feet in the first frame (not run: needs the user's yes)
'motherR9n':dict(out='shot05_r9_draftN',dur=15,draft=True,start=B+'/stills/r9/m5n_1c.jpg',end=B+'/stills/r9/m5l_4.jpg',p=MWALKN+PINS,style=STYLENIGHT),      # storyboard N: opens on his feet, tilts up (not run: needs the user's yes)
'motherR9m':dict(out='shot05_r9_draftM',dur=15,draft=True,start=B+'/stills/r9/m5l_1d.jpg',end=B+'/stills/r9/m5l_4.jpg',p=MWALKM+PINS,style=STYLENIGHT),      # storyboard M (not run: needs the user's yes)
'motherR9l':dict(out='shot05_r9_draftL',dur=15,draft=True,start=B+'/stills/r9/m5l_1d.jpg',end=B+'/stills/r9/m5l_4.jpg',p=MWALKL+PINS,style=STYLENIGHT),      # storyboard L (not run: needs the user's yes)
'motherR9k':dict(out='shot05_r9_draftK',dur=15,draft=True,start=B+'/stills/r9/m5k_1x.jpg',end=B+'/stills/r9/m5k_4b.jpg',p=MWALKK+PINS,style=STYLENIGHT),      # storyboard K (not run: needs the user's yes)
'motherR9j':dict(out='shot05_r9_draftJ',dur=15,draft=True,start=B+'/stills/r9/m5j_1m.jpg',end=B+'/stills/r9/m5j_4b.jpg',p=MWALKJ+PINS,style=STYLENIGHT),      # storyboard J; m5j_1m: its first moment with the film's own mother
'sunriseR9v':dict(out='shot13_r9_draftV',dur=15,draft=True,start=B+'/stills/r8/s2dawn_first.jpg',end=B+'/stills/r9/s13u_c.jpg',p=SUNRISE5+PINS,style=STYLESUN2),   # draft U came back as still as the film's shot (same poses in both pictures). This one ends on a picture in which the people have shifted (not run: needs the user's yes)
'sunriseR9u':dict(out='shot13_r9_draftU',dur=15,draft=True,start=B+'/stills/r8/s2dawn_first.jpg',end=B+'/stills/r8/s2dawn_last.jpg',p=SUNRISE5+PINS,style=STYLESUN2),   # the sunrise as in the film, with the people alive (not run: needs the user's yes). The chosen glow 9 is laid on afterwards with r8_sunglow.py
'sunriseR9t':dict(out='shot13_r9_test5',edit=B+'/clips/kling_l/shot13_glow09_first5.mp4',res='720p',start=B+'/stills/r9/s13_moon_f000.jpg',end=B+'/stills/r9/s13_moon_f119.jpg',p=MOON13,style=''),   # the 5-second test, about $1
'sunriseR9m':dict(out='shot13_r9_moon',edit=B+'/clips/kling_l/shot13_glow09.mp4',start=B+'/stills/r9/s13_moon_f000.jpg',end=B+'/stills/r9/s13_moon_f359.jpg',p=MOON13,style=''),                       # the whole shot at full quality
'motherR9e':dict(out='shot05_r9_draftE',dur=10,draft=True,start=B+'/stills/r9/m5e_1.jpg',p=MWALKE,style=STYLENIGHT),
'motherR9f':dict(out='shot05_r9_draftF',dur=10,draft=True,start=B+'/stills/r9/m5f_1.jpg',p=MWALKF,style=STYLENIGHT),
'motherR9g':dict(out='shot05_r9_draftG',dur=10,draft=True,start=B+'/stills/r9/m5g_1.jpg',p=MWALKG,style=STYLENIGHT),
'motherR9h':dict(out='shot05_r9_draftH',dur=10,draft=True,start=B+'/stills/r9/m5h_1.jpg',p=MWALKH,style=STYLENIGHT),
# ---- round 10 (23 Dec). Prepared; each runs only on the user's yes.
# Shot 4 (0:39): "the mom doesn't appear to be wearing the backpack with baby" and "0:39 - 0:47 -- weird dust is flying up from the ground all around the boy's feet as he walks".
# The same take as N5 (in the film), from the same pictures with the sling added and the air near the ground cleaned (prompts/r10_stills.py).
'boyR10a':dict(out='shot04_r10_draftA',dur=12,draft=True,start=B+'/stills/r10/s4w_a.jpg',end=B+'/stills/r10/s4v_a.jpg',p=BOYS('rise')+SLING10+NODUST10+PINS,style=STYLEGRAVE),
# Shot 15 (hands raised): "in the two shots we have of the sun rising in the arch, the sun isn't right against the Heel Stone ... Let's fix it." / "don't change the symmetry and
# composition of the shots. simply place the heel stone in the shot where it needs to be". The same take as D4 (in the film), from the same pictures with the stone added, in two sizes.
#VOID (23 Dec: no Heel Stone anywhere; shot 15 stays as in the film) 'handsR10a':dict(out='shot15_r10_draftA',dur=15,draft=True,start=B+'/stills/r10/s15r_a.jpg',end=B+'/stills/r10/s15q_a.jpg',p=HANDS15D+HEEL15+PINS,style=STYLEHANDS),
#VOID (23 Dec: no Heel Stone anywhere; shot 15 stays as in the film) 'handsR10b':dict(out='shot15_r10_draftB',dur=15,draft=True,start=B+'/stills/r10/s15r_b.jpg',end=B+'/stills/r10/s15q_b.jpg',p=HANDS15D+HEEL15+PINS,style=STYLEHANDS),
}
def req(url,d=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
def up(path,ctype):      # put a file in fal's own storage and get its address (Motion Control does not accept a clip sent inline)
    r=req('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3',{'file_name':os.path.basename(path),'content_type':ctype})
    urllib.request.urlopen(urllib.request.Request(r['upload_url'],data=open(path,'rb').read(),method='PUT',headers={'Content-Type':ctype}),timeout=300)
    return r['file_url']
def uri(p,tag):
    t=f'{S}/k4v_{tag}.jpg'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf','scale=1920:1080','-q:v','2',t],check=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode()
# 24 Dec (the user, card K): "Why are w repeating the hands shot so closely. The sun is supposed to be barely risen". And 23 Dec: the film is the winter solstice, the sun rises in the middle of the
# great trilithon, no Heel Stone anywhere; this shot is the boy's own view. So the sunrise is the film's own dark sunrise shot again (nearly night, the people's backs close, the sun a sliver)
# with the great trilithon of the hands-raised shot in place of the row of stones. No lens flare (he took the flare out on 19 Dec). NOT run until he says yes.
SUNRISE6=("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the great stone monument, facing the tallest of its stone arches: "
          "two massive uprights with one huge lintel across their tops. The sun is rising exactly in the middle of the gap between the two uprights. "
          "THE SUN: at the start it is barely risen: only a thin sliver, the top edge of a deep red-orange disc, on the far flat horizon in the middle of the gap, exactly as in @image_1. "
          "It rises very slowly and steadily the whole time, at a calm natural pace. It never slides, jumps or visibly races. By 15 seconds a low segment of its disc, still less than half of it, shows above the horizon, exactly as in @image_2. "
          "No more of the sun than that is ever seen in this shot. Nothing else is in the gap: only the far horizon, the sun and the glow. There is no stone on the horizon. "
          "THE GLOW: this shot is about the glow of dawn, not about the sun. The red on the horizon slowly warms and spreads a little around the sun; a little more red light finds the edges of the stones that face the gap; "
          "a thin warm rim grows on the people's hair and shoulders; the long shadows of the two uprights on the grass, reaching toward the camera, grow a little clearer. All of this arrives gradually and evenly, with no flash and no flicker. "
          "The sky overhead stays night-dark for the whole shot and the stones stay dark shapes. There is no lens flare at all: no streak of light, no star, no rays, no ghost spots, no white glare. "
          "THE PEOPLE: all through the long night they feared the sun might never come back. Now they watch it return, in awe. They are living people, watching: this is never a freeze-frame or a photograph. "
          "For the whole shot every one of them keeps moving a little, each in their own time: they shift their weight from one foot to the other; heads tilt, lift and turn a little, toward the light and toward a neighbour; "
          "shoulders rise and fall slowly as they breathe; their hair, the fur at their collars and the edges of their hide clothes keep stirring in the dawn breeze. At about 5 seconds the person at the left slowly lifts their head a little. "
          "At about 9 seconds the long-haired person at the right turns their head slightly toward the light. All of it is small, slow and reverent. Nobody raises their arms, nobody kneels, nobody walks, nobody turns round, nobody speaks, nobody smiles. "
          "NO BREATH: there is no visible breath anywhere in the shot: no vapour, no wisps, no puffs from anyone's mouth, and no smoke, dust or mist. The air is perfectly clear. "
          "CAMERA: the hand-held camera holds its place among the shoulders for the whole shot, with only a very slight natural breathing drift. It does not push in, pull back, pan or tilt.")
STYLESUN6=STYLESUN2.replace("the first moment of midsummer sunrise","the first moment of sunrise").replace("the narrow gaps they have","the gaps they have")
assert 'midsummer' not in STYLESUN6 and 'midsummer' not in SUNRISE6
J.update({'sunriseR11far':dict(out='shot13_r11_draftFar',dur=15,draft=True,start=B+'/stills/r10/s13p_b.jpg',end=B+'/stills/r10/s13p_b_end.jpg',p=SUNRISE6+PINS,style=STYLESUN6),
          'sunriseR11near':dict(out='shot13_r11_draftNear',dur=15,draft=True,start=B+'/stills/r10/s13p_c2.jpg',end=B+'/stills/r10/s13p_c2_end.jpg',p=SUNRISE6+PINS,style=STYLESUN6)})
# 24 Dec, 7:52 to 7:55 PM EST (the user, card K, on the film's own sunrise shot): "The sun is supposed to be whatever it would be *after* the boy has it in his eyes. So probably more than a sliver on the
# horizon. But definitely not full blast as in the hands shot" / "this framing (people and arches as is)" / "we don't need the great trilithon in this shot, I like saving that for the hands shot".
# So the jobs just above (sunriseR11far / near, the great trilithon) are VOID. These are the film's shot again: its own first and last frames with the Heel Stone out and the sun higher
# (stills/r10/s13q_<n>.jpg and s13q_<n>e.jpg; n = how high the sun starts, 1 a low cap, 2 half, 3 three quarters, 4 the whole disc). No lens flare. NOT run until he says yes.
def SUNRISE7(a,b): return ("0 to 15 seconds, one continuous shot. Seen from a small boy's eye height among the villagers, who stand with their backs to us inside the ring of great standing stones, facing the rising sun. "
          "THE SUN: it has already risen a little. At the start "+a+", in the middle gap between two uprights, exactly as in @image_1. "
          "It rises very slowly and steadily the whole time, at a calm natural pace. It never slides, jumps or visibly races. By 15 seconds "+b+", exactly as in @image_2. No more of the sun than that is ever seen in this shot. "
          "It is always a clean round disc with a sharp edge, cut off flat along the bottom by the horizon while part of it is still below the land. Nothing else is in the middle gap: only the far horizon, the sun and the sky. There is no stone on the horizon. "
          "THE GLOW: the light grows slowly with the sun. The glow on the horizon warms and spreads a little; warm light finds the edges of the stones beside the gap; the warm rim on the people's hair and shoulders grows a little; "
          "the long shadows of the stones on the grass, reaching toward the camera, grow a little clearer. All of this arrives gradually and evenly, with no flash and no flicker. "
          "The sky overhead stays dark for the whole shot and the stones and the people stay dark shapes: this is the first minutes of dawn, not daylight. "
          "There is no lens flare at all: no streak of light, no star, no rays, no ghost spots, no white glare over the picture. "
          "THE PEOPLE: all through the long night they feared the sun might never come back. Now they watch it return, in awe. They are living people, watching: this is never a freeze-frame or a photograph. "
          "For the whole shot every one of them keeps moving a little, each in their own time: they shift their weight from one foot to the other; heads tilt, lift and turn a little, toward the light and toward a neighbour; "
          "shoulders rise and fall slowly as they breathe; their hair, the fur at their collars and the edges of their hide cloaks keep stirring in the dawn breeze. At about 6 seconds the person at the far left edge slowly bows their head a little. "
          "At about 10 seconds the long-haired person at the right lifts their head a little higher toward the light. All of it is small, slow and reverent. Nobody raises their arms, nobody kneels, nobody walks, nobody turns round, nobody speaks, nobody smiles. "
          "NO BREATH: there is no visible breath anywhere in the shot: no vapour, no wisps, no puffs or clouds from anyone's mouth, and no smoke, dust or mist. The air is perfectly clear. "
          "CAMERA: the hand-held camera edges very slowly and steadily forward between the shoulders, a small move, so that by the end everything is slightly larger in the frame, exactly as in @image_2.")
_sun7={1:("only a low cap of its deep red-orange disc, about a quarter of it, stands above the horizon","half of its disc stands above the horizon"),
       2:("half of its orange disc stands above the horizon","about three quarters of its disc stands above the horizon"),
       3:("about three quarters of its orange-gold disc stands above the horizon","its whole disc has just cleared the horizon, its lower edge touching the land"),
       4:("its whole gold disc has just cleared the horizon, its lower edge touching the land","its whole disc stands a little above the horizon")}
STYLESUN7=STYLESUN2.replace("the first moment of midsummer sunrise, the sky still night-dark","the first minutes of sunrise, the sky overhead still dark")
assert 'midsummer' not in STYLESUN7
J.update({f'sunriseR11s{n}':dict(out=f'shot13_r11_draftSun{n}',dur=15,draft=True,start=B+f'/stills/r10/s13q_{n}.jpg',end=B+f'/stills/r10/s13q_{n}e.jpg',p=SUNRISE7(*_sun7[n])+PINS,style=STYLESUN7) for n in (1,2,3,4)})
# 24 Dec, about 8:15 PM EST, the user in the chat: "the shot of the boy with the sun in his eyes still looks frozen at the start or extremely slow-motion. it needs to look normal."
# Measured: the take in the film (eyesR9g) hardly moves at all. Its prompt asked for a still head, people standing completely still and a locked-off camera, and that won. This one asks for life first.
# 8:25 PM EST, his click on card N (owner, from the page): "Yes, run a 15-second draft of the light-in-his-eyes close-up (shot 12) with natural movement ..., on Kling 4.5 Preview, $0.74."
LIVE12=("0 to 15 seconds, one continuous shot, in normal real-time motion from the very first frame: never a freeze-frame, never a still photograph, never slow motion. "
        "Close-up of a ten-year-old boy standing in a crowd at the first light of sunrise. He is a living, breathing child and he MOVES NATURALLY THE WHOLE TIME, starting in the first second: "
        "his chest and shoulders rise and fall with each breath, about one breath every three seconds; his head is never locked: it drifts, tilts and settles a little as he shifts his weight from foot to foot; "
        "he swallows once; his lips part a little more as the light comes; a steady dawn breeze keeps lifting and moving the loose strands of hair round his face for the whole shot. "
        "He looks straight ahead toward the rising sun, which is where the camera is, in awe: eyes wide, brow relaxed, no frown, no squint, no smile, no tears. He blinks naturally, two or three quick blinks in the shot. "
        "THE PEOPLE BEHIND HIM, out of focus, are alive too and move the whole time: they breathe, blink, sway, shift from foot to foot, one turns his head a little toward a neighbour and back, "
        "one slowly lifts his chin toward the light; their hair and the fur at their collars stir in the same breeze. Nobody walks away, nobody crosses the frame, nobody speaks, nobody smiles, nobody raises a hand. "
        "THE LIGHT: the sun is rising in front of them. At the start a faint deep red-orange warmth already lies softly across his eyes and the bridge of his nose and on the upper faces of the people behind him, exactly as @image_1. "
        "It grows steadily for the whole shot, from deep red to orange to gold, spreading gently toward his temples, with soft feathered edges, no flicker and no jump, the way daylight grows; "
        "a tiny point of reflected sun appears in each of his eyes and his pupils narrow a little. It is never a line, a bar, a beam or a spotlight and never sweeps across a face. "
        "Everywhere else the faces stay in cool blue shade. By the end it is exactly as @image_2. The air is clear: no visible breath, no vapour, no smoke crossing his face.")
STYLE12L=(" STYLE: documentary footage on grainy 16mm film, one single continuous take with no cut. Hand-held camera on a long lens, held on the boy's face, with a slight natural breathing drift: never locked off, never shaky, "
          "no zoom, no push in. Real-time natural motion at normal speed from the first frame to the last. Neolithic Britain 2500 BC, the first minutes of sunrise: cool blue light before dawn and the first soft, warm sunlight of the day. "
          "People are weathered, grave and unsmiling, in awe; nobody speaks. The boy and every person stay the same people as in the first frame: the same faces, hair and hide clothes. "
          "SOUND: natural only: wind, distant birds. No music, no voices, no speech.")
J['eyesR11live']=dict(out='shot12_r11_draftLive',dur=15,draft=True,start=B+'/stills/r9/l12_first_soft.jpg',end=B+'/stills/r9/l12_soft_fh.jpg',p=LIVE12+PINS,style=STYLE12L)
sf=S+'/k4_video_state.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
if sys.argv[1:2]==['finish']:
    # full-quality version of an approved draft: the same take, finished at 1080p. Writes clips/kling_l/<out>_full.mp4
    k=sys.argv[2]; o=J[k]['out']; did=json.load(open(f"{S}/{o}.draft.json"))['draft_id']; fk=k+'_full'
    if fk not in st or st[fk]['done']=='error':
        r=req('https://queue.fal.run/'+FIN,{'draft_id':did}); st[fk]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',fk,flush=True)
    J[fk]=dict(out=o+'_full'); sys.argv[1:]=[fk]
for k in sys.argv[1:]:
    j=J[k]
    if k in st and st[k]['done'] in (False,True): continue      # never pay for the same job twice
    p=j['p']+j.get('style',STYLE); assert len(p)<26000,(k,len(p)); open(f"{B}/clips/kling_l/{j['out']}.txt",'w').write(p)
    d={'prompt':p,'start_image_url':uri(j['start'],k+'s'),'duration':j.get('dur'),'resolution':'480p' if j.get('draft') else '1080p'}
    if j.get('mid'): d['middle_image_urls']=[uri(m,f'{k}m{i}') for i,m in enumerate(j['mid'])]
    if j.get('end'): d['end_image_url']=uri(j['end'],k+'e')
    if j.get('edit'):     # edit an existing clip: the clip itself is sent along, its own sound is kept, the length stays the clip's length
        d={'prompt':p,'video_url':'data:video/mp4;base64,'+base64.b64encode(open(j['edit'],'rb').read()).decode(),'start_image_url':uri(j['start'],k+'s'),'keep_audio':True,'resolution':j.get('res','1080p')}   # res='720p': the cheaper rate ($0.094 a billable second instead of $0.141)
        if j.get('end'): d['end_image_url']=uri(j['end'],k+'e')
    if j.get('motion'):   # movement transfer: the reference clip cut to exactly 10 seconds, without sound
        assert len(p)<=2500,(k,len(p))
        t=f'{S}/k4v_{k}_ref.mp4'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',j['motion'],'-t','10','-an','-vf','scale=1280:720','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',t],check=True)
        uri(j['start'],k+'s'); d={'prompt':p,'image_url':up(f'{S}/k4v_{k}s.jpg','image/jpeg'),'video_url':up(t,'video/mp4'),'character_orientation':'image','keep_original_sound':False}
    if j.get('ref'):      # reference video: the clip built in code is the movement, the start picture is the first frame
        t=f'{S}/k4v_{k}_ref.mp4'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',j['ref'],'-t','10','-an','-vf','scale=1280:720','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',t],check=True)
        d={'prompt':p,'start_image_url':uri(j['start'],k+'s'),'video_urls':['data:video/mp4;base64,'+base64.b64encode(open(t,'rb').read()).decode()],'duration':j['dur'],'resolution':'720p','aspect_ratio':'16:9','keep_audio':False}
    r=req('https://queue.fal.run/'+(EPR if j.get('ref') else EPM if j.get('motion') else EPE if j.get('edit') else EP45 if j.get('draft') else EP),d); st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',k,flush=True)
while any(st[k]['done'] is False for k in sys.argv[1:]):
    for k in sys.argv[1:]:
        if st[k]['done'] is not False: continue
        try:
            s=req(st[k]['status_url'])['status']
            if s=='COMPLETED':
                r=req(st[k]['response_url'])
                if 'video' not in r: print('failed',k,json.dumps(r)[:600],flush=True); st[k]['done']='error'; json.dump(st,open(sf,'w')); continue
                urllib.request.urlretrieve(r['video']['url'],f"{B}/clips/kling_l/{J[k]['out']}.mp4")
                if r.get('draft_id'): open(f"{S}/{J[k]['out']}.draft.json",'w').write(json.dumps({'draft_id':r['draft_id'],'draft_expires_at':r.get('draft_expires_at')}))
                st[k]['done']=True; json.dump(st,open(sf,'w')); print('done',k,flush=True)
        except Exception as e:
            m=str(e)[:300]; print('err',k,m,flush=True)
            if '422' in m or '400' in m:
                try: print(e.read().decode()[:600],flush=True)
                except Exception: pass
                st[k]['done']='error'; json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',{k:st[k]['done'] for k in sys.argv[1:]},flush=True)
