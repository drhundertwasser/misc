# Shot list L: 16 longer shots, 180 s. Same stills as list K with shots 7-10 and The hush removed. No rendering: copies from stills/k.
# Each entry: (seconds, title, shot number in stills/k).
import json,os,shutil
K='/home/user/misc/storyboard/stills/k'; OUT='/home/user/misc/storyboard/stills/l'; os.makedirs(OUT,exist_ok=True)
L=[(10,'The boy wakes',2),(11,'Out the door after his father',3),(13,'The village sets off',4),
(12,'The boy walks',5),(10,'His mother and sister',6),(13,'On his fathers shoulders',11),(11,'He senses it',12),
(11,'Black shapes',14),(15,'The torches go out',13),(10,'Cold stone',15),
(13,'Father points',17),(15,'Light in his eyes',19),(15,'SUNRISE',18),(12,'His family in the sun',21),(15,'He takes it all in',22),(10,'His father',23)]
assert sum(x[0] for x in L)==196
for i,(d,t,k) in enumerate(L,1):
    for e in ('jpg','txt'): shutil.copy(f'{K}/shot{k:02d}.{e}',f'{OUT}/shot{i:02d}.{e}')
json.dump([{'n':i+1,'seconds':x[0],'title':x[1]} for i,x in enumerate(L)],open(f'{OUT}/shotlist.json','w'),indent=1)
