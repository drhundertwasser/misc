# To-scale layout for the hands-raised shot (15), keeping the arrangement of the shot in the film: the Great Trilithon in the middle of the frame
# with the sun in its gap, the crowd in front of it with raised arms. The camera stands south-west of the Great Trilithon, just inside the outer
# ring, looking north-east along the solstice line. Real sizes: Great Trilithon 7.3 m to the top of its lintel (uprights about 6.5 m above ground,
# 2.4 m wide), the trilithons either side 6.6 m, the far ring 4.9 m, people about 1.65 m.
# Usage: python3 prompts/r8_scale15.py <name> <gap between the two uprights in metres> [distance of the camera from the trilithon in metres]     -> stills/r8/layout_<name>.png and .jpg
# With a distance, the camera steps back (further than the real outer ring allows, so the near part of the ring is left out): from the real spot,
# 7.4 m away, a 7.3 m trilithon fills the frame whatever its true height, so its height cannot be read. Stepping back lets it be seen against the crowd.
import math,os,random,sys
sys.path.insert(0,'/home/user/misc/storyboard/prompts')
import r8_scale as S
from PIL import Image
name=sys.argv[1]; gap=float(sys.argv[2]); S.RUG=1; S.GTS=(2.4+gap)/2
GY=-7.2                                   # the Great Trilithon stands on this line
CX,CY,CZ,PITCH,HFOV=0.0,-14.6,1.05,18.5,86.0
BACK=float(sys.argv[3]) if len(sys.argv)>3 else None
if BACK:
    CY,CZ,HFOV=GY-BACK,1.5,66.0; PITCH=7.5 if BACK<13 else 6.0
    _scene=S.scene; S.scene=lambda: [b for b in _scene() if not (math.hypot(b[0],b[1])>12 and b[1]<-8.5)]      # no ring stones between the camera and the trilithon
# round 9 (the user: "use the wide angle view that's in the film ... the people that are in the distance and closest to the stones are too tiny" and "make the lintel twice as thick"):
#   CAMD=6.0  the wide-angle camera of the film, this many metres from the trilithon (instead of 7.4)      PITCHW=16  its tilt in degrees
#   LINTEL=1.6 UPRIGHT=6.0  the Great Trilithon's lintel thickness and upright height in metres             NEARFAR=5  nobody stands more than this many metres beyond the trilithon (no tiny far figures)
if os.environ.get('CAMD'): CY=GY-float(os.environ['CAMD'])
if os.environ.get('PITCHW'): PITCH=float(os.environ['PITCHW'])
if os.environ.get('LINTEL'): S.GTL=float(os.environ['LINTEL'])
if os.environ.get('UPRIGHT'): S.GTH=float(os.environ['UPRIGHT'])
NEARFAR=float(os.environ.get('NEARFAR','0'))
PS=float(os.environ.get('PEOPLE','1'))   # PEOPLE=1.4 draws every person 1.4 times life size (and lifts the camera with them): the stones then stand lower against the crowd than they really do
CZ*=PS
rnd=random.Random(5); P=[]
def add(x,y,h=None):
    if any(math.hypot(x-a,y-b)<0.7 for a,b,_ in P): return False
    P.append((x,y,(h or rnd.uniform(1.52,1.76))*PS)); return True
WIDE=os.environ.get('WIDE')   # round 9: a crowd placed by hand for the film's wide view, every figure large and readable, a clear lane to the sun, nobody far away
if WIDE:
    J=lambda v,a=0.18: v+rnd.uniform(-a,a)
    for x in (-5.3,-3.4,-1.9,1.9,3.4,5.3): add(J(x),J(GY-1.0,0.12))                                                        # right at the foot of the Great Trilithon
    for x in (-4.7,-3.0,-1.35,1.4,3.05,4.8): add(J(x),J(GY-2.7))                                                           # two loose rows in front of them
    for x in (-5.6,-3.7,-1.95,2.0,3.8,5.7): add(J(x),J(GY-4.2))
    for x,y in [(-2.5,CY+1.9),(2.6,CY+2.0),(-4.2,CY+2.7),(4.3,CY+2.8)]: add(x,y,1.66)                                      # the people nearest the camera, cut by the frame
    for x,y in [(-0.95,GY+2.2),(1.0,GY+3.1),(-5.6,GY+2.0),(5.7,GY+2.4)]: add(x,y)                                          # a few just beyond the trilithon: near enough to stay large
for x,y in ([] if WIDE else [(-2.9,CY+1.7),(-1.5,CY+2.3),(1.6,CY+2.2),(3.0,CY+1.8),(-4.3,CY+2.9),(4.4,CY+3.0)]): add(x,y,1.66)      # the people nearest the camera
for x in (() if WIDE else (-1.3,1.3,-3.0,3.0) if BACK else (-3.3,-1.75,1.75,3.3)): add(x,GY-0.95,1.66)                                                                         # people right at the foot of the Great Trilithon, for scale
NMID=0 if WIDE else 34 if not BACK else int(34+5*(BACK-7.4))
while len(P)<NMID:                                                                                                        # the crowd between the camera and the trilithon
    x=rnd.uniform(-8.5,8.5) if BACK else rnd.uniform(-6.5,6.5); y=rnd.uniform(CY+3.2,GY-(3.6 if BACK else 1.4))
    if abs(x)<(1.0+0.9*(y-CY)/(GY-CY) if BACK else 0.9): continue                                                                                 # a clear line to the sun
    add(x,y)
n=len(P)
while not WIDE and len(P)<n+(10 if NEARFAR else 26):                                                                                   # people beyond it, inside the horseshoe, seen through the gap and round the sides
    x=rnd.uniform(-9,9); y=rnd.uniform(GY+1.5,GY+NEARFAR if NEARFAR else 9)
    if abs(x)<0.3: continue
    if any(abs(x-sx*6.1)<2.6 and abs(y-ty)<1.6 for sx in (-1,1) for ty in (-3.3,3.9)): continue                           # not inside a stone
    add(x,y)
hy=S.render(name,CX,CY,CZ,PITCH,HFOV,arms=True,people=P)
Image.open(f'/home/user/misc/storyboard/stills/r8/layout_{name}.png').convert('RGB').save(f'/home/user/misc/storyboard/stills/r8/layout_{name}.jpg',quality=93)
print(name,'gap',gap,'m; horizon at line',round(hy))
