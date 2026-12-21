#!/usr/bin/env python3
"""A slow push in and drift, added to the end of a finished clip in the edit: the same take, re-framed.

  python3 prompts/r9_reframe.py <in.mp4> <out.mp4> [t0=18.5] [t1=23.04] [zoom=1.4] [cx=0.36] [cy=0.40]

From t0 to t1 seconds the picture eases in from its full frame to <zoom> times closer, while the centre of the view
drifts from the middle of the frame to (cx, cy) (fractions of the width and height; clamped so the frame stays filled).
The move eases in and out. Before t0 the clip is untouched. The clip's own sound is kept.

Shot 5, the user (21 Dec, of the 23-second take): "At the end, it zooms straight ahead a little bit mechanically. It'd be better if it
zoomed just near the end a little bit to the left, because the path of everyone walking kind of moves to the left as it gets to the horizon."
"""
import sys, subprocess, json
import numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
a = [float(x) for x in sys.argv[3:]]; t0, t1, Z, CX, CY = (a + [18.5, 23.04, 1.4, 0.36, 0.40][len(a):])[:5]
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H = info['width'], info['height']; num, den = info['r_frame_rate'].split('/'); fps = float(num) / float(den)
rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', info['r_frame_rate'], '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?',
                       '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
n = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3); t = n / fps
    if t > t0:
        u = min(1.0, (t - t0) / (t1 - t0)); e = u * u * (3 - 2 * u)            # ease in and out
        z = 1 + (Z - 1) * e; half = 0.5 / z
        cx = min(max(0.5 + (CX - 0.5) * e, half), 1 - half); cy = min(max(0.5 + (CY - 0.5) * e, half), 1 - half)   # the frame always stays filled
        M = np.float32([[z, 0, W / 2 - z * cx * W], [0, z, H / 2 - z * cy * H]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    wr.stdin.write(f.tobytes()); n += 1
wr.stdin.close(); wr.wait(); print('wrote', dst, n, 'frames')
