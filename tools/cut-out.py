# Removes the pink background from the plant photos: photo-src/<name>.png -> assets/<name>.png (see-through)
# Run:  python3.11 tools/cut-out.py
import subprocess, os, sys, struct
here = os.path.dirname(os.path.abspath(__file__)); src = here + '/photo-src/'; out = here + '/../assets/'
# name: (green plant?, width, height, cut this share off the bottom, darken the green)
JOBS = {'tuft': (1, 512, 512, .065, 1), 'fern': (1, 512, 384, .04, .82), 'branch': (1, 512, 640, 0, .8), 'birch': (0, 512, 768, 0, 1), 'bough1': (1, 640, 832, 0, .85), 'bough2': (1, 640, 832, 0, .85), 'goose': (0, 768, 512, 0, 1),
        'meadow1': (1, 1024, 384, 0, 1), 'meadow2': (1, 1024, 448, 0, 1), 'old1': (1, 384, 1024, .005, .95), 'old2': (1, 384, 1024, .005, .95), 'dead': (1, 384, 1024, .005, 1), 'flowers': (1, 1024, 448, 0, 1), 'litter': (1, 512, 512, 0, 1), 'bush': (1, 640, 448, 0, .9),
        'jtree1': (1, 640, 1152, .005, .9), 'jtree2': (1, 512, 896, .005, .9), 'jtree3': (1, 896, 768, .01, .9), 'banana': (1, 768, 704, .02, .85), 'broad': (1, 576, 576, .02, .8), 'macaw': (0, 768, 640, 0, 1)}
for name, (green, W, H, cut, dark) in JOBS.items():
    if sys.argv[1:] and name not in sys.argv[1:]: continue
    SX, SY = struct.unpack('>II', open(src + name + '.png', 'rb').read(24)[16:])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src + name + '.png', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    c = [raw[(y * SX + x) * 3:(y * SX + x) * 3 + 3] for y in (4, 12) for x in (4, 30, SX - 34, SX - 6)]; bg = [sum(q[k] for q in c) / len(c) for k in range(3)]; mb = (min(bg[0], bg[2]) - bg[1]) / max(bg)
    px = bytearray(SX * SY * 4); x0, x1, y0, y1 = SX, 0, SY, 0; tot = [0, 0, 0]; cnt = 0
    for i in range(SX * SY):
        r, g, b = raw[i * 3], raw[i * 3 + 1], raw[i * 3 + 2]; mx = max(r, g, b) or 1
        a = 1 - max(0, min(1, ((min(r, b) - g) / mx / mb - .06) / .72))
        if a > .02:
            q = [(v - (1 - a) * w) / a for v, w in zip((r, g, b), bg)]
            if green: q[2] = min(q[2], q[1] * .8); q[0] = min(q[0], q[1] * 1.22)
            else: q[2] = min(q[2], max(q[1], 0) * 1.12)
            if name.startswith('meadow'): q[0] = min(q[0], q[1] * 1.08)
            q = [max(0, min(255, round(v * dark))) for v in q]; px[i * 4:i * 4 + 4] = bytes(q + [round(a * 255)])
            if a > .5:
                x, y = i % SX, i // SX; x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y); cnt += 1
                for k in range(3): tot[k] += q[k]
    m = bytes(round(t / cnt) for t in tot)
    for i in range(SX * SY):
        if px[i * 4 + 3] < 40: px[i * 4:i * 4 + 3] = m                    # no pink or black rim when it is drawn small
    y1 = int(y1 - (y1 - y0) * cut); w, h = (x1 - x0 + 5) & ~1, (y1 - y0 + 3) & ~1; x0 = max(0, x0 - 2); y0 = max(0, y0 - 2); w = min(w, SX - x0); h = min(h, SY - y0)
    # colour and see-through part are resized apart, so the rim keeps its colour
    f = f'format=rgba,crop={w}:{h}:{x0}:{y0},split[a][b];[b]alphaextract,scale={W}:{H}[al];[a]format=rgb24,scale={W}:{H}[c];[c][al]alphamerge'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{SX}x{SY}', '-i', '-', '-filter_complex', f, '-frames:v', '1', out + name + '.png'], input=bytes(px), check=True)
    print(name, 'shape', w, h, 'kB', os.path.getsize(out + name + '.png') // 1024)
