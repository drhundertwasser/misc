# Build a labelled contact sheet: python3 sheet.py j
import subprocess,sys,json,os,math
k=sys.argv[1]; B='/home/user/misc/storyboard'; T=f'/tmp/claude-0/s/493982551386/scratchpad/t_{k}'; os.makedirs(T,exist_ok=True)
L=json.load(open(f'{B}/stills/{k}/shotlist.json')); rows=math.ceil(len(L)/4)
for i in range(1,rows*4+1):
    if i<=len(L):
        lab=f"{i}  {L[i-1]['title']}  {L[i-1]['seconds']}s".replace("'","")
        a=['-i',f'{B}/stills/{k}/shot{i:02d}.jpg','-vf',f"scale=640:360,setsar=1,format=yuvj420p,drawbox=0:330:640:30:black@0.6:fill,drawtext=text='{lab}':fontcolor=white:fontsize=20:x=8:y=335"]
    else: a=['-f','lavfi','-i','color=black:s=640x360','-frames:v','1','-vf','format=yuvj420p']
    subprocess.run(['ffmpeg','-y','-loglevel','error']+a+[f'{T}/t{i:02d}.jpg'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-start_number','1','-i',f'{T}/t%02d.jpg','-vf',f'tile=4x{rows}','-frames:v','1','-q:v','3',f'{B}/stills_{k}_sheet.jpg'],check=True)
