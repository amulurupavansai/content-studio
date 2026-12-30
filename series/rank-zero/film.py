# Rank Zero, Part 1. Every frame is posed in code from the time in seconds, so any frame can be rendered alone.
# blender -b --factory-startup --python film.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import bpy, sys, math, random, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = a[0], int(a[1]), int(a[2])
STEP = int(a[3]) if len(a) > 3 else 1
SAMPLES = int(a[4]) if len(a) > 4 else 16
PCT = int(a[5]) if len(a) > 5 else 75
LIST = [int(x) for x in open(a[6]).read().split()] if len(a) > 6 else None
FPS, END = 24, 37.0
CUTS = [0, 3.30, 5.50, 7.35, 8.33, 9.55, 12.05, 15.95, 19.85, 22.05, 23.15, 28.45, 30.7, 32.3, END + 1]
D = bpy.data
for o in list(D.objects): D.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
sc.render.fps = FPS
try:                                                    # use a graphics card when the machine has one
    pr = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        pr.compute_device_type = kind; pr.get_devices()
        gpus = [d for d in pr.devices if d.type == kind]
        if gpus:
            for d in pr.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; print('GPU', kind, [d.name for d in gpus]); break
except Exception as e: print('CPU render', e)
FONT = D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'DejaVuSans-Bold.ttf'))
rnd = random.Random(7)

# ---------- materials ----------
_m = {}
def mat(col, rough=.5, glow=0):
    k = (tuple(round(c, 3) for c in col), rough, glow)
    if k not in _m:
        m = D.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
        if glow: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = glow
        _m[k] = m
    return _m[k]

def pbr(col, kind='noise', rough=.6, scale=30, bump=.2, col2=None, rough2=None, metal=0):
    """Textured material: colour variation, roughness variation and a bump map from one procedural texture."""
    k = ('pbr', tuple(round(c, 3) for c in col), kind, rough, scale, bump, col2, rough2, metal)
    if k in _m: return _m[k]
    m = D.materials.new('p'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']
    b.inputs['Metallic'].default_value = metal
    tc = N.new('ShaderNodeTexCoord'); c2 = col2 or tuple(c * .78 for c in col)
    if kind == 'brick':
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        add = N.new('ShaderNodeMath'); L.new(sep.outputs['X'], add.inputs[0]); L.new(sep.outputs['Y'], add.inputs[1])
        cmb = N.new('ShaderNodeCombineXYZ'); L.new(add.outputs[0], cmb.inputs['X']); L.new(sep.outputs['Z'], cmb.inputs['Y'])
        t = N.new('ShaderNodeTexBrick'); L.new(cmb.outputs[0], t.inputs['Vector'])
        t.inputs['Scale'].default_value = scale; t.inputs['Color1'].default_value = (*col, 1); t.inputs['Color2'].default_value = (*c2, 1)
        t.inputs['Mortar'].default_value = (*[c * .55 for c in col], 1); t.inputs['Mortar Size'].default_value = .025
        L.new(t.outputs['Color'], b.inputs['Base Color'])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(t.outputs['Fac'], inv.inputs[1]); height = inv.outputs[0]
        b.inputs['Roughness'].default_value = rough
    else:
        t = N.new('ShaderNodeTexNoise'); L.new(tc.outputs['Object'], t.inputs['Vector'])
        t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 7; t.inputs['Roughness'].default_value = .6
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65
        r.color_ramp.elements[0].color = (*c2, 1); r.color_ramp.elements[1].color = (*col, 1)
        L.new(t.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
        rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = .4; rr.inputs['From Max'].default_value = .6
        rr.inputs['To Min'].default_value = rough2 if rough2 is not None else rough * .8; rr.inputs['To Max'].default_value = rough
        L.new(t.outputs['Fac'], rr.inputs[0]); L.new(rr.outputs[0], b.inputs['Roughness']); height = t.outputs['Fac']
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
        L.new(height, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    _m[k] = m; return m

def beam_mat(col, strength):
    """Soft cone of light: emission that fades down the cone and towards its edge, mixed with transparency."""
    m = D.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); mix = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = strength
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L.new(sep.outputs['Z'], pw.inputs[0]); pw.inputs[1].default_value = 1.6
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(inv.outputs[0], mu.inputs[0]); L.new(pw.outputs[0], mu.inputs[1])
    m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(mu.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = .55
    L.new(m2.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0])
    return m

def rain_mat():
    m = D.materials.new('rain'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); mix = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    em.inputs[0].default_value = (.75, .85, 1, 1); em.inputs[1].default_value = .9; mix.inputs[0].default_value = .45
    L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs[0]); return m

# ---------- building blocks ----------
def box(loc, size, m, r=0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if r:
        b = o.modifiers.new('b', 'BEVEL'); b.width = r * min(size); b.segments = 5; bpy.ops.object.shade_smooth()
    o.data.materials.append(m); o.parent = parent; return o
def ball(loc, s, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc); o = bpy.context.object
    o.scale = s; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; return o
def cyl(loc, r, h, m, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=20); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = parent; return o
def empty(loc=(0, 0, 0), parent=None):
    o = D.objects.new('e', None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def text(body, loc, size, m, parent=None, ext=.03):
    c = D.curves.new('t', 'FONT'); c.body = body; c.font = FONT; c.align_x = 'CENTER'; c.size = size; c.extrude = ext
    o = D.objects.new('t', c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0)
    c.materials.append(m); o.parent = parent; return o
def light(loc, energy, col, size=4, kind='AREA', target=(0, 0, 1), parent=None):
    l = D.lights.new('l', kind); l.energy = energy; l.color = col
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    o = D.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.parent = parent
    if kind == 'AREA': o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

_proto = {}
def inst(key, make, loc, rot=0, s=1.0, parent=None):
    """Procedural instancing: the mesh of each prop is built once and every copy shares it."""
    if key not in _proto:
        o = make(); o.location = (0, 0, -300); _proto[key] = o
    o = D.objects.new(key, _proto[key].data); sc.collection.objects.link(o)
    for md in _proto[key].modifiers:
        if md.type == 'BEVEL': b = o.modifiers.new('b', 'BEVEL'); b.width = md.width; b.segments = md.segments
    o.location = loc; o.rotation_euler = (0, 0, rot) if not isinstance(rot, tuple) else rot; o.scale = (s, s, s) if not isinstance(s, tuple) else s
    o.parent = parent; return o

WHITE, INK = mat((.95, .95, .95), .3), mat((.01, .01, .015), .2)
RED, BLUE, GREEN, GOLD = (1, .16, .12), (.25, .65, 1), (.3, 1, .45), (1, .72, .1)
def rank_mat(r):
    if r in ('0',): return mat(RED, .3, 2.2)
    if r == '∞': return mat((1, .8, .25), .3, 3)
    n = int(r); return mat(BLUE if n < 50 else GREEN if n < 80 else GOLD, .3, 1.8)

# ---------- characters ----------
class Fig:
    def __init__(s, skin, shirt, legs, rank=None, h=1.0, hood=None, eye_glow=0, hair=None, style=0, trim=None):
        s.h = h; s.root = empty(); s.root.scale = (h, h, h); e = s.root
        S, T, L = mat(skin, .55), pbr(shirt, rough=.75, scale=180, bump=.12, col2=tuple(c * .9 for c in shirt)), pbr(legs, rough=.8, scale=160, bump=.1)
        SH = mat((.08, .08, .1), .4)
        s.legL, s.legR = empty((-.17, 0, .52), e), empty((.17, 0, .52), e)
        for p in (s.legL, s.legR):
            box((0, 0, -.22), (.26, .30, .44), L, .25, p); box((0, -.03, -.46), (.28, .36, .14), SH, .35, p)
        box((0, 0, .86), (.70, .40, .72), T, .22, e)
        if trim:
            TR = mat(trim, .4)
            box((0, -.205, .62), (.72, .02, .1), TR, 0, e); box((0, -.205, 1.02), (.2, .02, .2), TR, .3, e)
        s.armL, s.armR = empty((-.47, 0, 1.19), e), empty((.47, 0, 1.19), e)
        for p in (s.armL, s.armR):
            box((0, 0, -.31), (.20, .24, .62), T, .35, p); ball((0, 0, -.67), (.12, .13, .12), S, p)
        s.head = empty((0, 0, 1.27), e)
        box((0, 0, .33), (.82, .70, .66), S, .38, s.head)
        ew = mat((1, .95, .8), .3, eye_glow) if eye_glow else WHITE
        for sx in (-1, 1):
            ball((.19 * sx, -.345, .36), (.075, .03, .13), ew, s.head); ball((.19 * sx, -.365, .34), (.045, .02, .08), INK, s.head)
            ball((.205 * sx, -.385, .39), (.014, .008, .022), WHITE, s.head)                       # catch light
            if not hood: ball((.27 * sx, -.34, .2), (.07, .012, .04), mat((1, .55, .5), .6), s.head)   # cheeks
        box((0, -.352, .13), (.13, .02, .035), mat((.35, .12, .12), .5), .4, s.head)               # mouth
        if hair and not hood:
            HM = pbr(hair, rough=.5, scale=60, bump=.15)
            box((0, .03, .62), (.88, .76, .22), HM, .4, s.head); box((0, .3, .38), (.88, .2, .62), HM, .4, s.head)
            if style == 0: box((-.12, -.3, .6), (.5, .2, .16), HM, .45, s.head)                    # fringe
            if style == 1: box((0, .34, .05), (.5, .26, .8), HM, .4, s.head)                       # long hair
            if style == 2: box((0, -.2, .7), (.9, .5, .1), mat(trim or (.9, .2, .2), .5), .4, s.head); box((0, -.52, .66), (.6, .3, .05), mat(trim or (.9, .2, .2), .5), .4, s.head)   # cap
            if style == 3: ball((0, .1, .86), (.2, .2, .18), HM, s.head)                           # bun
        if hood:
            H = pbr(hood, rough=.9, scale=140, bump=.2)
            hd = box((0, .02, .40), (1.02, .92, .90), H, .38, s.head)
            cut = box((0, -.42, .31), (.74, .5, .56), H, .3, s.head); cut.hide_render = True; cut.display_type = 'WIRE'
            bo = hd.modifiers.new('o', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut
            box((0, .12, .80), (.84, .50, .76), H, .3, e)
        s.num = text(rank or '', (0, 0, 2.30), .44, rank_mat(rank) if rank else WHITE, e) if rank else None
        s.plate = box((0, .16, -.05), (1, .56, .05), mat((.02, .02, .05), .35), .45, s.num) if rank else None
        if rank: s.plate.scale.x = .3 * len(rank) + .28
        s.park()
    def park(s):
        s.root.location = (0, 0, -200); s.root.rotation_euler = (0, 0, 0)
        for p in (s.legL, s.legR, s.armL, s.armR, s.head): p.rotation_euler = (0, 0, 0)
        if s.num: s.num.scale = (1, 1, 1); s.num.location = (0, 0, 2.30)
    def at(s, x, y, rot=0, z=0):
        s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, rot); return s
    def walk(s, ph, amp=.55):
        w = math.sin(ph) * amp
        s.legL.rotation_euler[0], s.legR.rotation_euler[0] = w, -w
        s.armL.rotation_euler[0], s.armR.rotation_euler[0] = -w * .8, w * .8
        s.root.location.z += abs(math.sin(ph)) * .035 * s.h; return s
    def rank(s, r):
        if s.num.data.body != r:
            s.num.data.body = r; s.num.data.materials[0] = rank_mat(r); s.plate.scale.x = .3 * len(r) + .28
            s.num.data.size = .78 if r == '∞' else .44; s.num.data.offset_y = -.1 if r == '∞' else 0
            if r == '∞': s.plate.scale.x = .95

SKINS = [(1, .78, .56), (.93, .66, .5), (.72, .5, .36), (.55, .37, .26), (1, .85, .7)]
SHIRTS = [(.95, .5, .1), (.1, .7, .62), (.55, .28, .8), (.9, .22, .22), (.3, .62, .2), (.95, .78, .15), (.2, .4, .85), (.9, .4, .6)]
HAIRS = [(.12, .08, .06), (.35, .2, .1), (.05, .05, .07), (.75, .55, .2), (.5, .12, .1), (.3, .3, .35)]
kip = Fig((1, .78, .56), (.1, .34, .95), (.13, .14, .2), '0', hair=(.1, .08, .12), style=0, trim=(1, 1, 1))
vessa = Fig((.95, .68, .55), (.85, .06, .32), (.96, .96, .98), '91', 1.03, hair=(.95, .8, .3), style=1, trim=GOLD)
tamsin = Fig((.7, .52, .4), (.2, .17, .26), (.15, .13, .18), None, .95, hood=(.3, .2, .42), eye_glow=1.5)
kid = Fig((1, .85, .7), (.98, .75, .12), (.25, .4, .8), '12', .66, hair=(.35, .2, .1), style=2, trim=(.9, .2, .2))
crowd = [Fig(SKINS[i % 5], SHIRTS[i % 8], [(.2, .2, .26), (.35, .28, .2), (.15, .2, .3)][i % 3], str(n), .9 + .02 * (i % 6),
             hair=HAIRS[i % 6], style=(0, 1, 3, 2, 0, 3)[i % 6], trim=SHIRTS[(i + 3) % 8] if i % 2 else None)
         for i, n in enumerate([43, 67, 58, 36, 72, 49, 61, 55, 38, 74, 83, 66])]
FIGS = [kip, vessa, tamsin, kid] + crowd

# ---------- props, each built once and instanced ----------
WALLS = [(.95, .5, .32), (.35, .65, .9), (.98, .8, .35), (.62, .45, .85), (.4, .8, .6), (.92, .42, .5), (.95, .65, .2)]
GLASS = pbr((.12, .2, .32), rough=.12, scale=3, bump=0, col2=(.2, .35, .5), rough2=.05)
def window(lit, night):
    def mk():
        o = box((0, 0, 0), (.9, .12, 1.1), mat((.93, .93, .9), .5))
        box((0, -.03, 0), (.74, .1, .94), mat((1, .8, .45), .3, (2.6 if night else 1.0)) if lit else GLASS, 0, o)
        box((0, -.09, -.6), (1.0, .2, .08), mat((.9, .9, .88), .5), 0, o); return o
    return mk
def flat(o):
    """Join an object and its children into one mesh so a prop can be instanced as a single object."""
    bpy.ops.object.select_all(action='DESELECT'); kids = list(o.children_recursive)
    for k in [o] + kids:
        k.select_set(True)
        for md in list(k.modifiers):
            bpy.context.view_layer.objects.active = k
            try: bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception: k.modifiers.remove(md)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); return o
def mk_window(lit, night): return lambda: flat(window(lit, night)())
def mk_tree():
    o = cyl((0, 0, .7), .13, 1.4, pbr((.4, .25, .14), rough=.9, scale=40, bump=.4))
    G = pbr((.2, .62, .22), rough=.8, scale=25, bump=.3, col2=(.1, .42, .16))
    for p, s in (((0, 0, 1.9), (1.3, 1.3, 1.1)), ((.35, .1, 2.5), (.9, .9, .8)), ((-.3, -.1, 2.6), (.8, .8, .7))): box(p, s, G, .4, o)
    return flat(o)
def mk_lamp():
    o = cyl((0, 0, 2.2), .07, 4.4, pbr((.1, .1, .13), rough=.4, scale=80, bump=.05, metal=1))
    box((.25, 0, 4.4), (.8, .3, .22), mat((1, .85, .5), .3, 14), .2, o); return flat(o)
def mk_bin():
    o = cyl((0, 0, .42), .26, .84, pbr((.12, .45, .35), rough=.5, scale=60, bump=.1, metal=.6)); cyl((0, 0, .86), .29, .06, mat((.08, .3, .24), .4), o); return flat(o)
def mk_planter():
    o = box((0, 0, .25), (1.3, .5, .5), pbr((.55, .32, .2), rough=.85, scale=50, bump=.3), .1)
    for i in range(5): ball((-.48 + i * .24, 0, .58), (.17, .17, .15), mat([(1, .35, .55), (1, .8, .2), (.95, .3, .2)][i % 3], .6), o)
    for i in range(4): ball((-.36 + i * .24, .05, .52), (.16, .16, .12), mat((.15, .55, .2), .7), o)
    return flat(o)
def mk_bench():
    W_ = pbr((.6, .38, .2), rough=.7, scale=40, bump=.3); o = box((0, 0, .45), (1.5, .45, .08), W_, .2)
    box((0, .2, .8), (1.5, .08, .4), W_, .2, o)
    for sx in (-1, 1): box((.6 * sx, 0, .22), (.08, .4, .44), mat((.1, .1, .12), .4), 0, o)
    return flat(o)
def mk_flag(c): return lambda: box((0, 0, 0), (.3, .02, .36), mat(c, .6))
def mk_cloud():
    o = box((0, 0, 0), (5, 2, 1.4), mat((1, 1, 1), .9, .35), .45)
    box((1.6, 0, .9), (3, 2, 1.3), mat((1, 1, 1), .9, .35), .45, o); box((-1.8, 0, .6), (2.6, 2, 1.1), mat((1, 1, 1), .9, .35), .45, o); return flat(o)
def mk_dash(): return box((0, 0, 0), (.16, 1.2, .012), mat((.95, .93, .8), .6))
def mk_awning(c): return lambda: flat(_awn(c))
def _awn(c):
    o = box((0, -.45, 0), (2.2, .9, .08), mat(c, .7)); o.rotation_euler = (math.radians(-18), 0, 0)
    for i in range(5): box((-.88 + i * .44, -.9, -.3), (.22, .04, .14), mat((1, 1, 1), .7), 0, o)
    return o
def mk_drop(): return cyl((0, 0, 0), .004, .4, rain_mat())
FLAGS = [(1, .25, .3), (1, .8, .15), (.2, .7, 1), (.3, .85, .4), (.75, .4, 1)]

def bunting(ox, y, z, x0, x1, n=11):
    for i in range(n):
        u = i / (n - 1); inst('flag%d' % (i % 5), mk_flag(FLAGS[i % 5]), (ox + x0 + (x1 - x0) * u, y, z - 1.0 * math.sin(u * math.pi) * .6))
    cyl((ox + (x0 + x1) / 2, y, z + .14), .012, 0.01, INK)

def building(ox, x, y, w, d, h, col, side, night, r):
    """side: -1 the front faces +x, 1 faces -x, 0 faces -y."""
    M = pbr(col, 'brick', rough=.85, scale=2.2, bump=.5, col2=tuple(min(1, c * 1.12) for c in col))
    box((ox + x, y, h / 2), (w, d, h), M); box((ox + x, y, h + .12), (w + .3, d + .3, .24), mat(tuple(c * .5 for c in col), .7))
    box((ox + x, y, .3), (w + .08, d + .08, .6), mat(tuple(c * .45 for c in col), .8))
    if side: fx, fy, rot, span = x - side * (w / 2 + .02), y, -side * math.pi / 2, d
    else: fx, fy, rot, span = x, y - d / 2 - .02, 0, w
    cols = max(1, int(span // 1.5))
    for k in range(int((h - 2.2) // 1.75)):
        for j in range(cols):
            off = (j - (cols - 1) / 2) * 1.5; lit = r.random() < (.6 if night else .25)
            p = (ox + fx, fy + off, 3.0 + k * 1.75) if side else (ox + fx + off, fy, 3.0 + k * 1.75)
            inst('win%d%d' % (lit, night), mk_window(lit, night), p, rot)
    c = r.choice(FLAGS); dr = (ox + fx, fy, 1.15) if side else (ox + fx, fy, 1.15)
    door = box(dr, (1.0, .1, 1.9) if not side else (.1, 1.0, 1.9), pbr((.3, .18, .1), rough=.6, scale=30, bump=.3), .1)
    aw = inst('awn%s' % (c,), mk_awning(c), (dr[0], dr[1], 2.45), rot)

def street(ox, y0, y1, seed, night, xs=(-3.6, 3.6)):
    r = random.Random(seed); y = y0
    while y < y1:
        d = r.uniform(3.2, 4.6)
        for x in xs:
            w, h = r.uniform(3.4, 4.6), r.uniform(5.5, 11); s = 1 if x > 0 else -1
            building(ox, x + s * w / 2, y + d / 2, w, d, h, r.choice(WALLS), s, night, r)
        y += d + .12
    for s in (-1, 1):
        box((ox + s * 3.15, (y0 + y1) / 2, .07), (.9, y1 - y0, .14), pbr((.7, .7, .72), rough=.8, scale=20, bump=.2))
        yy = y0 + 2
        while yy < y1:
            k = r.choice(['tree', 'lamp', 'bin', 'planter', 'bench', 'tree'])
            inst(k, {'tree': mk_tree, 'lamp': mk_lamp, 'bin': mk_bin, 'planter': mk_planter, 'bench': mk_bench}[k], (ox + s * 3.1, yy, .14), (math.pi / 2 * s) if k in ('bench', 'planter') else (0 if s < 0 else math.pi), r.uniform(.9, 1.1))
            yy += r.uniform(2.6, 4.2)
    yy = y0
    while yy < y1: inst('dash', mk_dash, (ox, yy, .012)); yy += 2.6
    for yy in range(int(y0) + 6, int(y1), 7): bunting(ox, yy, 5.2, -3.4, 3.4)

def backrow(ox, y, seed, night=True, w=26):
    r = random.Random(seed); x = -w / 2
    while x < w / 2:
        bw, h = r.uniform(3.0, 4.4), r.uniform(6, 12)
        building(ox, x + bw / 2, y + 2, bw, 4, h, r.choice(WALLS), 0, night, r); x += bw + .1

def ground(ox, wet=False):
    if wet: m = pbr((.06, .065, .09), rough=.42, scale=1.3, bump=.06, col2=(.03, .035, .06), rough2=.03)
    else: m = pbr((.36, .37, .43), rough=.9, scale=14, bump=.25, col2=(.3, .31, .37))
    box((ox, 10, -.05), (60, 70, .1), m)

def clouds(ox, seed):
    r = random.Random(seed)
    for i in range(7): inst('cloud', mk_cloud, (ox + r.uniform(-30, 30), r.uniform(45, 70), r.uniform(16, 34)), 0, r.uniform(1.2, 2.4))

def neon(body, loc, size, col):
    text(body, loc, size, mat(col, .3, 7), ext=.05)
    box((loc[0], loc[1] + .12, loc[2] + size * .36), (size * .62 * len(body) + .5, .1, size * 1.5), mat((.02, .02, .04), .4), .2)

def beam(parent, loc, r=1.9, h=4.6, strength=.9):
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r, radius2=.12, depth=h, location=(loc[0], loc[1], loc[2] - h / 2)); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(beam_mat((1, .8, .45), strength)); o.parent = parent
    o.visible_shadow = False; return o

RAIN = {}
def rain(ox, n=420, seed=1):
    r = random.Random(seed); RAIN[ox] = [(inst('drop', mk_drop, (0, 0, -300)), r.uniform(-6, 8), r.uniform(-2.2, 4.5), r.uniform(0, 10), r.uniform(.8, 1.2)) for i in range(n)]
    for o, *_ in RAIN[ox]: o.rotation_euler = (0, math.radians(8), 0); o.visible_shadow = False

# ---------- sets, 100 apart so the lights of one do not reach the next ----------
# 0: day street
ground(0); street(0, -6, 40, 1, False); box((0, 46, 8), (30, 2, 16), pbr((.5, .62, .9), 'brick', scale=2, bump=.4)); clouds(0, 3)
light((5, -6, 4), 200, (.7, .8, 1), 6, target=(0, 4, 1.5))
# 100: wall with a door and a sign
ground(100)
wall3 = box((100, 3.6, 5), (16, 1, 10), pbr((.95, .5, .32), 'brick', rough=.85, scale=2.2, bump=.5))
WALL3 = [pbr(c, 'brick', rough=.85, scale=2.2, bump=.5, col2=tuple(min(1, x * 1.12) for x in c)) for c in ((.95, .5, .32), (.3, .62, .9), (.6, .42, .85))]
box((100, 3.12, 1.45), (1.9, .12, 2.9), mat((.04, .04, .07), .6)); box((100, 3.1, 3.0), (2.3, .16, .2), mat((.9, .9, .88), .5))
for sx in (-1, 1):
    box((100 + 1.05 * sx, 3.1, 1.5), (.2, .16, 3.0), mat((.9, .9, .88), .5))
    for k in range(3): inst('win10', mk_window(True, False), (100 + 3.4 * sx, 3.08, 2.2 + k * 2.0), 0, 1.25)
    inst('planter', mk_planter, (100 + 2.3 * sx, 2.75, 0)); inst('lamp', mk_lamp, (100 + 5.2 * sx, 2.4, 0), 0 if sx < 0 else math.pi)
box((100, 3.1, 3.92), (5.6, .1, 1.75), mat((.03, .03, .07), .4), .2)
sign3 = text('SCHOOL', (100, 3.03, 4.12), .62, mat((1, 1, 1), .3, 1.6)); need3 = text('70+', (100, 3.03, 3.3), .62, mat(GOLD, .3, 2.2))
bunting(100, 3.0, 6.6, -6, 6, 17)
bar3 = empty((100, 0, -200))
for i in range(7): box((-2.4 + i * .8, 0, 1.05), (.8, .16, .3), mat((1, .12, .08) if i % 2 else (.95, .95, .95), .4), 0, bar3)
for sx in (-1, 1): box((2.95 * sx, 0, .6), (.2, .2, 1.2), mat((.2, .2, .25), .5), 0, bar3)
light((105, -5, 3), 150, (.7, .8, 1), 6, target=(100, 2, 1.5)); clouds(100, 4)
# 200: academy gate
ground(200)
W = pbr((.88, .86, .94), 'brick', rough=.8, scale=1.6, bump=.5, col2=(.8, .78, .9))
box((195.25, 4, 4.5), (6.5, .9, 9), W); box((204.75, 4, 4.5), (6.5, .9, 9), W); box((200, 4, 6.75), (3, .9, 4.5), W)
GM = pbr((1, .72, .1), rough=.3, scale=60, bump=.05, metal=1)
for sx in (-1, 1):
    box((200 + 1.75 * sx, 3.5, 2.3), (.5, .4, 4.6), mat((.95, .95, 1), .5), .1); ball((200 + 1.75 * sx, 3.5, 4.85), (.32, .32, .32), GM)
    box((200 + 3.4 * sx, 3.5, 4.2), (1.1, .06, 3.0), mat((.12, .15, .5), .6)); text('★', (200 + 3.4 * sx, 3.45, 4.4), .7, GM)
    inst('tree', mk_tree, (200 + 5.2 * sx, 2.6, 0), 0, 1.25); inst('planter', mk_planter, (200 + 3.3 * sx, 3.1, 0))
box((200, 3.5, 4.35), (4.0, .5, .3), mat((.95, .95, 1), .5), .1)
text('ACADEMY', (200, 3.5, 5.75), .52, GM); box((200, 3.56, 5.1), (3.3, .06, .78), mat((.03, .03, .07), .4), .3); text('RANK 50+', (200, 3.5, 4.9), .5, mat(GOLD, .3, 2.2))
bars = empty((200, 4, 4.3))
BM = pbr((.12, .12, .16), rough=.3, scale=80, bump=.05, metal=1)
for i in range(7): cyl((-1.26 + i * .42, 0, 2.2), .07, 4.4, BM, bars)
box((0, 0, .12), (3, .16, .16), BM, 0, bars)
street(200, 7, 30, 5, False); box((200, 34, 8), (30, 2, 16), pbr((.5, .62, .9), 'brick', scale=2, bump=.4)); clouds(200, 6)
light((205, -6, 3), 150, (.7, .8, 1), 6, target=(200, 2, 1.5))
broom = empty((0, 0, -200)); cyl((0, 0, .95), .035, 1.5, pbr((.75, .55, .3), rough=.7, scale=60, bump=.3), broom); box((0, 0, .14), (.5, .12, .28), pbr((.9, .72, .25), rough=.95, scale=200, bump=.6), .1, broom)
# 300: night street with the lamp post
ground(300, True); backrow(300, 5.5, 11)
PM = pbr((.1, .1, .13), rough=.35, scale=80, bump=.05, metal=1)
cyl((300, 0, .2), .13, .4, PM)
pole = empty((300, 0, .4)); PL = 5.2
cyl((0, 0, PL / 2), .085, PL, PM, pole); box((.25, 0, PL), (.8, .34, .26), mat((1, .85, .5), .3, 30), .2, pole)
light((.25, 0, PL - .35), 520, (1, .8, .5), .15, 'POINT', parent=pole); BEAM = beam(pole, (.25, 0, PL - .1))
toy = ball((0, 0, -200), (.13, .13, .13), mat((1, .2, .25), .25))
light((296, -7, 6), 150, (.45, .55, 1), 8, target=(302, 0, 1)); light((306, -5, 2), 70, (.6, .6, 1), 5, target=(302, 0, 1.2))
light((304.5, 4.6, 3.4), 220, (1, .2, .7), 3, target=(302.5, 0, 0)); light((298, 4.6, 3.4), 200, (.1, .8, 1), 3, target=(300.5, 0, 0))
neon('NOODLES', (304.4, 4.9, 3.1), .5, (1, .15, .6)); neon('RANK UP!', (297.6, 4.9, 3.5), .5, (.1, .85, 1)); neon('24H', (301.2, 4.9, 2.6), .45, (1, .8, .1))
for i, x in enumerate((296.2, 305.6)): inst('bin', mk_bin, (x, 3.6, 0)); inst('planter', mk_planter, (x + (1.6 if i == 0 else -1.6), 3.9, 0))
inst('bench', mk_bench, (303.4, 3.7, 0)); rain(300)
glow = light((0, 0, -200), 0, (1, .85, .5), .2, 'POINT')
# 400: the lamp keeper's corner
ground(400, True); backrow(400, 4, 23)
cyl((398.6, .8, 2.4), .085, 4.8, PM); box((398.85, .8, 4.8), (.8, .34, .26), mat((1, .85, .5), .3, 30), .2)
light((398.85, .8, 4.45), 500, (1, .8, .5), .15, 'POINT'); beam(None, (398.85, .8, 4.7), 1.8, 4.6)
staff = empty((0, 0, -200)); cyl((0, 0, 1.0), .03, 2.0, pbr((.3, .22, .15), rough=.7, scale=60, bump=.3), staff); box((0, 0, 2.08), (.2, .2, .24), mat((1, .7, .3), .3, 25), .2, staff)
light((-.2, -.45, 1.75), 110, (1, .7, .35), .1, 'POINT', parent=staff)
light((396, -6, 5), 160, (.5, .6, 1), 8, target=(400, 0, 1)); light((402.6, 3.2, 3.2), 180, (.6, .2, 1), 3, target=(400.5, 0, 0))
neon('LAMPS', (402.3, 3.4, 3.0), .5, (.7, .3, 1)); inst('bin', mk_bin, (402.2, 2.2, 0)); rain(400, seed=2)

sun = light((0, 0, 50), 3.0, (1, .95, .85), .02, 'SUN'); sun.rotation_euler = (math.radians(52), 0, math.radians(-32))
world = D.worlds.new('w'); sc.world = world; world.use_nodes = True; nt = world.node_tree; BG = nt.nodes['Background']
tcw = nt.nodes.new('ShaderNodeTexCoord'); sepw = nt.nodes.new('ShaderNodeSeparateXYZ')
SKY = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tcw.outputs['Generated'], sepw.inputs[0]); nt.links.new(sepw.outputs['Z'], SKY.inputs[0]); nt.links.new(SKY.outputs[0], BG.inputs[0])
SKY.color_ramp.elements[0].position = .0; SKY.color_ramp.elements[1].position = .55
cd = D.cameras.new('c'); cam = D.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam

def ease(t, a, b):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def shot(pos, target, lens, day):
    cam.location = pos; cd.lens = lens; cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    e = SKY.color_ramp.elements
    e[0].color, e[1].color = ((.95, .8, .7, 1), (.12, .42, 1, 1)) if day else ((.1, .05, .2, 1), (.005, .01, .04, 1))
    BG.inputs[1].default_value = .9 if day else .6
    sun.data.energy = 3.0 if day else 0
def shake(t, amp):
    r = random.Random(int(t * FPS)); cam.location.x += r.uniform(-amp, amp); cam.location.z += r.uniform(-amp, amp)
def rainfall(ox, t):
    for o, x, y, z, v in RAIN[ox]: o.location = (ox + x, y, (z - t * 13 * v) % 10)

HAND_X, HAND_Z = 1.5, 1.98                      # where Kip's raised left hand meets the pole, in the night set
TH_END = math.atan2(HAND_X, HAND_Z - .4)

def pose(t):
    for f in FIGS: f.park()
    for o in (bar3, broom, toy, staff, glow): o.location = (0, 0, -200)
    broom.rotation_euler = (0, 0, 0); glow.data.energy = 0; kip.rank('0'); pole.rotation_euler = (0, 0, 0)
    if t < 3.30:                                                         # 1 the crowd
        for i, f in enumerate(crowd):
            f.at(-2.0 + (i % 4) * 1.33 + .35 * math.sin(i * 2.1), 1.6 + (i // 4) * 3.0 + (i % 4) * .8 - t * .6).walk(t * 5.5 + i * 1.7)
        shot((0, -3.6 + t * .35, 1.25), (0, 6, 2.2), 32, True)
    elif t < 5.50:                                                       # 2 Kip, and the crowd steps away
        u = t - 3.30; k = ease(t, 3.5, 4.6)
        kip.at(0, 2.6 - u * .5).walk(u * 6, .4)
        for i, f in enumerate(crowd[:8]):
            sx = -1 if i % 2 else 1
            f.at(sx * (1.05 + (i // 2) * .28 + k * .55), 4.2 + (i // 2) * 2.2, sx * k * .9)
            f.head.rotation_euler[2] = -sx * k * .5
            if k < 1: f.walk(u * 9 + i, .3 * math.sin(k * math.pi))
        shot((0, -2.6 + u * .25, 1.55), (0, 2.4, 1.75), 42, True)
    elif t < 9.55:                                                       # 3 school, job, street
        i = 0 if t < 7.35 else 1 if t < 8.33 else 2; t0 = (5.50, 7.35, 8.33)[i]; u = t - t0
        sign3.data.body = ('SCHOOL', 'JOBS', 'THIS STREET')[i]; need3.data.body = ('70+', '50+', '30+')[i]
        wall3.data.materials[0] = WALL3[i]
        if i < 2:
            f = crowd[(9, 7)[i]]; f.at(100 - .1, -1.2 + u * 1.9, math.pi).walk(u * 8)
            g = crowd[(3, 8)[i]]; g.at(100 + 2.3, .4, math.radians(150)); g.head.rotation_euler[0] = .35
        else:
            bar3.location = (100, 1.3, 0); f = crowd[3]; f.at(100, -.1, math.pi); f.head.rotation_euler[0] = .4 * ease(t, 8.5, 9.0)
            crowd[0].at(100 - .5, 2.6 + u * .8, math.pi).walk(u * 7)
        shot((100, -7.4 + u * .25, 1.9), (100, 3, 2.75), 30, True)
    elif t < 12.05:                                                      # 4 the gate shuts
        u = t - 9.55; d = ease(t, 10.55, 10.9)
        bars.location.z = 4.3 - 4.3 * d + (.12 * math.sin((t - 10.9) * 30) * math.exp(-(t - 10.9) * 9) if t > 10.9 else 0)
        kip.at(200, .2 + min(u, 1.0) * 1.6, math.pi)
        if u < 1.0: kip.walk(u * 8)
        kip.head.rotation_euler[0] = .45 * ease(t, 11.1, 11.7); kip.armR.rotation_euler[0] = 1.5 * ease(t, 11.0, 11.4) * (1 - ease(t, 11.6, 12.0))
        for i, (x, y) in enumerate([(-.8, 5.5), (.7, 6.4), (0, 8)]):
            f = crowd[(10, 4, 9)[i]]; f.at(200 + x, y + u * 1.2, math.pi).walk(u * 7 + i)
        shot((200, -4.6 + u * .2, 1.9), (200, 4, 2.6), 32, True)
        if 10.9 < t < 11.15: shake(t, .03)
    elif t < 15.95:                                                      # 5 Vessa and the broom
        u = t - 12.05; bars.location.z = 0; g = ease(t, 12.35, 12.75); turn = ease(t, 14.2, 14.9)
        kip.at(199.05, 1.6, math.radians(50)); vessa.at(200.95 + turn * .3, 1.6, -math.radians(50) + turn * 1.6)
        vessa.armL.rotation_euler[0] = -1.35 * math.sin(g * math.pi) ** .6 if g < 1 else 0
        kip.armR.rotation_euler[0] = -1.1 * g; kip.head.rotation_euler[0] = .4 * ease(t, 13.3, 14.0)
        broom.location = (lerp(200.4, 199.65, g), 1.6 + .47 * (1 - g) - .47 * g * 0 - .47 * g, 0); broom.rotation_euler = (0, lerp(-.25, .12, g), 0)
        vessa.num.scale = (1 + .35 * ease(t, 14.6, 15.0),) * 3
        shot((200, -4.9 + u * .12, 1.5), (200, 1.6, 1.55), 36, True)
    elif t < 23.15:                                                      # 6-7 the lamp post
        th = lerp(0, .34, ease(t, 17.7, 19.85) ** 2) if t < 19.85 else lerp(.34, TH_END, ease(t, 19.85, 21.3) ** 1.5)
        if 17.7 <= t < 17.95: th += .04 * math.sin((t - 17.7) * 50) * (1 - (t - 17.7) / .25)
        pole.rotation_euler = (0, th, 0)
        kid.at(303.05, 0, 0); kid.head.rotation_euler[0] = -.5 * ease(t, 18.0, 18.5)
        kid.armL.rotation_euler[0] = kid.armR.rotation_euler[0] = math.pi * .95 * ease(t, 20.2, 20.8)
        if t < 18.0: toy.location = (303.05 + .35, -.45, .13 + .5 * abs(math.sin(t * 5)))
        else: toy.location = (303.4 + (t - 18.0) * .5, -.45 - (t - 18) * .2, .13)
        k = ease(t, 19.95, 21.2)
        if t >= 19.85:
            kip.at(lerp(296.5, 300 + HAND_X + .47, k), 0, (1 - k) * math.pi / 2); kip.num.location = (0, -.6, 2.42)
            if k < 1: kip.walk(t * 14, .8)
            kip.armL.rotation_euler[0] = math.pi * ease(t, 20.7, 21.25)
            kip.root.location.z -= .05 * math.sin(min(1, max(0, (t - 21.3) / .3)) * math.pi)
        if t < 19.85:
            shot((301.5, -7.6 + (t - 15.95) * .2, 1.1), (301.5, 0, 2.75), 30, False)
            if t > 17.7: shake(t, .02)
        elif t < 22.05:
            shot((301.8, -7.4, 1.3), (301.8, 0, 2.3), 34, False)
            if 21.3 < t < 21.6: shake(t, .05)
        else: shot((300.9, -3.9 + (t - 22.05) * .15, .75), (301.75, 0, 1.85), 36, False)
    elif t < 28.45 or (32.3 <= t):                                        # 8 the number; 10b Kip again
        pole.rotation_euler = (0, TH_END, 0)
        kip.at(300 + HAND_X + .47, 0, 0); kip.armL.rotation_euler[0] = math.pi
        kid.at(303.05, 0, 0); kid.head.rotation_euler[0] = -.5
        kip.num.location = (0, -.6, 2.42)
        on = (25.05 <= t < 25.2) or (25.4 <= t < 28.2) or (36.0 <= t < 36.25)
        if on:
            kip.rank('∞'); g = 1 if t > 36 else ease(t, 25.4, 26.2)
            kip.num.scale = (1.05 + .2 * g,) * 3
            glow.location = (301.97, -1.9, 1.9); glow.data.energy = 10 + 30 * g
        kip.head.rotation_euler[0] = -.3 * ease(t, 25.6, 26.4) * (1 - ease(t, 28.2, 28.4)) if t < 30 else 0
        if t < 30: shot((301.97, -4.5 + (t - 23.15) * .12, 1.7), (301.97, 0, 1.98), 44, False)
        else:
            kip.head.rotation_euler[2] = -.25 * (1 - ease(t, 32.6, 33.4))
            shot((301.6, -4.6 + (t - 32.3) * .2, 1.75), (301.97, 0, 1.95), 44, False)
    else:                                                                # 9-10a the lamp keeper
        tamsin.at(400.3, 0, -.25); staff.location = (400.3 + .5, -.12, 0)
        tamsin.head.rotation_euler[0] = -.12
        if t < 30.7: shot((400.1, -6.8 + (t - 28.45) * .5, 1.5), (399.9, 0, 2.0), 34, False)
        else: shot((400.2, -2.9 + (t - 30.7) * .15, 1.45), (400.3, 0, 1.55), 55, False)
    for f in FIGS:                                                       # numbers turn to the camera
        if f.num and f.root.location.z > -100:
            dx, dy = cam.location.x - f.root.location.x, cam.location.y - f.root.location.y
            f.num.rotation_euler = (math.pi / 2, 0, math.atan2(dx, -dy) - f.root.rotation_euler[2])


def on_frame(scene, *_):
    """Runs for every frame and for the sub-frames motion blur samples, kept inside the shot of the frame being rendered."""
    f = scene.frame_current; t0 = f / FPS; t = (f + scene.frame_subframe) / FPS
    for a_, b_ in zip(CUTS, CUTS[1:]):
        if a_ <= t0 + 1e-6 < b_: t = min(max(t, a_), b_ - 1e-3)
    pose(t); BEAM.hide_render = t >= 22.05                      # no haze over the close-ups
    if 15.95 <= t < 28.45 or t >= 32.3: rainfall(300, t)
    elif t >= 28.45: rainfall(400, t)
bpy.app.handlers.frame_change_pre.append(on_frame)

for fr in (LIST or range(F0, F1 + 1, STEP)):
    sc.frame_set(fr)
    sc.render.filepath = f'{OUT}/{fr:04d}.jpg'; bpy.ops.render.render(write_still=True)
    print('DONE', fr, flush=True)
