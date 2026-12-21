"""A draft in context: the shot before it (from the film) + the draft + the shot after it (from the film), with the film's sound all the way through.
The user's rule (21 Dec): "whenever you show me drafts of a shot, always include the shot before and the shot after as well because we need to see the new shot in context".
Use: python3 -B prompts/context_clip.py <draft clip> <film second where the shot before starts> <film second where the draft's slot starts> <where its slot ends> <where the shot after ends> <output mp4>
The draft keeps its own length; the film's sound for the slot is laid under it (cut or padded with silence to fit)."""
import subprocess, sys, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FILM = B+'/First_Light.mp4'
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout)
def build(draft, t0, a, b, t1, out, label='DRAFT', crf=21):
    d = dur(draft); os.makedirs(os.path.dirname(out), exist_ok=True)
    v = 'scale=1280:720:flags=lanczos,setsar=1,fps=24,format=yuv420p'
    fc = (f"[0:v]trim={t0}:{a},setpts=PTS-STARTPTS,{v}[v0];"
          f"[1:v]{v},drawbox=x=0:y=0:w={40+16*len(label)}:h=44:color=black@0.55:t=fill,drawtext=text='{label}':x=18:y=12:fontsize=24:fontcolor=white[v1];"
          f"[0:v]trim={b}:{t1},setpts=PTS-STARTPTS,{v}[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v];"
          f"[0:a]atrim={t0}:{a},asetpts=PTS-STARTPTS[a0];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,apad,atrim=0:{d}[a1];[0:a]atrim={b}:{t1},asetpts=PTS-STARTPTS[a2];[a0][a1][a2]concat=n=3:v=0:a=1[au]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', FILM, '-i', draft, '-filter_complex', fc, '-map', '[v]', '-map', '[au]', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow',
                    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], check=True)
    return out
if __name__ == '__main__':
    a = sys.argv[1:]; print(build(a[0], float(a[1]), float(a[2]), float(a[3]), float(a[4]), a[5], *(a[6:7] or ['DRAFT']), *(int(x) for x in a[7:8])), 'made')   # optional: a label, then a crf
