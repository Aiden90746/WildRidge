# Makes the scenery of the fishing waters in Blender: 3D pines, leafy trees, palms, rocks, water lilies, reeds, a log and a log cabin.
# Run:  Blender -b --factory-startup -P tools/scenery.py            (or "-- look" for test pictures of every model in $TMPDIR/scenery)
# Parts, to run at the same time after "-- leaves":  "-- bin" (all models, no pictures)  and  "-- far pineA" (one far tree: pineA, pineB, leafA, palm)
# Writes assets/leaves.png (4 twigs), assets/far-<tree>.png (the same trees as flat pictures for far away), assets/scenery.bin and .json
# One point is 16 bytes: int16 x y z kind, int8 normal + 0, uint8 colour r g b + shade. Leaves keep their place in leaves.png in the colour bytes (u, v).
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets'); TMP = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'scenery'); os.makedirs(TMP, exist_ok=True)
LEAF, WOOD, ROCK, PLAIN, GLOW = range(5); R = random.Random(7); TAU = math.tau
V = lambda *a: Vector(a)

class Kit:   # a pile of triangles. y is up
    def __init__(s): s.p, s.n, s.c, s.k, s.f = [], [], [], [], []
    def tri(s, i, *f): s.f += [(i + a, i + b, i + c) for a, b, c in f]
    def add(s, P, N, C, k, F): i = len(s.p); s.p += P; s.n += N; s.c += C; s.k += [k] * len(P); s.tri(i, *F)
    def tube(s, pts, rad, k, col, n=8, cap=True):   # a round stick along points
        i = len(s.p); q = V(.3, .1, .9).normalized(); m = len(pts)
        for j, p in enumerate(pts):
            d = (pts[min(j + 1, m - 1)] - pts[max(j - 1, 0)]).normalized(); u = d.cross(q).normalized(); w = d.cross(u)
            for a in range(n): e = u * math.cos(a / n * TAU) + w * math.sin(a / n * TAU); s.p.append(p + e * rad[j]); s.n.append(e); s.c.append((*col, 1)); s.k.append(k)
        for j in range(m - 1):
            for a in range(n): o = i + j * n + a; t = i + j * n + (a + 1) % n; s.f += [(o, t, o + n), (t, t + n, o + n)]
        if cap:
            for j, sg in ((0, -1), (m - 1, 1)):
                d = (pts[j] - pts[j - sg]).normalized(); b = len(s.p); light = tuple(min(1, v * 1.7) for v in col); s.p += [pts[j]] + s.p[i + j * n:i + j * n + n]; s.n += [d] * (n + 1); s.c += [(*light, 1)] * (n + 1); s.k += [PLAIN if k == WOOD else k] * (n + 1); s.f += [(b, b + 1 + a, b + 1 + (a + 1) % n) for a in range(n)]
    def box(s, c, d, k, col, rot=0, tilt=0):
        M = Matrix.Rotation(rot, 3, 'Y') @ Matrix.Rotation(tilt, 3, 'X'); h = V(*d) / 2
        for ax in range(3):
            for sg in (-1, 1):
                n = V(0, 0, 0); n[ax] = sg; u = V(0, 0, 0); u[(ax + 1) % 3] = 1; w = n.cross(u); P = [V(*c) + M @ V(*[(n * 1 + u * a + w * b)[t] * h[t] for t in range(3)]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.add(P, [M @ n] * 4, [(*col, 1)] * 4, k, [(0, 1, 2), (0, 2, 3)])
    def card(s, root, out, up, L, W, cell, crown, droop=.25, fold=.3, seg=2, two=True, lod=1):   # a twig from leaves.png, folded like a roof and hanging down a little. crown gives the normal from a point
        side = out.cross(up).normalized(); up = side.cross(out).normalized(); u0, v0, u1, v1 = cell; cols = (-1, 0, 1) if two else (-1, 1); P, N, C, F = [], [], [], []
        for j in range(seg + 1):
            t = j / seg; c = root + out * L * t - V(0, 1, 0) * L * droop * t * t
            for x in cols: p = c + side * x * W / 2 - up * abs(x) * W * fold * .5; P.append(p); N.append(crown(p)); C.append((u0 + (u1 - u0) * (x + 1) / 2, v0 + (v1 - v0) * t, 0, 1))
        m = len(cols)
        for j in range(seg):
            for a in range(m - 1): o = j * m + a; F += [(o, o + 1, o + m), (o + 1, o + m + 1, o + m)]
        s.add(P, N, C, LEAF, F)
    def shade(s, far=.25, rays=40, low=.3, ground=True):   # how much sky every point sees
        P = [tuple(p) for p in s.p]; F = list(s.f)
        if ground: b = len(P); P += [(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)]; F += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
        T = BVHTree.FromPolygons(P, F); dirs = []
        for i in range(rays): y = 1 - 2 * (i + .5) / rays; a = i * 2.39996; r = math.sqrt(1 - y * y); dirs.append(V(r * math.cos(a), y, r * math.sin(a)))
        for i, p in enumerate(s.p):
            n = s.n[i].normalized(); hit = tot = 0
            for d in dirs:
                w = d.dot(n) * .7 + .3 if s.k[i] == LEAF else d.dot(n)
                if w <= 0: continue
                tot += w; h = T.ray_cast(p + n * .004 + d * .006, d, far)
                if h[0] is not None: hit += w * (1 - .6 * h[3] / far) * (.45 if s.k[i] == LEAF else 1)
            s.c[i] = (*s.c[i][:3], max(low, 1 - hit / max(tot, 1e-6)))
        return s

# ---------- leaves.png: twigs made from real little leaves ----------
CELL = {'pine': (.005, .005, .495, .495), 'leaf': (.505, .005, .995, .495), 'palm': (.005, .505, .495, .995), 'blade': (.505, .505, .995, .995)}
def flat(name, P, F, C, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(C): a.data[i].color = (*c[:3], 1)
    o = bpy.data.objects.new(name, me); me.materials.append(mat); bpy.context.collection.objects.link(o); return o
def leaf_mat():
    m = bpy.data.materials.new('leaf'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); c = n.new('ShaderNodeVertexColor'); c.layer_name = 'c'; d = n.new('ShaderNodeBsdfDiffuse'); t = n.new('ShaderNodeBsdfTranslucent'); x = n.new('ShaderNodeMixShader'); o = n.new('ShaderNodeOutputMaterial'); x.inputs[0].default_value = .35
    l.new(c.outputs[0], d.inputs[0]); l.new(c.outputs[0], t.inputs[0]); l.new(d.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
def mixc(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def blade(P, F, C, a, d, L, W, col, col2, z, bend=0, tip=.0, seg=3):   # one leaf or needle in the picture plane (x, y), z is towards you
    s = V(-d.y, d.x, 0).normalized(); i = len(P)
    for j in range(seg + 1):
        t = j / seg; w = W * (math.sin(math.pi * (t * .92 + .08)) ** .8 if tip == 0 else 1 - t * .92) ; c = a + d * L * t + s * bend * L * t * t; c = V(c.x, c.y, z + .02 * math.sin(t * 3))
        for q in (-1, 0, 1): P.append(tuple(c + s * w * q * .5 + V(0, 0, .15 * W * (1 - abs(q))))); C.append(mixc(col, col2, t * .7 + .3 * R.random()) if q else mixc(col, (1, 1, .7), .16))
    for j in range(seg):
        for q in (0, 1): o = i + j * 3 + q; F.append((o, o + 1, o + 4, o + 3))
def twig(kind):   # inside x -.5 to .5, y 0 to 1
    P, F, C = [], [], []; U = R.uniform
    if kind == 'pine':
        def needles(a, d, L, size):
            n = int(L * 230); s = V(-d.y, d.x, 0)
            for i in range(n):
                t = i / n; p = a + d * L * t; sg = 1 if i % 2 else -1; q = (d * U(.55, 1.0) + s * sg * U(.5, 1.0)).normalized(); g = U(0, 1); blade(P, F, C, p, q, size * U(.75, 1.1) * (1 - t * .35), .0085, mixc((.045, .13, .045), (.10, .22, .07), g), mixc((.11, .26, .09), (.22, .38, .14), g), U(-.03, .05), U(-.15, .15), 1, 2)
            blade(P, F, C, a, d, L, .014, (.12, .075, .04), (.16, .11, .05), 0, 0, 1)
        needles(V(0, 0, 0), V(0, 1, 0), .93, .085)
        for i in range(11):
            t = .05 + i * .078
            for sg in (-1, 1):
                L = (.47 * (1 - t) ** .75 + .05) * U(.85, 1.05); d = V(sg * U(.75, .9), U(.5, .72), 0).normalized(); a = V(0, t + U(-.02, .02), 0); needles(a, d, L, .075)
                for k in (.35, .62): e = V(sg * .35, 1, 0).normalized() if k < .5 else V(sg, .05, 0).normalized(); needles(a + d * L * k, e, L * .36, .06)
    if kind == 'leaf':
        def sprig(a, d, L, n):
            s = V(-d.y, d.x, 0); blade(P, F, C, a, d, L, .012, (.14, .09, .05), (.2, .14, .07), -.02, 0, 1)
            for i in range(n):
                t = (i + 1) / n; sg = 1 if i % 2 else -1; q = (d * U(.3, 1) + s * sg * U(.4, 1)).normalized(); g = U(0, 1); blade(P, F, C, a + d * L * t * .97, q, U(.060, .092), U(.034, .046), mixc((.10, .22, .05), (.17, .32, .08), g), mixc((.20, .38, .09), (.33, .50, .15), g), U(-.06, .08), U(-.25, .25), 0, 4)
        sprig(V(0, 0, 0), V(0, 1, 0), .90, 34)
        for i in range(10):
            for sg in (-1, 1): t = .05 + i * .085; d = V(sg * U(.7, 1), U(.45, .9), 0).normalized(); L = (.40 * math.sin(math.pi * min(1, t + .22)) + .04) * U(.85, 1.1); sprig(V(0, t, 0), d, max(.08, L), 20)
    if kind == 'palm':
        blade(P, F, C, V(0, 0, 0), V(0, 1, 0), .99, .03, (.28, .30, .10), (.30, .36, .12), .06, 0, 1)
        for i in range(74):
            t = .07 + i / 74 * .90; L = .47 * math.sin(math.pi * (t * .80 + .16)) ** .7
            for sg in (-1, 1): d = V(sg, .35 + t * .75, 0).normalized(); g = U(0, 1); blade(P, F, C, V(0, t, 0), d, L * U(.88, 1.04), .021, mixc((.07, .19, .035), (.12, .26, .05), g), mixc((.20, .38, .09), (.36, .46, .13), g), U(-.03, .03), sg * -.10, 1, 4)
    if kind == 'blade':
        for i in range(15): x = -.42 + i * .06; g = U(0, 1); blade(P, F, C, V(x * .55, 0, 0), V(x * U(.3, .9), 1, 0).normalized(), U(.62, .97), U(.030, .046), mixc((.09, .17, .035), (.15, .24, .05), g), mixc((.28, .36, .10), (.48, .46, .18), g), i % 5 * .02, x * .25, 1, 7)
    return P, F, C
def clean():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def setup(w, h, samples):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.render.film_transparent = True; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.threads_mode = 'FIXED'; s.render.threads = 3; s.cycles.transparent_max_bounces = 48
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True; b = s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (1, 1, 1, 1); return s, b
def camera(s, at, look, size): c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = size; c.clip_end = 100; o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(look) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; return o
def sunlamp(power, rot): l = bpy.data.lights.new('l', 'SUN'); l.energy = power; l.angle = .2; o = bpy.data.objects.new('l', l); o.rotation_euler = rot; bpy.context.collection.objects.link(o)
def pixels(path): i = bpy.data.images.load(path); w, h = i.size; a = np.array(i.pixels[:], np.float32).reshape(h, w, 4); bpy.data.images.remove(i); return a
def save(a, path): h, w = a.shape[:2]; i = bpy.data.images.new('o', w, h, alpha=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels = np.clip(a, 0, 1).ravel(); i.filepath_raw = path; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
def bleed(a, n=24):   # colour runs out under the see-through part, so far leaves get no dark edge
    c = a[..., :3] * (a[..., 3:] > .5); w = (a[..., 3] > .5).astype(np.float32)
    for _ in range(n):
        C, W = c.copy(), w.copy()
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): C += np.roll(c * w[..., None], d, ax); W += np.roll(w, d, ax)
        new = (w < .5) & (W > .5); c[new] = (C - c)[new] / W[new][:, None]; w[new] = 1
    c[w < .5] = a[a[..., 3] > .5][:, :3].mean(0); a[..., :3] = c; return a
def make_leaves():
    A = np.zeros((1024, 1024, 4), np.float32)
    for kind, (ox, oy) in {'pine': (0, 0), 'leaf': (512, 0), 'palm': (0, 512), 'blade': (512, 512)}.items():
        clean(); s, b = setup(512, 512, 40); b.inputs[1].default_value = .75; flat(kind, *twig(kind), leaf_mat()); camera(s, (0, .5, 5), (0, .5, 0), 1.02); sunlamp(2.2, (-.5, .5, 0)); f = os.path.join(TMP, kind + '.png'); s.render.filepath = f; bpy.ops.render.render(write_still=True); A[oy:oy + 512, ox:ox + 512] = bleed(pixels(f))
    save(A, os.path.join(OUT, 'leaves.png'))

# ---------- the models ----------
def bark(c, v=.1): q = R.uniform(1 - v, 1 + v); return tuple(x * q for x in c)
def pine(seed, levels, wide, bare):   # height 1
    R.seed(seed); k = Kit(); lean = [V(R.uniform(-.008, .008), 0, R.uniform(-.008, .008)) for _ in range(9)]; lean[0] = V(0, 0, 0); k.tube([V(0, i / 8 * .98 - .03, 0) + lean[i] for i in range(9)], [.0165 * (1 - i / 8) ** .8 + .0016 + (.006 if not i else 0) for i in range(9)], WOOD, (.42, .31, .24), 7, False)
    def crown(p): return V(p.x * 2.4, .30 + (p.y - .5) * .25, p.z * 2.4).normalized()
    for i in range(levels):
        t = i / (levels - 1); y = bare + (.965 - bare) * t ** .92; r = wide * (1 - t) ** .70 * R.uniform(.82, 1.12) + .026; n = 6 if t < .35 else 5; a0 = i * 2.4
        for j in range(n):
            a = a0 + (j + R.uniform(-.25, .25)) / n * TAU; q = r * R.uniform(.8, 1.15); out = V(math.cos(a), .30 - .42 * (1 - t) + .5 * t * t, math.sin(a)).normalized(); k.card(V(0, y + R.uniform(-.012, .012), 0), out, V(0, 1, 0), q, q * (.80 + .35 * t), CELL['pine'], crown, .20, .42, 2)
    for a in (0, 1.05, 2.1): k.card(V(0, .90, 0), V(math.cos(a) * .02, 1, math.sin(a) * .02).normalized(), V(math.cos(a), 0, math.sin(a)), .10, .055, CELL['pine'], crown, 0, 0, 1, False)
    return k.shade(.12, 36, .34)
def leafy(seed):   # a round tree, height 1
    R.seed(seed); k = Kit(); top = V(R.uniform(-.03, .03), .50, R.uniform(-.03, .03)); k.tube([V(0, -.03, 0), V(.004, .05, 0), V(-.006, .2, .006), V(.006, .34, 0), top], [.040, .027, .022, .019, .013], WOOD, (.40, .33, .27), 8, False); blobs = [(V(0, .76, 0), .21)]
    for i in range(8): a = i * TAU / 8 * 1.0 + R.uniform(-.25, .25); d = R.uniform(.17, .25); y = .50 + .20 * (i % 2) + R.uniform(-.03, .05); blobs.append((V(math.cos(a) * d, y, math.sin(a) * d), R.uniform(.125, .165)))
    for c, r in blobs[1:]: m = top.lerp(c, .5) + V(0, -.03, 0); k.tube([V(0, .36 + R.uniform(-.06, .08), 0), m, c], [.011, .008, .003], WOOD, (.38, .31, .25), 5, False)
    def crown(p): return ((p - V(0, .58, 0)) * 1.0 + V(0, .06, 0)).normalized()
    for c, r in blobs:
        n = int(1500 * r * r) + 6
        for i in range(n): y = 1 - 1.75 * (i + .5) / n; a = i * 2.39996 + R.uniform(-.3, .3); h = math.sqrt(max(0, 1 - y * y)); d = V(h * math.cos(a), y, h * math.sin(a)); p = c + d * r * R.uniform(.35, .6); out = (d + V(R.uniform(-.5, .5), R.uniform(-.1, .5), R.uniform(-.5, .5))).normalized(); k.card(p, out, V(R.uniform(-1, 1), R.uniform(.2, 1), R.uniform(-1, 1)).normalized(), r * .95, r * 1.05, CELL['leaf'], crown, .12, .25, 1)
    return k.shade(.16, 36, .30)
def palm(seed):
    R.seed(seed); k = Kit(); P = [V(.16 * (i / 9) ** 1.8, i / 9 * .80 - .02, .02 * math.sin(i)) for i in range(10)]; k.tube(P, [.030, .021, .018, .0165, .0155, .015, .0145, .014, .0145, .016], WOOD, (.52, .43, .33), 9); top = P[-1]
    def crown(p): d = p - top; return (V(d.x, d.y * .6 + .16, d.z)).normalized()
    for i in range(21): a = i * 2.39996; e = .80 - i * .054; out = V(math.cos(a), e, math.sin(a)).normalized(); k.card(top + V(0, .006, 0), out, V(0, 1, 0), R.uniform(.30, .37), .17, CELL['palm'], crown, .55 + .25 * (i / 21), .55, 5)
    for i in range(5): a = i * 1.256; ball(k, top + V(math.cos(a) * .020, -.016, math.sin(a) * .020), .0135, PLAIN, (.34, .24, .12))
    return k.shade(.16, 36, .34)
def ball(k, c, r, kind, col, n=1, fx=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); bm.normal_update(); P = [V(*c) + (fx(v.co) if fx else v.co * r) for v in bm.verts]; k.add(P, [v.normal.copy() for v in bm.verts], [(*col, 1)] * len(P), kind, [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
def stone(seed, size, cuts, tris, arch=None):   # a ball, cut by flat planes, with cracks; then made light
    R.seed(seed); me = bpy.data.meshes.new('r'); bm = bmesh.new()
    if arch: arch(bm)
    else: bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    pl = [(V(R.gauss(0, 1), R.gauss(.1, .7), R.gauss(0, 1)).normalized(), R.uniform(.62, .90)) for _ in range(cuts)]; off = V(seed * 3.1, seed * 1.7, 0)
    for v in bm.verts:
        p = v.co.copy()
        for n, d in pl:
            e = p.dot(n) - d
            if e > 0 and not arch: p -= n * e * .94
        u = p * 1.6 + off; r1 = 1 - abs(noise.noise(u)) * 2; f = noise.fractal(p * 3.2 + off, .9, 2.1, 5); lay = math.sin((p.y * size[1] + noise.noise(p * 1.2 + off) * .25) * 7.5) * .022; v.co = p + p.normalized() * (.10 * r1 * abs(r1) * .6 + .065 * f + lay)
    for v in bm.verts: v.co = V(v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])
    bm.normal_update(); bm.to_mesh(me); bm.free(); hi = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); HN = [v.normal.copy() for v in me.vertices]; HF = [tuple(p.vertices) for p in me.polygons]
    o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / max(1, sum(len(p.vertices) - 2 for p in me.polygons)); t = o.modifiers.new('t', 'TRIANGULATE'); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); k = Kit(); P = [v.co.copy() for v in e.vertices]; N = [v.normal.copy() for v in e.vertices]
    C = []
    for p, n in zip(P, N): g = .5 + .5 * noise.noise(p * 1.3 + off); C.append((.55 + .25 * g, .55 + .22 * g, .55 + .18 * g, 1))
    k.add(P, N, C, ROCK, [tuple(f.vertices) for f in e.polygons]); bpy.data.objects.remove(o); return k.shade(.9, 48, .22, False)
def arch_form(bm):   # a stone gate in the water
    bmesh.ops.create_grid(bm, x_segments=150, y_segments=56, size=1)
    for v in bm.verts: u, w = (v.co.x + 1) / 2, v.co.y * math.pi; a = math.pi * u; th = .30 + .16 * abs(math.cos(a)) ** 2; c = V(-math.cos(a) * .80, math.sin(a) * .95 - .25 - 7 * max(0, abs(math.cos(a)) - .90), 0); d = V(-math.cos(a), math.sin(a), 0); v.co = c + d * th * math.cos(w) + V(0, 0, 1) * th * 1.15 * math.sin(w)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
def lilies():
    R.seed(5); k = Kit(); spots = [(0, 0, .40), (.72, .15, .30), (-.55, .50, .34), (.25, -.72, .33), (-.60, -.42, .26), (.42, .78, .24), (1.02, -.48, .22)]
    for x, z, r in spots:
        g = R.uniform(0, 1); col = mixc((.10, .30, .09), (.24, .42, .12), g); a0 = R.uniform(0, TAU); n = 18; P = [V(x, .012, z)]; C = [(*mixc(col, (.6, .7, .3), .35), 1)]; N = [V(0, 1, 0)]
        for q, h in ((.55, .010), (1, .030)):
            for i in range(n + 1): a = a0 + .16 + i / n * (TAU - .32); w = 1 + .025 * math.sin(a * 7); P.append(V(x + math.cos(a) * r * q * w, h, z + math.sin(a) * r * q * w)); N.append(V(-math.cos(a) * .25 * q, 1, -math.sin(a) * .25 * q).normalized()); C.append((*(mixc(col, (.45, .20, .10), .30) if q == 1 else col), 1))
        m = n + 1; F = [(0, 2 + i, 1 + i) for i in range(n)]
        for i in range(n): a, b = 1 + i, 1 + m + i; F += [(a, a + 1, b), (a + 1, b + 1, b)]
        k.add(P, N, C, PLAIN, F)
    for (x, z, s), col in (((.36, .10, .17), (.98, .52, .68)), ((-.22, -.26, .14), (1, .93, .92)), ((-.12, .62, .12), (.98, .60, .74))):
        for ring, (n, el, L) in enumerate(((9, .28, 1), (8, .75, .88), (6, 1.15, .68))):
            for i in range(n):
                a = (i + ring * .5) / n * TAU; d = V(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)); t = V(-math.sin(a), 0, math.cos(a)); c = V(x, .04, z); up = t.cross(d); up = up if up.y > 0 else -up; pale = mixc(col, (1, .97, .9), .55)
                P = [c, c + d * s * L * .5 + t * s * .19 - up * .0, c + d * s * L + up * s * .10, c + d * s * L * .5 - t * s * .19, c + d * s * L * .5 - up * s * .06]; k.add(P, [(up * .6 + V(0, .6, 0)).normalized()] * 5, [(*pale, 1), (*col, 1), (*mixc(col, (.95, .3, .5), .35), 1), (*col, 1), (*pale, 1)], PLAIN, [(0, 1, 4), (1, 2, 4), (4, 2, 3), (0, 4, 3)])
        ball(k, (x, .07, z), s * .16, PLAIN, (1, .74, .14))
    return k.shade(.25, 32, .45, False)
def reeds():
    R.seed(9); k = Kit(); up = lambda p: V(p.x * .5, .8, p.z * .5).normalized()
    for i in range(7): a = i * 2.4; r = .05 + .05 * i ** .7; k.card(V(math.cos(a) * r, -.05, math.sin(a) * r), V(math.cos(a) * .12, 1, math.sin(a) * .12).normalized(), V(math.cos(a), 0, math.sin(a)), R.uniform(.62, .86), .46, CELL['blade'], up, -.02, 0, 2, False)
    for i in range(6): a = i * 1.1; r = .05 + .035 * i; h = R.uniform(.74, 1); t = V(math.cos(a) * (r + .05), h, math.sin(a) * (r + .05)); b = V(math.cos(a) * r, -.05, math.sin(a) * r); d = (t - b).normalized(); k.tube([b, t], [.0055, .004], PLAIN, (.42, .46, .18), 4, False); k.tube([t - d * .17, t - d * .165, t - d * .05, t - d * .045], [.002, .0165, .0155, .002], PLAIN, (.30, .16, .07), 7, False)
    return k.shade(.3, 24, .45)
def log():   # length about 4 m
    R.seed(4); k = Kit(); P = [V(-2 + i * .5, .22 + .05 * math.sin(i * .9), .12 * math.sin(i * .7)) for i in range(9)]; k.tube(P, [.30, .25, .24, .225, .21, .20, .185, .17, .15], WOOD, (.50, .44, .38), 11)
    for x, a, L in ((-.9, .9, .8), (.3, -1.1, .65), (1.1, .5, .9), (1.6, -.6, .5)): b = V(x, .24, 0); d = V(.45, math.cos(a) * .9, math.sin(a)).normalized(); k.tube([b, b + d * L * .5, b + d * L + V(.1, .06, 0)], [.07, .045, .016], WOOD, (.48, .42, .36), 6)
    for i in range(6): a = i * 1.05; k.tube([V(-1.9, .22, 0), V(-2.1, .22 + math.sin(a) * .33, math.cos(a) * .33), V(-2.2, .22 + math.sin(a) * .55, math.cos(a) * .55)], [.10, .06, .015], WOOD, (.44, .36, .29), 5)
    return k.shade(.5, 32, .3)
def cabin():   # 5 by 4 m, door to +z
    R.seed(3); k = Kit(); W, D, H, r = 5., 4., 2.5, .125; n = int(H / (r * 1.86)); lg = lambda: bark((.55, .36, .21), .14); y0 = .42
    for i in range(n):
        y = y0 + r + i * r * 1.86
        for z in (-D / 2, D / 2):
            gaps = [(-.5, .5)] * (z > 0 and y < y0 + 2.05) + [(1.15, 2.05), (-2.05, -1.15)] * (z > 0 and y0 + .9 < y < y0 + 1.9); x = -W / 2 - .28
            for a, b in sorted(gaps) + [(W / 2 + .28, None)]:
                if a - x > .1: k.tube([V(x, y, z), V(a, y, z)], [r, r], WOOD, lg(), 9)
                x = b
        for x in (-W / 2, W / 2):
            z = -D / 2 - .28
            for a, b in ([(-.5, .5)] if y0 + .9 < y < y0 + 1.9 else []) + [(D / 2 + .28, None)]:
                if a - z > .1: k.tube([V(x, y + r * .93, z), V(x, y + r * .93, a)], [r, r], WOOD, lg(), 9)
                z = b
    for s in (-1, 1):   # the gables
        k.add([V(-2.95, y0 + H - .25, s * D / 2), V(2.95, y0 + H - .25, s * D / 2), V(0, y0 + H + 1.9, s * D / 2)], [V(0, 0, s)] * 3, [(.40, .26, .15, 1)] * 3, PLAIN, [(0, 1, 2)])
        for i in range(7):
            y = y0 + H + .1 + i * r * 1.86; w = 3.05 * (1 - (y + r - (y0 + H - .30)) / 2.3); k.tube([V(-w, y, s * D / 2), V(w, y, s * D / 2)], [r, r], WOOD, lg(), 8)
    wood2 = (.36, .23, .13)
    for z, xs in ((D / 2 + .02, (1.6, -1.6)),):
        for x in xs: k.box((x, y0 + 1.4, z - .02), (.94, 1.02, .05), GLOW, (1, .74, .36)); [k.box((x + a, y0 + 1.4, z + .05), (.07, 1.16, .16), PLAIN, wood2) for a in (-.49, 0, .49)]; [k.box((x, y0 + 1.4 + b, z + .05), (1.1, .08, .20), PLAIN, wood2) for b in (-.54, 0, .54)]; k.box((x, y0 + .72, z + .20), (1.1, .20, .26), PLAIN, (.45, .28, .16)); [ball(k, (x - .45 + q * .1, y0 + .88 + R.uniform(-.02, .04), z + .2 + R.uniform(-.06, .06)), .075, PLAIN, R.choice([(.9, .2, .2), (1, .75, .2), (.95, .45, .65), (.25, .45, .15)])) for q in range(10)]
    for x in (-W / 2 - .02, W / 2 + .02): k.box((x, y0 + 1.5, 0), (.05, 1.02, .96), GLOW, (1, .74, .36)); [k.box((x, y0 + 1.5, a), (.20, 1.16, .07), PLAIN, wood2) for a in (-.5, 0, .5)]; [k.box((x, y0 + 1.5 + b, 0), (.22, .08, 1.1), PLAIN, wood2) for b in (-.54, .54)]
    for q in range(5): k.box((-.38 + q * .19, y0 + 1.02, D / 2 - .03), (.182, 2.02, .08), PLAIN, bark((.34, .20, .11), .15))
    for a in (-.52, .52): k.box((a, y0 + 1.03, D / 2 + .05), (.09, 2.1, .24), PLAIN, wood2)
    k.box((0, y0 + 2.10, D / 2 + .05), (1.2, .1, .26), PLAIN, wood2); ball(k, (.3, y0 + 1.0, D / 2 + .05), .04, PLAIN, (.85, .65, .25))
    for q in range(20): k.box((-W / 2 - .2 + (q + .5) * (W + .4) / 20, .36, D / 2 + .88), (.262, .07, 2.0), PLAIN, bark((.56, .42, .28), .12))   # the porch
    k.box((0, -.49, 0), (W + .2, 1.82, D + .2), ROCK, (.6, .6, .6)); [k.box((0, .23 - q * .13, D / 2 + 2.05 + q * .3), (1.5, .07, .34), PLAIN, bark((.56, .42, .28), .1)) for q in range(2)]
    for x in (-2.55, -.85, .85, 2.55): k.tube([V(x, -1.6, D / 2 + 1.75), V(x, 2.62, D / 2 + 1.75)], [.075, .065], WOOD, (.50, .34, .21), 8)
    for a, b in ((-2.55, -.85), (.85, 2.55)): [k.tube([V(a, y, D / 2 + 1.75), V(b, y, D / 2 + 1.75)], [.04, .04], WOOD, (.50, .34, .21), 6) for y in (.62, 1.12)]; [k.tube([V(a + (b - a) * (q + 1) / 7, .62, D / 2 + 1.75), V(a + (b - a) * (q + 1) / 7, 1.12, D / 2 + 1.75)], [.025, .025], WOOD, (.48, .33, .2), 5) for q in range(6)]
    k.tube([V(-2.9, 2.66, D / 2 + 1.75), V(2.9, 2.66, D / 2 + 1.75)], [.08, .08], WOOD, (.48, .33, .2), 8)
    top = y0 + H + .05 + 1.95; rows = 12; zA, zB = -D / 2 - .45, D / 2 + .45
    def roof(a, b, za, zb, rows, flip=0):   # wooden shingles between two edges
        d = b - a; nn = V(-d.y, d.x, 0) if not flip else V(d.y, -d.x, 0); nn = nn.normalized(); nn = nn if nn.y > 0 else -nn; L = d.length; e = d.normalized()
        for i in range(rows):
            z = za; q0, q1 = a + e * (L * i / rows - .05), a + e * L * (i + 1) / rows
            while z < zb - .01:
                w = min(R.uniform(.26, .46), zb - z); u = R.uniform(0, .02); col = bark(mixc((.30, .22, .17), (.38, .30, .24), R.random()), .16); j = R.uniform(-.03, .03); g = .012; P0 = q0 - e * j + nn * (.075 + u); P1 = q1 + nn * .025; pp = [P0 + V(0, 0, z + g), P0 + V(0, 0, z + w - g), P1 + V(0, 0, z + w - g), P1 + V(0, 0, z + g)]; lo = [pp[0] - nn * .05, pp[1] - nn * .05]; f = [(0, 1, 2), (0, 2, 3)]; c = [(*col, 1)] * 4; dark = [(*mixc(col, (0, 0, 0), .4), 1)] * 4
                k.add(pp, [nn] * 4, c, PLAIN, f); k.add([pp[0], pp[1], lo[1], lo[0]], [-e] * 4, dark, PLAIN, f); z += w
    eave = y0 + H - .30
    for s in (-1, 1): roof(V(s * (W / 2 + .55), eave, 0), V(0, top, 0), zA, zB, rows); k.add([V(s * (W / 2 + .55), eave, zA), V(s * (W / 2 + .55), eave, zB), V(0, top - .02, zB), V(0, top - .02, zA)], [V(0, -1, 0)] * 4, [(.3, .2, .13, 1)] * 4, PLAIN, [(0, 1, 2), (0, 2, 3)])
    for z in (zA, zB):
        for s in (-1, 1): a, b = V(s * (W / 2 + .6), eave - .06, z), V(0, top + .02, z); k.tube([a, b], [.07, .07], WOOD, (.42, .28, .17), 6)
    k.tube([V(0, top + .06, zA - .05), V(0, top + .06, zB + .05)], [.09, .09], WOOD, (.36, .25, .17), 7)
    for i in range(7):   # the porch roof: boards
        for q in range(16): z0 = D / 2 + .30 + i * .27; y = 2.95 - i * .065 + .02 * (q % 2); k.box((-3 + (q + .5) * .375, y, z0 + .13), (.36, .035, .33), PLAIN, bark((.36, .28, .22), .15), 0, .22)
    for i in range(15):   # the chimney
        for q in range(4): a = q * TAU / 4 + (i % 2) * .5; ball(k, (1.55 + math.cos(a) * .20, 3.0 + i * .145, -.9 + math.sin(a) * .20), .2, ROCK, bark((.62, .60, .57), .15), 1, lambda c: V(c.x * .23, c.y * .10, c.z * .23))
    k.box((1.55, 5.2, -.9), (.8, .09, .8), ROCK, (.55, .54, .52)); k.box((1.55, 5.26, -.9), (.34, .06, .34), PLAIN, (.05, .04, .04))
    for i in range(3):   # fire wood
        for q in range(7 - i): k.tube([V(-W / 2 - .95, .12 + i * .2, -1.3 + q * .215 + i * .107), V(-W / 2 - .22, .12 + i * .2, -1.3 + q * .215 + i * .107)], [.1, .1], WOOD, bark((.58, .43, .30), .12), 7)
    k.box((-1.6, .62, D / 2 + .75), (1.3, .06, .42), PLAIN, (.50, .33, .2)); [k.box((-1.6 + a, .50, D / 2 + .75), (.07, .24, .36), PLAIN, wood2) for a in (-.5, .5)]
    return k.shade(1.1, 48, .25)
MODELS = dict(pineA=lambda: pine(11, 23, .215, .10), pineB=lambda: pine(23, 26, .165, .05), leafA=lambda: leafy(5), palm=lambda: palm(3), rockA=lambda: stone(2, (1, .72, .86), 15, 620), rockB=lambda: stone(8, (1.05, .46, .8), 13, 460), rockC=lambda: stone(14, (.62, 1.25, .58), 17, 620), arch=lambda: stone(21, (1, 1, 1), 0, 2400, arch_form), lily=lilies, reeds=reeds, log=log, cabin=cabin)

# ---------- pictures of a model ----------
def view_mat(raw):   # raw: only the colour times the shade, without light
    m = bpy.data.materials.new('v'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(OUT, 'leaves.png')); im.extension = 'EXTEND'; uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'u'; vc = n.new('ShaderNodeVertexColor'); vc.layer_name = 'c'; sh = n.new('ShaderNodeVertexColor'); sh.layer_name = 's'; sp = n.new('ShaderNodeSeparateColor')
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; em = n.new('ShaderNodeEmission' if raw else 'ShaderNodeBsdfDiffuse'); tr = n.new('ShaderNodeBsdfTransparent'); ms = n.new('ShaderNodeMixShader'); al = n.new('ShaderNodeMath'); al.operation = 'GREATER_THAN'; al.inputs[1].default_value = .42; a2 = n.new('ShaderNodeMath'); a2.operation = 'MAXIMUM'; o = n.new('ShaderNodeOutputMaterial'); gr = n.new('ShaderNodeCombineColor')
    l.new(uv.outputs[0], im.inputs[0]); l.new(sh.outputs[0], sp.inputs[0]); l.new(sp.outputs[1], mix.inputs[0]); l.new(vc.outputs[0], mix.inputs[6]); l.new(im.outputs[0], mix.inputs[7]); [l.new(sp.outputs[0], gr.inputs[i]) for i in range(3)]; l.new(mix.outputs[2], mul.inputs[6]); l.new(gr.outputs[0], mul.inputs[7]); l.new(mul.outputs[2], em.inputs[0]); l.new(im.outputs[1], al.inputs[0]); inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; l.new(sp.outputs[1], inv.inputs[1]); l.new(al.outputs[0], a2.inputs[0]); l.new(inv.outputs[0], a2.inputs[1]); l.new(a2.outputs[0], ms.inputs[0]); l.new(tr.outputs[0], ms.inputs[1]); l.new(em.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], o.inputs[0]); return m
def show(k, raw, bark_c=(1, 1, 1)):
    me = bpy.data.meshes.new('m'); me.from_pydata([(p.x, -p.z, p.y) for p in k.p], [], k.f); uv = me.uv_layers.new(name='u'); c = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); s = me.color_attributes.new('s', 'FLOAT_COLOR', 'POINT')
    for i, (q, kd) in enumerate(zip(k.c, k.k)): lin = tuple(x * x for x in q[:3]); c.data[i].color = (*lin, 1); s.data[i].color = (q[3], 1. if kd == LEAF else 0., 0, 1)
    for lp in me.loops: uv.data[lp.index].uv = k.c[lp.vertex_index][:2]
    me.materials.append(view_mat(raw)); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o)
def far_pic(name, k):   # the tree from the side, for the far trees. Says how wide it is
    w = max(abs(p.x) for p in k.p) * 1.04; clean(); W, H = 512, 1024; s, b = setup(W, H, 24); show(k, True); camera(s, (0, -5, .5), (0, 0, .5), 1.0); s.render.pixel_aspect_x = 1; s.render.pixel_aspect_y = 1; f = os.path.join(TMP, name + '-far.png')
    half = w; s.render.resolution_x = int(1024 * 2 * half); s.render.filepath = f; bpy.ops.render.render(write_still=True); a = pixels(f); h0, w0 = a.shape[:2]; xs = (np.arange(W) + .5) / W * w0; i = np.clip(xs.astype(int), 0, w0 - 1); save(bleed(a[:, i]), os.path.join(OUT, 'far-' + name + '.png'))
def look(name, k): clean(); s, b = setup(560, 560, 32); s.render.film_transparent = False; b.inputs[0].default_value = (.55, .7, .9, 1); b.inputs[1].default_value = .8; show(k, False); S = max(max(abs(c) for c in p) for p in k.p); ys = [p.y for p in k.p]; m = (min(ys) + max(ys)) / 2; size = max(max(ys) - min(ys), 2 * max(max(abs(p.x), abs(p.z)) for p in k.p)) * 1.12; camera(s, (size * 2, -size * 3, m + size * 1.0), (0, 0, m), size); sunlamp(3.2, (.75, .2, .9)); s.render.filepath = os.path.join(TMP, 'look-' + name + '.png'); bpy.ops.render.render(write_still=True)

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not arg or 'leaves' in arg: make_leaves()
if arg == ['leaves']: sys.exit()
buf = bytearray(); info = {}; only = [a for a in arg if a in MODELS]
for name, f in MODELS.items():
    if only and name not in only: continue
    k = f(); P = np.array([tuple(p) for p in k.p], np.float64); S = float(abs(P).max()); n = len(P); d = np.zeros(n, [('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4)]); d['p'][:, :3] = np.round(P / S * 32767); d['p'][:, 3] = k.k; N = np.array([tuple(v.normalized()) for v in k.n]); d['n'][:, :3] = np.round(N * 127); d['c'] = np.round(np.clip(np.array(k.c), 0, 1) * 255)
    ix = np.array(k.f, '<u2').ravel(); ix = np.append(ix, [0] * (len(ix) % 2)).astype('<u2'); info[name] = dict(s=round(S, 5), at=len(buf), n=n, t=len(k.f) * 3); buf += d.tobytes() + ix.tobytes(); print('MODEL', name, n, 'points', len(k.f), 'triangles', flush=True)
    if name in ('pineA', 'pineB', 'leafA', 'palm'):
        info[name]['w'] = round(max(abs(p.x) for p in k.p) * 2.08, 4)
        if not arg or 'far' in arg: far_pic(name, k)
    if 'look' in arg: look(name, k)
if not arg or 'bin' in arg: open(os.path.join(OUT, 'scenery.bin'), 'wb').write(buf); json.dump(info, open(os.path.join(OUT, 'scenery.json'), 'w'), separators=(',', ':'))
