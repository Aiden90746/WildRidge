# second half of monsters.py: the light mesh, its map, and the pictures
from mathutils.kdtree import KDTree
low = high.copy(); low.data = high.data.copy(); low.name = 'low'; bpy.context.collection.objects.link(low); bpy.context.view_layer.objects.active = low; md = low.modifiers.new('d', 'DECIMATE'); md.ratio = ((10500 if name in FRIEND else 9500) if PEOPLE else 17500) / (len(F) * 2); md.use_symmetry = False
if PEOPLE and name in FRIEND:   # hands and face keep more corners
    vg = low.vertex_groups.new(name='g'); fine = (V[:, 1] < .03) & (V[:, 1] > -.25) & (abs(V[:, 0]) > J['wr'][0] - .03) | (V[:, 1] > .76) & (V[:, 2] > .03)
    for q, v in ((fine, .12), (~fine, 1.)): vg.add(np.nonzero(q)[0].tolist(), v, 'REPLACE')
    md.vertex_group = 'g'; md.vertex_group_factor = 1.
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
md = low.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); lm = low.data; lm.shade_smooth(); hd = np.array(info['head']); cen = np.array([p.center[:] for p in lm.polygons]); face = (cen[:, 1] > .68) & (cen[:, 2] > .02) & (abs(cen[:, 0]) < .16)
# the face gets more room in the picture
lm.uv_layers.new(name='UV'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
for sel in (face, ~face):
    bpy.ops.object.mode_set(mode='OBJECT'); lm.polygons.foreach_set('select', sel); lm.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002)
bpy.ops.object.mode_set(mode='OBJECT'); uv = np.zeros(len(lm.loops) * 2, np.float32); lm.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); P3 = np.array([v.co[:] for v in lm.vertices]); T3 = np.array([p.vertices[:] for p in lm.polygons]); area = np.linalg.norm(np.cross(P3[T3[:, 1]] - P3[T3[:, 0]], P3[T3[:, 2]] - P3[T3[:, 0]]), axis=1); u = uv.reshape(-1, 3, 2); ua = abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1]))
for sel, k in ((face, 2.3), (~face, 1.)): u[sel] *= k * math.sqrt(area[sel].sum() / ua[sel].sum()) * .5
lm.uv_layers[0].data.foreach_set('uv', uv.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
# bake: colour, soft shadow in the folds, and bumps (wrinkles on the skin, strands in the fur)
at = me.attributes.new('Skin', 'FLOAT', 'POINT'); at.data.foreach_set('value', B.astype(np.float32)); m = bpy.data.materials.new('h'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N_ = lambda t, **k: [nt.nodes.new(t), None][0]; out = N_('ShaderNodeOutputMaterial'); em = N_('ShaderNodeEmission'); df = N_('ShaderNodeBsdfDiffuse'); ca = N_('ShaderNodeAttribute'); ca.attribute_name = 'Col'; sk = N_('ShaderNodeAttribute'); sk.attribute_name = 'Skin'; tc = N_('ShaderNodeTexCoord'); ln = nt.links.new
def tex(scale, sc, det=4): mp = N_('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; ln(tc.outputs['Object'], mp.inputs['Vector']); t = N_('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = det; ln(mp.outputs[0], t.inputs['Vector']); return t.outputs['Fac'], mp
fur, _ = tex(70, (1, .13, 1)); wr, mp = tex(46, (.7, 1.7, .9), 6); vo = N_('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 210; vo.feature = 'DISTANCE_TO_EDGE'; ln(tc.outputs['Object'], vo.inputs['Vector']); ad = N_('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ln(vo.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .9; ln(wr, ad.inputs[2])
mx = N_('ShaderNodeMix'); ln(sk.outputs['Fac'], mx.inputs[0]); ln(fur, mx.inputs[2]); ln(ad.outputs[0], mx.inputs[3]); bp = N_('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22 if PEOPLE else .75; bp.inputs['Distance'].default_value = .006; ln(mx.outputs[0], bp.inputs['Height']); ln(bp.outputs[0], df.inputs['Normal']); ln(ca.outputs['Color'], em.inputs['Color']); me.materials.clear(); me.materials.append(m)
lw = bpy.data.materials.new('l'); lw.use_nodes = True; lm.materials.clear(); lm.materials.append(lw); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = .012; bk.max_ray_distance = .03; bk.margin = 6; sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .12; high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
def bake(kind, size, spp, src):
    im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); n = lw.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; lw.node_tree.nodes.active = n; ln(src.outputs[0], out.inputs['Surface']); sc.cycles.samples = spp; bpy.ops.object.bake(type=kind); a = np.zeros(size * size * 4, np.float32); im.pixels.foreach_get(a); print('baked', kind, flush=True); return a.reshape(size, size, 4)
CS = 1024 if PEOPLE else 2048; Cb = bake('EMIT', CS, 4 if PEOPLE else 1, em)[..., :3]; Ab = bake('AO', 1024, 20, df)[..., :1]; Ab = Ab if PEOPLE else np.repeat(np.repeat(Ab, 2, 0), 2, 1); Nb = bake('NORMAL', 1024, 2, df)
def save(a, path, q): n = a.shape[0]; im = bpy.data.images.new('o', n, n); im.pixels.foreach_set(np.concatenate([a, np.ones((n, n, 1))], 2).astype(np.float32).ravel()); im.filepath_raw = path; im.file_format = 'JPEG'; sc.render.image_settings.quality = q; im.save(quality=q)
c = np.clip(Cb * (.32 + .68 * np.clip(Ab, 0, 1)) * 1.1, 0, 1); save(np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055), f'{OUT}/{name}.jpg', 86); save(np.clip(Nb[..., :3], 0, 1), f'{OUT}/{name}-n.jpg', 88)
if PEOPLE: ca.attribute_name = 'Mask'; save(np.clip(bake('EMIT', 512 if name in FRIEND else 1024, 4, em)[..., :3], 0, 1), f'{OUT}/{name}-m.jpg', 84)
# points: one for each corner with its own place in the picture
lm.uv_layers[0].data.foreach_get('uv', uv_ := np.zeros(len(lm.loops) * 2, np.float32)); uv_ = uv_.reshape(-1, 2); uv_[:, 1] = 1 - uv_[:, 1]; vi = T3.ravel(); key = {}; I = []; src = []; UV = []
for c_, v in enumerate(vi): k = (int(v), round(float(uv_[c_, 0]), 5), round(float(uv_[c_, 1]), 5)); I.append(key.setdefault(k, len(key))); (src.append(int(v)), UV.append(uv_[c_])) if len(key) > len(src) else None
UV = np.array(UV); P = P3[src]; NR = np.array([v.normal[:] for v in lm.vertices])[src]; kd = KDTree(len(V)); [kd.insert(v, i) for i, v in enumerate(V)]; kd.balance(); near = [kd.find(p)[1] for p in P]; HL = L[near]; W, jt = skin_to_bones(P, J, info['R']); o = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, o, 1); w4 = w4 / w4.sum(1, keepdims=True); q = np.round(w4 * 255).astype(int); q[:, 0] += 255 - q.sum(1); o[q == 0] = 0
def light(cell):
    rep = {}; f = [rep.setdefault((round(a / cell), round(b / cell), round(c / cell), int(x * 12), int(y * 12)), i) for i, ((a, b, c), (x, y)) in enumerate(zip(P, UV))]; r, seen = [], set()
    for t in range(0, len(I), 3):
        a, b, c = f[I[t]], f[I[t + 1]], f[I[t + 2]]
        if a != b and b != c and a != c and (k := tuple(sorted((a, b, c)))) not in seen: seen.add(k); r += [a, b, c]
    return r
if PEOPLE: person_file(name, P, NR, UV, W, I, J)
else:
    L1, L2 = light(.030), light(.06); nv = len(P); pos = array.array('h', np.clip(np.round(P * 30000), -32767, 32767).astype(int).ravel().tolist()); pos.append(0) if len(pos) % 2 else None
    nor = np.concatenate([np.clip(np.round(NR * 127), -127, 127), np.clip(np.round(HL * 1000), 0, 127)[:, None]], 1).astype(np.int8); ft = [x for lg in ('arm', 'arm', 'leg', 'leg') for x in J[lg][4][1:]]
    head = struct.pack('<6I', nv, len(I), len(L1), len(L2), 23, 0) + array.array('f', [x for a in jt for x in a] + ft + [J['arm'][3][0], J['leg'][3][0], float(P[:, 1].min()), 0]).tobytes()
    open(f'{OUT}/{name}.bin', 'wb').write(head + pos.tobytes() + nor.tobytes() + np.clip(np.round(UV * 65535), 0, 65535).astype(np.uint16).tobytes() + o.astype(np.uint8).tobytes() + q.astype(np.uint8).tobytes() + array.array('H', I + L1 + L2).tobytes()); print(name, 'low', nv, len(I) // 3, len(L1) // 3, len(L2) // 3, 'eye', info['eye'], flush=True)
