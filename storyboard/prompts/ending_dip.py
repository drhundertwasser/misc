# The ending: the cut from the last shot (his father, 3:16 to 3:26) to the end card, shown as a 2-second dip.
# The user, 22 Dec: "the cut from the last shot to the credits card is too abrupt. Show it to me as a dip to black and a dip to color (and the color should be the same
# color of the sunlight that's shining on the father's face in the last shot). Show me a 2 second dip to black and a 2 second dip to color and I'll chose."
# The dip is centred on the cut, as an editor's dip is: the last second of the shot fades to the colour, the first second of the card comes up from it. The film's length and sound do not change.
# usage: python3 -B prompts/ending_dip.py film       -> the ending as it is in the film now, for the board (clips/ctx/ending_in_film.mp4)
#        python3 -B prompts/ending_dip.py            -> the two preview clips (the whole last shot, the dip, the whole card), 1280x720, in clips/ctx/
import subprocess,sys,cv2,numpy as np
B='/home/user/misc/storyboard'; FILM=B+'/First_Light.mp4'
CUT=206.0; SHOT=196.0; END=217.6; HALF=1.0     # the cut, where the last shot starts, where the film ends, half the dip (seconds)
def sunlight():
    # the colour of the sunlight on his face: the brightest sunlit skin (red > green > blue) in the last second of the shot, averaged
    c=cv2.VideoCapture(FILM); cols=[]
    for fr in range(int(CUT*24)-24,int(CUT*24),4):
        c.set(cv2.CAP_PROP_POS_FRAMES,fr); ok,f=c.read(); face=f[150:800,560:1300].reshape(-1,3).astype(np.float32)
        lum=face@np.array([0.114,0.587,0.299],np.float32); warm=(face[:,2]>face[:,1])&(face[:,1]>face[:,0]); v=face[warm]; l=lum[warm]
        a,b=np.percentile(l,[97,99.7]); cols.append(v[(l>=a)&(l<=b)].mean(0)[::-1])
    return '%02x%02x%02x'%tuple(int(round(x)) for x in np.mean(cols,axis=0))
def build(colour,out):
    d=CUT-SHOT
    fc=(f"[0:v]trim=0:{d},setpts=PTS-STARTPTS,fade=t=out:st={d-HALF}:d={HALF}:color=0x{colour}[a];"
        f"[0:v]trim={d}:{END-SHOT},setpts=PTS-STARTPTS,fade=t=in:st=0:d={HALF}:color=0x{colour}[b];[a][b]concat=n=2:v=1,scale=1280:720,format=yuv420p[v]")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(SHOT),'-i',FILM,'-filter_complex',fc,'-map','[v]','-map','0:a','-c:v','libx264','-crf','20','-preset','medium',
                    '-c:a','aac','-b:a','160k','-t',str(END-SHOT),'-movflags','+faststart',out],check=True)
def from_film(out):
    # the ending as it now is in the film (the user's pick: 1 s fade to the color, 1 s held, 1 s up to the card): the whole last shot and the credits, cut out of the film for the board
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(SHOT),'-i',FILM,'-vf','scale=1280:720,format=yuv420p','-c:v','libx264','-crf','20','-preset','medium','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
if __name__=='__main__':
    if sys.argv[1:2]==['film']: from_film(B+'/clips/ctx/ending_in_film.mp4'); print('done'); sys.exit()
    sun=sunlight(); print('sunlight on his face: #'+sun)
    build('000000',B+'/clips/ctx/ending_dip_black.mp4'); build(sun,B+'/clips/ctx/ending_dip_sunlight.mp4'); print('done')
