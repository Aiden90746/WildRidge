# Sculpts Bigfoot and the Werewolf in Blender and makes small game files: assets/<name>.bin + .jpg (colour) + -n.jpg (bumps)
# Run:  Blender -b --factory-startup --python tools/monsters.py -- foot were        (add "look" to only make test pictures)
# x = side, y = up, z = forward. They stand up: feet at y -1, top of the head near y 1. Same 23 bones as the other animals.
import bpy, sys, os, math, struct, array, numpy as np
from mathutils import noise, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'assets'); ARG = sys.argv[sys.argv.index('--') + 1:]; LOOK = 'look' in ARG; TMP = os.environ.get('TMPDIR', '/tmp')
H = .0065 if not LOOK else .009

# ---------- shapes: a list of (kind, numbers, softness, part). part: 0 fur, 1 skin, 2 claw, 3 tooth, 4 nose, 5 mouth inside, 6 short fur
def cone(a, b, ra, rb, k=.05, part=0): return ('c', (a, b, ra, rb), k, part)
def egg(c, r, k=.05, part=0, rx=0, ry=0, rz=0): return ('e', (c, r, rx, ry, rz), k, part)
def cut(s): return ('-' + s[0],) + s[1:]
def curve(pts, rads, k, part): return [cone(pts[i], pts[i + 1], rads[i], rads[i + 1], k, part) for i in range(len(pts) - 1)]
def rot(rx, ry, rz):
    a, b, c = (math.cos(q) for q in (rx, ry, rz)); d, e, f = (math.sin(q) for q in (rx, ry, rz)); X = np.array([[1, 0, 0], [0, a, -d], [0, d, a]]); Y = np.array([[b, 0, e], [0, 1, 0], [-e, 0, b]]); Z = np.array([[c, -f, 0], [f, c, 0], [0, 0, 1]]); return Z @ Y @ X
def hand(wr, kn, L, r, claw):   # palm, four fingers and a thumb that hang down and bend a little
    w, n = np.array(wr), np.array(kn); S = [egg(tuple((w + n) / 2 + np.array([-.004, -.01, 0])), (r * 1.15, L * .46, r * 2.5), .03, 1, rx=.12)]
    for i, (dz, l) in enumerate([(1.75, .92), (.62, 1.05), (-.55, 1.0), (-1.65, .80)]):
        p = n + np.array([.0, -.01 - abs(dz) * .006, dz * r]); q = p + np.array([.008, -L * .42 * l, .006]); t = q + np.array([-.012, -L * .33 * l, .022]); e = t + np.array([-.020, -L * .24 * l, .026]); S += curve([tuple(w * .35 + p * .65), tuple(p), tuple(q), tuple(t), tuple(e)], [r * .66, r * .72, r * .62, r * .58, r * .44], .012, 1)
        S += [egg(tuple(p), (r * .74, r * .70, r * .62), .012, 1), egg(tuple(q), (r * .66, r * .60, r * .58), .010, 1)]
        if claw: c = e + np.array([-.006, -claw * .55, .012]); S += curve([tuple(e + np.array([.002, .012, 0])), tuple(c), tuple(c + np.array([-.018, -claw * .5, -.006]))], [r * .46, r * .32, .0015], .003, 2)
        else: S.append(egg(tuple(e + np.array([.010, -.002, .008])), (r * .22, r * .5, r * .34), .003, 2))
    p = w * .6 + n * .4 + np.array([-.012, 0, r * 2.0]); q = p + np.array([-.018, -L * .26, r * 1.1]); t = q + np.array([-.010, -L * .24, .006]); S += curve([tuple(p), tuple(q), tuple(t)], [r * .95, r * .74, r * .5], .016, 1)
    if claw: S += curve([tuple(t), tuple(t + np.array([-.008, -claw * .6, .008])), tuple(t + np.array([-.016, -claw, .002]))], [r * .5, r * .3, .0015], .003, 2)
    return S

def foot():
    J = dict(spine=[(0, -.02, -.03), (0, .20, -.05)], neck=[(0, .60, .0), (0, .68, .05), (0, .755, .085), (0, .86, .20)], tail=[(0, -.06, -.16), (0, -.10, -.17), (0, -.14, -.17)], arm=[(.345, .50, -.03), (.462, .13, -.055), (.492, -.215, .045), (.490, -.335, .085), (.478, -.50, .125)], leg=[(.155, -.08, -.03), (.185, -.47, .025), (.178, -.86, -.055), (.190, -.955, .075), (.195, -.97, .18)])
    S = [egg((0, .36, -.04), (.285, .30, .205), .09), egg((0, .09, .005), (.245, .24, .185), .10), egg((0, -.06, -.035), (.235, .15, .165), .08), egg((.085, -.10, -.110), (.150, .145, .110), .12), egg((.130, .455, .085), (.170, .095, .078), .09, rz=-.12), egg((.215, .31, -.09), (.115, .22, .115), .07, rz=.18), egg((0, .16, .135), (.13, .17, .06), .06),
         cone((0, .70, -.02), (.28, .565, -.05), .125, .105, .09), cone((0, .50, -.13), (0, .74, -.02), .15, .12, .09), egg((.355, .495, -.03), (.125, .15, .125), .06), cone((.35, .48, -.03), J['arm'][1], .112, .080, .05), egg((.405, .31, .025), (.068, .135, .066), .04, rz=.25), egg((.425, .31, -.085), (.066, .15, .066), .04, rz=.25),
         cone(J['arm'][1], J['arm'][2], .088, .054, .04), egg((.474, .045, -.02), (.080, .135, .076), .04), egg((.462, .125, -.085), (.045, .05, .04), .03), cone(J['leg'][0], J['leg'][1], .165, .100, .07), egg((.175, -.25, .05), (.105, .20, .095), .05), egg((.145, -.27, -.085), (.095, .19, .085), .05), egg((.187, -.465, .055), (.072, .075, .055), .035),
         cone(J['leg'][1], J['leg'][2], .090, .060, .04), egg((.190, -.60, -.060), (.082, .155, .078), .045)]
    S += hand(J['arm'][2], J['arm'][3], .150, .0235, 0)
    S += [egg((.178, -.935, -.085), (.062, .062, .062), .04, 1), cone((.180, -.905, -.06), (.192, -.955, .09), .062, .050, .04, 1), egg((.196, -.965, .085), (.088, .042, .060), .03, 1)]
    for i, (x, l, r) in enumerate([(.135, .085, .034), (.178, .080, .024), (.212, .070, .022), (.241, .055, .020), (.265, .036, .018)]): S += curve([(x + .002, -.966, .09), (x, -.962, .125 + l * .55), (x - .002, -.972, .125 + l)], [r, r * 1.02, r * .9], .012, 1); S.append(egg((x - .002, -.953, .125 + l * 1.18), (r * .62, r * .3, r * .5), .003, 2))
    # head: an old forest man, heavy brow, wide nose, kind deep eyes
    Y, Z = .835, .115
    S += [egg((0, Y + .035, Z - .01), (.118, .125, .135), .05), cone((0, Y + .135, Z - .005), (0, Y + .10, Z - .105), .052, .062, .06), egg((0, Y - .02, Z + .085), (.088, .090, .060), .04, 1), cone((0, Y + .043, Z + .131), (.078, Y + .036, Z + .098), .0245, .022, .022, 1), egg((.066, Y - .022, Z + .098), (.036, .030, .030), .025, 1), egg((0, Y - .066, Z + .118), (.064, .052, .052), .035, 1),
          egg((.048, Y - .095, Z + .06), (.045, .045, .075), .04), egg((0, Y - .112, Z + .112), (.040, .030, .036), .025), cut(egg((.040, Y + .007, Z + .150), (.026, .0175, .024), .016, 1)), cone((0, Y + .022, Z + .136), (0, Y - .018, Z + .158), .0145, .020, .016, 1), egg((.0205, Y - .029, Z + .154), (.0195, .0155, .019), .010, 1), egg((0, Y - .028, Z + .166), (.018, .0155, .016), .010, 1),
          cut(egg((.0175, Y - .041, Z + .170), (.0085, .0075, .014), .004, 5)), cone((0, Y - .060, Z + .1705), (.036, Y - .066, Z + .152), .0115, .0075, .008, 1), cone((0, Y - .083, Z + .1665), (.034, Y - .078, Z + .149), .0130, .0075, .008, 1), cut(cone((0, Y - .0712, Z + .184), (.046, Y - .0735, Z + .153), .0042, .0030, .005, 5)),
          cone((.024, Y + .0215, Z + .138), (.058, Y + .0175, Z + .121), .0085, .0075, .006, 1), cone((.025, Y - .0065, Z + .137), (.056, Y - .0050, Z + .120), .0070, .0062, .006, 1), cut(cone((.036, Y - .034, Z + .160), (.060, Y - .078, Z + .136), .0032, .0032, .012, 1)), egg((.121, Y + .005, Z - .012), (.014, .036, .026), .010, 1, ry=.5), cut(egg((.133, Y + .006, Z - .002), (.010, .024, .015), .006, 1, ry=.5))]
    return J, S, dict(eye=(.0405, Y + .0068, Z + .1215, .0165), head=(0, Y - .02, Z + .06), R=dict(body=.34, neck=.20, head=.19, tail=.02, arm=[.15, .11, .07, .06], leg=[.19, .13, .09, .08]))

def were():
    J = dict(spine=[(0, .0, -.07), (0, .21, -.055)], neck=[(0, .575, .035), (0, .655, .10), (0, .725, .15), (0, .74, .40)], tail=[(0, .0, -.19), (0, -.24, -.34), (0, -.56, -.40)], arm=[(.285, .485, .0), (.392, .125, -.065), (.425, -.215, .045), (.425, -.325, .085), (.415, -.50, .12)], leg=[(.125, -.04, -.06), (.170, -.415, .095), (.158, -.735, -.145), (.160, -.945, -.045), (.160, -.97, .06)])
    S = [egg((0, .365, -.01), (.225, .255, .185), .08), egg((0, .12, -.03), (.150, .20, .125), .09), egg((0, -.03, -.065), (.165, .12, .125), .07), egg((.065, -.06, -.115), (.110, .115, .082), .10), egg((.105, .440, .095), (.135, .080, .066), .065, rz=-.14), egg((.172, .28, -.07), (.075, .20, .085), .05, rz=.28),
         cone((0, .64, .02), (.235, .530, -.03), .100, .085, .07), cone((0, .44, -.11), (0, .66, .03), .115, .105, .08), cone((0, .60, .05), (0, .735, .15), .105, .085, .07), egg((.290, .485, -.005), (.100, .118, .098), .05), cone((.285, .47, 0), J['arm'][1], .082, .055, .04), egg((.334, .30, .035), (.050, .115, .052), .03, rz=.28), egg((.350, .30, -.065), (.046, .13, .050), .03, rz=.28),
         cone(J['arm'][1], J['arm'][2], .062, .038, .03), egg((.404, .045, -.030), (.056, .115, .056), .03), egg((.392, .120, -.095), (.030, .040, .028), .02), cone(J['leg'][0], J['leg'][1], .125, .068, .06), egg((.150, -.20, .045), (.072, .165, .070), .04, rx=-.3), egg((.130, -.235, -.055), (.070, .165, .070), .04, rx=-.35), egg((.172, -.41, .120), (.046, .05, .036), .025),
         cone(J['leg'][1], J['leg'][2], .066, .034, .035), egg((.168, -.535, -.045), (.050, .125, .052), .035, rx=.65), cone(J['leg'][2], J['leg'][3], .038, .036, .025), egg((.158, -.735, -.165), (.026, .034, .026), .02), cone((.160, -.925, -.04), (.160, -.950, .030), .046, .044, .025, 1)]
    for i in range(3): S += [egg((.050, .245 - i * .085, .098 - i * .012), (.046, .036, .024), .018), cut(cone((0, .30, .158), (0, .03, .112), .004, .004, .022))]
    S += curve([(0, .0, -.165), (0, -.12, -.285), (0, -.32, -.375), (0, -.50, -.40), (0, -.60, -.385)], [.045, .062, .070, .050, .012], .04, 0)
    S += hand(J['arm'][2], J['arm'][3], .155, .0195, .085)
    for x, z in [(.108, .070), (.142, .100), (.178, .100), (.212, .068)]: S += curve([(.160 + (x - .160) * .6, -.945, .0), (x, -.948, z - .035), (x, -.966, z)], [.030, .027, .021], .012, 1) + curve([(x, -.958, z + .006), (x, -.964, z + .042), (x, -.994, z + .070)], [.014, .010, .0015], .003, 2)
    # head: a wolf with an open mouth
    Y, Z = .775, .175
    S += [egg((0, Y + .030, Z + .0), (.083, .078, .098), .04), egg((.050, Y - .012, Z + .030), (.046, .050, .060), .03), cone((0, Y + .020, Z + .075), (0, Y - .012, Z + .262), .050, .0285, .035, 6), egg((.022, Y - .020, Z + .195), (.024, .022, .070), .016, 6), cone((.014, Y + .062, Z + .070), (.058, Y + .050, Z + .050), .018, .014, .016, 6), egg((0, Y + .004, Z + .288), (.021, .0165, .016), .008, 4), cut(egg((.0125, Y + .002, Z + .302), (.0055, .0045, .008), .003, 4)),
          cone((.036, Y - .050, Z + .045), (.018, Y - .112, Z + .195), .027, .0155, .022, 6), cone((0, Y - .114, Z + .190), (0, Y - .118, Z + .225), .020, .0165, .018, 6), cut(egg((0, Y - .050, Z + .165), (.030, .030, .125), .010, 5, rx=.22)), egg((0, Y - .078, Z + .130), (.019, .009, .085), .004, 5, rx=.40), cut(egg((.040, Y + .036, Z + .092), (.017, .0105, .018), .010, 6)),
          cone((.052, Y + .080, Z - .020), (.088, Y + .215, Z - .038), .040, .004, .020), cut(cone((.060, Y + .098, Z + .020), (.090, Y + .195, Z - .008), .024, .002, .008, 1)), egg((.085, Y - .030, Z - .020), (.040, .065, .055), .04)]
    for x, z, l, r in [(.0230, .252, .056, .0078), (.0275, .218, .020, .0052), (.0290, .192, .021, .0055), (.0300, .165, .023, .0060), (.0310, .138, .024, .0062)]: S += curve([(x, Y - .022, Z + z), (x * 1.02, Y - .030 - l * .6, Z + z + .004), (x * .96, Y - .030 - l, Z + z - .003)], [r, r * .7, .0012], .002, 3)
    for x, z, l, r in [(.0165, .222, .044, .0068), (.0210, .188, .018, .0048), (.0250, .158, .019, .0052), (.0290, .128, .019, .0054)]: y = Y - .105 + (.222 - z) * .42; S += curve([(x, y, Z + z), (x * 1.04, y + l * .6, Z + z + .004), (x, y + l, Z + z)], [r, r * .7, .0012], .002, 3)
    for x in (.005, .0145): S += curve([(x, Y - .020, Z + .277), (x, Y - .040, Z + .276)], [.0048, .002], .002, 3)
    return J, S, dict(eye=(.0410, Y + .0365, Z + .0835, .0110), head=(0, Y, Z + .08), R=dict(body=.26, neck=.16, head=.17, tail=.09, arm=[.12, .09, .06, .05], leg=[.15, .10, .07, .07]))

def build(S, fine=((-1, .155), (.655, 2), (.03, .50)), hf=.46):   # all shapes melt together in a grid (only one side, the other is a mirror), then a skin is put around it
    h0 = H * hf; lo = np.array([-2 * h0, -1.03, -.50]); hi = np.array([.64, 1.05 if hf == .46 else 1.14, .56]); ax = []
    for i in range(3):
        a = [lo[i]]
        while a[-1] < hi[i]: a.append(a[-1] + (h0 if fine[i][0] < a[-1] < fine[i][1] else H))
        ax.append(np.array(a))
    n = np.array([len(a) for a in ax]); D = np.full(n, 1., np.float32); P = np.zeros(n, np.int8)
    for kd, q, k, part in S:
        neg = kd[0] == '-'; kd = kd[-1]
        if kd == 'c': a, b, ra, rb = np.array(q[0], float), np.array(q[1], float), q[2], q[3]; mn, mx = np.minimum(a - ra, b - rb), np.maximum(a + ra, b + rb)
        else: c, r = np.array(q[0], float), np.array(q[1], float); mn, mx = c - r.max(), c + r.max()
        i0 = [int(np.searchsorted(ax[i], mn[i] - k - .05)) for i in range(3)]; i1 = [int(np.searchsorted(ax[i], mx[i] + k + .05)) + 1 for i in range(3)]; s = tuple(slice(i0[i], i1[i]) for i in range(3)); X, Yy, Zz = np.meshgrid(*[ax[i][s[i]] for i in range(3)], indexing='ij', sparse=True)
        if kd == 'c':
            d = b - a; l = d @ d + 1e-12; t = np.clip(((X - a[0]) * d[0] + (Yy - a[1]) * d[1] + (Zz - a[2]) * d[2]) / l, 0, 1); v = np.sqrt((X - a[0] - d[0] * t) ** 2 + (Yy - a[1] - d[1] * t) ** 2 + (Zz - a[2] - d[2] * t) ** 2) - (ra + (rb - ra) * t)
        else:
            M = rot(*q[2:]).T; u = [(X - c[0]) * M[i, 0] + (Yy - c[1]) * M[i, 1] + (Zz - c[2]) * M[i, 2] for i in range(3)]; k0 = np.sqrt(sum((u[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((u[i] / r[i] ** 2) ** 2 for i in range(3))) + 1e-9; v = k0 * (k0 - 1) / k1; v = np.maximum(v, -u[1]) if kd == 'd' else v
        v = v.astype(np.float32); o = D[s]
        if neg: h = np.clip(.5 - .5 * (o + v) / k, 0, 1); m = o * (1 - h) - v * h + k * h * (1 - h); w = h > .5
        else: h = np.clip(.5 + .5 * (o - v) / k, 0, 1); m = o * (1 - h) + v * h - k * h * (1 - h); w = h > .5
        D[s] = m; P[s] = np.where(w, part, P[s])
    Yg = ax[1][None, :, None]; D = np.maximum(D, (-1.0 - Yg).astype(np.float32))
    k = int(np.argmin(abs(ax[0]))); D = np.concatenate([D[:k:-1], D[k:]], 0); P = np.concatenate([P[:k:-1], P[k:]], 0); ax[0] = np.concatenate([-ax[0][:k:-1], ax[0][k:]]); ax[0][abs(ax[0]) < 1e-6] = 0
    # surface nets
    N = D.shape; neg = D < 0; C = np.zeros([x - 1 for x in N], np.int8); cs = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; sl = lambda o: tuple(slice(o[i], N[i] - 1 + o[i]) for i in range(3))
    for o in cs: C += neg[sl(o)]
    act = (C > 0) & (C < 8); idx = np.full(C.shape, -1, np.int64); W = np.argwhere(act); idx[act] = np.arange(len(W)); val = np.stack([D[sl(o)][act] for o in cs], 1); sm = np.zeros((len(W), 3)); ct = np.zeros(len(W))
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(x != y for x, y in zip(cs[a], cs[b])) != 1: continue
            va, vb = val[:, a], val[:, b]; x = (va < 0) != (vb < 0); t = np.where(x, va / np.where(x, va - vb, 1), 0); sm += np.where(x[:, None], np.array(cs[a]) + (np.array(cs[b]) - np.array(cs[a])) * t[:, None], 0); ct += x
    G = W + sm / ct[:, None]; V = np.stack([np.interp(G[:, i], np.arange(N[i]), ax[i]) for i in range(3)], 1); F = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3; s0 = [slice(1, N[i] - 1) for i in range(3)]; s1 = list(s0); s0[a] = slice(0, N[a] - 1); s1[a] = slice(1, N[a]); x = np.argwhere(neg[tuple(s0)] != neg[tuple(s1)]); x[:, b] += 1; x[:, c] += 1; inn = neg[tuple(x.T)]
        def at(db, dc): y = x.copy(); y[:, b] -= db; y[:, c] -= dc; return idx[tuple(y.T)]
        q = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], 1); q[~inn] = q[~inn][:, ::-1]; F.append(q)
    F = np.concatenate(F); part = P[tuple(np.clip(np.round(W + sm / ct[:, None]).astype(int), 0, np.array(N) - 1).T)]; return V, F, part

def mesh(name, V, F):
    m = bpy.data.meshes.new(name); m.from_pydata(V.tolist(), [], F.tolist()); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.shade_smooth(); return o
sm01 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def fbm(V, f, seed=0, oct=3): return np.array([noise.fractal(Vector((v[0] * f[0] + seed, v[1] * f[1], v[2] * f[2])), 1.0, 2.0, oct) for v in V])

def colours(kind, V, part, info):   # linear colour, hair length, how much bump
    n = len(V); y, z, x = V[:, 1], V[:, 2], np.abs(V[:, 0]); big = fbm(V, (3, 2.2, 3), 4); strand = fbm(V, (26, 5, 26), 9); fine = fbm(V, (60, 60, 60), 2, 2); hd = np.array(info['head']); skin = np.isin(part, (1,)).astype(float); C = np.zeros((n, 3)); L = np.zeros(n); col = lambda c: np.array(c)[None, :]
    if kind == 'foot':
        C[:] = col([.105, .050, .022]); C = C * (1 + .55 * big[:, None]) * (1 + .5 * strand[:, None]); g = sm01(.25, .60, y) * sm01(.02, -.12, z); C += g[:, None] * col([.085, .050, .026]) * (1 + strand[:, None]); C *= (1 - .45 * sm01(-.45, -.8, y) * (1 - skin))[:, None]; sk = col([.150, .088, .062]) * (1 + .5 * big[:, None] + .25 * fine[:, None]); C = C + (sk - C) * skin[:, None]
        L = np.where(part == 0, .034 + .020 * sm01(.5, .3, x) * sm01(-.3, .2, y) + .026 * np.exp(-((y - .60) / .13) ** 2) + .022 * np.exp(-((x - .45) / .08) ** 2) * sm01(-.22, 0., y), 0); d = np.linalg.norm((V - hd) * [1, 1, 1], axis=1); L = np.where((y > .74), L * .72 + .012 * sm01(.13, .06, z), L); beard = (part == 0) & (y < .77) & (y > .66) & (z > .12); L = np.where(beard, .055, L); L = np.where((y < -.80) & (part == 0), .03, L)
    else:
        C[:] = col([.040, .035, .036]); C = C * (1 + .5 * big[:, None]) * (1 + .55 * strand[:, None]); g = sm01(.05, .13, z) * sm01(.19, .05, x) * sm01(-.1, .05, y) * sm01(.60, .5, y); C += g[:, None] * col([.050, .043, .042]) * (1 + strand[:, None]); g = sm01(.3, .6, y) * sm01(-.02, -.12, z); C += g[:, None] * col([.055, .050, .052]) * (1 + strand[:, None]); mz = (part == 6) & (z > .30); C[mz] = C[mz] * .9 + np.array([.030, .024, .022]); sk = col([.052, .042, .042]) * (1 + .4 * big[:, None]); C = C + (sk - C) * skin[:, None]
        L = np.where(part == 0, .020 + .012 * sm01(-.5, .1, y), np.where(part == 6, .009, 0)); L += np.where(part == 0, .060 * np.exp(-((y - .62) / .12) ** 2) * sm01(.19, .05, z) + .025 * np.exp(-((y - .47) / .1) ** 2) * sm01(.16, .30, x) + .040 * sm01(-.20, -.30, z), 0); L = np.where((part == 0) & (z > .07) & (y < .48) & (y > -.05) & (x < .17), .009, L); L = np.where((part == 0) & (y > .84), .012, L); L = np.where((part == 0) & (y < -.45) & (z > -.2), .012, L)
        L = np.where((part == 0) & (y > .66) & (x > .07) & (y < .82), .050, L)
    for p, c in ((2, [.055, .045, .036]), (3, [.56, .48, .34]), (4, [.010, .009, .010]), (5, [.10, .018, .016])): C[part == p] = np.array(c) * (1 + .3 * fine[part == p][:, None])
    if kind == 'were': C[part == 2] = np.array([.11, .095, .075]) * (1 + .3 * fine[part == 2][:, None])
    return np.clip(C, .002, 1), L, np.where(part == 1, 1., np.where(part == 6, .5, .0))

def shot(o, name, info, cams):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'MATCAP' if 'clay' in ARG else 'STUDIO'; sc.display.shading.color_type = 'VERTEX'; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = 'BOTH'; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 1.6
    cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.type = 'ORTHO'
    for i, (p, t, s, w, h) in enumerate(cams): cd.ortho_scale = s; c.location = Vector(p); d = (Vector(p) - Vector(t)).normalized(); r = Vector((0, 1, 0)).cross(d).normalized(); u = d.cross(r); from_ = __import__('mathutils').Matrix((r, u, d)).transposed(); c.rotation_euler = from_.to_euler(); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = f'{TMP}/mon-{name}-{i}.png'; bpy.ops.render.render(write_still=True)

def dseg(P, a, b): d = b - a; t = np.clip(((P - a) @ d) / (d @ d + 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)
def skin_to_bones(V, J, R):
    A = lambda q: np.array(q, float); s, nk, tl = J['spine'], J['neck'], J['tail']; B = [(0, A(s[0]), A(s[1]), R['body'], 0), (1, A(s[1]), A(nk[0]), R['body'], 0), (2, A(nk[0]), A(nk[1]), R['neck'], 0), (3, A(nk[1]), A(nk[2]), R['neck'], 0), (4, A(nk[2]), A(nk[3]), R['head'], 0), (5, A(tl[0]), A(tl[1]), R['tail'], 0), (6, A(tl[1]), A(tl[2]), R['tail'], 0)]; jt = [s[0], s[1], nk[0], nk[1], nk[2], tl[0], tl[1]]; b = 7
    for lg in ('arm', 'leg'):
        for sd in (1, -1):
            q = [(p[0] * sd, p[1], p[2]) for p in J[lg]]
            for k in range(4): B.append((b, A(q[k]), A(q[k + 1]), R[lg][k], sd)); jt.append(q[k]); b += 1
    W = np.zeros((len(V), 23))
    for bi, a, c, r, sd in B:
        w = 1 / (dseg(V, a, c) / r + .02) ** 5
        if sd: w[V[:, 0] * sd < -.01] = 0
        if bi in (5, 6): w[V[:, 2] > J['tail'][0][2] + .03] = 0
        if bi < 2: w[(V[:, 1] < J['leg'][0][1] - .22)] = 0; w[np.abs(V[:, 0]) > J['arm'][0][0] + .06] = 0
        if bi in (7, 8, 9, 10, 11, 12, 13, 14): w[np.abs(V[:, 0]) < J['arm'][0][0] * .45] = 0
        if bi > 14: w[V[:, 1] > J['leg'][0][1] + .16] = 0; w[(np.abs(V[:, 0]) > J['arm'][0][0] + .03) & (V[:, 1] > -.8)] = 0   # a hand never hangs on a leg
        if 6 < bi < 15: w[(np.abs(V[:, 0]) < J['arm'][0][0] + .03) & (V[:, 1] < 0)] = 0
        if bi == 4: w[V[:, 1] < J['neck'][1][1] - .03] = 0
        W[:, bi] = w
    return W, jt

PEOPLE = False
for name in [a for a in ARG if a in ('foot', 'were')]:
    bpy.ops.wm.read_factory_settings(use_empty=True); J, S, info = (foot if name == 'foot' else were)(); V, F, part = build(S); high = mesh('high', V, F); me = high.data
    for _ in range(2):   # smooth away the grid
        e = np.array([x.vertices[:] for x in me.edges]); s = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(s, e[:, 0], V[e[:, 1]]); np.add.at(s, e[:, 1], V[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); k = np.where(np.isin(part, (2, 3)), .15, .5)[:, None]; V = V * (1 - k) + s / c[:, None] * k
    me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update(); C, L, B = colours(name, V, part, info); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel()); me.color_attributes.active_color = a; print(name, 'high', len(V), len(F), flush=True)
    if LOOK:
        h = info['head']; ex, ey, ez, er = info['eye']
        for s in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=er, location=(ex * s, ey, ez))
        shot(high, name, info, [((0, 0, 5), (0, 0, 0), 2.15, 560, 860), ((3.4, .6, 3.4), (0, 0, 0), 2.15, 560, 860), ((5, 0, 0), (0, 0, 0), 2.15, 560, 860), ((0, .2, -5), (0, 0, 0), 2.15, 560, 860), ((0, h[1], 5), (0, h[1], 0), .44, 860, 860), ((3, h[1] + .5, 4), (0, h[1], h[2]), .48, 860, 860)]); continue
    exec(open(os.path.join(HERE, 'monsters-bake.py')).read())
