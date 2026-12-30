# Rank Zero, Part 1. Every frame is posed in code from the time in seconds, so any frame can be rendered alone.
# blender -b --factory-startup --python film.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT]
import bpy, sys, math, random
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
OUT, F0, F1 = a[0], int(a[1]), int(a[2])
STEP = int(a[3]) if len(a) > 3 else 1
SAMPLES = int(a[4]) if len(a) > 4 else 16
PCT = int(a[5]) if len(a) > 5 else 75
FPS, END = 24, 37.0
D = bpy.data
for o in list(D.objects): D.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
FONT = D.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
rnd = random.Random(7)

_m = {}
def mat(col, rough=.5, glow=0):
    k = (tuple(round(c, 3) for c in col), rough, glow)
    if k not in _m:
        m = D.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
        if glow: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = glow
        _m[k] = m
    return _m[k]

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

WHITE, INK = mat((.95, .95, .95), .3), mat((.01, .01, .015), .2)
RED, BLUE, GREEN, GOLD = (1, .16, .12), (.25, .65, 1), (.3, 1, .45), (1, .72, .1)
def rank_mat(r):
    if r in ('0',): return mat(RED, .3, 2.2)
    if r == '∞': return mat((1, .8, .25), .3, 3)
    n = int(r); return mat(BLUE if n < 50 else GREEN if n < 80 else GOLD, .3, 1.8)

class Fig:
    def __init__(s, skin, shirt, legs, rank=None, h=1.0, hood=None, eye_glow=0):
        s.h = h; s.root = empty(); s.root.scale = (h, h, h); e = s.root
        S, T, L = mat(skin, .55), mat(shirt, .5), mat(legs, .6)
        s.legL, s.legR = empty((-.17, 0, .52), e), empty((.17, 0, .52), e)
        for p in (s.legL, s.legR): box((0, 0, -.26), (.26, .30, .52), L, .25, p)
        box((0, 0, .86), (.70, .40, .72), T, .22, e)
        s.armL, s.armR = empty((-.47, 0, 1.19), e), empty((.47, 0, 1.19), e)
        for p in (s.armL, s.armR):
            box((0, 0, -.31), (.20, .24, .62), T, .35, p); ball((0, 0, -.67), (.12, .13, .12), S, p)
        s.head = empty((0, 0, 1.27), e)
        box((0, 0, .33), (.82, .70, .66), S, .38, s.head)
        ew = mat((1, .95, .8), .3, eye_glow) if eye_glow else WHITE
        for sx in (-1, 1):
            ball((.19 * sx, -.345, .36), (.075, .03, .13), ew, s.head); ball((.19 * sx, -.365, .34), (.045, .02, .08), INK, s.head)
        if hood:
            H = mat(hood, .85)
            hd = box((0, .02, .40), (1.02, .92, .90), H, .38, s.head)              # hood with an opening cut for the face
            cut = box((0, -.42, .31), (.74, .5, .56), H, .3, s.head); cut.hide_render = True; cut.display_type = 'WIRE'
            bo = hd.modifiers.new('o', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut
            box((0, .12, .80), (.84, .50, .76), H, .3, e)                          # cloak over the back
        s.num = text(rank or '', (0, 0, 2.30), .44, rank_mat(rank) if rank else WHITE, e) if rank else None
        s.plate = box((0, .16, -.05), (1, .56, .05), mat((.02, .02, .05), .5), .45, s.num) if rank else None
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
SHIRTS = [(.95, .55, .15), (.2, .7, .65), (.6, .35, .8), (.9, .3, .3), (.35, .6, .25), (.95, .8, .25), (.3, .45, .8), (.85, .45, .6)]
kip = Fig((1, .78, .56), (.12, .36, .95), (.13, .14, .2), '0')
vessa = Fig((.95, .68, .55), (.85, .08, .35), (.96, .96, .98), '91', 1.03)
tamsin = Fig((.7, .52, .4), (.2, .17, .26), (.15, .13, .18), None, .95, hood=(.24, .17, .33), eye_glow=1.5)
kid = Fig((1, .85, .7), (.98, .78, .2), (.3, .45, .8), '12', .66)
crowd = [Fig(SKINS[i % 5], SHIRTS[i % 8], [(.2, .2, .26), (.35, .28, .2), (.15, .2, .3)][i % 3], str(n), .9 + .02 * (i % 6))
         for i, n in enumerate([43, 67, 58, 36, 72, 49, 61, 55, 38, 74, 83, 66])]
FIGS = [kip, vessa, tamsin, kid] + crowd

# ---------- sets, 100 apart so the lights of one do not reach the next ----------
def buildings(ox, xs, y0, y1, seed, night=False):
    r = random.Random(seed); y = y0
    while y < y1:
        w, d, h = r.uniform(3, 4.6), r.uniform(3, 4.5), r.uniform(5, 11)
        for x in xs:
            col = r.choice([(.95, .62, .45), (.55, .75, .9), (.95, .85, .55), (.7, .6, .85), (.6, .85, .7), (.9, .55, .6)])
            sx = 1 if x > 0 else -1
            box((ox + x + sx * w / 2, y + d / 2, h / 2), (w, d, h), mat(col, .8))
            for k in range(int(h // 1.7)):
                if r.random() < .75:
                    box((ox + x - sx * .01, y + d / 2, 1.5 + k * 1.7), (.06, d * .5, .7), mat((1, .85, .5), .3, 2.2 if night else .7))
        y += d + .15

def backrow(ox, y, seed, night=True, w=26):
    r = random.Random(seed); x = -w / 2
    while x < w / 2:
        bw, h = r.uniform(2.6, 4.2), r.uniform(5, 12)
        col = r.choice([(.5, .45, .7), (.4, .55, .75), (.65, .45, .55), (.45, .6, .6)])
        box((ox + x + bw / 2, y + 2, h / 2), (bw, 4, h), mat(col, .8))
        for k in range(int(h // 1.6)):
            for j in (-1, 1):
                if r.random() < .6: box((ox + x + bw / 2 + j * bw * .22, y - .02, 1.5 + k * 1.6), (bw * .22, .06, .7), mat((1, .8, .45), .3, 2.2 if night else .7))
        x += bw + .1

def ground(ox, col): box((ox, 10, -.05), (60, 70, .1), mat(col, .85))

# 0: day street
ground(0, (.42, .43, .5)); box((0, 14, .005), (5.2, 60, .02), mat((.3, .31, .38), .8))
buildings(0, (-3.4, 3.4), -4, 40, 1); box((0, 46, 8), (30, 2, 16), mat((.6, .7, .9), .8))
light((-6, -8, 9), 500, (1, .95, .85), 8, target=(0, 6, 1)); light((5, -6, 4), 250, (.7, .8, 1), 6, target=(0, 4, 1.5))
# 100: wall with a door and a sign
ground(100, (.42, .43, .5))
wall3 = box((100, 3.6, 5), (16, 1, 10), mat((.95, .62, .45), .8))
box((100, 3.12, 1.45), (1.9, .12, 2.9), mat((.05, .05, .08), .6))
box((100, 3.1, 3.82), (5.6, .1, 1.75), mat((.03, .03, .07), .5), .2)
sign3 = text('SCHOOL', (100, 3.03, 4.02), .62, mat((1, 1, 1), .3, 1.6)); need3 = text('70+', (100, 3.03, 3.2), .62, mat(GOLD, .3, 2))
bar3 = empty((100, 0, -200))
for i in range(7): box((-2.4 + i * .8, 0, 1.05), (.8, .16, .3), mat((1, .15, .1) if i % 2 else (.95, .95, .95), .5), 0, bar3)
for sx in (-1, 1): box((2.95 * sx, 0, .6), (.2, .2, 1.2), mat((.2, .2, .25), .6), 0, bar3)
light((96, -8, 7), 350, (1, .95, .85), 8, target=(100, 3, 2)); light((105, -5, 3), 150, (.7, .8, 1), 6, target=(100, 2, 1.5))
# 200: academy gate
ground(200, (.45, .44, .5))
W = mat((.86, .84, .92), .8)
box((195.25, 4, 4.5), (6.5, .9, 9), W); box((204.75, 4, 4.5), (6.5, .9, 9), W); box((200, 4, 6.75), (3, .9, 4.5), W)
text('ACADEMY', (200, 3.5, 5.6), .52, mat((.15, .15, .3), .4)); box((200, 3.56, 5.0), (3.3, .06, .78), mat((.03, .03, .07), .5), .3); text('RANK 50+', (200, 3.5, 4.8), .5, mat(GOLD, .3, 2))
bars = empty((200, 4, 4.3))
for i in range(7): cyl((-1.26 + i * .42, 0, 2.2), .07, 4.4, mat((.12, .12, .16), .35), bars)
box((0, 0, .12), (3, .16, .16), mat((.12, .12, .16), .35), 0, bars)
buildings(200, (-3.6, 3.6), 7, 30, 5); box((200, 34, 8), (30, 2, 16), mat((.6, .7, .9), .8))
light((194, -8, 9), 350, (1, .95, .85), 8, target=(200, 3, 2)); light((205, -6, 3), 150, (.7, .8, 1), 6, target=(200, 2, 1.5))
light((200, 9, 7), 300, (1, .95, .85), 6, target=(200, 9, 0))
broom = empty((0, 0, -200)); cyl((0, 0, .95), .035, 1.5, mat((.75, .55, .3), .6), broom); box((0, 0, .14), (.5, .12, .28), mat((.9, .75, .3), .9), .1, broom)
# 300: night street with the lamp post
ground(300, (.2, .21, .3)); backrow(300, 5.5, 11)
cyl((300, 0, .2), .13, .4, mat((.1, .1, .13), .4))
pole = empty((300, 0, .4)); PL = 5.2
cyl((0, 0, PL / 2), .085, PL, mat((.1, .1, .13), .4), pole); box((.25, 0, PL), (.8, .34, .26), mat((1, .85, .5), .3, 30), .2, pole)
light((.25, 0, PL - .35), 900, (1, .8, .5), .15, 'POINT', parent=pole)
toy = ball((0, 0, -200), (.13, .13, .13), mat((1, .25, .3), .4))
light((296, -7, 6), 260, (.5, .6, 1), 8, target=(302, 0, 1)); light((306, -5, 2), 120, (.6, .6, 1), 5, target=(302, 0, 1.2))
glow = light((0, 0, -200), 0, (1, .85, .5), .2, 'POINT')
# 400: the lamp keeper's corner
ground(400, (.2, .21, .3)); backrow(400, 4, 23)
cyl((398.6, .8, 2.4), .085, 4.8, mat((.1, .1, .13), .4)); box((398.85, .8, 4.8), (.8, .34, .26), mat((1, .85, .5), .3, 30), .2)
light((398.85, .8, 4.45), 500, (1, .8, .5), .15, 'POINT')
staff = empty((0, 0, -200)); cyl((0, 0, 1.0), .03, 2.0, mat((.3, .22, .15), .6), staff); box((0, 0, 2.08), (.2, .2, .24), mat((1, .7, .3), .3, 25), .2, staff)
light((-.2, -.45, 1.75), 110, (1, .7, .35), .1, 'POINT', parent=staff)
light((396, -6, 5), 160, (.5, .6, 1), 8, target=(400, 0, 1))

sun = light((0, 0, 50), 2.2, (1, .96, .9), .03, 'SUN'); sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
world = D.worlds.new('w'); sc.world = world; world.use_nodes = True; BG = world.node_tree.nodes['Background']
cd = D.cameras.new('c'); cam = D.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam

def ease(t, a, b):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def shot(pos, target, lens, day):
    cam.location = pos; cd.lens = lens; cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    BG.inputs[0].default_value = (.45, .68, 1, 1) if day else (.015, .02, .07, 1); BG.inputs[1].default_value = .55 if day else .5
    sun.data.energy = 2.6 if day else 0
def shake(t, amp):
    r = random.Random(int(t * FPS)); cam.location.x += r.uniform(-amp, amp); cam.location.z += r.uniform(-amp, amp)

HAND_X, HAND_Z = 1.5, 1.98                      # where Kip's raised left hand meets the pole, in the night set
TH_END = math.atan2(HAND_X, HAND_Z - .4)

def pose(t):
    for f in FIGS: f.park()
    for o in (bar3, broom, toy, staff, glow): o.location = (0, 0, -200)
    broom.rotation_euler = (0, 0, 0); glow.data.energy = 0; kip.rank('0'); pole.rotation_euler = (0, 0, 0)
    if t < 3.30:                                                         # 1 the crowd
        for i, f in enumerate(crowd):
            f.at(-2.0 + (i % 4) * 1.33 + .35 * math.sin(i * 2.1), 3.5 + (i // 4) * 3.4 + (i % 4) * .9 - t * 1.1).walk(t * 7 + i * 1.7)
        shot((0, -3.6 + t * .35, 1.25), (0, 6, 2.2), 32, True)
    elif t < 5.50:                                                       # 2 Kip, and the crowd steps away
        u = t - 3.30; k = ease(t, 3.5, 4.6)
        kip.at(0, 2.6 - u * .5).walk(u * 6, .4)
        for i, f in enumerate(crowd[:8]):
            sx = -1 if i % 2 else 1
            f.at(sx * (1.05 + (i // 2) * .28 + k * 1.15), 3.4 + (i // 2) * 1.5, sx * k * .9)
            f.head.rotation_euler[2] = -sx * k * .5
            if k < 1: f.walk(u * 9 + i, .3 * math.sin(k * math.pi))
        shot((0, -2.6 + u * .25, 1.55), (0, 2.4, 1.75), 42, True)
    elif t < 9.55:                                                       # 3 school, job, street
        i = 0 if t < 7.35 else 1 if t < 8.33 else 2; t0 = (5.50, 7.35, 8.33)[i]; u = t - t0
        sign3.data.body = ('SCHOOL', 'JOBS', 'THIS STREET')[i]; need3.data.body = ('70+', '50+', '30+')[i]
        wall3.data.materials[0] = mat(((.95, .62, .45), (.5, .72, .9), (.62, .5, .8))[i], .8)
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
            kip.num.scale = (1.25 + .25 * g,) * 3
            glow.location = (301.97, -1.9, 1.9); glow.data.energy = 20 + 70 * g
        kip.head.rotation_euler[0] = -.3 * ease(t, 25.6, 26.4) * (1 - ease(t, 28.2, 28.4)) if t < 30 else 0
        if t < 30: shot((301.97, -3.6 + (t - 23.15) * .1, 1.7), (301.97, 0, 2.1), 50, False)
        else:
            kip.head.rotation_euler[2] = -.25 * (1 - ease(t, 32.6, 33.4))
            shot((301.6, -3.9 + (t - 32.3) * .18, 1.75), (301.97, 0, 2.05), 48, False)
    else:                                                                # 9-10a the lamp keeper
        tamsin.at(400.3, 0, -.25); staff.location = (400.3 + .5, -.12, 0)
        tamsin.head.rotation_euler[0] = -.12
        if t < 30.7: shot((400.1, -6.8 + (t - 28.45) * .5, 1.5), (399.9, 0, 2.0), 34, False)
        else: shot((400.2, -2.9 + (t - 30.7) * .15, 1.45), (400.3, 0, 1.55), 55, False)
    for f in FIGS:                                                       # numbers turn to the camera
        if f.num and f.root.location.z > -100:
            dx, dy = cam.location.x - f.root.location.x, cam.location.y - f.root.location.y
            f.num.rotation_euler = (math.pi / 2, 0, math.atan2(dx, -dy) - f.root.rotation_euler[2])

for fr in range(F0, F1 + 1, STEP):
    pose(fr / FPS); sc.frame_set(fr)
    sc.render.filepath = f'{OUT}/{fr:04d}.jpg'; bpy.ops.render.render(write_still=True)
    print('DONE', fr, flush=True)
