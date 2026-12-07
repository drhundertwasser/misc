# Shot list L: 18 longer shots, 180 s. Same stills as list K with shots 7-10 removed. No rendering: copies from stills/k.
# Each entry: (seconds, title, shot number in stills/k).
import json,os,shutil
K='/home/user/misc/storyboard/stills/k'; OUT='/home/user/misc/storyboard/stills/l'; os.makedirs(OUT,exist_ok=True)
L=[(8,'Father wakes him',1),(8,'The boy wakes',2),(8,'Out the door after his father',3),(12,'The village wakes',4),
(10,'The boy walks',5),(8,'His mother and sister',6),(12,'On his fathers shoulders',11),(7,'He senses it',12),
(10,'Black shapes',14),(7,'The torches go out',13),(8,'Cold stone',15),(12,'The hush',16),
(10,'Father points',17),(15,'SUNRISE',18),(12,'Light in his eyes',19),(9,'The old man weeps',20),
(9,'His family in the sun',21),(15,'The whole circle',22)]
assert sum(x[0] for x in L)==180
for i,(d,t,k) in enumerate(L,1):
    for e in ('jpg','txt'): shutil.copy(f'{K}/shot{k:02d}.{e}',f'{OUT}/shot{i:02d}.{e}')
json.dump([{'n':i+1,'seconds':x[0],'title':x[1]} for i,x in enumerate(L)],open(f'{OUT}/shotlist.json','w'),indent=1)
