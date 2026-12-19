# To-scale layout for the hands-raised shot (15), keeping the arrangement of the shot in the film: the Great Trilithon in the middle of the frame
# with the sun in its gap, the crowd in front of it with raised arms. The camera stands south-west of the Great Trilithon, just inside the outer
# ring, looking north-east along the solstice line. Real sizes: Great Trilithon 7.3 m to the top of its lintel (uprights about 6.5 m above ground,
# 2.4 m wide), the trilithons either side 6.6 m, the far ring 4.9 m, people about 1.65 m.
# Usage: python3 prompts/r8_scale15.py <name> <gap between the two uprights in metres>     -> stills/r8/layout_<name>.png and .jpg
import math,random,sys
sys.path.insert(0,'/home/user/misc/storyboard/prompts')
import r8_scale as S
from PIL import Image
name=sys.argv[1]; gap=float(sys.argv[2]); S.RUG=1; S.GTS=(2.4+gap)/2
CX,CY,CZ,PITCH,HFOV=0.0,-14.6,1.05,18.5,86.0
GY=-7.2                                   # the Great Trilithon stands on this line
rnd=random.Random(5); P=[]
def add(x,y,h=None):
    if any(math.hypot(x-a,y-b)<0.7 for a,b,_ in P): return False
    P.append((x,y,h or rnd.uniform(1.52,1.76))); return True
for x,y in [(-2.9,CY+1.7),(-1.5,CY+2.3),(1.6,CY+2.2),(3.0,CY+1.8),(-4.3,CY+2.9),(4.4,CY+3.0)]: add(x,y,1.66)      # the people nearest the camera
for x in (-3.3,-1.75,1.75,3.3): add(x,GY-0.95,1.66)                                                                         # people right at the foot of the Great Trilithon, for scale
while len(P)<34:                                                                                                          # the crowd between the camera and the trilithon
    x=rnd.uniform(-6.5,6.5); y=rnd.uniform(CY+3.2,GY-1.4)
    if abs(x)<0.9: continue                                                                                 # a clear line to the sun
    add(x,y)
n=len(P)
while len(P)<n+26:                                                                                                        # people beyond it, inside the horseshoe, seen through the gap and round the sides
    x=rnd.uniform(-9,9); y=rnd.uniform(GY+1.5,9)
    if abs(x)<0.3: continue
    if any(abs(x-sx*6.1)<2.6 and abs(y-ty)<1.6 for sx in (-1,1) for ty in (-3.3,3.9)): continue                           # not inside a stone
    add(x,y)
hy=S.render(name,CX,CY,CZ,PITCH,HFOV,arms=True,people=P)
Image.open(f'/home/user/misc/storyboard/stills/r8/layout_{name}.png').convert('RGB').save(f'/home/user/misc/storyboard/stills/r8/layout_{name}.jpg',quality=93)
print(name,'gap',gap,'m; horizon at line',round(hy))
