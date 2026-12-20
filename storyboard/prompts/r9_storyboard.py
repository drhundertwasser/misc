#!/usr/bin/env python3
"""Shot 5, the mother: a storyboard for each new version, from the end of the shot before to the start of the shot after
(the user: "Show me a storyboard that begins with the end of the shot before and ends with the start of the shot that follows, so we can see how this will work").
Free, made in code from the film and from stills. For each version it writes
  stills/r9/storyboard5_<V>.jpg         one sheet: the shot before, the three beats of the new shot, the shot after
  clips/kling_l/storyboard5_<V>.mp4     the same in time: 3 s of the film, the three stills for 10 s, 3 s of the film (no sound)
Usage: python3 prompts/r9_storyboard.py"""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
B='/home/user/misc/storyboard'; R=B+'/stills/r9'; FILM=B+'/First_Light.mp4'; FPS=24
FONT='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; FONTR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
V={'B':dict(title='B: she kneels and ties his tunic',beats=[('m5b2','She kneels and ties his tunic'),('m5b_mid','Her hand on his cheek; she holds his eyes'),('m5b_end','One small nod; he stands straighter')]),
   'D':dict(title='D: she holds him; her fear shows where he can\u2019t see it',beats=[('m5d','She holds him; over his head her fear shows'),('m5d_mid','She shuts her eyes and steadies'),('m5d_end','Calm now, she looks down at him; he looks up')])}
BEFORE='Shot before ends: he walks with his torch'; AFTER='Shot after starts: on his father\u2019s shoulders'

def frames(ss,t,w=1280,h=720):
    p=subprocess.run(['ffmpeg','-loglevel','error','-ss',f'{ss:.4f}','-i',FILM,'-t',f'{t:.4f}','-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,h,w,3)
def cut_near(sec):
    """The exact time of the cut nearest to sec: the biggest jump between two frames."""
    f=frames(sec-0.5,1.0,320,180).astype(np.float32); d=np.abs(f[1:]-f[:-1]).mean((1,2,3)); return sec-0.5+(int(d.argmax())+1)/FPS
def caption(im,num,text,size=None):
    """A numbered caption on a dark strip along the bottom of a panel."""
    im=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).convert('RGBA'); w,h=im.size; s=size or round(h*0.058); f=ImageFont.truetype(FONT,s); pad=round(s*0.55)
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); d.rectangle([0,h-s-2*pad,w,h],fill=(0,0,0,150)); d.text((pad,h-s-pad-round(s*0.12)),f'{num}  {text}' if num else text,font=f,fill=(255,255,255,255))
    return cv2.cvtColor(np.array(Image.alpha_composite(im,o).convert('RGB')),cv2.COLOR_RGB2BGR)
def textcell(w,h,title,lines):
    im=Image.new('RGB',(w,h),(14,14,16)); d=ImageDraw.Draw(im); f1=ImageFont.truetype(FONT,round(h*0.075)); f2=ImageFont.truetype(FONTR,round(h*0.058)); y=round(h*0.16)
    for ln in wrap(d,title,f1,w-2*round(w*0.07)): d.text((round(w*0.07),y),ln,font=f1,fill=(240,236,228)); y+=round(h*0.10)
    y+=round(h*0.04)
    for para in lines:
        for ln in wrap(d,para,f2,w-2*round(w*0.07)): d.text((round(w*0.07),y),ln,font=f2,fill=(170,166,158)); y+=round(h*0.082)
        y+=round(h*0.03)
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def wrap(d,text,font,width):
    out=[]; cur=''
    for wd in text.split():
        t=(cur+' '+wd).strip()
        if d.textlength(t,font=font)<=width: cur=t
        else: out.append(cur); cur=wd
    return out+[cur]

if __name__=='__main__':
    ca=cut_near(51.0); cb=cut_near(61.0); print('cuts at %.3f s and %.3f s'%(ca,cb))
    before=frames(ca-3.0,3.0); after=frames(cb,3.0); print('film frames',len(before),len(after))
    hi=lambda ss: frames(ss,0.05,1920,1080)[0]
    fb=hi(ca-2.5/FPS); fa=hi(cb+0.5/FPS); cv2.imwrite(R+'/sb5_before.jpg',fb,[cv2.IMWRITE_JPEG_QUALITY,92]); cv2.imwrite(R+'/sb5_after.jpg',fa,[cv2.IMWRITE_JPEG_QUALITY,92])
    for k,v in V.items():
        st=[cv2.imread(f'{R}/{n}.jpg') for n,_ in v['beats']]
        # the sheet: 3 x 2 panels of 800 x 450
        cell=lambda im,num,text: caption(cv2.resize(im,(800,450),interpolation=cv2.INTER_AREA),num,text)
        top=[cell(fb,1,BEFORE),cell(st[0],2,v['beats'][0][1]),cell(st[1],3,v['beats'][1][1])]
        bot=[cell(st[2],4,v['beats'][2][1]),cell(fa,5,AFTER),textcell(800,450,v['title'],['Panels 2 to 4 are the new shot, 10 seconds.','Panels 1 and 5 are the film as it is.'])]
        sheet=np.vstack([np.hstack(top),np.hstack(bot)]); sheet[448:452]=0; sheet[:,798:802]=0; sheet[:,1598:1602]=0
        cv2.imwrite(f'{R}/storyboard5_{k}.jpg',sheet,[cv2.IMWRITE_JPEG_QUALITY,90])
        # the same in time: the film, the three stills (half-second dissolves between them), the film
        s=[caption(cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA),'',f'Storyboard {k} (still pictures): '+t,30).astype(np.float32) for im,(_,t) in zip(st,v['beats'])]
        out=f'{B}/clips/kling_l/storyboard5_{k}.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for f in before: ff.stdin.write(f.tobytes())
        for n in range(10*FPS):
            t=n/FPS; a=float(np.clip((t-3.25)/0.5,0,1)); b=float(np.clip((t-6.75)/0.5,0,1))
            ff.stdin.write((s[0]*(1-a)+s[1]*a*(1-b)+s[2]*b if b>0 else s[0]*(1-a)+s[1]*a).astype(np.uint8).tobytes())
        for f in after: ff.stdin.write(f.tobytes())
        ff.stdin.close(); ff.wait(); print('wrote',out,len(before)+10*FPS+len(after),'frames')
