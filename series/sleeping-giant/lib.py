# Shared code for The Sleeping Giant: materials, drawn faces, characters, giants, the village on the hill, moods, camera, render loop.
# A part file sets CUTS and END, runs this file with exec(), defines pose(t) and calls run(pose).
import bpy, sys, math, random, os, numpy as np
from mathutils import Vector, Matrix, noise as mnoise
a = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = a[0], int(a[1]), int(a[2])
STEP = int(a[3]) if len(a) > 3 else 1
SAMPLES = int(a[4]) if len(a) > 4 else 16
PCT = int(a[5]) if len(a) > 5 else 75
LIST = [int(x) for x in open(a[6]).read().split()] if len(a) > 6 else None
FPS = 24
D = bpy.data
for o in list(D.objects): D.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.render.motion_blur_position = 'START'   # never reach back across a cut
sc.render.fps = FPS
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        pr.compute_device_type = kind; pr.get_devices()
        gpus = [d for d in pr.devices if d.type == kind]
        if gpus:
            for d in pr.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; sc.cycles.denoiser = 'OPTIX' if kind == 'OPTIX' else 'OPENIMAGEDENOISE'; print('GPU', kind, [d.name for d in gpus]); break
except Exception as e: print('CPU render', e)
rnd = random.Random(7)
pi = math.pi

# ---------- materials ----------
_m = {}
class NT:
    """Small helper to wire shader nodes in one line each."""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.N, s.L = s.t.nodes, s.t.links; s.b = s.N['Principled BSDF']
    def n(s, kind, **kw):
        x = s.N.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(x, k, v)
        return x
    def link(s, o, i): s.L.new(o, i)
    def math(s, op, x, y=None):
        n = s.n('Math', operation=op)
        for i, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: s.link(v, n.inputs[i])
        return n.outputs[0]
    def obj(s): return s.n('TexCoord').outputs['Object']
    def xyz(s, v): x = s.n('SeparateXYZ'); s.link(v, x.inputs[0]); return x.outputs
    def noise(s, v, scale, detail=4, rough=.55):
        t = s.n('TexNoise'); s.link(v, t.inputs['Vector']); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough; return t.outputs[0]
    def ramp(s, f, stops):
        r = s.n('ValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1) if len(c) == 3 else c
        s.link(f, r.inputs[0]); return r.outputs[0]
    def mix(s, f, c1, c2):
        m = s.n('Mix', data_type='RGBA')
        for i, v in ((0, f), (6, c1), (7, c2)):
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            elif isinstance(v, tuple): m.inputs[i].default_value = (*v[:3], 1)
            else: s.link(v, m.inputs[i])
        return m.outputs[2]
    def bump(s, h, k=.3, dist=.03): b = s.n('Bump'); b.inputs['Strength'].default_value = k; b.inputs['Distance'].default_value = dist; s.link(h, b.inputs['Height']); s.link(b.outputs[0], s.b.inputs['Normal'])
    def base(s, c):
        if isinstance(c, tuple): s.b.inputs['Base Color'].default_value = (*c[:3], 1)
        else: s.link(c, s.b.inputs['Base Color'])
    def set(s, **kw):
        for k, v in kw.items(): s.b.inputs[k.replace('_', ' ')].default_value = v
def dk(c, k): return tuple(min(1, x * k) for x in c)
def memo(f):
    def g(*a, **k):
        key = (f.__name__, a, tuple(sorted(k.items())))
        if key not in _m: _m[key] = f(*a, **k)
        return _m[key]
    return g
@memo
def mat(col, rough=.5, glow=0, metal=0):
    m = D.materials.new('m'); s = NT(m); s.base(col); s.set(Roughness=rough, Metallic=metal)
    if glow: s.set(Emission_Color=(*col, 1), Emission_Strength=glow)
    return m
@memo
def cloth(col, scale=1.0):
    """Woven cloth: fine cross threads and soft colour variation."""
    m = D.materials.new('cloth'); s = NT(m); v = s.obj(); x, y, z = s.xyz(v)
    w = s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', s.math('ADD', x, y), 230 * scale)), s.math('SINE', s.math('MULTIPLY', z, 230 * scale)))
    s.base(s.mix(s.noise(v, 5 * scale), dk(col, .74), dk(col, 1.12))); s.set(Roughness=.85, Sheen_Weight=.25); s.bump(s.math('ADD', w, s.math('MULTIPLY', s.noise(v, 9), 2)), .25, .008); return m
@memo
def knit(col, f=9.0):
    """Knitted wool: columns of V stitches."""
    m = D.materials.new('knit'); s = NT(m); v = s.obj(); x, y, z = s.xyz(v)
    u = s.math('MULTIPLY', s.math('ADD', x, y), f); tri = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', u), .5))
    h = s.math('ABSOLUTE', s.math('SINE', s.math('MULTIPLY', s.math('ADD', s.math('MULTIPLY', z, f * 1.6), s.math('MULTIPLY', tri, 1.7)), pi)))
    rib = s.math('MULTIPLY', h, s.math('SMOOTH_MIN', s.math('MULTIPLY', s.math('SUBTRACT', .5, tri), 6), 1))
    s.base(s.mix(rib, dk(col, .45), dk(col, 1.1))); s.set(Roughness=.95, Sheen_Weight=.4); s.bump(rib, .9, .03); return m
@memo
def leather(col):
    m = D.materials.new('leather'); s = NT(m); v = s.obj(); n = s.noise(v, 22, 6)
    s.base(s.mix(n, dk(col, .6), dk(col, 1.2))); s.set(Roughness=.5); s.bump(n, .35, .02); return m
@memo
def wood(col, f=1.0):
    m = D.materials.new('wood'); s = NT(m); v = s.obj(); mp = s.n('Mapping'); s.link(v, mp.inputs[0]); mp.inputs['Scale'].default_value = (9 * f, 9 * f, 1.1 * f)
    n = s.noise(mp.outputs[0], 1.6, 6, .65); s.base(s.ramp(n, [(.3, dk(col, .5)), (.7, dk(col, 1.15))])); s.set(Roughness=.7); s.bump(n, .5, .03); return m
@memo
def metal(col, rough=.32):
    m = D.materials.new('metal'); s = NT(m); v = s.obj(); n = s.noise(v, 6, 5); s.base(s.mix(n, dk(col, .65), dk(col, 1.1))); s.set(Roughness=rough, Metallic=.9); s.bump(n, .12, .02); return m
@memo
def plaster(col):
    m = D.materials.new('plaster'); s = NT(m); v = s.obj(); n = s.noise(v, 2.5, 8, .65); s.base(s.mix(n, dk(col, .72), dk(col, 1.1))); s.set(Roughness=.9); s.bump(n, .4, .05); return m
@memo
def hairmat(col):
    m = D.materials.new('hair'); s = NT(m); v = s.obj(); mp = s.n('Mapping'); s.link(v, mp.inputs[0]); mp.inputs['Scale'].default_value = (30, 30, 5)
    n = s.noise(mp.outputs[0], 1, 3); s.base(s.mix(n, dk(col, .55), dk(col, 1.25))); s.set(Roughness=.38, Coat_Weight=.15); s.bump(n, .35, .012); return m
def rockmat(col, moss=None, scale=1.0, live=None):
    """Rock with cracks, moss on the upward sides. live=glow colour gives a material that can turn to grey stone: returns (material, value node)."""
    m = D.materials.new('rock'); s = NT(m); v = s.obj(); n = s.noise(v, 1.6 * scale, 8, .62); n2 = s.noise(v, .5 * scale, 3)
    vo = s.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); s.link(v, vo.inputs['Vector']); vo.inputs['Scale'].default_value = .9 * scale
    crack = s.math('LESS_THAN', s.math('ADD', vo.outputs[0], s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .12)), .022)
    c = s.mix(s.math('MULTIPLY', n, 1.0), dk(col, .55), dk(col, 1.25)); c = s.mix(crack, c, dk(col, .28)); val = None
    if moss:
        g = s.n('NewGeometry'); nz = s.xyz(g.outputs['Normal'])[2]
        f = s.ramp(s.math('ADD', nz, s.math('MULTIPLY', s.math('SUBTRACT', n2, .5), 1.6)), [(.5, (0, 0, 0)), (.62, (1, 1, 1))])
        c = s.mix(f, c, s.mix(n, dk(moss, .55), dk(moss, 1.25)))
    if live:
        val = s.n('Value'); val.outputs[0].default_value = 0; k = val.outputs[0]
        z = s.xyz(s.n('NewGeometry').outputs['Position'])[2]; hz = s.n('Value'); hz.outputs[0].default_value = 10; val['h'] = hz.name
        # grey climbs from the feet: 0 at the ground to 1 at the top
        climb = s.ramp(s.math('SUBTRACT', s.math('MULTIPLY', k, 1.25), s.math('ADD', s.math('DIVIDE', z, hz.outputs[0]), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .3))), [(0.0, (0, 0, 0)), (.06, (1, 1, 1))])
        edge = s.ramp(s.math('SUBTRACT', s.math('MULTIPLY', k, 1.25), s.math('ADD', s.math('DIVIDE', z, hz.outputs[0]), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .3))), [(-.0, (0, 0, 0)), (.02, (1, 1, 1)), (.09, (0, 0, 0))])
        c = s.mix(climb, c, s.mix(n, (.16, .16, .18), (.42, .42, .45)))
        em = s.math('MULTIPLY', s.math('ADD', s.math('MULTIPLY', s.math('MULTIPLY', crack, s.ramp(n2, [(.42, (.04, .04, .04)), (.56, (1, 1, 1))])), s.math('SUBTRACT', 1, climb)), s.math('MULTIPLY', s.math('MULTIPLY', edge, s.math('GREATER_THAN', k, .02)), 4)), .6); gl = s.n('Value'); gl.outputs[0].default_value = 1; val['e'] = gl.name; em = s.math('MULTIPLY', em, gl.outputs[0])
        s.b.inputs['Emission Color'].default_value = (*live, 1); s.link(em, s.b.inputs['Emission Strength'])
    s.base(c); s.set(Roughness=.88); s.bump(s.math('SUBTRACT', n, s.math('MULTIPLY', crack, .5)), .7, .12 / scale)
    return (m, val) if live else m

# ---------- building blocks ----------
def col(o): sc.collection.objects.link(o); return o
def smooth(o):
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
_cube = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
_cf = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(loc, size, m, r=.12, parent=None, taper=1.0, rot=None, seg=3):
    """Bevelled box with its origin at its centre. taper narrows the top."""
    me = D.meshes.new('b'); me.from_pydata([(x * size[0] * (taper if z > 0 else 1), y * size[1] * (taper if z > 0 else 1), z * size[2]) for x, y, z in _cube], [], _cf)
    o = col(D.objects.new('b', me)); o.location = loc; o.parent = parent
    if rot: o.rotation_euler = rot
    if r: b = o.modifiers.new('b', 'BEVEL'); b.width = r * min(size); b.segments = seg; smooth(o)
    me.materials.append(m); return o
def boxes(items, m, r=0, name='bs'):
    """Many boxes in one mesh. items: (loc, size, euler)."""
    V, F = [], []
    for loc, size, rot in items:
        M = Matrix.Translation(loc) @ (Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') if rot else Matrix()); n = len(V)
        V += [M @ Vector((x * size[0], y * size[1], z * size[2])) for x, y, z in _cube]; F += [tuple(i + n for i in f) for f in _cf]
    me = D.meshes.new(name); me.from_pydata(V, [], F); o = col(D.objects.new(name, me)); me.materials.append(m)
    if r: b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 2; smooth(o)
    return o
def ball(loc, s, m, parent=None, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2); o = bpy.context.object
    for v in o.data.vertices: v.co = (v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])
    o.location = loc; o.data.materials.append(m); o.parent = parent; return smooth(o)
def cyl(loc, r, h, m, parent=None, r2=None, n=24, bev=.0, rot=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=n); o = bpy.context.object
    o.location = loc; o.data.materials.append(m); o.parent = parent
    if rot: o.rotation_euler = rot
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev or min(r, h) * .08; b.segments = 2; b.limit_method = 'ANGLE'; return smooth(o)
def torus(loc, R, r, m, parent=None, rot=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=10); o = bpy.context.object
    o.location = loc; o.data.materials.append(m); o.parent = parent
    if rot: o.rotation_euler = rot
    return smooth(o)
def empty(loc=(0, 0, 0), parent=None): o = col(D.objects.new('e', None)); o.location = loc; o.parent = parent; return o
def light(loc, energy, c, size=4, kind='AREA', target=(0, 0, 1), parent=None):
    l = D.lights.new('l', kind); l.energy = energy; l.color = c
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = col(D.objects.new('l', l)); o.location = loc; o.parent = parent; o.visible_camera = False
    if kind == 'AREA': aim(o, target)
    return o
def aim(o, target): o.rotation_euler = (Vector(target) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
def join(objs, name='j'):
    """Bake modifiers and transforms of objects into one mesh at the world origin."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V, F, MI, mats, n = [], [], [], [], 0
    for o in objs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world
        idx = []
        for mt in o.data.materials:
            if mt not in mats: mats.append(mt)
            idx.append(mats.index(mt))
        V += [M @ v.co for v in me.vertices]
        for p in me.polygons: F.append([i + n for i in p.vertices]); MI.append(idx[p.material_index] if idx else 0)
        n += len(me.vertices); e.to_mesh_clear()
    me = D.meshes.new(name); me.from_pydata(V, [], F)
    for mt in mats: me.materials.append(mt)
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F))
    for o in objs: D.objects.remove(o)
    return me
def prop(build):
    """Run a builder and pack everything it made into one mesh, for instancing."""
    before = set(D.objects); build(); bpy.context.view_layer.update(); new = [o for o in D.objects if o not in before]
    me = join([o for o in new if o.type == 'MESH'])
    for o in new:
        try: D.objects.remove(o)
        except ReferenceError: pass
    return me
def put(me, loc, rot=0, s=1.0, parent=None):
    o = col(D.objects.new('i', me)); o.location = loc; o.rotation_euler = rot if isinstance(rot, tuple) else (0, 0, rot); o.scale = s if isinstance(s, tuple) else (s, s, s); o.parent = parent; return o
def rockmesh(size, seed, box_=.55, amp=.12, freq=1.3, sub=4):
    """Boulder between a ball and a block."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; me = o.data; me = me.copy(); D.objects.remove(o); off = Vector((seed * 7.3, seed * 3.1, seed * 1.7)); p = 2 + box_ * 6
    for v in me.vertices:
        c = v.co; k = (abs(c.x) ** p + abs(c.y) ** p + abs(c.z) ** p) ** (-1 / p); q = c * k
        d = mnoise.fractal(c * freq + off, 1, 2, 4) * amp + (mnoise.cell(c * freq * 1.5 + off) - .5) * amp * .5
        q *= 1 + d; v.co = (q.x * size[0], q.y * size[1], q.z * size[2])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me
def rock(loc, size, m, seed=1, parent=None, **k):
    me = rockmesh(size, seed, **k); me.materials.append(m); return put(me, loc, 0, 1, parent)

# ---------- faces, drawn into small pictures ----------
FN = 384
_yy, _xx = np.mgrid[-1:1:FN * 1j, -1:1:FN * 1j]
def _ell(cx, cy, rx, ry, ang=0):
    X, Y = _xx - cx, _yy - cy; c, s = math.cos(ang), math.sin(ang); X, Y = X * c + Y * s, -X * s + Y * c
    return (np.sqrt((X / rx) ** 2 + (Y / ry) ** 2) - 1) * min(rx, ry)
def _line(pts, w):
    d = np.full(_xx.shape, 9.0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((_xx - x0) * dx + (_yy - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(_xx - x0 - t * dx, _yy - y0 - t * dy))
    return d - w
def _arc(cx, cy, rx, ry, a0, a1, w, n=14): return _line([(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w)
INK = (.035, .02, .03)
FACES = {   # eyes, look (x, y), brow angle, brow height, mouth, extras
    'calm': ('open', (0, 0), 0, 0, 'smile', ''), 'happy': ('open', (0, .1), .1, .06, 'grin', ''), 'joy': ('arc', (0, 0), .12, .08, 'laugh', ''),
    'laugh': ('arc', (0, 0), .1, .08, 'laugh', 't'), 'sad': ('open', (0, -.25), .38, .03, 'frown', ''), 'cry': ('open', (0, .1), .42, .05, 'wobble', 't'),
    'brave': ('open', (0, 0), -.32, -.05, 'flat', ''), 'angry': ('lid', (0, 0), -.5, -.09, 'grit', ''), 'smug': ('half', (.15, 0), -.12, .05, 'smirk', ''),
    'shock': ('wide', (0, 0), .12, .16, 'o', ''), 'awe': ('wide', (0, .25), .1, .12, 'smallo', ''), 'worry': ('open', (.1, 0), .35, .04, 'wobble', ''),
    'guilty': ('open', (.4, .1), .25, .08, 'full', ''), 'blow': ('half', (0, 0), -.2, 0, 'blow', ''), 'shut': ('down', (0, 0), .12, -.02, 'smile', ''), 'fear': ('wide', (0, 0), .42, .14, 'wobble', 's'),
    'meh': ('half', (0, 0), .05, .02, 'flat', ''), 'yell': ('lid', (0, 0), -.45, -.06, 'yell', '')}
_faces = {}
def face(name, iris=(.25, .5, .2), brow=(.2, .1, .05), blink=False, beard=None):
    key = (name, iris, brow, blink, beard)
    if key in _faces: return _faces[key]
    ey, lk, ba, bh, mo, ex = FACES[name]
    if blink: ey = 'down'
    A = np.zeros((FN, FN)); C = np.zeros((FN, FN, 3)); C[:] = INK
    def paint(c, sd, al=1.0, soft=1.0):
        nonlocal A, C
        k = np.clip(.5 - sd * FN / 2 / soft, 0, 1) * al; na = k + A * (1 - k); C = np.where(na[..., None] > 1e-5, (np.array(c) * k[..., None] + C * (A * (1 - k))[..., None]) / np.maximum(na, 1e-5)[..., None], C); A = na
    for s in (-1, 1):
        paint((1, .28, .25), _ell(.63 * s, -.22, .15, .085), .5, 14)
        cx, cy = .37 * s, .12
        if ey in ('open', 'wide', 'lid', 'half'):
            rx, ry = {'open': (.17, .26), 'wide': (.22, .32), 'lid': (.18, .24), 'half': (.18, .23)}[ey]; clip = None
            if ey == 'lid': clip = (_yy - cy - .08) - (_xx - cx) * s * .55
            if ey == 'half': clip = _yy - cy - .06
            cut = (lambda q: np.maximum(q, clip)) if clip is not None else (lambda q: q)
            paint(INK, cut(_ell(cx, cy, rx + .035, ry + .04))); paint((1, 1, .98), cut(_ell(cx, cy - .006, rx, ry)) + (.0 if clip is None else .012))
            ir = .125 if ey != 'wide' else .105; px, py = cx + lk[0] * .12, cy - .02 + lk[1] * .22
            paint(dk(iris, .45), cut(np.maximum(_ell(px, py, ir, ir * 1.35), _ell(cx, cy, rx, ry)))); paint(iris, cut(np.maximum(_ell(px, py - .025, ir * .82, ir * 1.1), _ell(cx, cy, rx, ry))))
            paint(INK, cut(_ell(px, py, ir * .5, ir * .75))); paint((1, 1, 1), cut(_ell(px - .045, py + .075, .038, .048))); paint((1, 1, 1), cut(_ell(px + .05, py - .07, .02, .024)), .8)
            if clip is not None: paint(INK, np.maximum(np.abs(clip) - .028, _ell(cx, cy, rx + .05, ry + .05)))
            else: paint(INK, _arc(cx, cy, rx + .02, ry + .025, 25, 155, .03))
        elif ey == 'arc': paint(INK, _arc(cx, cy - .08, .17, .2, 15, 165, .036))
        else: paint(INK, _arc(cx, cy + .06, .17, .15, 195, 345, .034))
        by = .54 + bh; dx, dy = .16, .16 * ba
        paint(brow, _line([(cx - dx * s, by + dy), (cx, by + .035), (cx + dx * s, by - dy)], .042))
        if 't' in ex: paint((.45, .8, 1), _ell(cx + .16 * s, -.16, .04, .075)); paint((1, 1, 1), _ell(cx + .15 * s, -.13, .012, .02))
    if 's' in ex: paint((.55, .85, 1), _ell(.78, .55, .045, .085))
    my = -.45; RED, TNG, TTH = (.36, .03, .05), (.95, .35, .38), (1, 1, .97)
    if beard: paint(beard, _line([(-.3, my + .17), (-.1, my + .2), (.1, my + .2), (.3, my + .17)], .06))
    if mo == 'smile': paint(INK, _arc(0, my + .14, .2, .17, 205, 335, .026))
    elif mo == 'smirk': paint(INK, _line([(-.12, my + .0), (.02, my - .015), (.14, my + .03), (.22, my + .12)], .027))
    elif mo == 'frown': paint(INK, _arc(0, my - .13, .16, .13, 25, 155, .026))
    elif mo == 'flat': paint(INK, _line([(-.13, my), (.13, my + .012)], .026))
    elif mo == 'wobble': paint(INK, _line([(-.18 + .03 * i, my + .03 * math.sin(i * 1.4)) for i in range(13)], .024))
    elif mo in ('o', 'smallo', 'yell'):
        rx, ry = {'o': (.13, .19), 'smallo': (.075, .095), 'yell': (.22, .2)}[mo]; paint(INK, _ell(0, my, rx + .03, ry + .03)); paint(RED, _ell(0, my, rx, ry)); paint(TNG, np.maximum(_ell(0, my - ry * .75, rx * .8, ry * .55), _ell(0, my, rx, ry)))
        if mo == 'yell': paint(TTH, np.maximum(_ell(0, my, rx, ry), my + ry * .55 - _yy))
    elif mo in ('grin', 'laugh'):
        rx, ry = (.23, .2) if mo == 'grin' else (.29, .3); top = my + .1; sh = np.maximum(_ell(0, top, rx, ry), _yy - top)
        paint(INK, sh - .032); paint(RED, sh); paint(TNG, np.maximum(_ell(0, top - ry * .95, rx * .62, ry * .45), sh)); paint(TTH, np.maximum(sh, top - ry * .28 - _yy))
    elif mo == 'grit':
        sh = np.maximum(np.abs(_xx) - .2, np.abs(_yy - my) - .075); paint(INK, sh - .034); paint(TTH, sh)
        for x in (-.1, 0, .1): paint(INK, np.maximum(np.abs(_xx - x) - .009, sh))
        paint(INK, np.maximum(np.abs(_yy - my) - .009, sh))
    elif mo == 'blow': paint(INK, _ell(.0, my, .075, .085)); paint(RED, _ell(0, my, .04, .05))
    elif mo == 'full': paint(INK, _line([(-.08, my), (.08, my)], .024)); [paint(INK, _arc(.3 * s, my, .09, .14, -70 if s > 0 else 110, 70 if s > 0 else 250, .018)) for s in (-1, 1)]
    im = D.images.new('f_' + name, FN, FN, alpha=True, float_buffer=False); lin = np.where(C <= .0031, C * 12.92, 1.055 * np.maximum(C, 1e-6) ** (1 / 2.4) - .055)
    im.pixels.foreach_set(np.dstack([lin, A]).astype('f4').ravel()); im.alpha_mode = 'CHANNEL_PACKED'; im.update(); im.pack(); _faces[key] = im; return im
def headmat(skin, w, h, z0):
    """Skin with the face picture projected on the front of the head."""
    m = D.materials.new('head'); s = NT(m); v = s.obj(); x, y, z = s.xyz(v)
    cb = s.n('CombineXYZ'); s.link(s.math('ADD', s.math('DIVIDE', x, w), .5), cb.inputs[0]); s.link(s.math('ADD', s.math('DIVIDE', s.math('SUBTRACT', z, z0), h), .5), cb.inputs[1])
    im = s.n('TexImage', extension='CLIP'); s.link(cb.outputs[0], im.inputs[0])
    f = s.math('MULTIPLY', im.outputs['Alpha'], s.math('LESS_THAN', y, -.1)); n = s.noise(v, 3)
    s.base(s.mix(f, s.mix(n, dk(skin, .93), dk(skin, 1.05)), im.outputs['Color'])); s.set(Roughness=.42, Subsurface_Weight=.12, Subsurface_Scale=.05); s.b.inputs['Subsurface Radius'].default_value = (1, .3, .15); return m, im

# ---------- characters ----------
def remesh(objs, m, parent, voxel=.02, sm=4):
    """Blend several shapes into one sculpted form."""
    bpy.context.view_layer.update(); me = join(objs); o = col(D.objects.new('hair', me)); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    q = o.modifiers.new('s', 'SMOOTH'); q.iterations = sm; q.factor = .5; o.data.materials.clear(); o.data.materials.append(m); o.parent = parent; return o
def tuft(p, L, w, rx, ry, rz=0): return box((p[0], p[1], p[2]), (w, w * .8, L), INKM, .3, None, .25, (rx, ry, rz))
INKM = mat(INK, .3); WHITE = mat((.93, .93, .9), .4); GOLD = metal((1, .66, .18)); IRON = metal((.32, .33, .38), .42); BRASS = metal((.95, .6, .2), .25)
class Toon:
    """Blocky figure about 2 units tall with jointed arms and legs and a drawn face."""
    HW, HH = .80, .66
    def __init__(s, skin, iris, brow, top, pants, boots, h=1.0, sleeve=None, beard=None, sleeves=True):
        s.h = h; s.iris, s.brow, s.beard = iris, brow, beard; s.root = empty(); s.body = empty((0, 0, .62), s.root); S = mat(skin, .45)
        s.skin = S; s.torso = box((0, 0, .36), (.74, .44, .74), top, .16, s.body); sl = sleeve or top
        s.legs, s.knees, s.arms, s.elbows = [], [], [], []
        for sx in (-1, 1):
            p = empty((.19 * sx, 0, .02), s.body); box((0, 0, -.14), (.32, .36, .36), pants, .2, p); k = empty((0, 0, -.3), p); box((0, 0, -.1), (.30, .34, .26), pants, .2, k)
            box((0, 0, -.12), (.345, .39, .1), boots, .35, k); box((0, -.05, -.24), (.345, .48, .17), boots, .4, k); s.legs.append(p); s.knees.append(k)
            p = empty((.48 * sx, 0, .60), s.body); box((0, 0, -.14), (.27, .32, .42), sl, .25, p); e = empty((0, 0, -.33), p); box((0, 0, -.1), (.25, .29, .30), sl if sleeves else S, .25, e)
            box((0, 0, -.23), (.285, .325, .09), boots, .35, e); box((0, 0, -.36), (.235, .27, .2), S, .35, e); box((-.12 * sx, -.07, -.33), (.09, .11, .14), S, .4, e); s.arms.append(p); s.elbows.append(e)
        s.aL, s.aR = s.arms; s.eL, s.eR = s.elbows; s.lL, s.lR = s.legs; s.kL, s.kR = s.knees
        s.head = empty((0, 0, .76), s.body); s.hm, s.im = headmat(skin, .70, .64, .33); s.skull = box((0, 0, 0), (s.HW, .70, s.HH), s.hm, .3, s.head, seg=5)
        for v in s.skull.data.vertices: v.co.z += .33
        s.fc = 'calm'; s.seed = rnd.random() * 9; s.root.location = (0, 0, -900)
    def f(s, name, blink=False): s.fc = name; s.im.image = face(name, s.iris, s.brow, blink, s.beard); return s
    def park(s):
        s.root.location = (0, 0, -900); s.root.rotation_euler = (0, 0, 0); s.root.scale = (s.h,) * 3; s.body.rotation_euler = (0, 0, 0); s.body.location = (0, 0, .62); s.body.scale = (1, 1, 1)
        for p in s.legs + s.knees + s.arms + s.elbows + [s.head]: p.rotation_euler = (0, 0, 0)
        s.aL.rotation_euler = (0, .1, 0); s.aR.rotation_euler = (0, -.1, 0); s.eL.rotation_euler[0] = s.eR.rotation_euler[0] = -.15
    def at(s, x, y, rot=0, z=None): s.root.location = (x, y, ground(x, y) if z is None else z); s.root.rotation_euler[2] = rot; return s
    def idle(s, t):
        """Breathing, small head moves and a blink now and then."""
        q = t + s.seed; s.body.scale = (1 - .008 * math.sin(q * 3), 1, 1 + .015 * math.sin(q * 3)); s.head.rotation_euler[2] += .05 * math.sin(q * 1.3); s.head.rotation_euler[1] += .03 * math.sin(q * 1.9)
        if q % 2.7 < .12 and FACES[s.fc][0] in ('open', 'half'): s.f(s.fc, True)
        return s
    def walk(s, ph, amp=.6):
        w = math.sin(ph) * amp; s.lL.rotation_euler[0], s.lR.rotation_euler[0] = w, -w; s.kL.rotation_euler[0] = max(0, math.cos(ph)) * amp * 1.2; s.kR.rotation_euler[0] = max(0, -math.cos(ph)) * amp * 1.2
        s.aL.rotation_euler[0], s.aR.rotation_euler[0] = -w * .9, w * .9; s.eL.rotation_euler[0] = s.eR.rotation_euler[0] = -.5 * amp / .6; s.body.location.z = .62 + abs(math.cos(ph)) * .06 - .02; s.body.rotation_euler[0] = .1 * amp; s.body.rotation_euler[2] = .1 * math.sin(ph) * amp; return s
    def arm(s, side, fwd=0, out=.1, elbow=.15, tw=0):
        """side 'L' or 'R' (screen left or right when facing the camera). fwd: 0 down, 1.57 forward, 3 up."""
        i = 0 if side == 'L' else 1; sg = 1 if i == 0 else -1; s.arms[i].rotation_euler = (-fwd, out * sg, tw * sg); s.elbows[i].rotation_euler = (-elbow, 0, 0); return s
    def crossed(s): return s.hips()
    def hips(s): s.arm('L', -.25, .75, .0); s.arm('R', -.25, .75, .0); s.eL.rotation_euler = (0, -1.35, 0); s.eR.rotation_euler = (0, 1.35, 0); return s
    def nod(s, x=0, z=0, tilt=0): s.head.rotation_euler = (x, tilt, z); return s
    def lean(s, x=0, y=0, z=0): s.body.rotation_euler = (x, y, z); return s
    def kneel(s): s.body.location.z = .36; s.lL.rotation_euler[0] = -1.35; s.kL.rotation_euler[0] = 1.45; s.lR.rotation_euler[0] = .35; s.kR.rotation_euler[0] = 1.2; return s
    def sit(s, z=.42): s.body.location.z = z; s.lL.rotation_euler[0] = s.lR.rotation_euler[0] = -1.45; s.kL.rotation_euler[0] = s.kR.rotation_euler[0] = 1.3; return s
def hair_spiky(c, h, seed=1, n=26, up=1.0):
    r = random.Random(seed); o = [box((0, .05, .60), (.84, .74, .2), INKM, .3), box((0, .30, .38), (.84, .2, .56), INKM, .3), box((-.40, .1, .48), (.09, .5, .34), INKM, .3), box((.40, .1, .48), (.09, .5, .34), INKM, .3)]
    for i in range(n):
        x, y = r.uniform(-.36, .36), r.uniform(-.3, .32); o.append(tuft((x * 1.05, y, .74 + r.uniform(0, .06)), .34 * up, .2, -.5 + y * -1.2 + r.uniform(-.2, .2), x * 1.5 + r.uniform(-.25, .25)))
    for i in range(6): o.append(tuft((-.33 + i * .13, -.36, .60 + .02 * (i % 2)), .26, .17, pi + .15, r.uniform(-.35, .35)))
    return remesh(o, hairmat(c), h)
def hair_flat(c, h, bun=False, long=False, part=0.0):
    o = [box((0, .05, .62), (.86, .76, .22), INKM, .35), box((0, .32, .34), (.86, .2, .62 + .5 * long), INKM, .35)]
    for sx in (-1, 1): o.append(box((.41 * sx, .06, .38 - .1 * long), (.1, .56, .44 + .4 * long), INKM, .35))
    for i in range(5): o.append(tuft((-.32 + i * .16, -.35, .62), .24, .2, pi + .1, (i * .16 - .32 - part) * .9))
    if bun: o.append(ball((0, .12, .84), (.22, .22, .2), INKM))
    return remesh(o, hairmat(c), h)
def beard_(c, h, L=.3):
    o = [tuft((-.3 + i * .12, -.32, .06 - .06 * (1 - abs(i - 2.5) / 2.5)), L * (1.3 - abs(i - 2.5) * .15), .2, pi - .1, 0) for i in range(6)] + [box((.39 * sx, -.12, .16), (.1, .34, .34), INKM, .3) for sx in (-1, 1)]
    return remesh(o, hairmat(c), h)
def scarf(c, body, tail=True):
    M = knit(c); o = torus((0, 0, .75), .33, .115, M, body); o.scale = (1.12, .84, 1); q = torus((0, -.02, .66), .35, .1, M, body); q.scale = (1.1, .84, 1); q.rotation_euler = (.12, .05, 0); tl = None
    if tail: tl = empty((.2, -.26, .66), body); box((0, -.02, -.22), (.2, .07, .46), M, .3, tl); [box((-.07 + i * .045, -.02, -.48), (.03, .04, .1), M, .3, tl) for i in range(4)]
    return tl
def belt(body, c=(.25, .12, .05), pouch=True):
    L = leather(c); box((0, 0, .06), (.79, .49, .12), L, .25, body); box((0, -.25, .06), (.17, .04, .15), BRASS, .3, body); box((0, -.272, .06), (.09, .02, .07), L, .2, body)
    if pouch: box((.3, -.25, -.03), (.2, .14, .22), L, .3, body); box((.3, -.325, .03), (.21, .02, .1), leather(dk(c, 1.5)), .3, body)
def stitches(body, pts, c=(.95, .85, .6)):
    boxes([((x, y, z), (.05, .012, .016) if not v else (.016, .012, .05), None) for x, y, z, v in pts], mat(c, .8)).parent = body

oren = Toon((1, .74, .55), (.22, .55, .25), (.3, .1, .04), cloth((.10, .30, .34)), cloth((.30, .20, .13)), leather((.22, .11, .05)))
hair_spiky((.62, .20, .05), oren.head, 3); oTAIL = scarf((1, .36, .04), oren.body); belt(oren.body)
box((0, -.01, -.02), (.80, .50, .16), cloth((.10, .30, .34)), .2, oren.body); stitches(oren.body, [(-.33 + i * .083, -.262, -.06, 0) for i in range(9)] + [(-.12, -.224, .2 + i * .08, 1) for i in range(5)] + [(.12, -.224, .2 + i * .08, 1) for i in range(5)])
box((-.2, -.226, .40), (.2, .02, .18), leather((.45, .25, .1)), .3, oren.body, rot=(0, .1, 0))
little = Toon((1, .74, .55), (.22, .55, .25), (.3, .1, .04), cloth((.16, .40, .42)), cloth((.34, .23, .15)), leather((.22, .11, .05)), .68)
hair_spiky((.66, .22, .06), little.head, 5, 20, .8); scarf((1, .36, .04), little.body); belt(little.body, pouch=False)
pim = Toon((.62, .38, .24), (.45, .25, .08), (.08, .04, .03), cloth((1, .70, .06), 1.4), cloth((.25, .32, .55)), mat((.95, .25, .12), .25), .88)
_y = cloth((1, .70, .06), 1.4)
remesh([box((0, .04, .68), (.90, .82, .30), INKM, .4), ball((0, .04, .80), (.36, .34, .22), INKM), box((0, -.02, .56), (1.12, 1.06, .09), INKM, .45), box((0, .5, .47), (.8, .24, .09), INKM, .4, rot=(-.5, 0, 0))], _y, pim.head, .022, 5)
for sx in (-1, 1):
    for k in range(4): ball((.43 * sx, -.02 + .02 * k, .38 - k * .13), (.095 - k * .008, .1, .085), hairmat((.10, .05, .035)), pim.head, 16)
    ball((.43 * sx, .06, -.14), (.05, .05, .05), mat((1, .3, .2), .4), pim.head, 12)
box((0, 0, .02), (.90, .60, .30), _y, .2, pim.body, .88); [ball((0, -.235, .18 + k * .19), (.045, .025, .045), mat((.35, .16, .08), .3), pim.body, 14) for k in range(3)]; box((0, -.05, .72), (.62, .5, .12), _y, .4, pim.body)
dorn = Toon((.96, .72, .58), (.75, .35, .08), (.06, .03, .04), cloth((.55, .04, .05)), cloth((.13, .12, .16)), IRON, 1.12)
hair_spiky((.07, .06, .10), dorn.head, 9, 30, 1.25); belt(dorn.body, (.1, .07, .06), False)
box((0, -.02, .42), (.80, .50, .46), IRON, .18, dorn.body); box((0, -.29, .45), (.24, .03, .28), GOLD, .3, dorn.body); box((0, -.31, .45), (.09, .03, .2), mat((.6, .04, .05), .3), .2, dorn.body)
for p in dorn.arms: ball((0, 0, .03), (.24, .25, .2), IRON, p); torus((0, 0, -.05), .21, .03, GOLD, p)
CAPE = box((0, .30, .05), (.78, .07, 1.35), cloth((.62, .03, .05)), .4, dorn.body)
dad = Toon((.96, .68, .5), (.22, .5, .25), (.3, .1, .04), cloth((.22, .20, .16)), cloth((.24, .17, .12)), leather((.2, .1, .05)), 1.22, beard=(.45, .15, .05))
hair_flat((.45, .14, .04), dad.head); beard_((.45, .14, .04), dad.head, .22); belt(dad.body); COAT = leather((.42, .24, .10))
box((0, .02, .10), (.84, .54, 1.0), COAT, .12, dad.body, .92); box((0, -.27, .3), (.2, .02, .7), knit((.75, .65, .45)), .1, dad.body); box((-.24, -.262, .22), (.17, .02, .17), knit((.15, .50, .16)), .1, dad.body, rot=(0, .12, 0)); box((0, .06, .74), (.82, .56, .2), knit((.85, .78, .62), 7), .4, dad.body); PACK = box((0, .45, .4), (.7, .36, .8), leather((.3, .2, .1)), .25, dad.body); cyl((0, .45, .9), .16, .85, knit((.2, .35, .3)), dad.body, rot=(0, pi / 2, 0))
baker = Toon((.98, .72, .58), (.3, .45, .7), (.75, .73, .7), cloth((.92, .9, .84)), cloth((.3, .35, .45)), leather((.25, .13, .06)), 1.02)
beard_((.85, .83, .8), baker.head, .24); box((0, -.235, .2), (.6, .03, .8), cloth((.95, .55, .45)), .3, baker.body); hair_flat((.85, .83, .8), baker.head)
remesh([cyl((0, .02, .8), .36, .24, INKM), ball((0, .02, 1.05), (.5, .46, .24), INKM), ball((.22, -.1, 1.1), (.28, .26, .2), INKM), ball((-.24, .1, 1.1), (.28, .26, .2), INKM)], cloth((.96, .95, .9)), baker.head, .025, 4)
SK = [(1, .76, .58), (.6, .38, .25), (.9, .64, .46), (.42, .26, .17), (1, .82, .68), (.75, .5, .34)]; TP = [(.2, .45, .75), (.75, .25, .35), (.35, .55, .22), (.85, .55, .15), (.5, .3, .6), (.2, .55, .5), (.8, .4, .2), (.5, .5, .56)]; HR = [(.12, .07, .05), (.55, .32, .12), (.8, .6, .25), (.05, .04, .05), (.6, .58, .58), (.4, .1, .05)]
crowd = []
for i in range(8):
    c = Toon(SK[i % 6], [(.3, .45, .7), (.4, .25, .1), (.25, .5, .3)][i % 3], dk(HR[i % 6], .8), (knit if i % 3 == 0 else cloth)(TP[i]), cloth([(.25, .2, .18), (.2, .25, .35), (.35, .27, .18)][i % 3]), leather((.2, .11, .06)), [1.0, 1.04, .94, 1.1, .97, 1.06, .72, 1.0][i])
    [lambda: hair_flat(HR[i % 6], c.head, bun=True), lambda: hair_spiky(HR[i % 6], c.head, 20 + i, 14, .7), lambda: hair_flat(HR[i % 6], c.head, long=True), lambda: hair_flat(HR[i % 6], c.head)][i % 4]()
    if i % 4 == 3: beard_(HR[i % 6], c.head)
    if i in (1, 5): cyl((0, .02, .72), .62, .05, mat((.85, .65, .3), .9), c.head); cyl((0, .02, .83), .34, .24, mat((.85, .65, .3), .9), c.head, .28); torus((0, .02, .77), .34, .03, mat((.7, .15, .1), .7), c.head)
    if i in (2, 4): box((0, -.235, .1), (.56, .03, .6), cloth((.93, .9, .82)), .3, c.body)
    if i % 2: belt(c.body, pouch=False)
    if i == 0: scarf((.85, .8, .7), c.body, False)
    crowd.append(c)
FIGS = [oren, little, pim, dorn, dad, baker] + crowd

# ---------- giants ----------
@memo
def eyemat(c, k): return mat(c, .3, k)
class Giant:
    """Boulder giant. h is its height; petrify(k) turns it to grey stone from the feet up."""
    def __init__(s, h, c, moss, glow=(1, .62, .12), seed=1, wide=1.0, top=None):
        s.h = h; s.root = empty(); s.M, s.V = rockmat(c, moss, 1.1, glow); s.S = empty(parent=s.root); s.S.scale = (h / 4,) * 3; R = lambda p, sz, m=None, sd=0, par=None, **k: rock(p, sz, m or s.M, seed + sd, par or s.S, **k)
        s.legs = []
        for sx in (-1, 1): p = empty((.52 * sx * wide, 0, 1.15), s.S); R((0, 0, -.35), (.36, .36, .42), None, 1 + sx, p, sub=3); R((0, -.1, -.92), (.42, .52, .24), None, 3 + sx, p, sub=3); s.legs.append(p)
        s.body = empty((0, 0, 1.2), s.S); R((0, 0, .12), (.82 * wide, .58, .45), None, 5, s.body); R((0, .04, .95), (1.08 * wide, .72, .68), None, 6, s.body)
        s.arms, s.elb = [], []
        for sx in (-1, 1):
            p = empty((1.15 * sx * wide, 0, 1.32), s.body); R((.06 * sx, 0, 0), (.44, .44, .40), None, 8 + sx, p, sub=3); R((.10 * sx, 0, -.55), (.28, .30, .40), None, 10 + sx, p, sub=3); e = empty((.12 * sx, 0, -.92), p)
            R((0, 0, -.30), (.36, .38, .42), None, 12 + sx, e, sub=3); R((0, -.05, -.80), (.40, .42, .30), None, 14 + sx, e, sub=3); s.arms.append(p); s.elb.append(e)
        s.head = empty((0, -.22, 1.68), s.body); R((0, 0, .42), (.60, .52, .50), None, 16, s.head); s.brow = R((0, -.42, .62), (.52, .18, .13), None, 17, s.head, sub=3); R((0, -.5, .34), (.13, .15, .19), None, 18, s.head, sub=3); R((0, -.36, .06), (.46, .22, .16), None, 19, s.head, sub=3)
        s.eyeM = D.materials.new('ge'); q = NT(s.eyeM); q.base(dk(glow, .8)); q.set(Emission_Color=(*glow, 1), Emission_Strength=6, Roughness=.3); s.eyeN = q.b; s.eyes = [ball((.25 * sx, -.49, .44), (.13, .07, .12), s.eyeM, s.head) for sx in (-1, 1)]
        [ball((.25 * sx, -.56, .44), (.045, .02, .065), INKM, s.head, 14) for sx in (-1, 1)]
        if top: top(s)
        s.V.id_data.nodes[s.V['h']].outputs[0].default_value = h * 1.0; s.seed = seed; s.root.location = (0, 0, -900)
    def petrify(s, k): s.V.outputs[0].default_value = k; s.eyeN.inputs['Emission Strength'].default_value = 6 * max(0, 1 - max(0, k - .6) * 4); s.eyeN.inputs['Base Color'].default_value = (.12, .12, .13, 1) if k > .85 else (1, .5, .1, 1)
    def park(s):
        s.root.location = (0, 0, -900); s.root.rotation_euler = (0, 0, 0); s.root.scale = (1, 1, 1)
        for p in s.legs + s.arms + s.elb + [s.body, s.head]: p.rotation_euler = (0, 0, 0)
        s.body.location = (0, 0, 1.2); s.petrify(0); s.brow.location.z = .62
    def at(s, x, y, rot=0, z=None): s.root.location = (x, y, ground(x, y) - .02 * s.h if z is None else z); s.root.rotation_euler[2] = rot; return s
    def idle(s, t):
        q = t * .9 + s.seed; s.body.rotation_euler[1] += .03 * math.sin(q); s.head.rotation_euler[2] += .08 * math.sin(q * .7); s.body.location.z = 1.2 + .02 * math.sin(q * 1.6)
        for e in s.eyes: e.scale.z = .1 if q % 3.4 < .13 else 1
        return s
    def arm(s, side, fwd=0, out=.12, elbow=.2): i = 0 if side == 'L' else 1; g = 1 if i == 0 else -1; s.arms[i].rotation_euler = (-fwd, out * g, 0); s.elb[i].rotation_euler = (-elbow, 0, 0); return s
    def wave(s, t, side='R'): s.arm(side, .3, 2.5 + .25 * math.sin(t * 7), .1); return s
    def walk(s, ph, amp=.4): w = math.sin(ph) * amp; s.legs[0].rotation_euler[0], s.legs[1].rotation_euler[0] = w, -w; s.arms[0].rotation_euler[0], s.arms[1].rotation_euler[0] = -w, w; s.body.rotation_euler[1] = .06 * math.sin(ph); s.body.location.z = 1.2 - .06 * abs(math.sin(ph)); return s
def leafball(loc, r, c, seed, parent, m=None):
    M = m or leafmat(c); return rock(loc, (r, r, r * .85), M, seed, parent, box_=.05, amp=.35, freq=2.4, sub=4)
@memo
def leafmat(c):
    m = D.materials.new('leaf'); s = NT(m); v = s.obj(); vo = s.n('TexVoronoi'); s.link(v, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 9
    s.base(s.mix(vo.outputs[0], dk(c, 1.35), dk(c, .4))); s.set(Roughness=.75); s.bump(vo.outputs[0], 1.0, .12); return m
WOOD = wood((.38, .22, .11)); DARKW = wood((.20, .11, .06)); GREEN_ = (.13, .36, .07)
def top_tree(g): cyl((0, .1, 1.15), .1, .7, WOOD, g.head); leafball((0, .1, 1.7), .55, (.16, .42, .08), 3, g.head); leafball((.35, 0, 1.45), .32, (.2, .46, .1), 4, g.head); leafball((-.36, .15, 1.5), .34, (.14, .38, .08), 5, g.head)
def top_castle(g):
    BM = metal((.30, .30, .34), .5); torus((0, 0, .93), .5, .09, BM, g.head)
    for i in range(8): box((.5 * math.cos(i * pi / 4), .5 * math.sin(i * pi / 4), 1.08), (.2, .2, .26), BM, .15, g.head, rot=(0, 0, i * pi / 4))
    for i in range(4): box((-.33 + i * .22, -.76, .95), (.07, .07, .9), BM, .3, g.body)
    for i in range(3): box((0, -.78, .62 + i * .32), (.95, .06, .07), BM, .3, g.body)
    for p in g.arms: torus((0, 0, -.5), .36, .08, BM, p)
def top_flowers(g):
    for i in range(16): t = i * 2.4; r = .12 + .4 * (i / 16) ** .5; ball((r * math.cos(t), r * math.sin(t), .92 - r * .15), (.1, .1, .08), mat([(1, .35, .5), (1, .8, .15), (.95, .95, .95), (.7, .4, 1)][i % 4], .6), g.head, 12)
def top_pot(g): cyl((0, 0, 1.05), .52, .5, metal((.75, .32, .16), .3), g.head, .44); torus((0, 0, 1.3), .45, .05, metal((.75, .32, .16), .3), g.head); [torus((.55 * sx, 0, 1.1), .12, .035, IRON, g.head, (pi / 2, 0, 0)) for sx in (-1, 1)]
bastion = Giant(13.5, (.36, .33, .36), None, (1, .25, .08), 31, 1.18, top_castle)
moss_ = Giant(11, (.34, .36, .30), (.16, .40, .08), (1, .7, .15), 11, 1.05, top_tree)
hay = Giant(8, (.52, .40, .22), (.70, .52, .14), (.4, .9, 1), 21, 1.0, top_flowers)
pot = Giant(9.5, (.44, .26, .18), None, (1, .8, .3), 41, 1.1, top_pot)
small = [Giant(3.6, (.38, .40, .46), (.2, .45, .12), (.5, 1, .5), 51, .9), Giant(4.6, (.5, .34, .26), (.45, .5, .1), (1, .6, .2), 61, 1.0, top_flowers), Giant(2.9, (.30, .36, .44), None, (.4, .8, 1), 71, .95)]
crumb = Giant(.30, (.80, .58, .40), None, (.2, .12, .05), 81, 1.0)      # Pim's teacup giant: pale clay, a leaf on its head
crumb.eyeN.inputs['Emission Strength'].default_value = 0
_stem = cyl((0, 0, 1.0), .03, .3, mat((.25, .5, .1), .5), crumb.head); [ball((.14 * sx, 0, 1.2), (.17, .07, .07), mat((.3, .7, .12), .4), crumb.head, 16) for sx in (-1, 1)]
[ball((.42 * sx, -.42, .3), (.1, .05, .06), mat((1, .45, .38), .6), crumb.head, 14) for sx in (-1, 1)]
def _crumbeyes(k): crumb.V.outputs[0].default_value = k; crumb.eyeN.inputs['Emission Strength'].default_value = 0; crumb.eyeN.inputs['Base Color'].default_value = (.03, .02, .02, 1)
crumb.petrify = _crumbeyes
CGL = [ball((.21 * sx, -.57, .50), (.03, .015, .035), mat((1, 1, 1), .2, 1), crumb.head, 10) for sx in (-1, 1)]
GIANTS = [bastion, moss_, hay, pot, crumb] + small

# ---------- the hill, the face in its cliff, the valley ----------
def ss(a_, b_, x): x = min(1, max(0, (x - a_) / (b_ - a_))); return x * x * (3 - 2 * x)
def ground(x, y):
    d = math.hypot(x / 27, (y - 2) / (22 if y < 2 else 30)); s = max(0, d - 1)
    west = ss(.55, .9, -x / (math.hypot(x, y - 2) + .01)) if x < -20 else 0; s *= 1 - .62 * west
    z = -48 * (1 - math.exp(-(s * 1.9) ** 1.5)) - 60 * ss(-20.5, -26, y) * ss(27, 20, abs(x)); z = max(-48, z)
    return z + (.8 * mnoise.noise(Vector((x * .06, y * .06, 0))) * min(1, .15 + s * 5) + 3 * mnoise.noise(Vector((x * .02, y * .02, 4))) * min(1, s * 1.5))
def grid(nx, ny, f, m):
    V = [f(i / (nx - 1), j / (ny - 1)) for j in range(ny) for i in range(nx)]; F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = D.meshes.new('g'); me.from_pydata(V, [], F); me.materials.append(m); return smooth(col(D.objects.new('g', me)))
def groundmat():
    m = D.materials.new('ground'); s = NT(m); v = s.obj(); x, y, z = s.xyz(v); n = s.noise(v, 1.2, 8); n2 = s.noise(v, .12, 4)
    gr = s.mix(n, (.05, .17, .02), (.16, .36, .05)); gr = s.mix(s.ramp(n2, [(.4, (0, 0, 0)), (.65, (1, 1, 1))]), gr, s.mix(n, (.12, .24, .03), (.32, .42, .08)))
    nz = s.xyz(s.n('NewGeometry').outputs['Normal'])[2]; rk = s.ramp(s.math('ADD', nz, s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .3)), [(.62, (1, 1, 1)), (.78, (0, 0, 0))])
    c = s.mix(rk, gr, s.mix(n, (.13, .11, .10), (.36, .32, .28)))
    wob = s.math('MULTIPLY', s.math('SUBTRACT', s.noise(v, .35, 3), .5), 3.0)     # a dirt path: along the street and down to the lookout
    p1 = s.math('SUBTRACT', s.math('ABSOLUTE', s.math('ADD', s.math('SUBTRACT', y, 1.5), wob)), 1.5); p2 = s.math('MAXIMUM', s.math('SUBTRACT', s.math('ABSOLUTE', s.math('ADD', x, wob)), 1.1), s.math('SUBTRACT', y, 2)); p2 = s.math('MAXIMUM', p2, s.math('SUBTRACT', -14.5, y))
    far = s.math('SUBTRACT', s.math('ABSOLUTE', x), 60); path = s.ramp(s.math('ADD', s.math('MAXIMUM', s.math('MINIMUM', p1, p2), far), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .9)), [(.0, (1, 1, 1)), (.3, (0, 0, 0))])
    c = s.mix(path, c, s.mix(n, (.22, .13, .07), (.50, .34, .20))); s.base(c); s.set(Roughness=.95); s.bump(n, .6, .08)
    # warm light in the cracks of the ground, for the shots where the hill wakes
    vo = s.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); s.link(v, vo.inputs['Vector']); vo.inputs['Scale'].default_value = .9; k = s.n('Value'); k.outputs[0].default_value = 0
    cr = s.ramp(s.math('ADD', vo.outputs[0], s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .12)), [(.0, (1, 1, 1)), (.05, (.25, .25, .25)), (.14, (0, 0, 0))])
    s.b.inputs['Emission Color'].default_value = (1, .38, .05, 1); s.link(s.math('MULTIPLY', cr, k.outputs[0]), s.b.inputs['Emission Strength']); return m, k
GRM, WARM = groundmat()
def _g(u, v, X=70, Y0=-40, Y1=75): x = -X + 2 * X * u; y = Y0 + (Y1 - Y0) * v; return (x, y, ground(x, y))
HILL = grid(240, 200, _g, GRM)
def cliftop(x): return ground(x, -19.6) + .15
def wall(x, z):
    """The cliff on the front of the hill: a sleeping face. Returns y."""
    B = math.cos(pi / 2 * min(1, abs(x) / 27)) ** .6; g = lambda cx, cz, rx, rz: math.exp(-((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2); ax = abs(x); dt = min(1, max(0, (cliftop(x) - z) / 7)); dome = math.sqrt(1 - (1 - dt) ** 2)
    y = -19.4 - dome * (1.2 + B * (6 + 3.5 * min(1, -z / 30))); y -= 3.0 * g(9.5 if x > 0 else -9.5, -8.8 + .012 * (ax - 9) ** 2 * -1, 7.0, 1.7)
    y += 4.2 * g(9.5 if x > 0 else -9.5, -15.2, 5.8, 4.6); y -= (5.6 * ss(-10, -23, z) * ss(-27.5, -24.5, z) + .8 * ss(-31, -26, z)) * math.exp(-(x / (2.2 + 1.9 * ss(-12, -23, z))) ** 2) * ss(-7, -11, z)
    y -= 2.6 * g(12 if x > 0 else -12, -23.5, 5.5, 4); y += 2.6 * math.exp(-((z + 31 - .022 * x * x) / .7) ** 2) * ss(13, 10, ax); y -= 1.8 * g(0, -28.9, 9, 1.0) + 2.4 * g(0, -33.8, 8, 1.7) + 3.0 * g(0, -40, 9, 4)
    q = Vector((x * .16, z * .16, 3)); y += .9 * mnoise.fractal(q, 1, 2, 5) + .22 * (mnoise.cell(Vector((x * .3, z * .55, 1))) - .5) + .10 * math.sin(z * 2.1 + x * .15 + 2 * mnoise.noise(q)); return y
CLIFFM, CLV = rockmat((.50, .40, .31), (.17, .42, .06), .45, (1, .36, .05)); CLV.outputs[0].default_value = -9; CLG = CLIFFM.node_tree.nodes[CLV['e']]
def _cl(u, v): x = -27 + 54 * u; zt = cliftop(x); z = zt + (-48.6 - zt) * v ** 1.25; return (x, wall(x, z), z)
CLIFF = grid(230, 230, _cl, CLIFFM)
for p in CLIFF.data.polygons: p.flip()
def gianteye():
    m = D.materials.new('hilleye'); s = NT(m); v = s.obj(); x, y, z = s.xyz(v); r = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', x, x), s.math('MULTIPLY', z, z))); n = s.noise(v, 1.5, 4)
    c = s.ramp(s.math('ADD', s.math('DIVIDE', r, 5.4), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .1)), [(.17, (.01, .004, .002)), (.21, (1, .62, .10)), (.40, (1, .40, .03)), (.60, (.55, .10, .01)), (.72, (.9, .55, .25)), (.9, (.5, .25, .10))])
    s.base(c); s.link(c, s.b.inputs['Emission Color']); k = s.n('Value'); k.outputs[0].default_value = 1.5; s.link(k.outputs[0], s.b.inputs['Emission Strength']); s.set(Roughness=.08, Coat_Weight=.5); return m, k
EYEM, EYEK = gianteye(); EYES, LIDS, EYEL = [], [], []
LIDM = rockmat((.36, .31, .28), None, .5)
for sx in (-1, 1):
    c = (9.5 * sx, wall(9.5 * sx, -15.2) + 1.2, -15.2); e = ball(c, (5.2, 5.2, 5.2), EYEM, None, 48); EYES.append(e); pr_ = []
    for up in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=5.65); o = bpy.context.object; me = o.data; import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z * up < -.12], context='VERTS')
        for v in bm.verts: v.co *= 1 + .035 * mnoise.fractal(v.co * .8 + Vector((sx * 3, up, 0)), 1, 2, 4) + (.03 if abs(v.co.z) < .35 else 0)
        bm.to_mesh(me); bm.free(); o.location = c; me.materials.append(LIDM); smooth(o); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .25; pr_.append(o)
    LIDS.append(pr_); EYEL.append(light((c[0], c[1] - 9, c[2] + 1), 0, (1, .5, .12), 3, 'POINT'))
def hill_eyes(k, look=(0, 0)):
    """k: 0 asleep, 1 wide open."""
    for (u, l), e, L in zip(LIDS, EYES, EYEL): u.rotation_euler[0] = -.95 * k; l.rotation_euler[0] = .42 * k; e.rotation_euler = (look[1], 0, look[0]); L.data.energy = 3800 * k
box((0, 0, -48.6), (900, 900, 1), GRM, 0)

# ---------- plants, sky things ----------
def grasspatch(seed, n=800, size=2.2, flowers=0):
    r = random.Random(seed); V, F = [], []
    for i in range(n):
        x, y, h, w, t, b = r.uniform(-size / 2, size / 2), r.uniform(-size / 2, size / 2), r.uniform(.07, .19), r.uniform(.009, .017), r.uniform(0, pi), r.uniform(.03, .14); c, s = math.cos(t), math.sin(t); k = len(V)
        V += [(x - c * w, y - s * w, -.03), (x + c * w, y + s * w, -.03), (x + c * w * .7 - s * b * .4, y + s * w * .7 + c * b * .4, h * .6), (x - c * w * .7 - s * b * .4, y - s * w * .7 + c * b * .4, h * .6), (x - s * b, y + c * b, h)]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    me = D.meshes.new('grass'); me.from_pydata(V, [], F); me.materials.append(GRASSM); me.polygons.foreach_set('use_smooth', [True] * len(F))
    if flowers:
        o = col(D.objects.new('q', me)); L = [o]
        for i in range(flowers):
            x, y, h, c = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.2, .34), [(1, .9, .9), (1, .75, .1), (.95, .3, .35), (.5, .45, 1)][(seed + i % 2) % 4]; L.append(cyl((x, y, h / 2), .008, h, mat((.15, .4, .06), .7), n=5)); L += [ball((x + .04 * math.cos(q * 1.257), y + .04 * math.sin(q * 1.257), h), (.034, .034, .014), mat(c, .6), seg=8) for q in range(5)] + [ball((x, y, h + .012), (.022, .022, .015), mat((1, .6, .05), .6), seg=8)]
        bpy.context.view_layer.update(); me = join(L)
    return me
def _grassm():
    m = D.materials.new('blade'); s = NT(m); z = s.xyz(s.obj())[2]; n = s.noise(s.n('NewGeometry').outputs['Position'], .35, 3); c = s.mix(s.ramp(n, [(.35, (0, 0, 0)), (.65, (1, 1, 1))]), (.10, .34, .03), (.34, .50, .07)); s.base(s.mix(s.ramp(z, [(0, (0, 0, 0)), (.2, (1, 1, 1))]), (.03, .11, .012), c)); s.set(Roughness=.6); return m
GRASSM = _grassm(); GP = [grasspatch(i) for i in range(4)] + [grasspatch(9 + i, 650, 2.2, 7) for i in range(4)]
PONDC, PONDR = (10.5, -9), 3.6
def onpath(x, y): return abs(y - 1.5) < 2.4 or (abs(x) < 1.9 and -14 < y < 2) or math.hypot(x - PONDC[0], y - PONDC[1]) < PONDR + .6
r = random.Random(5)
for i in range(-13, 14):
    for j in range(-12, 7):
        x, y = i * 2.0 + r.uniform(-.2, .2), j * 2.0 + 1.5 + r.uniform(-.2, .2)
        if onpath(x, y) or math.hypot(x / 27, (y - 2) / 22) > 1.02 or y > 12: continue
        dz = (ground(x + .5, y) - ground(x - .5, y), ground(x, y + .5) - ground(x, y - .5)); put(GP[r.randrange(8) if r.random() < .5 else r.randrange(4)], (x, y, ground(x, y)), (math.atan(dz[1]), -math.atan(dz[0]), r.choice((0, pi / 2, pi))))
def _tree(k):
    def b():
        c = [(.12, .34, .06), (.20, .42, .07), (.42, .36, .05), (.10, .30, .10)][k % 4]; cyl((0, 0, 1.1), .24, 2.4, WOOD, None, .13)
        for i in range(6): t = i * 2.4 + k; leafball((.7 * math.cos(t) * (i > 0), .7 * math.sin(t) * (i > 0), 2.6 + .35 * (i % 3) + (.6 if i == 0 else 0)), .95 - .08 * i, c, k * 9 + i, None)
    return b
def _pine():
    cyl((0, 0, .6), .2, 1.4, DARKW)
    for i in range(5): c = cyl((0, 0, 1.3 + i * .72), 1.25 - i * .23, 1.15, leafmat((.05, .20, .08)), None, .05, 16)
TREES = [prop(_tree(k)) for k in range(4)]; PINE = prop(_pine)
for x, y, k, s_ in ((22.5, 0, 1, 1.4), (-9.5, 12, 1, 1.6), (3.5, 13, 0, 1.8), (20, 13, 3, 1.7), (-16, 14, 2, 1.5), (6.4, -6, 1, .9), (-8, -9.5, 0, 1.05), (17.5, -8.5, 2, 1.1)): put(TREES[k], (x, y, ground(x, y) - .1), k, s_)
r = random.Random(8)
for i in range(520):                                                    # woods on the slopes and the valley floor
    t, d = r.uniform(0, 2 * pi), r.uniform(34, 230) if i > 120 else r.uniform(33, 60); x, y = d * math.cos(t), d * math.sin(t) * .95
    if y < -20 and abs(x) < 34 and y > -75: continue
    if -75 < y < -20 and abs(x) < 20: continue
    if x < -20 and abs(y + 6 + (x + 20) * .15) < 7: continue
    put(PINE if r.random() < .6 else TREES[r.randrange(4)], (x, y, (ground(x, y) if abs(x) < 70 and -40 < y < 75 else -48.1) - .2), r.uniform(0, 6), r.uniform(1.3, 2.6))
for i in range(60): x = r.uniform(-26, 26); put(PINE if i % 3 else TREES[i % 4], (x, wall(x, -46) - r.uniform(1.5, 16), -48.2), r.uniform(0, 6), r.uniform(1.0, 2.2))   # the beard
r = random.Random(14)
for sx in (-1, 1):                                                      # eyebrows of bushes, a moustache of ivy
    for i in range(13): x = sx * (4.2 + i * .95); z = -8.0 - .012 * (abs(x) - 9) ** 2 * 1.4 + r.uniform(-.3, .3); leafball((x, wall(x, z) - .1, z + .4), r.uniform(.9, 1.35), (.13, .34, .06), i % 5, None).rotation_euler = (0, 0, i)
def mount(x, y, R, H, seed, m):
    def f(u, v):
        X, Y = (u * 2 - 1), (v * 2 - 1); d = math.hypot(X, Y); k = max(0, 1 - d) ** 1.15; q = Vector((X * 2.6 + seed, Y * 2.6, seed)); return (x + X * R, y + Y * R, -49 + H * k * (1 + .55 * (mnoise.ridged_multi_fractal(q, 1, 2, 5, 1, 2) - 1) * .55) + 2)
    return grid(70, 70, f, m)
def mountmat():
    m = D.materials.new('mount'); s = NT(m); v = s.obj(); z = s.xyz(v)[2]; n = s.noise(v, .08, 7, .65); nz = s.xyz(s.n('NewGeometry').outputs['Normal'])[2]
    c = s.mix(n, (.10, .11, .16), (.34, .33, .38)); sn = s.ramp(s.math('ADD', s.math('ADD', s.math('MULTIPLY', z, .012), s.math('MULTIPLY', nz, .6)), s.math('MULTIPLY', n, .5)), [(.78, (0, 0, 0)), (.86, (1, 1, 1))]); s.base(s.mix(sn, c, (.88, .91, .97))); s.set(Roughness=.9); s.bump(n, .8, 2); return m
MTM = mountmat()
for i, (x, y, R, H) in enumerate(((-250, -230, 150, 210), (-120, -330, 130, 150), (-340, -90, 140, 180), (60, -380, 170, 190), (220, -300, 150, 160), (330, -60, 150, 200), (-300, 150, 160, 170), (-120, 300, 170, 200), (110, 330, 160, 160), (300, 220, 170, 210))): mount(x, y, R, H, i * 3.7, MTM)
CLOUDM = D.materials.new('cloud'); _s = NT(CLOUDM); _s.base((.95, .95, .97)); _s.set(Roughness=1, Emission_Color=(.75, .85, 1, 1), Emission_Strength=.12); CLN = _s.b
def _cloud(seed):
    def b():
        r = random.Random(seed); L = [ball((r.gauss(0, 1.5), r.gauss(0, .6), abs(r.gauss(0, .5))), (q, q * .9, q * .85), INKM, seg=16) for q in [r.uniform(.6, 1.35) for _ in range(15)]]; o = remesh(L, CLOUDM, None, .09, 2)
        tx = D.textures.new('c', 'VORONOI'); tx.noise_scale = .75; dm = o.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = -.42; dm.mid_level = .3; dm.texture_coords = 'GLOBAL'; q = o.modifiers.new('s2', 'SMOOTH'); q.iterations = 2
    return b
CL = [prop(_cloud(i)) for i in range(4)]; CLOUDS = []; r = random.Random(12)
for i in range(46): t, d = i * 2.399, r.uniform(120, 300); CLOUDS.append((put(CL[i % 4], (0, 0, 0), r.uniform(-.4, .4) + t, r.uniform(8, 17)), t, d, r.uniform(38, 130)))

# ---------- village ----------
STONE = rockmat((.42, .40, .38), (.16, .34, .08), 2.2); PLS = [(.92, .82, .62), (.62, .74, .78), (.90, .62, .45), (.80, .84, .66), (.86, .70, .74)]; ROOF = [(.52, .13, .07), (.10, .27, .36), (.55, .28, .07), (.30, .14, .30), (.14, .32, .20)]
WINM = D.materials.new('win'); _w = NT(WINM); _w.base((.9, .6, .3)); _w.set(Emission_Color=(1, .62, .22, 1), Emission_Strength=.4, Roughness=.15); WIN = _w.b
def tiles(w, d, h, over, c, r):
    """Two roof slopes covered in rows of small tiles, ridge along x."""
    L = [[], [], []]; ang = math.atan2(h, d / 2 + .0); ln = math.hypot(h, d / 2) + over; rows = int(ln / .27)
    for sy in (-1, 1):
        for j in range(rows):
            n = int((w + 2 * over) / .32)
            for i in range(n):
                x = -(w / 2 + over) + (i + .5 + .5 * (j % 2)) * (w + 2 * over) / n; s = (j + .5) * .27; y = sy * s * math.cos(ang); z = h - s * math.sin(ang) + .07; L[r.randrange(3)].append(((x, y, z + r.uniform(-.012, .012)), (.29, .36, .055), (-sy * (ang - .12), 0, r.uniform(-.04, .04))))
    for q, k in zip(L, (.8, 1.0, 1.25)): boxes(q, mat(dk(c, k), .7), .015)
def _house(k, w=4.6, d=4.0, h=2.9, floors=1):
    def b():
        r = random.Random(k); P = plaster(PLS[k % 5]); H = h * floors; RH = 2.3; box((0, 0, .25), (w + .3, d + .3, .7), STONE, .15); box((0, 0, H / 2 + .4), (w, d, H), P, .02)
        for fl in range(floors):
            z0 = .55 + fl * h
            for sx in (-1, 1):
                for sy in (-1, 1): box((sx * w / 2, sy * d / 2, z0 + h / 2), (.24, .24, h), DARKW, .15)
            for z in (z0, z0 + h - .15): box((0, -d / 2, z), (w + .2, .2, .2), DARKW, .15); [box((sx * w / 2, 0, z), (.2, d + .2, .2), DARKW, .15) for sx in (-1, 1)]
            for sx in (-1, 1):
                wx = sx * w * .27
                if fl or sx * (1 if k % 2 else -1) > 0:
                    box((wx, -d / 2 - .02, z0 + 1.35), (1.0, .1, 1.05), WINM, .05); [box((wx + q, -d / 2 - .08, z0 + 1.35), (.1, .1, 1.2), DARKW, .1) for q in (-.52, 0, .52)]; [box((wx, -d / 2 - .08, z0 + 1.35 + q), (1.14, .1, .1), DARKW, .1) for q in (-.55, 0, .55)]
                    box((wx, -d / 2 - .22, z0 + .62), (1.15, .3, .22), WOOD, .15)
                    for q in range(9): ball((wx - .48 + q * .12, -d / 2 - .24 + .05 * (q % 2), z0 + .80), (.09, .09, .08), mat([(1, .3, .35), (1, .75, .1), (.9, .9, .95), (.2, .5, .1)][q % 4], .7), seg=10)
                    for q in (-1, 1): box((wx + q * .74, -d / 2 - .06, z0 + 1.35), (.34, .08, 1.15), wood(ROOF[(k + 1) % 5]), .1)
                else:
                    box((wx, -d / 2 - .03, z0 + .95), (1.05, .14, 1.95), wood(ROOF[(k + 2) % 5]), .06); box((wx, -d / 2 - .05, z0 + 2.0), (1.4, .24, .2), DARKW, .15); ball((wx + .33, -d / 2 - .13, z0 + .95), (.06, .06, .06), BRASS, seg=12); box((wx, -d / 2 - .4, .3), (1.4, .7, .18), STONE, .2); box((wx, -d / 2 - .12, z0 + 1.45), (.36, .05, .36), WINM, .2)
                box((sx * w / 2 + sx * .02, .2, z0 + 1.35), (.1, 1.0, 1.0), WINM, .05); box((sx * w / 2 + sx * .06, .2, z0 + 1.35), (.1, .1, 1.1), DARKW, .1); box((sx * w / 2 + sx * .06, .2, z0 + 1.35), (.1, 1.1, .1), DARKW, .1)
            box((-w * .02, -d / 2 - .01, z0 + h / 2), (.18, .16, h), DARKW, .15)
        me = D.meshes.new('gable'); y = d / 2; z = H + .4; me.from_pydata([(sx * w / 2, sy, z + zz) for sx in (-1, 1) for sy, zz in ((-y, 0), (y, 0), (0, RH))], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)]); me.materials.append(P); col(D.objects.new('g', me))
        before = set(D.objects); tiles(w, d, RH, .45, ROOF[k % 5], r)
        for o in set(D.objects) - before: o.location.z = H + .42
        box((0, 0, H + .42 + RH + .1), (w + .95, .26, .16), DARKW, .3); [box((sx * (w / 2 + .42), sy * d * .29, H + .42 + RH * .46), (.12, math.hypot(RH, d / 2) + .5, .2), DARKW, .1, rot=(-sy * math.atan2(RH, d / 2), 0, 0)) for sx in (-1, 1) for sy in (-1, 1)]
        box((w * .28, .7, H + RH + .55), (.62, .62, 1.7), STONE, .1); box((w * .28, .7, H + RH + 1.45), (.78, .78, .2), STONE, .2)
    return b
HOUSES = [prop(_house(k, floors=1 + (k in (1, 3)))) for k in range(5)]
HP = [(-18.5, 8.5, 0, .35), (-11.5, 9.5, 1, .1), (-4.5, 9.8, 2, .0), (2.6, 10, 3, .0), (9.4, 9.5, 4, -.1), (16.2, 8.2, 0, -.3), (21.5, -5, 2, -1.15), (-14.8, 17.5, 4, .1), (-1, 18, 1, 0), (8, 18, 0, 0), (17, 16, 1, -.2)]
HOUSEO = [put(HOUSES[k], (x, y, ground(x, y) - .15), rt) for x, y, k, rt in HP]
def _tower():
    cyl((0, 0, 4.6), 2.0, 9.4, STONE, None, 1.7, 20); cyl((0, 0, 9.5), 2.15, .7, STONE, None, 2.15, 20); [box((1.95 * math.cos(i * pi / 5), 1.95 * math.sin(i * pi / 5), 10.2), (.5, .7, .8), STONE, .1, rot=(0, 0, i * pi / 5)) for i in range(10)]
    for i in range(3): t = -pi / 2 + (i - 1) * .7; box((1.9 * math.cos(t), 1.9 * math.sin(t), 3 + i * 2), (.3, .5, 1.1), WINM, .1, rot=(0, 0, t))
    cyl((0, 0, 12), .06, 3.4, DARKW); box((.62, 0, 13.2), (1.2, .04, .7), mat((.75, .05, .06), .7), 0); [cyl((0, 0, z), 2.0 - z * .03, .22, STONE, None, None, 20) for z in (2.2, 5.6)]
def _gate():
    [box((2.5 * sx, 0, 2.3), (1.2, 1.3, 4.6), STONE, .08) for sx in (-1, 1)]; box((0, 0, 4.9), (6.4, 1.4, 1.1), STONE, .08); [box((-2.8 + i * .94, 0, 5.75), (.5, 1.3, .7), STONE, .1) for i in range(7)]; box((0, -.75, 4.7), (1.3, .1, 1.3), GOLD, .2); box((0, -.82, 4.7), (.9, .08, .9), mat((.6, .04, .05), .4), .2)
    for i in range(9): box((-1.7 + i * .42, .1, 3.7), (.1, .1, 1.5), IRON, .2)
    for sx in (-1, 1): box((2.5 * sx, -.75, 2.9), (.16, .3, .16), DARKW); ball((2.5 * sx, -.9, 3.2), (.13, .13, .22), mat((1, .5, .1), .4, 6)); box((1.6 * sx, .9, 2), (.2, 1.7, 3.8), WOOD, .1)
TOWER = put(prop(_tower), (-20.5, 2.6, ground(-20.5, 2.6) - .2)); GATE = put(prop(_gate), (-14.2, 1.5, ground(-14.2, 1.5) - .1), -pi / 2)
def _belltower(): [box((1.0 * sx, 1.0 * sy, 3.6), (.34, .34, 7.4), DARKW, .1, rot=(-.03 * sy, .03 * -sx, 0)) for sx in (-1, 1) for sy in (-1, 1)]; [box((0, 0, z), (2.5, 2.5, .2), WOOD, .1) for z in (.3, 4.7)]; [box((0, s_ * 1.0, 6.9), (2.4, .24, .24), DARKW, .1) for s_ in (-1, 1)]; [box((0, -1.05 * s_, 2.4), (.16, .16, 3.9), DARKW, .1, rot=(0, .5 * s_, 0)) for s_ in (-1, 1)]; cyl((0, 0, 8.3), 2.0, 2.2, mat((.10, .27, .36), .6), None, .05, 4, rot=(0, 0, pi / 4)); ball((0, 0, 9.5), (.16, .16, .16), BRASS)
BT = (5.6, 5.4); BTZ = ground(*BT); put(prop(_belltower), (*BT, BTZ - .1)); BELL = empty((BT[0], BT[1], BTZ + 6.75))
def _bell(): cyl((0, 0, -.62), .72, .9, BRASS, None, .42); ball((0, 0, -.2), (.43, .43, .25), BRASS); torus((0, 0, -1.05), .72, .09, BRASS); ball((0, 0, -1.15), (.16, .16, .18), IRON)
put(prop(_bell), (0, 0, 0), 0, 1, BELL)
def _well(): cyl((0, 0, .45), 1.0, 1.0, STONE, None, .95, 16); cyl((0, 0, .93), .78, .1, mat((.02, .05, .08), .1), n=16); [box((.95 * sx, 0, 1.5), (.16, .16, 2.2), DARKW, .1) for sx in (-1, 1)]; [box((0, s_ * .5, 2.75), (2.5, 1.2, .1), mat((.52, .13, .07), .7), .1, rot=(-s_ * .7, 0, 0)) for s_ in (-1, 1)]; cyl((0, 0, 2.1), .09, 1.9, WOOD, rot=(0, pi / 2, 0)); cyl((0, 0, 1.5), .22, .35, WOOD, None, .26)
WELL = (-5.4, -3.2); put(prop(_well), (*WELL, ground(*WELL)))
def _fence(): [box((x, 0, .5), (.16, .16, 1.15), WOOD, .15) for x in (-1.2, 0, 1.2)]; [box((0, -.09, z), (2.6, .07, .16), WOOD, .15, rot=(0, .02, 0)) for z in (.45, .85)]
FENCE = prop(_fence); [put(FENCE, (x, y, ground(x, y)), rt) for x, y, rt in [(5.9 + i * 2.5, -13.4, 0) for i in range(4)] + [(-4.5 - i * 2.5, -14.6 + i * .3, -.1) for i in range(5)] + [(4.6, -18.4, .15), (-4.6, -18.4, -.15), (-7.1, -17.9, -.25), (7.1, -17.9, .25)]]
def _barrel(): cyl((0, 0, .5), .36, 1.0, WOOD, None, .36, 16); [torus((0, 0, z), .37, .03, IRON) for z in (.15, .5, .85)]
BARREL = prop(_barrel); [put(BARREL, (x, y, ground(x, y)), 0) for x, y in ((-8.6, 6.8), (-7.9, 6.4), (6.6, 7.2), (12.4, 6.8), (-15.6, 5.6))]
def _stall(): [box((1.3 * sx, .7 * sy, 1.2), (.12, .12, 2.4), WOOD, .1) for sx in (-1, 1) for sy in (-1, 1)]; box((0, 0, .95), (2.9, 1.5, .14), WOOD, .1); box((0, -.7, .5), (2.7, .08, .8), WOOD, .05); boxes([((-1.4 + i * .4, -.1, 2.55), (.4, 1.9, .06), (.3, 0, 0)) for i in range(0, 8, 2)], mat((.85, .15, .12), .7), .02); boxes([((-1.0 + i * .4, -.1, 2.55), (.4, 1.9, .06), (.3, 0, 0)) for i in range(0, 7, 2)], mat((.95, .92, .85), .7), .02); [ball((-1.1 + .24 * i, -.2 + .3 * (i % 2), 1.12), (.12, .12, .11), mat([(.8, .1, .06), (.95, .6, .1), (.4, .6, .12)][i % 3], .4), seg=12) for i in range(10)]
STALL = prop(_stall); put(STALL, (-1.6, 5.9, ground(-1.6, 5.9)), .05); put(STALL, (12.5, 5.6, ground(12.5, 5.6)), -.1)
MILL = empty((22.5, 9, ground(22.5, 9) + 8.4))
def _mill(): cyl((0, 0, 4.2), 2.3, 8.6, plaster((.92, .86, .74)), None, 1.5, 12); cyl((0, 0, 9.4), 1.9, 1.9, mat((.52, .13, .07), .7), None, .1, 12); box((0, -1.95, 1.2), (1.1, .3, 2.2), DARKW, .1); box((0, -1.75, 5), (.8, .3, .9), WINM, .1)
put(prop(_mill), (22.5, 11, ground(22.5, 11) - .2))
def _blades():
    for i in range(4): t = i * pi / 2; [box((math.sin(t) * 2.3, 0, math.cos(t) * 2.3), (.16, .16, 4.6), DARKW, .1, rot=(0, t, 0))]; box((math.sin(t) * 2.7 + math.cos(t) * .45, .05, math.cos(t) * 2.7 - math.sin(t) * .45), (.9, .05, 3.4), cloth((.93, .88, .76)), .1, rot=(0, t, 0))
MILLB = put(prop(_blades), (0, 0, 0), 0, 1, MILL)
WATER = D.materials.new('water'); _q = NT(WATER); _q.base((.02, .16, .22)); _q.set(Roughness=.04); _q.bump(_q.noise(_q.obj(), 2.2, 3), .15, .05)
_pz = ground(*PONDC); cyl((PONDC[0], PONDC[1], _pz + .02), PONDR, .14, WATER, n=40); r = random.Random(3)
for i in range(30): t = i * 2 * pi / 30; put(rockmesh((.34, .30, .24), i % 6, sub=2), (PONDC[0] + (PONDR + .1) * math.cos(t), PONDC[1] + (PONDR + .1) * math.sin(t), _pz + .08), t, r.uniform(.8, 1.3)).data.materials.append(STONE)
def _duck(): ball((0, .02, .16), (.17, .25, .15), WHITE); ball((0, .26, .24), (.08, .1, .07), WHITE, seg=14); ball((0, -.2, .40), (.115, .12, .115), WHITE); ball((0, -.17, .28), (.08, .08, .12), WHITE, seg=14); box((0, -.34, .38), (.10, .13, .045), mat((1, .5, .03), .4), .4); [ball((.075 * sx, -.28, .43), (.022, .022, .03), INKM, seg=10) for sx in (-1, 1)]; [ball((.16 * sx, .05, .19), (.05, .17, .09), mat((.85, .86, .88), .5), seg=14) for sx in (-1, 1)]
DUCKM = prop(_duck); DUCKS = [put(DUCKM, (0, 0, -900)) for i in range(9)]
# lookout: a post with a hook, the lantern, and a tally of nights cut into the wood
LOOK = (0, -17.6); LZ = ground(*LOOK)
def _post(): box((0, 0, 1.45), (.24, .24, 3.0), WOOD, .15); box((.42, 0, 2.75), (.95, .14, .14), WOOD, .2); box((.2, 0, 2.45), (.1, .1, .62), WOOD, .2, rot=(0, .8, 0)); [put(rockmesh((.24, .22, .18), i, sub=2), (.26 * math.cos(i * 1.26), .26 * math.sin(i * 1.26), .06)).data.materials.append(STONE) for i in range(5)]
put(prop(_post), (LOOK[0], LOOK[1], LZ - .05))
TALLY = [boxes([((-.08 + .032 * (i % 5) if i % 5 < 4 else -.03, -.125, .75 + .14 * (i // 5)), (.012 if i % 5 < 4 else .15, .012, .10 if i % 5 < 4 else .012), None if i % 5 < 4 else (0, -.5, 0))], mat((.95, .85, .6), .8)) for i in range(50)]
for o in TALLY: o.location = (LOOK[0], LOOK[1], LZ)
LAN = empty((0, 0, -900)); LANG = D.materials.new('flame'); _f = NT(LANG); _f.base((1, .6, .2)); _f.set(Emission_Color=(1, .42, .07, 1), Emission_Strength=5); LANE = _f.b
def _lantern(): cyl((0, 0, -.50), .15, .06, BRASS); cyl((0, 0, -.16), .15, .05, BRASS, None, .13); cyl((0, 0, -.10), .12, .1, BRASS, None, .03); [cyl((.125 * math.cos(i * pi / 2 + .78), .125 * math.sin(i * pi / 2 + .78), -.33), .012, .32, BRASS, n=8) for i in range(4)]; torus((0, 0, -.02), .06, .012, BRASS, rot=(pi / 2, 0, 0)); cyl((0, 0, -.45), .03, .08, WHITE, n=10)
put(prop(_lantern), (0, 0, 0), 0, 1, LAN); FLAME = ball((0, 0, -.34), (.05, .05, .10), LANG, LAN, 16); LANL = light((0, 0, -.33), 0, (1, .55, .18), .08, 'POINT', parent=LAN)
def lantern(x, y, z, k=1.0, t=0, s=1.0):
    """k: flame size, 0 is out."""
    LAN.location = (x, y, z); LAN.scale = (s,) * 3; fl = k * (1 + .08 * math.sin(t * 23) + .06 * math.sin(t * 37)); FLAME.scale = (max(.001, k), max(.001, k), max(.001, fl)); LANL.data.energy = 60 * fl
def lantern_hang(k=1.0, t=0): lantern(LOOK[0] + .82, LOOK[1], LZ + 2.66, k, t, 1.25); LAN.rotation_euler = (0, .06 * math.sin(t * 2), 0)
CUP = empty((0, 0, -900)); _cw = mat((.74, .72, .67), .15)
def _cup():
    me = D.meshes.new('c'); n = 32; prof = [(.10, 0), (.15, .03), (.19, .12), (.20, .22), (.185, .22), (.17, .12), (.12, .045), (0.001, .04)]; V = [(q * math.cos(i * 2 * pi / n), q * math.sin(i * 2 * pi / n), z) for q, z in prof for i in range(n)]
    me.from_pydata(V, [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]); me.materials.append(_cw); smooth(col(D.objects.new('c', me)))
    torus((.24, 0, .12), .065, .018, _cw, rot=(pi / 2, 0, 0)); cyl((0, 0, -.01), .27, .02, _cw, None, .29, 32); [ball((.197 * math.cos(i * pi / 5), .197 * math.sin(i * pi / 5), .15), (.022, .022, .022), mat((.2, .45, .75), .3), seg=10) for i in range(10)]
put(prop(_cup), (0, 0, 0), 0, 1, CUP)
def _pie(): cyl((0, 0, .04), .24, .09, mat((.55, .30, .12), .7), None, .28); ball((0, 0, .08), (.25, .25, .09), mat((.85, .55, .22), .6)); [box((0, -.16 + i * .08, .15 - abs(i - 2) * .012), (.42, .035, .02), mat((.70, .38, .13), .6), .3) for i in range(5)]
PIE = put(prop(_pie), (0, 0, -900))
def dustmat():
    m = D.materials.new('dust'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; [N.remove(n) for n in list(N)]; out, mx, tr, df = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeBsdfDiffuse'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; r_ = N.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].color = (.5, .5, .5, 1); r_.color_ramp.elements[1].color = (0, 0, 0, 1); r_.color_ramp.elements[1].position = .8
    L.new(lw.outputs['Facing'], r_.inputs[0]); L.new(r_.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(df.outputs[0], mx.inputs[2]); df.inputs[0].default_value = (.7, .62, .52, 1); L.new(mx.outputs[0], out.inputs[0]); return m
DUST = [ball((0, 0, -900), (1, 1, 1), dustmat() if i == 0 else _dm, seg=20) for i in range(1) for _dm in [None]]; _dm = DUST[0].data.materials[0]; DUST += [put(DUST[0].data, (0, 0, -900)) for i in range(27)]
SHARD = [put(rockmesh((1, .8, .7), i, sub=2), (0, 0, -900)) for i in range(5)]; [o.data.materials.append(rockmat((.36, .34, .33), None, 2)) for o in SHARD]; SHARD += [put(SHARD[i % 5].data, (0, 0, -900)) for i in range(25)]
SPARKM = mat((1, .42, .06), .4, 5); SPARK = [ball((0, 0, -900), (1, 1, 1), SPARKM, seg=8)]; SPARK += [put(SPARK[0].data, (0, 0, -900)) for i in range(39)]
def burst(objs, t, t0, c, size=1.0, speed=3.0, up=2.0, g=6.0, life=1.4, seed=1, ring=False):
    """Throw a group of objects outwards from c at time t0."""
    u = t - t0; r = random.Random(seed)
    for i, o in enumerate(objs):
        an, sp, v, s_, q = r.uniform(0, 2 * pi), r.uniform(.4, 1) * speed, r.uniform(.3, 1) * up, r.uniform(.5, 1) * size, r.uniform(-6, 6)
        if u < 0 or u > life: continue
        k = (1 - math.exp(-3 * u)) / 3 * 2.2 if ring else u; o.location = (c[0] + math.cos(an) * sp * k, c[1] + math.sin(an) * sp * k, c[2] + (v * k * .5 if ring else v * u - g * u * u / 2)); z = s_ * ((.4 + u / life) * (1 - (u / life) ** 3) if ring else min(1, (life - u) * 4)); o.scale = (max(.001, z),) * 3; o.rotation_euler = (q * u, q * u * .7, q)
def embers(t, c, spread=3, size=.02, n=40, up=1.0, seed=2):
    r = random.Random(seed)
    for o in SPARK[:n]: x, y, ph, v = r.uniform(-spread, spread), r.uniform(-spread, spread), r.uniform(0, 3), r.uniform(.5, 1) * up; u = (t * v + ph) % 3; o.location = (c[0] + x + .3 * math.sin(t * 2 + ph * 5), c[1] + y, c[2] + u); z = size * min(1, u * 3, (3 - u) * 2); o.scale = (max(.0005, z),) * 3

# ---------- sky, moods, haze, camera ----------
sun = light((0, 0, 90), 3, (1, .95, .85), .012, 'SUN'); world = D.worlds.new('w'); sc.world = world; world.use_nodes = True; nt = world.node_tree; BG = nt.nodes['Background']
class W_(NT):
    def __init__(s): s.t = nt; s.N, s.L = nt.nodes, nt.links; s.b = None
w = W_(); gv = w.n('TexCoord').outputs['Generated']; wz = w.xyz(gv)[2]; SKY = w.n('ValToRGB'); [SKY.color_ramp.elements.new(.3) for _ in range(1)]; w.link(wz, SKY.inputs[0])
for e, p in zip(SKY.color_ramp.elements, (0, .16, .6)): e.position = p
vs = w.n('TexVoronoi'); w.link(gv, vs.inputs['Vector']); vs.inputs['Scale'].default_value = 95; STAR = w.n('Value'); st = w.math('MULTIPLY', w.math('MULTIPLY', w.math('LESS_THAN', vs.outputs[0], .06), STAR.outputs[0]), w.math('GREATER_THAN', wz, .02))
ad = w.n('Mix', data_type='RGBA', blend_type='ADD'); ad.inputs[0].default_value = 1; w.link(SKY.outputs[0], ad.inputs[6]); w.link(st, ad.inputs[7]); w.link(ad.outputs[2], BG.inputs[0])
HZ = D.node_groups.new('Haze', 'ShaderNodeTree'); HZ.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); HZ.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader')
gi, go = HZ.nodes.new('NodeGroupInput'), HZ.nodes.new('NodeGroupOutput'); hc = HZ.nodes.new('ShaderNodeEmission'); hm = HZ.nodes.new('ShaderNodeMixShader'); hd = HZ.nodes.new('ShaderNodeCameraData'); hx = HZ.nodes.new('ShaderNodeMath'); hx.operation = 'DIVIDE'; hx.inputs[1].default_value = 300; hy = HZ.nodes.new('ShaderNodeMath'); hy.operation = 'MINIMUM'; hy.inputs[1].default_value = .8
HZ.links.new(hd.outputs['View Distance'], hx.inputs[0]); HZ.links.new(hx.outputs[0], hy.inputs[0]); HZ.links.new(hy.outputs[0], hm.inputs[0]); HZ.links.new(gi.outputs[0], hm.inputs[1]); HZ.links.new(hc.outputs[0], hm.inputs[2]); HZ.links.new(hm.outputs[0], go.inputs[0])
def add_haze():
    for m in D.materials:
        if not m.use_nodes or m in (EYEM,): continue
        N, L = m.node_tree.nodes, m.node_tree.links; o = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
        if o and o.inputs[0].links: s_ = o.inputs[0].links[0].from_socket; g = N.new('ShaderNodeGroup'); g.node_tree = HZ; L.new(s_, g.inputs[0]); L.new(g.outputs[0], o.inputs[0])
MOODS = {   # sun energy, sun colour, sun (height, direction) in degrees, sky low / mid / top, sky strength, haze colour, haze distance, windows, stars, cloud glow
    'day': (4.6, (1, .93, .80), (48, -38), (.55, .78, 1), (.16, .46, 1), (.02, .14, .62), .85, (.45, .68, 1), 620, .4, 0, (.6, .78, 1, .16)),
    'gold': (4.2, (1, .60, .28), (17, -58), (1, .62, .28), (.80, .36, .38), (.13, .15, .48), .75, (1, .55, .33), 480, 1.5, 0, (1, .5, .4, .14)),
    'sunset': (3.6, (1, .42, .16), (8, 118), (1, .42, .10), (.75, .20, .30), (.09, .07, .32), .8, (.95, .36, .22), 420, 2.5, 0, (1, .35, .3, .18)),
    'dusk': (1.3, (.72, .50, .95), (24, -50), (.80, .28, .40), (.22, .12, .42), (.03, .03, .16), .75, (.40, .20, .42), 380, 5, .6, (.5, .25, .5, .14)),
    'night': (1.15, (.45, .62, 1), (42, -42), (.06, .13, .32), (.02, .05, .19), (.004, .010, .055), .9, (.05, .11, .28), 420, 6, 2.2, (.10, .18, .42, .16)),
    'storm': (1.7, (1, .45, .40), (30, -30), (.55, .10, .10), (.20, .05, .13), (.04, .015, .07), .9, (.38, .10, .12), 330, 4, .2, (.5, .10, .12, .16)),
    'dead': (2.2, (.70, .80, 1), (50, -20), (.22, .25, .30), (.10, .12, .17), (.03, .04, .07), 1.1, (.20, .22, .27), 400, 0, 0, (.3, .33, .38, .1)),
    'dawn': (4.0, (1, .70, .42), (14, -28), (1, .74, .45), (.55, .55, .80), (.10, .24, .66), .9, (1, .72, .55), 460, 1.2, 0, (1, .7, .6, .16))}
def lerp(a, b, x): return a + (b - a) * x
def lt(a, b, x): return tuple(lerp(p, q, x) for p, q in zip(a, b))
def mood(n, n2=None, k=0, az=0):
    A, B = MOODS[n], MOODS[n2 or n]; g = lambda i: lerp(A[i], B[i], k) if isinstance(A[i], (int, float)) else lt(A[i], B[i], k)
    sun.data.energy = g(0); sun.data.color = g(1); el, d = g(2); sun.rotation_euler = (math.radians(90 - el), 0, math.radians(d + az))
    for e, i in zip(SKY.color_ramp.elements, (3, 4, 5)): e.color = (*g(i), 1)
    BG.inputs[1].default_value = g(6); hc.inputs[0].default_value = (*g(7), 1); hx.inputs[1].default_value = g(8); WIN.inputs['Emission Strength'].default_value = g(9); STAR.outputs[0].default_value = g(10); c = g(11); CLN.inputs['Emission Color'].default_value = (*c[:3], 1); CLN.inputs['Emission Strength'].default_value = c[3]
cd = D.cameras.new('c'); cam = col(D.objects.new('c', cd)); sc.camera = cam; cd.clip_end = 1500; cd.clip_start = .03
BIGL = light((-45, -95, -30), 0, (.45, .62, 1), 40, target=(0, -24, -16)); RIM = light((0, 0, -900), 0, (1, .8, .6), 2); KEY = light((0, 0, -900), 0, (1, .95, .9), 2.5)
def rim(p, e=250, c=(1, .8, .6), d=(1.8, 2.4, 2.6)): RIM.location = (p[0] + d[0], p[1] + d[1], p[2] + d[2]); RIM.data.energy = e; RIM.data.color = c; aim(RIM, p)
def key(p, e=100, c=(1, .95, .9), d=(-2, -3, 1.6)): KEY.location = (p[0] + d[0], p[1] + d[1], p[2] + d[2]); KEY.data.energy = e; KEY.data.color = c; aim(KEY, p)
def haze(d): hx.inputs[1].default_value = d
def ease(t, a, b): return ss(a, b, t)
def pop(t, a, d=.35):
    """0 to 1 with a small overshoot."""
    x = min(1, max(0, (t - a) / d)); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x > 0 else 0
def shot(pos, target, lens=35, roll=0, dof=None, f=2.0):
    cam.location = pos; cd.lens = lens; q = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y'); cam.rotation_euler = (q @ Matrix.Rotation(roll, 3, 'Z').to_quaternion()).to_euler()
    cd.dof.use_dof = dof is not None
    if dof is not None: cd.dof.focus_distance = dof; cd.dof.aperture_fstop = f
def shake(t, amp): r = random.Random(int(t * FPS)); cam.location.x += r.uniform(-amp, amp); cam.location.z += r.uniform(-amp, amp); cam.rotation_euler[1] += r.uniform(-amp, amp) * .06
def reset(t):
    for f in FIGS + GIANTS: f.park()
    for o in DUCKS + DUST + SHARD + SPARK + [CUP, PIE]: o.location = (0, 0, -900)
    for f in FIGS: f.f('calm')
    LAN.location = (0, 0, -900); LAN.rotation_euler = (0, 0, 0); LANL.data.energy = 0; RIM.data.energy = KEY.data.energy = 0; WARM.outputs[0].default_value = 0; BELL.rotation_euler = (0, 0, 0); MILL.rotation_euler = (0, t * .7, 0); hill_eyes(0); EYEK.outputs[0].default_value = 1.5; CLG.outputs[0].default_value = 0; BIGL.data.energy = 0; oTAIL.rotation_euler = (-.12 + .1 * math.sin(t * 3), .1 * math.sin(t * 2.3), 0); CAPE.rotation_euler = (.12 + .05 * math.sin(t * 2.6), 0, 0)
    for o, th, d, z in CLOUDS: q = th + t * .004; o.location = (d * math.cos(q), d * math.sin(q), z)
    for o in TALLY: o.scale = (1, 1, 1)
def run(pose):
    add_haze()
    def on_frame(scene, *_):
        f = scene.frame_current; t0 = f / FPS; t = (f + scene.frame_subframe) / FPS
        for a_, b_ in zip(CUTS, CUTS[1:]):
            if a_ <= t0 + 1e-6 < b_: t = min(max(t, a_), b_ - 1e-3)
        reset(t); pose(t)
    bpy.app.handlers.frame_change_pre.append(on_frame); import time
    for fr in (LIST or range(F0, F1 + 1, STEP)):
        p = f'{OUT}/{fr:04d}.jpg'
        if os.path.exists(p) and os.path.getsize(p) > 20000 and not LIST: continue        # lets a stopped render carry on
        T = time.time(); sc.frame_set(fr); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('DONE', fr, round(time.time() - T, 1), flush=True)
