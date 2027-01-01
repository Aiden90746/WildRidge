# Sculpts the people of the fishing towns (man, lady, kid) in Blender, with the tools of monsters.py: assets/<name>.bin .json .jpg (colour) -n.jpg (bumps) -m.jpg (what is top, trousers, hair)
# Run:  Blender -b --factory-startup --python tools/people.py -- man lady kid        (add "look" to only make test pictures)
import os, json
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'monsters.py')).read())
PEOPLE = True; TOP, LEGS, SHOE, HAIR, EYE, BROW, LIP, SOLE = 7, 8, 9, 10, 11, 12, 13, 14
def sized(S, k, o):   # the same shapes, bigger or smaller around one point
    q = lambda p: tuple(o[i] + (p[i] - o[i]) * k for i in range(3)); return [(a[0], (q(a[1][0]), q(a[1][1]), a[1][2] * k, a[1][3] * k) if a[0][-1] == 'c' else (q(a[1][0]), tuple(v * k for v in a[1][1])) + a[1][2:], a[2] * k, a[3]) for a in S]
def ring(y, rx, rz, z0, r, part, tilt=0, k=.006): a = [math.pi * i / 10 for i in range(11)]; return curve([(rx * math.sin(t), y - tilt * (1 + math.cos(t)) / 2, z0 + rz * math.cos(t)) for t in a], [r] * 11, k, part)

def person(kind):
    lady, kid = kind == 'lady', kind == 'kid'; sh, wa, hp, lx = (.172, .118, .158, .082) if lady else (.160, .135, .140, .078) if kid else (.205, .150, .158, .090)
    J = dict(hip=(0, .0, -.01), spine=(0, .17, -.005), chest=(0, .40, -.01), neck=(0, .665, -.012), head=(0, .745, .005), top=(0, 1.0, .005), sh=(sh, .605, -.012), el=(sh + .108, .285, -.020), wr=(sh + .180, .010, .025), ha=(sh + .215, -.165, .045), hp=(lx, .01, -.005), kn=(lx + .012, -.455, .006), an=(lx + .016, -.895, -.018), to=(lx + .024, -.965, .13)); el, wr = J['el'], J['wr']; kn = (wr[0] + .018, wr[1] - .088, wr[2] + .010)
    # the top: a T-shirt (man, kid) or a sweater with long sleeves (lady)
    S = [egg((0, .46, -.005), (sh * .90, .19, .108 if not kid else .096), .06, TOP), egg((0, .22, .002), (wa, .20, .098 if not lady else .084), .08, TOP), cone((0, .600, -.012), (sh * .92, .598, -.012), .070, .058 if not lady else .050, .05, TOP), egg((0, .02, -.002), (hp * 1.06, .13, .116 if not kid else .104), .07, TOP)]
    if lady: S.append(egg((0, .455, .050), (.120, .085, .072), .07, TOP))
    else: S += [egg((.075, .490, .060), (.080, .065, .045), .06, TOP), egg((0, .17, .045), (.100, .12, .062), .06, TOP)]
    S += [cut(egg((0, -.22, 0), (.40, .195, .40), .012, TOP))]; m = tuple(sh + (.108 * .50 if k == 0 else (-.320 * .50 if k == 1 else -.004)) if k == 0 else (.605 if k == 1 else -.012) + (-.320 * .50 if k == 1 else -.004) for k in range(3))
    S += [cone((sh * .96, .590, -.012), m if not lady else el, .060 if not lady else .050, .053 if not lady else .040, .035, TOP)]
    if lady: S += [cone(el, (wr[0] - .004, wr[1] + .018, wr[2]), .0405, .034, .03, TOP), egg((wr[0] - .004, wr[1] + .018, wr[2]), (.034, .012, .034), .008, TOP)]
    a = .040 if not kid else .034; S += [cone((sh + .03, .53, -.014), el, a, a * .86, .004, 1), cone(el, wr, a * .90, a * .58, .02, 1), egg((el[0] + .020, el[1] - .075, el[2] + .012), (a * .98, .085, a * 1.02), .03, 1)] if not lady else [cone(el, wr, .030, .0215, .004, 1)]
    S += hand(wr, kn, .094 if not kid else .080, .0118 if lady else .0112 if kid else .0132, 0)
    # trousers and shoes
    lg = lx + .012; r0, r1, r2 = (.088, .056, .040) if lady else (.078, .056, .050) if kid else (.092, .064, .055)
    S += [egg((0, -.015, -.006), (hp * .98, .105, .102 if not kid else .092), .03, LEGS), egg((.062, -.045, -.062), (.078, .085, .058), .05, LEGS), cone((lx, -.05, -.004), (lg, -.455, .008), r0, r1, .05, LEGS), cone((lg, -.455, .006), (lg + .004, -.900, -.016), r1, r2, .04, LEGS), egg((lg, -.60, -.030), (r1 * .95, .12, r1 * 1.02), .04, LEGS)]
    for y, dz, rr in ((-.43, -.05, .012), (-.475, -.048, .012), (-.845, .030, .013), (-.875, .020, .014)): S.append(cone((lg - .035, y + .006, dz), (lg + .040, y - .008, dz), rr, rr, .022, LEGS))
    f = lx + .020; w = .040 if lady else .044 if kid else .047; S += [egg((f, -.945, -.032), (w * .94, .058, .055), .02, SHOE), egg((f + .003, -.958, .065), (w, .040, .098), .035, SHOE), egg((f, -.925, .012), (w * .80, .036, .058), .03, SHOE), egg((f + .002, -.986, .034), (w * 1.10, .017, .142), .006, SOLE)]
    for i in range(3): S.append(cone((f - .016, -.905 - i * .011, .040 + i * .020), (f + .020, -.905 - i * .011, .040 + i * .020), .0042, .0042, .004, SOLE))
    S += [cone((0, .60, -.022), (0, .755, .000), .054 if not lady and not kid else .043, .050 if not lady and not kid else .041, .012, 1)] + ring(.668 if not lady else .672, .064 if not lady and not kid else .056, .060 if not lady and not kid else .054, -.014, .0085 if not lady else .013, TOP, .030)
    S += [cone((.030, .672, -.024), (sh * .62, .612, -.016), .040 if not lady else .030, .050 if not lady else .040, .04, TOP)]
    # head. Hair first, then a hole for the face, then the face
    b = .012 if lady or kid else 0; A = [egg((0, .912, -.006), (.0880, .092, .1075), .02, HAIR)]
    if lady: A += [cone((0, .90, -.045), (0, .70, -.082), .078, .066, .03, HAIR), cone((0, .70, -.082), (0, .54, -.100), .066, .040, .03, HAIR), egg((.072, .845, -.010), (.022, .100, .045), .02, HAIR), egg((.072, .735, -.035), (.026, .085, .036), .03, HAIR), egg((.034, .972, .030), (.050, .022, .062), .035, HAIR, rz=-.45)]
    elif kid: A += [egg((.040, .985, .030), (.050, .026, .060), .02, HAIR, rz=-.35), egg((.0, .975, .075), (.050, .022, .034), .02, HAIR), egg((.055, .955, .070), (.030, .022, .028), .02, HAIR)]
    else: A += [egg((.0, .985, .020), (.064, .024, .070), .035, HAIR), egg((.018, .968, .066), (.046, .018, .026), .03, HAIR, rz=-.2)]
    A += [cut(egg((0, .850, .108), (.0760, .098 if not kid else .090, .078), .008, HAIR)), cut(egg((.095, .842, .020), (.030, .050, .032), .010, HAIR)) if not lady else cut(egg((0, .78, .085), (.060, .06, .06), .01, HAIR))]
    jaw = .80 if lady else .84 if kid else .96; lip = 1.2 if lady else .9 if kid else 1.; ch = 1.15 if kid else 1.; E = (.0325, .867, .0838, .0140 if not kid else .0152)
    A += [egg((0, .897, -.004), (.0800, .0900, .0980), .03, 1), egg((0, .848, .040), (.0630, .0880, .0600), .03, 1), egg((0, .7655, .0660), (.030 * jaw, .0240, .0300), .03, 1), egg((.040 * jaw, .800, .018), (.0200, .0320, .0420), .03, 1), egg((.026 * jaw, .800, .048), (.028, .032, .038), .03, 1), egg((.0385, .8370, .0730), (.0240 * ch, .0210 * ch, .0210), .025, 1), cone((0, .8900, .0900), (.048, .8880, .0720), .0135, .0120, .02, 1),
          cone((0, .8800, .0960), (0, .8400, .1150), .0080, .0110, .014, 1), egg((0, .8345, .1185), (.0125, .0108, .0118), .008, 1), egg((.0130, .8315, .1075), (.0088, .0086, .0110), .007, 1), cut(egg((.0066, .8245, .1140), (.0040, .0030, .0058), .002, 5)), egg((0, .8060, .0860), (.0300, .0230, .0210), .018, 1),
          cut(egg((E[0] + .0005, E[1] - .0005, E[2] + .0190), (.0205, .0120, .0125), .010, 1)), egg(E[:3], (E[3],) * 3, .0008, EYE),
          *curve([(.0175, .8655, .0905), (.0240, .8750, .0958), (.0330, .8780, .0972), (.0425, .8750, .0935), (.0490, .8662, .0845)], [.0022, .0034, .0036, .0034, .0022], .0035, 1), *curve([(.0180, .8645, .0905), (.0250, .8590, .0948), (.0335, .8570, .0958), (.0425, .8594, .0922), (.0490, .8655, .0845)], [.0020, .0026, .0027, .0026, .0020], .0035, 1),
          cone((0, .8108, .1068), (.0250, .8086, .0905), .0052 * lip, .0026, .0035, 1), cone((0, .8000, .1058), (.0230, .8056, .0910), .0060 * lip, .0026, .0035, 1), cut(cone((0, .8056, .1135), (.0290, .8082, .0920), .0016, .0010, .002, 1)), *curve([(.0150, .8895, .1000), (.0330, .8925, .0970), (.0520, .8860, .0815)], [.0040, .0042, .0018] if not lady else [.0026, .0028, .0012], .006, 1),
          egg((.0830, .8560, -.002), (.0085, .0300, .0190), .006, 1, ry=.35), cut(egg((.0915, .8580, .004), (.0055, .0200, .0110), .004, 1, ry=.35))]
    hs = 1.24 if kid else 1.; o = (0, .745, .0); S += sized(A, hs, o); up = lambda p: tuple(o[i] + (p[i] - o[i]) * hs for i in range(3)); J['top'] = up((0, 1.003, .005)); eye = up(E[:3]) + (E[3] * hs,); return J, S, dict(eye=eye, head=up((0, .86, .03)), kind=kind)

def paint(kind, V, part, info):
    n = len(V); x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; g = lambda a: a[:, None]; big = fbm(V, (4, 4, 4), 4); fine = fbm(V, (70, 70, 70), 2, 2); st = fbm(V, (75, 9, 75), 9); C = np.zeros((n, 3)); M = np.zeros((n, 3)); C[:] = [.56, .315, .215]; C *= 1 + .10 * g(big) + .10 * g(fine); ex, ey, ez, er = info['eye']; hy, hz = info['head'][1:]; hs = er / (.0152 if kind == 'kid' else .0140)
    d = lambda p, r: np.exp(-(((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2) / r ** 2)); q = lambda p: (p[0] * hs, .745 + (p[1] - .745) * hs, p[2] * hs); C += g(d(q((.040, .832, .090)), .024 * hs)) * np.array([.10, -.035, -.03]) + g(d(q((0, .833, .122)), .014 * hs)) * np.array([.08, -.03, -.025]) - g(d(q((.033, .858, .095)), .013 * hs)) * np.array([.07, .05, .03])
    u, v, f = x / hs, .745 + (y - .745) / hs, (z > .05) & (part == 1); mid = .8054 + .0026 * (u / .027) ** 2; top = mid + (.0078 - .0016 * np.exp(-(u / .0035) ** 2)) * np.clip(1 - (u / .0290) ** 2, 0, 1) ** .6; low_ = mid - .0088 * np.clip(1 - (u / .0265) ** 2, 0, 1) ** .7; lw = sm01(.0012, -.0008, v - top) * sm01(-.0012, .0008, v - low_) * (u < .0300) * f; lc = np.array([.44, .175, .150] if kind != 'lady' else [.50, .10, .105]); C += (lc * (1 + .12 * g(fine)) - C) * g(lw * .8); C *= 1 - .72 * g(np.exp(-((v - mid) / .0011) ** 2) * (u < .0285) * f)
    bx = np.clip((u - .0140) / .040, 0, 1); by = .8895 + .0042 * np.sin(bx * 2.6) - .0045 * bx; bw = (.0046 if kind != 'lady' else .0030) * (1 - .6 * bx); br = sm01(1.25, .55, abs(v - by) / bw + .30 * st) * (u > .0135) * (u < .0545) * f; C += (np.array([.62] * 3) - C) * g(br * .85); M[:, 2] += br * .85
    if kind == 'man': sb = sm01(.845, .815, v + .25 * (u - .03) * (u > .03)) * sm01(.735, .760, v) * (z > -.01) * (part == 1) * (1 - lw) * (.75 + .5 * fine); C *= 1 - np.clip(g(sb), 0, 1) * np.array([.42, .36, .30])
    lash = np.exp(-((v - (.8722 - 16. * (u - .033) ** 2)) / .0016) ** 2) * (u > .0165) * (u < .0500) * f; C *= 1 - .60 * g(lash)
    for p, c in ((2, [.68, .44, .36]), (5, [.07, .02, .02]), (SOLE, [.55, .53, .50])): C[part == p] = c
    i = part == TOP; C[i] = .74 * (1 + .10 * g(st[i]) + .06 * g(fine[i])); M[i, 0] = 1
    if kind == 'kid': s = i & (np.mod(y * 9.5, 1) < .36); C[s] = .74 * np.array([1, 1, 1]); M[s, 0] = .12
    if kind == 'man': s = i & (np.mod(y * 12, 1) < .08); C[s] *= .78
    i = part == LEGS; C[i] = .70 * (1 + .22 * g(st[i]) + .10 * g(big[i])); M[i, 1] = 1; i = part == SHOE; C[i] = np.array([.16, .095, .060]) * (1 + .25 * g(fine[i])) if kind != 'kid' else np.array([.50, .05, .045]); i = part == HAIR; C[i] = .62 * (1 + .75 * g(st[i])); M[i, 2] = 1
    i = part == EYE; r = np.hypot(x - ex + .0006, y - ey)[i] / er; e = np.where(g(r) < .20, [.006, .005, .005], np.where(g(r) < .46, np.array([.16, .085, .040]) * (1.25 - 1.4 * g(abs(r - .33))), [.78, .74, .70])); e = e * g(1 - .45 * sm01(.15, .75, (y[i] - ey) / er)); C[i] = e
    return np.clip(C, .002, 1), np.clip(M, 0, 1), np.where(part == 1, 1., .25)

def lowers(Q, NR, UV, o, q, I):   # two lighter models for far away: corners in one small cube move to one point, so there are no holes
    I = [int(i) for i in I]; pick = list(range(len(Q))); at = list(range(len(Q))); lists = [I]
    for cell in (.014, .028):
        cube = {}; c = [cube.setdefault(tuple(k), i) for i, k in enumerate(np.round(Q / cell).astype(int).tolist())]; new = {}; seen = set(); r = []
        for t in range(0, len(I), 3):
            f = I[t:t + 3]; k = tuple(sorted(c[i] for i in f))
            if len(set(k)) < 3 or k in seen: continue
            seen.add(k)
            for i in f:
                if i not in new: new[i] = len(pick); pick.append(i); at.append(c[i])
                r.append(new[i])
        lists.append(r)
    return (Q[at], NR[pick], UV[pick], o[at], q[at]), lists

def person_file(name, P, NR, UV, W, I, J):   # the game's layout for people: feet at 0, 1 tall
    k = 1 / (J['top'][1] + 1); fit = lambda p: [p[0] * k, (p[1] + 1) * k, p[2] * k]; Q = np.array([fit(p) for p in P]); names = ['hip', 'spine', 'chest', 'neck', 'head', 'lsh', 'lel', 'lwr', 'rsh', 'rel', 'rwr', 'lhp', 'lkn', 'lan', 'rhp', 'rkn', 'ran']; o = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, o, 1); w4 = w4 / w4.sum(1, keepdims=True); q = np.round(w4 * 255).astype(int); q[:, 0] += 255 - q.sum(1); o[q == 0] = 0
    low = lowers(Q, NR, UV, o, q, I); Q, NR, UV, o, q = low[0]; out = struct.pack('<4I', len(Q), *map(len, low[1])); nor = np.concatenate([np.clip(np.round(NR * 127), -127, 127), np.zeros((len(Q), 1))], 1).astype(np.int8)
    for a in (np.round(Q * 30000).astype(np.int16), nor, np.clip(np.round(UV * 65535), 0, 65535).astype(np.uint16), o.astype(np.uint8), q.astype(np.uint8), *(np.array(x, np.uint16) for x in low[1])): a = a.tobytes(); out += a + b'\0' * (-len(a) % 4)
    open(f'{OUT}/{name}.bin', 'wb').write(out); js = {a: fit(J[a]) for a in ('hip', 'spine', 'chest', 'neck', 'head', 'top')}
    for a in ('sh', 'el', 'wr', 'ha', 'hp', 'kn', 'an', 'to'): js['l' + a] = fit(J[a]); js['r' + a] = fit((-J[a][0],) + tuple(J[a][1:]))
    json.dump({'j': {a: [round(v, 5) for v in js[a]] for a in js}, 'own': 1}, open(f'{OUT}/{name}.json', 'w')); print(name, 'low', len(Q), *(len(x) // 3 for x in low[1]), flush=True)

def skin_to_bones(V, J, R):   # 17 bones, in the order of the game
    A = lambda a, s=1: np.array([J[a][0] * s, J[a][1], J[a][2]]); W = np.zeros((len(V), 17)); x, y = V[:, 0], V[:, 1]; w = lambda a, b, r, s=1: 1 / (dseg(V, A(a, s), A(b, s)) / r + .02) ** 5
    t = w('hip', 'chest', .17) + w('chest', 'neck', .17); t[np.abs(x) > J['sh'][0] + .05] = 0; h = sm01(.06, .20, y); c = sm01(.24, .44, y); W[:, 0] = t * (1 - h); W[:, 1] = t * h * (1 - c); W[:, 2] = t * c; W[:, 3] = w('neck', 'head', .055) * (y > .60); W[:, 4] = w('head', 'top', .11) * (y > .70)
    far = (y < .62) & (V[:, 2] < -.03) & (np.abs(x) < .07) & (y > .45)
    for s, a, l in ((1, 5, 11), (-1, 8, 14)):
        sd = x * s > -.01; arm = sd & (np.abs(x) > J['sh'][0] * .55); out = np.abs(x) > J['sh'][0] + .035
        for k, (p, q, r) in enumerate((('sh', 'el', .060), ('el', 'wr', .042), ('wr', 'ha', .040))): W[:, a + k] = w(p, q, r, s) * arm * (out | (y > .30))
        leg = sd & (y < .12) & ~(out & (y > -.5) & (np.abs(x) > J['hp'][0] + .125))
        for k, (p, q, r) in enumerate((('hp', 'kn', .095), ('kn', 'an', .065), ('an', 'to', .06))): W[:, l + k] = w(p, q, r, s) * leg
    hand = (np.abs(x) > J['hp'][0] + .125) & (y < .30); W[hand, :5] = 0; W[y > .76, :4] *= .02; i = W.sum(1) == 0; W[i, 0] = 1; return W / W.sum(1, keepdims=True), [J['hip']] * 23

for name in [a for a in ARG if a in ('man', 'lady', 'kid')]:
    bpy.ops.wm.read_factory_settings(use_empty=True); J, S, info = person(name); V, F, part = build(S, ((-1, .125), (.735, 2), (.055, .150)), .24); high = mesh('high', V, F); me = high.data
    for _ in range(2): e = np.array([v.vertices[:] for v in me.edges]); s = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(s, e[:, 0], V[e[:, 1]]); np.add.at(s, e[:, 1], V[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); V = V * .5 + s / c[:, None] * .5
    me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update(); C, M, B = paint(name, V, part, info); L = np.zeros(len(V)); soft = (part != EYE)[:, None] * .5
    for _ in range(3):   # soft edges between skin, hair and clothes
        for a in (C, M): t = np.zeros_like(a); np.add.at(t, e[:, 0], a[e[:, 1]]); np.add.at(t, e[:, 1], a[e[:, 0]]); a += (t / c[:, None] - a) * soft
    C *= 1 - 3.0 * (M * (1 - M)).max(1, keepdims=True)   # a dark line where two things meet
    print(name, 'high', len(V), len(F), flush=True); info['R'] = None
    if LOOK: C = C * (1 - M[:, :1] + M[:, :1] * np.array([[.15, .30, .55]])) * (1 - M[:, 1:2] + M[:, 1:2] * np.array([[.12, .15, .25]])) * (1 - M[:, 2:] + M[:, 2:] * np.array([[.14, .075, .04]]))
    for nm, a in (('Mask', M), ('Col', C)): at = me.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([a, np.ones((len(a), 1))], 1).astype(np.float32).ravel())
    me.color_attributes.active_color = me.color_attributes['Col']
    if LOOK: h = info['head']; shot(high, name, info, [((0, 0, 5), (0, 0, 0), 2.15, 560, 860), ((3.4, .6, 3.4), (0, 0, 0), 2.15, 560, 860), ((5, 0, 0), (0, 0, 0), 2.15, 560, 860), ((0, .2, -5), (0, 0, 0), 2.15, 560, 860), ((0, h[1], 5), (0, h[1], 0), .36, 860, 860), ((3, h[1] + .5, 4), (0, h[1], h[2]), .38, 860, 860)]); continue
    exec(open(os.path.join(HERE, 'monsters-bake.py')).read())
