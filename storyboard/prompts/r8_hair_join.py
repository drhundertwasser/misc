# Join short linked segments of the stones shot into one clip, with a short cross-fade at each join.
# Usage: python3 r8_hair_join.py <out name> <fade seconds> <seg> <seg> ...   e.g.  python3 r8_hair_join.py shot08_r8_hair9 0.25 seg2 seg3 seg5 seg6
import subprocess,sys
C='/home/user/misc/storyboard/clips/kling_l'; out,X,segs=sys.argv[1],float(sys.argv[2]),sys.argv[3:]
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
ins=[]; fc=''; t=0.0
for i,s in enumerate(segs):
    p=f'{C}/shot08_r8_{s}.mp4'; ins+=['-i',p]; fc+=f'[{i}:v]fps=24,setsar=1[v{i}];'
    if i==0: t=dur(p); last='v0'
    else: fc+=f'[{last}][v{i}]xfade=transition=fade:duration={X}:offset={t-X:.4f}[x{i}];'; t+=dur(p)-X; last=f'x{i}'
subprocess.run(['ffmpeg','-y','-v','error']+ins+['-filter_complex',fc+f'[{last}]format=yuv420p[o]','-map','[o]','-an','-c:v','libx264','-crf','16','-preset','medium',f'{C}/{out}.mp4'],check=True)
print(out,f'{t:.2f} s')
