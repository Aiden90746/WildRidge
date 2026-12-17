# Turns the big 3D models in animal-src/ into small game files with a skeleton: assets/<name>.bin + .jpg
# Run:  python3.11 tools/bake-animals.py     (needs ffmpeg)
# RIG = where the joints are, as (height, forward), measured with tools/side.html
import sys, struct, json, os, math, subprocess, array
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', 'assets')
# front / hind leg: shoulder, elbow, knee, ankle, toe. spine: pelvis, chest. neck: start, middle, head, nose. tail: points
RIG = {
 'stag': dict(front=[(.0,.28),(-.2,.22),(-.45,.25),(-.78,.34),(-.88,.42)], hind=[(.08,-.52),(-.17,-.45),(-.40,-.67),(-.78,-.60),(-.88,-.5)],
              spine=[(.1,-.5),(.1,.28)], neck=[(.12,.4),(.3,.5),(.46,.55),(.38,.83)], tail=[(.15,-.74),(.04,-.81)], R=dict(body=.30, neck=.2, head=.17, tail=.05, leg=[.15,.11,.08,.08])),
 'boar': dict(front=[(.1,.2),(-.12,.15),(-.34,.16),(-.55,.18),(-.6,.26)], hind=[(.15,-.6),(-.05,-.6),(-.28,-.71),(-.53,-.65),(-.6,-.57)],
              spine=[(.2,-.5),(.2,.2)], neck=[(.3,.33),(.34,.45),(.38,.56),(.16,.88)], tail=[(.2,-.82),(-.2,-.86)], R=dict(body=.36, neck=.26, head=.24, tail=.05, leg=[.17,.12,.09,.09])),
 'wolf': dict(front=[(.1,.36),(-.17,.3),(-.62,.37),(-.78,.42),(-.88,.55)], hind=[(.2,-.45),(-.12,-.42),(-.38,-.58),(-.78,-.52),(-.88,-.4)],
              spine=[(.2,-.42),(.2,.3)], neck=[(.28,.38),(.45,.44),(.6,.52),(.47,.87)], tail=[(.28,-.65),(-.15,-.78),(-.6,-.8)], R=dict(body=.3, neck=.24, head=.22, tail=.1, leg=[.16,.12,.1,.1])),
 'tiger': dict(front=[(.1,.36),(-.15,.33),(-.38,.45),(-.54,.46),(-.62,.58)], hind=[(.14,-.42),(-.12,-.34),(-.40,-.53),(-.55,-.40),(-.62,-.24)],
              spine=[(.2,-.42),(.2,.32)], neck=[(.3,.42),(.38,.53),(.44,.62),(.32,.88)], tail=[(.2,-.6),(-.2,-.68),(-.52,-.74)], R=dict(body=.34, neck=.26, head=.24, tail=.07, leg=[.19,.14,.11,.11])),
 'bear': dict(front=[(.15,.22),(-.12,.12),(-.33,.15),(-.46,.20),(-.53,.33)], hind=[(.15,-.6),(-.1,-.55),(-.31,-.9),(-.46,-.87),(-.53,-.70)], mirror=1,
              spine=[(.2,-.5),(.2,.2)], neck=[(.3,.32),(.32,.5),(.34,.62),(.22,.92)], tail=[(.2,-.82),(.12,-.86)], R=dict(body=.42, neck=.27, head=.26, tail=.04, leg=[.22,.17,.13,.13])),
 'buffalo': dict(front=[(.1,.28),(-.12,.24),(-.325,.27),(-.51,.29),(-.58,.37)], hind=[(.15,-.6),(-.09,-.6),(-.25,-.80),(-.51,-.72),(-.58,-.63)],
              spine=[(.2,-.58),(.22,.25)], neck=[(.25,.42),(.3,.55),(.33,.7),(.15,.92)], tail=[(.35,-.82),(.1,-.9),(-.3,-.94)], R=dict(body=.42, neck=.28, head=.22, tail=.04, leg=[.18,.11,.08,.08])),
 'croc': dict(front=[(-.09,.46),(-.16,.32),(-.28,.37),(-.33,.36),(-.41,.32)], hind=[(-.08,-.10),(-.33,-.05),(-.38,-.30),(-.56,-.19),(-.67,-.06)], tilt=.56, scale=.88, mirror=1,
              spine=[(-.08,-.08),(-.06,.4)], neck=[(.0,.55),(.03,.66),(.05,.76),(.0,1.02)], tail=[(-.1,-.28),(-.1,-.62),(0,-1.0)], R=dict(body=.26, neck=.2, head=.2, tail=.13, leg=[.11,.10,.08,.08])),
}
def dseg(p, a, b):
    d = [b[i] - a[i] for i in range(3)]; l = sum(x * x for x in d) or 1e-9; t = max(0, min(1, sum((p[i] - a[i]) * d[i] for i in range(3)) / l))
    return math.dist(p, [a[i] + d[i] * t for i in range(3)])
for name, g in RIG.items():
    if sys.argv[1:] and name not in sys.argv[1:]: continue
    d = open(f'{here}/animal-src/{name}.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); B = d[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = a['count'] * {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']]; x = array.array({5126: 'f', 5125: 'I', 5123: 'H'}[a['componentType']]); x.frombytes(B[o:o + c * x.itemsize]); return x
    p = j['meshes'][0]['primitives'][0]; P = acc(p['attributes']['POSITION']); N = acc(p['attributes']['NORMAL']); U = acc(p['attributes']['TEXCOORD_0']); I = list(acc(p['indices'])); nv = len(P) // 3
    if g.get('tilt'):                                                     # a model that stands up: tip it forward so the body is level
        c, q = math.cos(g['tilt']), math.sin(g['tilt'])
        for A in (P, N):
            for i in range(0, len(A), 3): y, z = A[i + 1], A[i + 2]; A[i + 1], A[i + 2] = y * c - z * q, y * q + z * c
    if g.get('scale'):                                                    # must stay inside -1.09 .. 1.09
        k = g['scale']; P = array.array('f', [x * k for x in P]); sc = lambda q: tuple(x * k for x in q)
        for w in ('front', 'hind', 'spine', 'neck', 'tail'): g[w] = [sc(q) for q in g[w]]
    if g.get('mirror'):                                                   # keep the half with the good legs (x > 0) and mirror it
        vs = [(tuple(P[i * 3:i * 3 + 3]), tuple(N[i * 3:i * 3 + 3]), tuple(U[i * 2:i * 2 + 2])) for i in range(nv)]; new, seen, tri = [], {}, []
        def put(v):
            if v not in seen: seen[v] = len(new); new.append(v)
            return seen[v]
        def cut(a, b): t = a[0][0] / (a[0][0] - b[0][0]); m = lambda p, q: tuple(x + (y - x) * t for x, y in zip(p, q)); return ((0.0,) + m(a[0], b[0])[1:], m(a[1], b[1]), m(a[2], b[2]))
        for t in range(0, len(I), 3):
            poly, q = [], [vs[k] for k in I[t:t + 3]]
            for a, b in zip(q, q[1:] + q[:1]):
                if a[0][0] >= 0: poly.append(a)
                if (a[0][0] >= 0) != (b[0][0] >= 0): poly.append(cut(a, b))
            for k in range(1, len(poly) - 1): tri.append([put(poly[0]), put(poly[k]), put(poly[k + 1])])
        n0 = len(new); P = array.array('f'); N = array.array('f'); U = array.array('f')
        for sd in (1, -1):
            for p0, n1, u in new: e = max(0, 1 - p0[0] / .02) if p0[0] < .02 else 0; P.extend((p0[0] * sd, p0[1], p0[2])); N.extend((n1[0] * sd * (1 - e), n1[1], n1[2])); U.extend(u)
        I = [k for t in tri for k in t] + [k + n0 for t in tri for k in (t[0], t[2], t[1])]; nv = len(P) // 3
    V = [list(P[i * 3:i * 3 + 3]) for i in range(nv)]
    if name == 'buffalo':
        for v in V:
            if abs(v[2] + .25) < .09 and v[1] < -.2 and abs(v[0]) < .08: v[1] = -.2
    if name == 'boar':   # a shorter tail without the white tuft
        tail = lambda v: v[2] < -.79 and abs(v[0]) < .1 and v[1] < .15
        I = [x for t in range(0, len(I), 3) if not any(tail(V[k]) and V[k][1] < -.2 for k in I[t:t + 3]) for x in I[t:t + 3]]
        for v in V:
            if tail(v): v[1] = .15 + (v[1] - .15) * .55
        g['tail'][1] = (-.03, -.86)
    # bones: 0 pelvis 1 chest 2 neck1 3 neck2 4 head 5 tail1 6 tail2 | legs FL FR HL HR, 4 bones each from 7
    lx = {}
    for nm, zc in (('front', g['front'][3]), ('hind', g['hind'][3])):
        xs = [abs(v[0]) for v in V if abs(v[1] - zc[0]) < .06 and abs(v[2] - zc[1]) < .15]; lx[nm] = sum(xs) / len(xs)
    s, nk, tl, R = g['spine'], g['neck'], g['tail'], g['R']; m = lambda q, x=0: (x, q[0], q[1]); mid = ((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2)
    tmid = tl[1] if len(tl) > 2 else tuple((a + b) / 2 for a, b in zip(tl[0], tl[1]))
    bones = [(0, m(s[0]), m(mid), R['body'], 0), (1, m(mid), m(s[1]), R['body'], 0), (2, m(nk[0]), m(nk[1]), R['neck'], 0), (3, m(nk[1]), m(nk[2]), R['neck'], 0), (4, m(nk[2]), m(nk[3]), R['head'], 0), (5, m(tl[0]), m(tmid), R['tail'], 0), (6, m(tmid), m(tl[-1]), R['tail'], 0)]
    joints = [m(s[0]), m(mid), m(nk[0]), m(nk[1]), m(nk[2]), m(tl[0]), m(tmid)]
    b = 7
    for leg, sd in (('front', 1), ('front', -1), ('hind', 1), ('hind', -1)):
        q = g[leg]; x = lx[leg] * sd
        for k in range(4): bones.append((b, m(q[k], x * (.8 if k == 0 else 1)), m(q[k + 1], x), R['leg'][k], sd)); joints.append(m(q[k], x)); b += 1
    SI, SW = bytearray(), bytearray(); belly = min(g['front'][1][0], g['hind'][1][0])
    for v in V:
        w = []
        for bi, a, c, r, sd in bones:
            if sd and v[0] * sd < -.02: continue
            if bi in (5, 6) and v[2] > g['tail'][0][1] + .06: continue
            if bi < 2 and v[1] < belly - .06: continue                       # the body never pulls on the lower legs
            e = dseg(v, a, c) / r; w.append((1 / (e + .02) ** 5, bi))
        if name == 'buffalo' and v[2] > .5 and (v[1] > .5 or abs(v[0]) > .15 and v[1] > .2): w = [(1, 4)]   # stiff horns and ears
        if name == 'stag' and v[1] > .5: w = [(1, 4)]                         # antlers are stiff
        w.sort(reverse=True); w = w[:4]; t = sum(x[0] for x in w); q = [round(255 * x[0] / t) for x in w]; q[0] += 255 - sum(q)
        SI.extend([x[1] for x in w] + [0] * (4 - len(w))); SW.extend(q + [0] * (4 - len(q)))
    # a lighter version for far away: snap points to a coarse grid, keep one point per cell
    def light(cell):
        rep, f = {}, []
        for i, v in enumerate(V): f.append(rep.setdefault((round(v[0] / cell), round(v[1] / cell), round(v[2] / cell), int(U[i * 2] * 14), int(U[i * 2 + 1] * 14)), i))
        o, seen = [], set()
        for t in range(0, len(I), 3):
            a, b, c = f[I[t]], f[I[t + 1]], f[I[t + 2]]
            if a != b and b != c and a != c and (k := tuple(sorted((a, b, c)))) not in seen: seen.add(k); o += [a, b, c]
        return o
    L1 = light(.035); L2 = light(.07); c0 = .010
    while len(I) > 60000: I = light(c0); c0 *= 1.15
    pos = array.array('h', [max(-32767, min(32767, round(x * 30000))) for v in V for x in v]); nor = array.array('b'); uv = array.array('H', [max(0, min(65535, round(x * 65535))) for x in U])
    for i in range(nv): nor.extend([max(-127, min(127, round(x * 127))) for x in N[i * 3:i * 3 + 3]] + [0])
    while len(pos) % 2: pos.append(0)
    idx = array.array('H', I + L1 + L2); head = struct.pack('<6I', nv, len(I), len(L1), len(L2), len(joints), 0) + array.array('f', [x for q in joints for x in q] + [x for leg in ('front', 'front', 'hind', 'hind') for x in g[leg][4]] + [lx['front'], lx['hind'], min(v[1] for v in V), 0]).tobytes()
    open(f'{out}/{name}.bin', 'wb').write(head + pos.tobytes() + nor.tobytes() + uv.tobytes() + bytes(SI) + bytes(SW) + idx.tobytes())
    if j.get('images'):
        im = j['bufferViews'][j['images'][0]['bufferView']]; o = im.get('byteOffset', 0); open('/tmp/_wr.jpg', 'wb').write(B[o:o + im['byteLength']])
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', '/tmp/_wr.jpg', '-vf', 'scale=1024:1024:flags=lanczos', '-q:v', '3', f'{out}/{name}.jpg'], check=True); os.remove('/tmp/_wr.jpg')
    print(name, nv, len(I) // 3, len(L1) // 3, len(L2) // 3, os.path.getsize(f'{out}/{name}.bin'), lx, len(joints))
