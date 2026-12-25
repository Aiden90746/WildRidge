# Repaints the Grumblewood farmer into Sam, the hunting friend: assets/hunter.jpg. Use: python3.11 tools/hunter.py (needs ffmpeg)
import subprocess, os, math, shutil
from multiprocessing import get_context
F = os.path.expanduser('~/.local/bin/ffmpeg'); H = os.path.dirname(os.path.abspath(__file__)) + '/../'; G = H + '../Grumblewood/assets/'
N = 1024; d = bytearray(subprocess.run([F, '-v', 'error', '-i', G + 'farmer.jpg', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
mix = lambda a, b, k: a + (b - a) * k
EYES = [(240, 88.6), (272.6, 88)]
def row(y):
    for x in range(N):
        i = (y * N + x) * 3; r, g, b = d[i:i + 3]; u = x % 512; l = r * .3 + g * .59 + b * .11; c = [r, g, b]
        k = sm(2, 16, g - max(r, b) + (6 if y < 620 and g > r + 8 else 0))                       # green skin -> normal skin
        c = [mix(v, w, k) for v, w in zip(c, (l * 1.20 + 8, l * .89, l * .70))]
        k = sm(4, 22, b - r) * (y > 130 and not (y < 215 and abs(u - 258) < 34) and not (abs(u - 258) > 128 and 430 < y < 600))                                                      # blue cloth -> dark green cloth
        c = [mix(v, w, k) for v, w in zip(c, (l * .98, l * 1.02, l * .62))]
        dx = abs(u - 258); k = (1 - sm(-5, 3, dx - (90 if y > 240 else mix(62, 90, (y - 190) / 50)))) * sm(186, 194, y) * (1 - sm(428, 434, y)) * sm(7, 11, dx - max(0, (262 - y) * .5))  # orange hunting vest
        s = .55 + l / 150; c = [mix(v, w, k) for v, w in zip(c, (228 * s, 92 * s, 22 * s))]
        if k > .5 and 330 < y < 344: c = [200 * s, 200 * s, 190 * s]                               # light stripe
        if x < 512:
            for ex, ey in EYES:                                                                   # open eyes
                px, py = (x - ex) / 7.2, (y - ey) / (2.5 if y > ey else 2.6); q = px * px + py * py
                if q < 1.5:
                    e = 1 - sm(.75, 1.15, q); ir = math.hypot(x - ex, y - ey + .3); w = 205 * (1 - .35 * abs(px)); t = [w, w * .96, w * .92]; a = 1 - sm(2.7, 3.6, ir); t = [mix(v, z, a) for v, z in zip(t, (70, 48, 30))]; a = 1 - sm(1, 1.7, ir); t = [mix(v, 8, a) for v in t]
                    if y < ey - 1.2: t = [v * .5 for v in t]
                    c = [mix(v, z, e) for v, z in zip(c, t)]
        d[i:i + 3] = bytes(int(min(255, max(0, v))) for v in c)
    return bytes(d[y * N * 3:(y + 1) * N * 3])
with get_context('fork').Pool(4) as po: d = b''.join(po.map(row, range(N), 32))
subprocess.run([F, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1024x1024', '-i', '-', '-q:v', '3', H + 'assets/hunter.jpg'], input=bytes(d), check=True)
for e in ('bin', 'json'): shutil.copy(G + 'farmer.' + e, H + 'assets/hunter.' + e)
shutil.copy(G + 'moves.json', H + 'assets/moves.json')
