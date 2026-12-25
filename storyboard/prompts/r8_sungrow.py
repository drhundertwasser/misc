# Shot 16, his father: the same take with the sunlight on him growing a little brighter through the shot,
# "because the sun is rising higher" (the user). Nothing is re-rendered: every frame of the approved clip is
# re-coloured, so his face and performance are exactly the same. The first frame is left untouched.
#
# How: each pixel that is lit by the low sun (warm and not in shadow) is lifted a little, green and blue more
# than red (blue most), so the light gets brighter and a touch less red, as it does when the sun climbs, without a green cast on his grey beard. Shadows and the
# blue sky barely move. The amount grows evenly from nothing at the first frame to full at the last.
#
#   python3 prompts/r8_sungrow.py            makes every version in VERSIONS
#   python3 prompts/r8_sungrow.py A          makes one
import subprocess, sys, numpy as np
B = '/home/user/misc/storyboard'
SRC = B+'/clips/kling_l/shot16_k45_draftD2_full.mp4'
W, H, FPS = 1888, 1072, 24
# name -> (label, red gain, green gain, blue gain) at the last frame, on fully sunlit pixels
VERSIONS = {
 'A': ('a little brighter', 1.06, 1.13, 1.17),
 'B': ('brighter',          1.10, 1.22, 1.30),
}
def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def grade(a, f, gains):
    # a: one frame, float 0..1, shape (H, W, 3); f: 0 at the start of the shot, 1 at the end
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = .2126*r+.7152*g+.0722*b
    w = smooth((r-b-.03)/.17)*smooth((lum-.10)/.25)      # 1 on sunlit skin, hair and hide; 0 in shadow and on the blue sky
    w = .12+.88*w                                        # the whole picture lifts very slightly with it
    out = a*(1+(np.array(gains, np.float32)-1)*f*w[..., None])
    knee = .86                                           # highlights roll off instead of clipping
    over = out > knee
    out[over] = knee+(1-knee)*np.tanh((out[over]-knee)/(1-knee))
    return out
def make(name):
    # The clip is read and written as its own brightness and colour planes (Y, U, V), and the change to and from
    # red, green and blue is done here, so frames that are not changed come out exactly as they went in.
    label, *gains = VERSIONS[name]; dst = f'{B}/clips/kling_l/shot16_sun{name}.mp4'
    dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-color_range', 'tv', '-colorspace', 'bt709', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', SRC, '-map', '0:v', '-map', '1:a?', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    rng = np.random.default_rng(16); n = 0; total = 241; N = W*H
    while True:
        raw = dec.stdout.read(N*3)
        if len(raw) < N*3: break
        if n == 0: enc.stdin.write(raw); n += 1; continue      # the first frame is the approved clip's own
        p = np.frombuffer(raw, np.uint8).reshape(3, H, W).astype(np.float32)
        y, cb, cr = (p[0]-16)/219, (p[1]-128)/224, (p[2]-128)/224
        a = np.stack([y+1.5748*cr, y-.1873*cb-.4681*cr, y+1.8556*cb], axis=-1)
        f = (n/(total-1))**1.15                                 # grows evenly, a touch slower at the very start
        o = np.clip(grade(np.clip(a, 0, 1), min(f, 1.0), gains), 0, 1)
        y2 = .2126*o[..., 0]+.7152*o[..., 1]+.0722*o[..., 2]
        q = np.stack([16+219*y2, 128+224*(o[..., 2]-y2)/1.8556, 128+224*(o[..., 0]-y2)/1.5748])
        q += rng.random(q.shape, dtype=np.float32)             # a hair of noise so a slow change never shows as steps
        enc.stdin.write(np.clip(q, 0, 255).astype(np.uint8).tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    return f'{name} ({label}): {n} frames -> {dst}'
if __name__ == '__main__':
    for n in sys.argv[1:] or list(VERSIONS): print(make(n), flush=True)
