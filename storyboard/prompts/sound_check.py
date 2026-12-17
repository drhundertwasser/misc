# Describe a crowd-walking sound in numbers, since it cannot be listened to here. Usage: python3 sound_check.py <file> [<file> ...]
#   beat      : how strongly the loudness repeats at a walking pace (0 = no rhythm, 1 = a perfect march)
#   lone steps: how far the loudest footfalls stick out above the general level, in dB (high = one walker close to the microphone)
#   steps/s   : how many separate footfalls can be picked out each second (a crowd has many, a lone walker about two)
#   rumble    : share of the sound below 250 Hz (high = a muddy roar)
#   swish     : share of the sound above 2000 Hz (grass and clothing)
import subprocess,sys,numpy as np,os
def load(p,sr=16000):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32),sr
def describe(p):
    x,sr=load(p); x=x[sr//2:len(x)-sr//2] if len(x)>3*sr else x
    S=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/sr); tot=S.sum()+1e-12
    rumble=S[f<250].sum()/tot; swish=S[f>2000].sum()/tot
    X=np.fft.rfft(x); X[(f<300)|(f>5000)]=0; y=np.fft.irfft(X,len(x))            # the band where footfalls live
    h=sr//100; e=np.sqrt(np.convolve(y**2,np.ones(2*h)/(2*h),'same'))[::h]+1e-9   # loudness every 10 ms
    db=20*np.log10(e); lone=np.percentile(db,99)-np.median(db)
    sm=np.convolve(e,np.ones(5)/5,'same'); pk=[i for i in range(3,len(sm)-3) if sm[i]==sm[i-3:i+4].max() and sm[i]>1.5*np.median(sm[max(0,i-30):i+30])]
    env=e-e.mean(); ac=np.correlate(env,env,'full')[len(env)-1:]; ac/=ac[0]+1e-12; beat=ac[35:120].max()   # repeats between 0.35 and 1.2 s
    return beat,lone,len(pk)/(len(e)/100),rumble,swish
if __name__=='__main__':
    print(f"{'file':28s} beat  lone steps  steps/s  rumble  swish")
    for p in sys.argv[1:]:
        b,l,n,r,s=describe(p); print(f'{os.path.basename(p):28s} {b:4.2f}  {l:7.1f} dB  {n:6.1f}  {r:5.0%}  {s:5.0%}')
