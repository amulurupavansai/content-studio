# My Dad Is A Wall. blender -b --factory-startup --python wall.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os, sys, math
HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE_)
from timeline import CUTS, END, WORDS
def ground(x, y): return 0.0
exec(open(os.path.join(os.path.dirname(os.path.dirname(HERE_)), 'kit.py'), encoding='utf-8').read())
def W_at(s, n=1): return [a for x, a, b in WORDS if x.lower().strip('.,?!') == s][n - 1]
MOODS['harbor'] = (4.4, (1, .90, .74), (40, -46), (.62, .84, 1), (.20, .52, .95), (.03, .17, .60), .8, (.55, .76, .98), 420, .4, 0, (.7, .84, 1, .16))
MOODS['gale'] = (1.25, (.62, .80, 1), (36, -34), (.20, .34, .40), (.08, .15, .22), (.02, .04, .09), .95, (.16, .27, .33), 210, 4.5, 0, (.16, .24, .30, .12))
MOODS['after'] = (4.3, (1, .72, .42), (20, -50), (1, .76, .46), (.62, .58, .74), (.13, .26, .62), .85, (1, .74, .55), 380, 1.5, 0, (1, .72, .55, .16))
clouds(30)

# ---------- ground, sea, wall ----------
def cobble():
    m = D.materials.new('cob'); s = NT(m); v = s.obj(); vo = s.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); s.link(v, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 1.9; v2 = s.n('TexVoronoi'); s.link(v, v2.inputs['Vector']); v2.inputs['Scale'].default_value = 1.9
    n = s.noise(v, 7, 5); h = s.ramp(vo.outputs[0], [(.0, (0, 0, 0)), (.11, (1, 1, 1))]); c = s.mix(s.xyz(v2.outputs['Color'])[0], (.20, .19, .21), (.44, .39, .34)); c = s.mix(h, (.06, .06, .07), s.mix(n, dk((.5, .5, .5), .5), c)); s.base(c)
    w_ = s.n('Value'); w_.outputs[0].default_value = 0; r_ = s.math('SUBTRACT', .85, s.math('MULTIPLY', w_.outputs[0], s.math('ADD', .45, s.math('MULTIPLY', n, .5)))); s.link(r_, s.b.inputs['Roughness']); s.bump(s.math('ADD', h, s.math('MULTIPLY', n, .25)), .6, .06); return m, w_
COB, WET = cobble(); box((0, -20, -.5), (90, 53, 1), COB, 0)
def watermat(deep=(.01, .13, .17), light_=(.10, .46, .46), foam=True):
    m = D.materials.new('water'); s = NT(m); v = s.obj(); mv = s.n('Mapping'); s.link(v, mv.inputs[0]); n = s.noise(mv.outputs[0], .35, 8, .62); n2 = s.noise(mv.outputs[0], 1.6, 6, .6)
    a_ = s.n('Attribute'); a_.attribute_name = 'cav'; k = a_.outputs['Fac']
    f = s.ramp(s.math('ADD', k if foam else 0.0, s.math('MULTIPLY', s.math('SUBTRACT', n2, .5), 1.1)), [(.60, (0, 0, 0)), (.78, (1, 1, 1))]); c = s.mix(s.math('ADD', s.math('MULTIPLY', n, .7), s.math('MULTIPLY', k, .5)), deep, light_); c = s.mix(f, c, (.90, .96, .97)); 
    if foam:
        m2 = s.n('Mapping'); s.link(v, m2.inputs[0]); m2.inputs['Scale'].default_value = (.95, .16, .16); q_ = s.noise(m2.outputs[0], 1.5, 7, .62); ve = s.ramp(q_, [(.47, (0, 0, 0)), (.515, (1, 1, 1)), (.56, (0, 0, 0))]); zz = s.xyz(v)[2]; up = s.ramp(s.math('DIVIDE', zz, 24), [(.15, (0, 0, 0)), (.85, (1, 1, 1))])
        c = s.mix(s.math('MULTIPLY', up, .55), c, (.10, .58, .54)); c = s.mix(s.math('MULTIPLY', ve, .75), c, (.62, .88, .88)); f = s.math('MAXIMUM', f, s.math('MULTIPLY', ve, .45))
    s.base(c)
    s.link(s.ramp(f, [(0, (.07, .07, .07)), (1, (.7, .7, .7))]), s.b.inputs['Roughness']); s.link(s.mix(f, dk(light_, .55), (.45, .55, .58)), s.b.inputs['Emission Color']); s.b.inputs['Emission Strength'].default_value = .22; s.bump(s.math('ADD', n, s.math('MULTIPLY', n2, .35)), .7, .35); return m, mv
SEAM, SEAV = watermat((.006, .08, .11), (.05, .27, .29), foam=False); box((0, 190, 2.2), (700, 365, 1), SEAM, 0)
LIME = rockmat((.46, .45, .46), (.14, .26, .10), 1.5)
def _wall():
    r = random.Random(3); L = []
    for j in range(7):
        z = .36 + j * .70; x = -27 + (j % 2) * .8
        while x < 27:
            w_ = r.uniform(1.15, 1.9); c = x + w_ / 2
            if not (abs(c) < 1.15 + w_ * .28 and z < 3.3): L.append(((c, 6.2 + r.uniform(-.07, .07), z), (w_ - .05, 1.25, .66), (r.uniform(-.015, .015), 0, r.uniform(-.02, .02))))
            x += w_
    boxes(L, LIME, .07); box((0, 6.35, 2.3), (56, .9, 4.6), rockmat((.25, .25, .26), None, 2), 0) if False else None
    boxes([((-26 + i * 2.05, 6.2, 5.06), (2.0, 1.6, .24), None) for i in range(27)], LIME, .05)
    boxes([((sx * (1.55 + .2 * (k % 2)), 6.25, .4 + k * .62), (.75, 1.2, .60), (0, 0, .04 * sx)) for sx in (-1, 1) for k in range(5)] + [((x, 6.25, 3.42), (1.0, 1.2, .55), (0, .03 * x, 0)) for x in (-.9, 0, .9)], LIME, .08)
_wall(); BACKW = box((0, 6.75, 1.7), (2.6, .5, 3.6), rockmat((.20, .20, .21), None, 2), .02)          # dark filling behind Dad
PLUG = [box((0, 0, -900), (.95, 1.0, .62), LIME, .1) for _ in range(12)]; PLP = [((i % 3 - 1) * .98, 6.15, .38 + (i // 3) * .74) for i in range(12)]
def plug(): [(setattr(o, 'location', p), setattr(o, 'rotation_euler', (0, 0, 0)), setattr(o, 'scale', (1, 1, 1))) for o, p in zip(PLUG, PLP)]
FLOOD = box((0, 0, -900), (1, 1, 1), SEAM, .2)

# ---------- street ----------
HS = [prop(_house(k, floors=1 + k % 2)) for k in range(5)]
for i, y in enumerate((-31, -24.5, -18, -11.5, -5, 1.2)): put(HS[i % 5], (-7.4, y, 0), pi / 2); put(HS[(i + 2) % 5], (7.4, y, 0), -pi / 2)
def _church():
    P = plaster((.86, .84, .78)); box((0, 0, 4.6), (3.2, 3.2, 9.2), P, .02); [box((sx * 1.6, sy * 1.6, 4.6), (.35, .35, 9.3), STONE, .1) for sx in (-1, 1) for sy in (-1, 1)]; box((0, 0, 9.3), (3.8, 3.8, .35), DARKW, .1); cyl((0, 0, 11.3), 2.5, 3.9, mat((.16, .30, .32), .6), None, .03, 4, rot=(0, 0, pi / 4))
    box((0, -1.62, 7.6), (1.3, .15, 1.8), mat((.03, .03, .05), .8), .2); box((0, -1.63, 1.3), (1.3, .2, 2.5), DARKW, .1); box((0, -1.63, 4.6), (.8, .12, 1.3), WINM, .2); box((0, 0, 13.6), (.10, .10, .9), BRASS, .1); box((0, 0, 13.7), (.5, .10, .10), BRASS, .1)
put(prop(_church), (-5.9, 3.0, 0)); CB = put(prop(_bell_ := (lambda: (cyl((0, 0, -.5), .5, .7, BRASS, None, .3), ball((0, 0, -.15), (.3, .3, .18), BRASS)))), (-5.9, 1.25, 8.35))
BAR = prop(_barrel); [put(BAR, p) for p in ((-3.7, 2.9, 0), (-4.3, 3.6, 0), (3.9, 3.4, 0))]
def _post(): cyl((0, 0, 1.55), .07, 3.1, IRON, n=12); cyl((0, 0, .15), .17, .3, IRON, n=12); box((0, 0, 3.15), (.5, .5, .08), IRON, .2)
# ---------- people ----------
def _tree_of(o): L = [o]; [L.extend(_tree_of(c)) for c in o.children]; return L
def petrifiable(f):
    """Gives a figure its own materials that turn to stone below a height. petr(f, z): z = -1 none, 9 all."""
    k = {}; f.V = []
    for o in _tree_of(f.root):
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if m not in k:
                q = m.copy(); k[m] = q; s = NT(q); b = s.b; inp = b.inputs['Base Color']; src = inp.links[0].from_socket if inp.links else None; col_ = tuple(inp.default_value)[:3]
                g = s.n('NewGeometry').outputs['Position']; z = s.xyz(g)[2]; n = s.noise(s.obj(), 5, 6, .62); H = s.n('Value'); H.outputs[0].default_value = -1; f.V.append(H)
                d = s.math('SUBTRACT', H.outputs[0], s.math('ADD', z, s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .35))); c = s.ramp(d, [(0, (0, 0, 0)), (.03, (1, 1, 1))]); e = s.ramp(d, [(0, (0, 0, 0)), (.03, (1, 1, 1)), (.10, (0, 0, 0))])
                bw = s.n('RGBToBW'); (s.link(src, bw.inputs[0]) if src else setattr(bw.inputs[0], 'default_value', (*col_, 1))); gr = s.math('ADD', s.math('MULTIPLY', bw.outputs[0], .42), s.math('MULTIPLY', n, .22)); cc = s.n('CombineXYZ'); [s.link(gr, cc.inputs[i]) for i in range(3)]
                s.link(s.mix(c, src or col_, cc.outputs[0]), inp); s.link(s.mix(c, (.5, .5, .5), (.92, .92, .92)), b.inputs['Roughness'])
                s.b.inputs['Emission Color'].default_value = (.55, .85, 1, 1); s.link(s.math('MULTIPLY', e, .75), b.inputs['Emission Strength'])
                if m is f.hm: f.im = next(x for x in q.node_tree.nodes if x.type == 'TEX_IMAGE'); f.hm = q
            sl.material = k[m]
    return f
def petr(f, z): [setattr(v.outputs[0], 'default_value', z) for v in f.V]; return f
def coat(f, c, L=1.0, m=None): return box((0, 0, .36 - .26 * L), (.86, .58, .60 * L), m or cloth(c, .8), .18, f.body, .9)
dad = Toon((.88, .62, .45), (.35, .22, .10), (.16, .09, .05), cloth((.30, .17, .08)), cloth((.14, .17, .24)), leather((.12, .08, .06)), 1.5); coat(dad, (.30, .17, .08)); hair_flat((.20, .11, .05), dad.head); beard_((.20, .11, .05), dad.head, .22)
BTN = cyl((0, -.335, .30), .075, .05, BRASS, dad.body, rot=(pi / 2, 0, 0)); cyl((0, -.335, .55), .06, .05, BRASS, dad.body, rot=(pi / 2, 0, 0)); petrifiable(dad)
tavi = Toon((.72, .46, .30), (.28, .55, .22), (.08, .05, .04), cloth((.10, .50, .24)), cloth((.20, .22, .32)), mat((.95, .72, .10), .3), .96); coat(tavi, (.12, .58, .28), 1.15, mat((.10, .52, .24), .28)); hair_flat((.07, .04, .03), tavi.head, long=True)
_h = mat((.12, .58, .28), .28); box((0, .0, .735), (1.16, 1.06, .07), _h, .4, tavi.head); box((0, .02, .88), (.84, .74, .28), _h, .35, tavi.head, .8); petrifiable(tavi)
baker = Toon((.95, .74, .62), (.25, .35, .55), (.45, .28, .12), cloth((.92, .90, .86)), cloth((.45, .45, .50)), leather((.25, .16, .10)), 1.15); coat(baker, (.95, .94, .90), 1.2); cyl((0, .03, .84), .40, .30, WHITE, baker.head); ball((0, .03, 1.06), (.50, .50, .26), WHITE, baker.head); beard_((.45, .28, .12), baker.head, .12)
mayor = Toon((.90, .66, .54), (.30, .25, .45), (.65, .63, .60), cloth((.12, .11, .20)), cloth((.10, .10, .14)), leather((.05, .05, .06)), 1.12); coat(mayor, (.12, .11, .20), 1.2); cyl((0, .02, .74), .56, .05, mat((.04, .04, .06), .4), mayor.head); cyl((0, .02, 1.05), .36, .60, mat((.04, .04, .06), .4), mayor.head, .39); torus((0, .02, .82), .37, .035, mat((.65, .08, .10), .5), mayor.head); box((0, -.02, .34), (.90, .64, .15), mat((.72, .10, .10), .5), .3, mayor.body, rot=(0, .75, 0)); beard_((.72, .70, .68), mayor.head, .16)
_sk = [(.95, .76, .64), (.60, .38, .25), (.84, .60, .44), (.45, .28, .18), (.92, .70, .55), (.76, .52, .36), (.97, .80, .70), (.55, .34, .22)]; _cl = [(.70, .16, .14), (.14, .36, .62), (.86, .56, .10), (.46, .18, .44), (.14, .48, .44), (.74, .36, .16), (.30, .34, .60), (.58, .62, .22)]; _hr = [(.12, .07, .04), (.06, .04, .03), (.55, .30, .10), (.62, .60, .58), (.30, .14, .06), (.08, .05, .05), (.78, .58, .26), (.05, .04, .04)]
folk = []
for i in range(8):
    f = Toon(_sk[i], (.3, .4, .3), dk(_hr[i], .8), knit(_cl[i]) if i % 2 else cloth(_cl[i]), cloth(dk(_cl[(i + 3) % 8], .4)), leather((.18, .11, .07)), (1.1, .98, 1.16, 1.02, .9, 1.12, .84, 1.06)[i]); coat(f, _cl[(i + 1) % 8], .9) if i in (1, 3, 6) else None
    hair_flat(_hr[i], f.head, bun=i in (1, 4), long=i in (3, 6)) if i % 2 or i == 6 or i == 4 else hair_spiky(_hr[i], f.head, 20 + i, 18, .7); folk.append(f)
lamp = Toon((.16, .18, .20), (1, .75, .25), (.75, .78, .80), IRON, IRON, IRON, .95)
for o in [c for p in lamp.legs for c in _tree_of(p)]: o.hide_render = True
LPOST = put(prop(_post), (0, 0, -900)); _c = cyl((0, 0, .76), .46, .22, IRON, lamp.head, .12); FIGS += [dad, tavi, baker, mayor, lamp] + folk
# Uncle Pete, a couch with a moustache
PETE = empty((0, 0, -900)); PC = (.56, .20, .12); _v = cloth(PC, .6); _v2 = cloth(dk(PC, 1.25), .6)
PHM, PIM = headmat(PC, 1.25, 1.05, 1.02); PB = box((0, .42, 1.02), (2.5, .46, 1.45), PHM, .28, PETE, seg=5)
for v in PB.data.vertices: v.co.z += 1.02
PB.location.z = 0
box((0, -.12, .34), (2.5, 1.25, .42), _v, .25, PETE); [box((.58 * sx, -.20, .62), (1.12, 1.05, .26), _v2, .4, PETE) for sx in (-1, 1)]; [box((1.36 * sx, -.08, .62), (.42, 1.30, .92), _v, .4, PETE, seg=5) for sx in (-1, 1)]; [cyl((1.36 * sx, -.74, .88), .20, .06, _v2, PETE, rot=(pi / 2, 0, 0)) for sx in (-1, 1)]; [cyl((1.2 * sx, -.55 + 1.0 * k, .07), .08, .16, DARKW, PETE) for sx in (-1, 1) for k in (0, 1)]
MOUS = remesh([ball((sx * (.10 + .11 * i), -.02 * i, -.012 * i * i + .02), (.11, .07, .085 - .014 * i), INKM, seg=12) for sx in (-1, 1) for i in range(4)], hairmat((.22, .10, .05)), PETE, .015, 2); MOUS.location = (0, .14, .90)
def pete(x, y, rot, name, blink=False): PETE.location = (x, y, 0); PETE.rotation_euler = (0, 0, rot); PIM.image = face(name, (.42, .30, .12), (.22, .10, .05), blink)
CAT = empty((0, 0, -900), None); _cm = mat((.92, .56, .20), .8); box((0, 0, .16), (.24, .46, .24), _cm, .4, CAT); CATH = empty((0, -.24, .32), CAT); box((0, 0, 0), (.28, .24, .24), _cm, .35, CATH); [cyl((.08 * sx, .02, .16), .06, .12, _cm, CATH, .005, 4) for sx in (-1, 1)]; [ball((.065 * sx, -.12, .02), (.026, .015, .038), INKM, CATH, 10) for sx in (-1, 1)]; cyl((0, -.13, -.03), .018, .02, mat((1, .4, .45), .5), CATH, n=8, rot=(pi / 2, 0, 0)); CATT = empty((0, .22, .2), CAT); cyl((0, .14, .10), .04, .34, _cm, CATT, .025, 10, rot=(-.9, 0, 0)); CATP = [box((.07 * sx, -.20, .04), (.08, .12, .12), _cm, .4, CAT) for sx in (-1, 1)]
GULL = empty((0, 0, -900)); ball((0, 0, .15), (.12, .21, .12), WHITE, GULL); ball((0, -.15, .30), (.085, .09, .085), WHITE, GULL, 14); cyl((0, -.27, .29), .026, .12, mat((1, .66, .10), .4), GULL, .004, 8, rot=(pi / 2, 0, 0)); [ball((.055 * sx, -.20, .32), (.014, .014, .018), INKM, GULL, 8) for sx in (-1, 1)]; [box((.11 * sx, .05, .17), (.04, .34, .13), mat((.55, .58, .62), .7), .4, GULL) for sx in (-1, 1)]; [cyl((.05 * sx, 0, .03), .012, .10, mat((1, .6, .1), .5), GULL, n=6) for sx in (-1, 1)]
# ---------- cracks that grow, water, rain ----------
CRM = mat((.012, .012, .015), .9)
def crackline(pts, w_=.028, branches=4, seed=1, parent=None):
    r = random.Random(seed); L = [pts] + [[pts[i], tuple(a + b for a, b in zip(pts[i], (r.uniform(-.28, .28), 0, r.uniform(-.28, .28)))), tuple(a + b for a, b in zip(pts[i], (r.uniform(-.5, .5), 0, r.uniform(-.5, .5))))] for i in [r.randrange(1, len(pts) - 1) for _ in range(branches)]]
    c = D.curves.new('cr', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = w_; c.bevel_resolution = 1; c.materials.append(CRM)
    for j, P in enumerate(L):
        s = c.splines.new('POLY'); s.points.add(len(P) - 1)
        for i, (q, p) in enumerate(zip(s.points, P)): q.co = (*p, 1); q.radius = (.35 + .65 * math.sin(pi * min(1, (i + .6) / len(P)))) * (1 if j == 0 else .5)
    o = col(D.objects.new('cr', c)); o.parent = parent; return o
def jag(a, b, n=14, amp=.16, seed=1): r = random.Random(seed); return [(lerp(a[0], b[0], i / n) + r.uniform(-amp, amp) * (0 < i < n), a[1], lerp(a[2], b[2], i / n) + r.uniform(-amp, amp) * (0 < i < n)) for i in range(n + 1)]
CRW = crackline(jag((-2.9, 5.53, 4.5), (-.62, 5.53, 1.9), 12, .2, 4), .04, 5, 5); CRB = crackline(jag((-.42, -.31, .52), (.40, -.31, .12), 10, .06, 2), .016, 4, 3, dad.body); CRF = crackline(jag((-.30, -.362, .62), (.24, -.362, .08), 9, .05, 6), .013, 2, 8, dad.head); CRW2 = crackline(jag((.62, 5.53, 2.4), (3.2, 5.53, 4.6), 12, .2, 9), .04, 5, 12)
def grow(o, k): o.data.bevel_factor_end = max(0, min(1, k)); o.hide_render = k <= 0
WATM = mat((.62, .86, .92), .04); DROP = [ball((0, 0, -900), (1, 1, 1), WATM, seg=10)]; DROP += [put(DROP[0].data, (0, 0, -900)) for _ in range(219)]
JET = cyl((0, 0, -900), .05, 1, WATM, None, .16, 16)
_burst = burst
def burst(objs, t, t0, c, *k, **kw):
    dust = objs and objs[0] in DUST
    if dust and abs(c[0] + 1.62) > .01: return
    _burst(objs, t, t0, c, *k, **kw); r = random.Random(77)
    for o in objs:
        d = Vector((r.uniform(-.55, .55), r.uniform(-.1, .1), r.uniform(-.55, .55)))
        if o.location.z > -500: o.location += d; o.location.z = max(.04, o.location.z)
def jet(t, t0, p, n=110, L=2.6, sp=7.0, k=1.0):
    u = t - t0
    if u < 0: return
    r = random.Random(5); 
    for o in DROP[:n]:
        ph, a, b, v, s_ = r.random(), r.gauss(0, .10), r.gauss(.02, .09), r.uniform(.75, 1.1) * sp, r.uniform(.012, .040) * (1 + .5 * (k > 1)); q = (u * 1.9 + ph) % 1 * .55
        if u * 1.9 + ph < 1 and q > u: continue
        o.location = (p[0] + .35 * (k > 1) * a * 10 + a * v * q, p[1] - v * q, max(.02, p[2] + b * v * q - 4.9 * q * q)); o.scale = (s_, s_ * 3.4, s_)
FOAM = [put(rockmesh((1, .8, .6), 40 + i, box_=.0, amp=.3, freq=2.2, sub=3), (0, 0, -900)) for i in range(4)]; _fm = mat((.90, .96, .97), .7, .12); [o.data.materials.append(_fm) for o in FOAM]; FOAM += [put(FOAM[i % 4].data, (0, 0, -900)) for i in range(30)]
def WAVEF(t, v):                                                            # churning foam on the front and sides of the flood
    r = random.Random(12)
    for i, o in enumerate(FOAM):
        a_, ph = r.uniform(-1, 1), r.uniform(0, 6); w_ = (2.2 + 5 * min(1, v)) / 2; fy = 6 - min(9, 9 * v); y = fy + r.uniform(-.25, .9) if i < 20 else r.uniform(fy, 5.4); x = a_ * w_ if i < 20 else (1 if a_ > 0 else -1) * w_ * r.uniform(.85, 1.02)
        o.location = (x, y, .35 + .35 * r.random() + .12 * math.sin(t * 14 + ph) + .5 * max(0, 1 - v * 2)); q = r.uniform(.22, .48); o.scale = (q, q, q); o.rotation_euler = (t * 5 + ph, t * 3, ph)
def splash(t, t0, c, n0=0, n=100, sp=5, up=5, size=.05, seed=3, life=1.5):
    u = t - t0; r = random.Random(seed)
    for o in DROP[n0:n0 + n]:
        an, v, w_, s_ = r.uniform(0, 2 * pi), r.uniform(.2, 1) * sp, r.uniform(.3, 1) * up, r.uniform(.4, 1) * size
        ox, oz = r.uniform(-.9, .9), r.uniform(-.7, .7)
        if 0 <= u < life: o.location = (c[0] + ox + math.cos(an) * v * u, c[1] - abs(math.sin(an)) * v * u, max(.05, c[2] + oz + w_ * u - 4.9 * u * u)); o.scale = (s_, s_, s_ * 1.5)
def drips(t, pts, seed=4, n=90):
    r = random.Random(seed)
    for o in DROP[100:100 + n]: x, y, z = r.choice(pts); ph, s_ = r.random() * 1.3, r.uniform(.010, .022); q = (t + ph) % 1.3 * .5; o.location = (x + r.uniform(-.42, .42), y + r.uniform(-.34, -.1), max(.02, z + r.uniform(-.5, .1) - 4.9 * q * q)); o.scale = (s_, s_, s_ * 2.0)
RAINM = mat((.70, .82, .90), .2, .25); RAIN = [box((0, 0, -900), (.008, .008, .55), RAINM, 0)]; RAIN += [put(RAIN[0].data, (0, 0, -900)) for _ in range(259)]
def rain(t, c, S=7, v=15, tilt=.16):
    r = random.Random(8)
    for o in RAIN: x, y, ph = r.uniform(-S, S), r.uniform(-S, S), r.uniform(0, 9); z = 9 - (t * v * r.uniform(.85, 1.1) + ph) % 9; o.location = (c[0] + x - tilt * z, c[1] + y, z); o.rotation_euler = (0, -tilt, 0)
    for o in RAIN:
        if (o.location - cam.location).length < 2.6: o.location.z = -900
# ---------- the wave ----------
def _wave(W=150, nx=380, ny=230, seed=3):
    P = [(95, -2), (60, 5), (34, 13), (14, 20), (3, 23.4), (-6, 23.6), (-12, 20.6), (-14, 16.6), (-11.6, 14.6), (-7.0, 14.8), (-3.0, 12.2), (-1.0, 7.4), (-2.4, 2.6), (-8, -1)]; C_ = []
    def cr(v):
        f = v * (len(P) - 1); i = min(len(P) - 2, int(f)); u = f - i; g = lambda j: P[max(0, min(len(P) - 1, j))]; a_, b_, c_, d_ = g(i - 1), g(i), g(i + 1), g(i + 2)
        return tuple(.5 * (2 * b_[k] + (c_[k] - a_[k]) * u + (2 * a_[k] - 5 * b_[k] + 4 * c_[k] - d_[k]) * u * u + (3 * b_[k] - a_[k] - 3 * c_[k] + d_[k]) * u ** 3) for k in (0, 1))
    def f(u, v):
        x = (u - .5) * W; y, z = cr(v); lip = ss(.36, .50, v) * (1 - ss(.58, .70, v)); foot = ss(.90, 1, v); hx_ = 1 + .14 * mnoise.noise(Vector((x * .04, seed, 0))) + .05 * mnoise.noise(Vector((x * .15, seed, 3)))
        rib = mnoise.noise(Vector((x * .55, v * 3.0, 1))) * .7 + mnoise.noise(Vector((x * 1.5, v * 7, 2))) * .3; q = Vector((x * .30, y * .30, z * .30)); d = lip * (2.0 * mnoise.fractal(q, 1, 2, 5) + .5) + .55 * rib; finger = lip * 2.2 * max(0, mnoise.noise(Vector((x * .42, 4, 4)))); C_.append(min(1, .95 * lip + .62 * foot + .34 * max(0, rib) * ss(.62, .9, v)))
        return (x, y * hx_ - d * .8 - finger, z * hx_ + d * .5 - finger * .8 + 3.2 * mnoise.noise(Vector((x * .05, 9, seed))) * lip)
    o = grid(nx, ny, f, WAVEM); at = o.data.attributes.new('cav', 'FLOAT', 'POINT'); at.data.foreach_set('value', C_); return o
WAVEM, WAVEV = watermat((.008, .10, .14), (.08, .44, .42)); SWAVE = _wave(); SWAVE.location.z = -900
def bigwave(y, k=1.0, sx=1): SWAVE.location = (0, y, 0); SWAVE.scale = (sx, .6 + .4 * k, k); WAVEV.inputs['Location'].default_value = (0, 0, 0)
def spray(t, y, z, n=27):
    r = random.Random(6)
    for i, o in enumerate(DUST[:n]): x = r.uniform(-22, 22); ph = r.random() * 2; q = (t + ph) % 2 / 2; o.location = (x, y - 3 - 5 * q, z + 1.5 * math.sin(q * pi) - 2 * q); s_ = (1.0 + 2.2 * q) * r.uniform(.6, 1); o.scale = (s_, s_, s_ * .7)
# a sheet of churning water right in front of the lens
def sheetmat():
    m = D.materials.new('sheet'); s = NT(m); v = s.obj(); mp = s.n('Mapping'); s.link(v, mp.inputs[0]); n = s.noise(mp.outputs[0], 1.4, 9, .66); n2 = s.noise(mp.outputs[0], .55, 5, .6); k = s.n('Value'); f = s.ramp(s.math('ADD', s.math('ADD', s.math('MULTIPLY', n, .8), s.math('MULTIPLY', n2, .5)), k.outputs[0]), [(.50, (.006, .10, .15)), (.68, (.05, .36, .42)), (.86, (.78, .93, .96))]); s.base((0, 0, 0)); s.set(Roughness=1); s.link(f, s.b.inputs['Emission Color']); s.b.inputs['Emission Strength'].default_value = 1; return m, mp, k
SHM, SHMP, SHK = sheetmat(); NOHAZE.append(SHM); SHEET = box((0, 0, -900), (6, 9, .01), SHM, 0)
def sheet(u, k): q = cam.rotation_euler.to_matrix(); SHEET.location = Vector(cam.location) + q @ Vector((0, 0, -2.2)); SHEET.rotation_euler = cam.rotation_euler; SHMP.inputs['Location'].default_value = (.15 * u, 1.3 * u / (1 + .8 * u), .5 * u); SHK.outputs[0].default_value = k
BTNF = cyl((0, 0, -900), .085, .05, BRASS); HIDE += FOAM + DROP + RAIN + PLUG + [FLOOD, JET, SWAVE, SHEET, PETE, CAT, GULL, LPOST, BTNF]; GONE = {'btn': BTN}
def _r(t):
    petr(dad, 9); petr(tavi, -1); [grow(o, 0) for o in (CRW, CRB, CRF, CRW2)]; BTN.hide_render = False; WET.outputs[0].default_value = 0; BACKW.location.z = 1.7; CB.rotation_euler = (0, 0, 0); JET.scale = (1, 1, 1); SEAV.inputs['Location'].default_value = (0, -t * .5, 0); CATH.rotation_euler = (0, 0, 0); lamp.head.scale = (1, 1, 1)
RESETS.append(_r)
DY = 5.78
def dadwall(name='brave', z=9): dad.at(0, DY, 0).f(name); dad.arm('L', .0, 1.25, .1).arm('R', .0, 1.25, .1); dad.eL.rotation_euler = (0, .25, 0); dad.eR.rotation_euler = (0, -.25, 0); petr(dad, z); return dad
def storm_(t, c, S=7): mood('gale'); haze(190); WET.outputs[0].default_value = 1; rain(t, c, S); CB.rotation_euler = (0, .5 * math.sin(t * 4), 0)
def brace(f, x, y=5.12, rot=0, name='brave'): f.at(x, y, rot).f(name).lean(-.16).arm('L', -.35, .55, .1).arm('R', -.35, .55, .1); f.lL.rotation_euler[0] = -.38; f.lR.rotation_euler[0] = -.22; return f
def slam(f, t, t0, x, x0, name='brave', d=.42):
    """Runs in from x0 and hits the wall with the back at t0."""
    if t < t0 - d: return False
    if t < t0 - .09: u = (t - t0 + d) / (d - .09); f.at(lerp(x0, x, u), lerp(2.6, 4.9, u), lerp(pi, pi * .55, u)).f('yell').walk(t * 17, .9); return False
    brace(f, x, name=name); q = t - t0; f.body.scale = (1 + .10 * math.exp(-9 * max(0, q)), 1, 1 - .08 * math.exp(-9 * max(0, q))); return True
def kick(t, t0, a=.10): u = t - t0; 0 <= u < .5 and shake(t, a * math.exp(-8 * u))
LINE = [-2.55, 3.55, -3.5, 4.5, -4.45, 5.4, -5.4, 2.62]
def town(t, name, upto=99): brace(baker, -1.62, name=name); brace(mayor, 2.62, name=name); [brace(f, x, name=name) for i, (f, x) in enumerate(zip(folk, (-2.55, 3.55, -3.5, 4.5, -4.45, 5.4, -5.4, 6.3))) if i < upto]; brace(tavi, 1.55, name=name); petr(tavi, 1.05)
SH = {}
def S(i):
    def d(f): SH[i] = f; return f
    return d
@S(0)
def _(t, u, L):                                                            # he cracks, twice
    mood('harbor'); c = W_at('cracked'); dadwall('calm' if t < c else 'shock'); grow(CRW, ease(t, .04, .32) ); grow(CRB, .30 * ease(t, .25, .5) + .7 * ease(t, c - .03, c + .16)); BTN.hide_render = t > c
    tavi.at(1.02, 4.2, pi * .82 if t < c else .35).f('worry' if t < c else 'shock').idle(t); tavi.nod(-.20 if t < c else -.05); t > c and tavi.arm('L', 1.5, .3, .9).arm('R', 1.5, .3, .9).lean(-.12)
    burst(SHARD[:16], t, .05, (-1.5, 5.35, 3.1), .10, 2.2, 1.6, 8, 1.3, 2); burst(DUST[:8], t, .05, (-1.3, 5.2, 2.9), .45, 1.5, .8, 0, 1.3, 3, True); burst(SHARD[16:], t, c, (0, 5.2, 1.6), .09, 2.6, 2.2, 8, 1.2, 4)
    if t > c: jet(t, c, (0, 5.28, 1.38), 210); v = t - c; BTNF.location = (.18 * v, 5.2 - 4.6 * v, 1.45 + .9 * v - 1.2 * v * v); BTNF.rotation_euler = (v * 14, v * 9, 0)
    rim((0, 5.2, 2), 160, (1, .9, .75), (2.6, -.4, 2.6)); key((0, 5, 2), 70); k = ease(t, 0, c); shot((-.55 + .35 * k, .15 + .75 * k, 1.85), (.16, 5.4, 2.02), 30, .02); kick(t, .04, .12); kick(t, c, .12)
@S(1)
def _(t, u, L):                                                            # fly back down the street; the lamp post waves
    mood('harbor'); dadwall('brave'); [grow(o, 1) for o in (CRW, CRB)]; k = 1 - (1 - min(1, u / 1.5)) ** 3; y = lerp(1.5, -14.5, k) - .25 * u; lamp.at(1.55, -9.6, -.1, 2.12).f('happy' if u > 1.2 else 'calm').idle(t).arm('L', .1, .15, .1).arm('R', .2, 2.35 + .35 * math.sin(t * 11), .2); LPOST.location = (1.55, -9.55, 0)
    for i, (x, yy, r_) in enumerate(((-2.6, -5, pi), (-1.7, -8.5, .3), (2.9, -2.5, pi), (-3.1, -11, .6))): folk[i].at(x, yy + (-.9 if r_ < 1 else .9) * u, r_).f('happy').walk(t * 9 + i, .5)
    rim((1.5, -9.6, 3), 150, (1, .85, .6)); key((1.5, -9.6, 3.6), 70, d=(-2, -4, 1)); shot((.1 + .25 * k, y, 2.0 + .7 * k), (.25 + .35 * k, 6, 2.2 + .35 * k), 26)
@S(2)
def _(t, u, L):                                                            # Uncle Pete
    mood('harbor'); k = ease(u, 1.45, 1.75); pete(0, -6, 0, 'smug' if u < 1.3 else 'happy', blink=1.9 < u < 2.05); PB.scale.z = 1 + .03 * math.exp(-4 * max(0, u - 1.5)) * math.sin(30 * max(0, u - 1.5)); CAT.location = (.95, -6.15, .76); CAT.rotation_euler = (0, 0, .35); [setattr(p.location, 'z', .04 + .05 * max(0, math.sin(t * 9 + i * pi))) for i, p in enumerate(CATP)]; CATH.rotation_euler = (.1 * math.sin(t * 9), 0, .1); CATT.rotation_euler = (0, .5 * math.sin(t * 3), 0)
    folk[2].at(-2.7, -4.0, .5).f('calm').idle(t); rim((0, -6, 1.4), 230, (1, .85, .6)); key((0, -6, 1.2), 90); shot((-.25 + .15 * u, -11.0 + .35 * k, 1.35), (.05, -6, 1.12), 40, 0, 4.7, 3)
@S(3)
def _(t, u, L):                                                            # six years ago: the sea breaks through
    b = W_at('broke'); storm_(t, (0, 1, 0)); petr(dad, -1); BACKW.location.z = -50; v = t - b
    if v < 0: plug(); [setattr(o.location, 'x', o.location.x + .03 * math.sin(t * 60 + i) * ease(t, b - .7, b)) for i, o in enumerate(PLUG)]; jet(t, b - .7, (.5, 5.6, 2.1), 40, k=.4)
    else:
        r = random.Random(2)
        for o, p in zip(PLUG, PLP): vx, vy, vz, q = r.uniform(-2.2, 2.2), r.uniform(-9, -4), r.uniform(1, 5), r.uniform(-7, 7); o.location = (p[0] + vx * v, p[1] + vy * v, max(.25, p[2] + vz * v - 4.9 * v * v)); o.rotation_euler = (q * v, q * .6 * v, 0)
        FLOOD.location = (0, 6 - min(9, 9 * v) / 2, .05); FLOOD.scale = (2.2 + 5 * min(1, v), min(9, 9 * v) + .1, 1.5 - .7 * min(1, v)); WAVEF(t, v); splash(t, b, (0, 5, 1.4), 0, 120, 6, 5, .13); splash(t, b + .3, (0, 4, .8), 120, 100, 6, 4, .11, 7); burst(DUST, t, b, (0, 4.8, 1.4), 1.5, 5, 3, 0, 1.6, 5, True)
    for i, (x, y) in enumerate(((-2.7, 1.0), (2.9, .4), (-3.6, 2.6))): folk[i].at(x, y - (3.2 * max(0, v - .1)), pi if v < .1 else .1).f('fear').walk(t * 15 + i, .9 if v > .1 else 0)
    rim((0, 4, 2), 520, (.6, .85, 1), (2, 3, 4)); key((0, 4, 1.8), 260, (.8, .9, 1)); shot((.5, -3.6, 1.05), (0, 6, 1.9), 25, .03); shake(t, .012); kick(t, b, .25)
@S(4)
def _(t, u, L):                                                            # he puts his back in it
    h, sd = W_at('hole'), W_at('said'); storm_(t, (0, 2, 0)); BACKW.location.z = -50 if t < h else 1.7
    if t < h - .08: k = (t - CUTS[4]) / (h - .08 - CUTS[4]); dad.at(lerp(-3.4, 0, k), lerp(1.6, DY - .2, k), lerp(2.3, pi * .5, k)).f('yell').walk(t * 15, .95); petr(dad, -1); FLOOD.location = (0, 2.2, .2); FLOOD.scale = (5.5, 8, .9); jet(t, CUTS[4] - 2, (0, 5.9, 1.3), 215, sp=10, k=5); WAVEF(t, .7)
    else: dadwall('yell' if t < h + .35 else 'brave', -1 + 2.9 * ease(t, sd + .1, CUTS[5])); splash(t, h, (0, 5.2, 1.2), 0, 160, 5, 4, .055, 9); FLOOD.location = (0, 2.2, .2 - .5 * ease(t, h, h + .8)); FLOOD.scale = (5.5, 8, .9); q = W_at('nobody'); q < t and dad.f('grit_' if False else ('brave' if (t * 6) % 1 < .5 else 'angry'))
    rim((0, 5, 2.4), 380, (.6, .85, 1), (2.2, -.5, 3)); key((0, 4, 2), 95, (.9, .93, 1)); k = ease(t, h, CUTS[5]); shot((.55 - .4 * k, -.9 + 1.5 * k, 1.5 + .15 * k), (0, 5.6, 1.95 + .1 * k), 29, -.02); shake(t, .010); kick(t, h, .20)
@S(5)
def _(t, u, L):                                                            # all stone, and a gull
    mood('harbor'); dadwall('brave', 1.9 + 3 * ease(u, 0, .5)); g = ease(u, .45, .8); GULL.location = (.05, DY - .05, 3.13 + 1.6 * (1 - g)); GULL.rotation_euler = (0, 0, .5 + .3 * math.sin(t * 2)); [grow(o, .0) for o in (CRW,)]; WET.outputs[0].default_value = .3
    rim((0, 5.3, 2.4), 170, (1, .88, .7), (2.4, -.6, 2.4)); key((0, 5, 2.2), 75); shot((.28, .55 + .15 * u, 2.0), (0, 5.6, 2.22), 31)
@S(6)
def _(t, u, L):                                                            # the wave, taller than the church
    storm_(t, (0, -5, 0), 8); haze(330); k = ease(u, 0, L * .95); bigwave(lerp(36, 20, k), lerp(.72, 1.16, k)); spray(t, lerp(36, 20, k) - 12, 21 * lerp(.72, 1.16, k), 24); dadwall('brave'); grow(CRW, 1)
    tavi.at(.9, -4.6, pi).nod(-.25); rim((.9, -4.6, 1.5), 330, (.6, .85, 1), (1.6, 2, 2.4)); shot((1.7, -9.3 + .4 * u, .85), (-1.5, 9, 8.3), 20, .04); shake(t, .018); WAVEM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .22 + .9 * math.exp(-9 * abs(u - .45))
@S(7)
def _(t, u, L):                                                            # the big crack
    c = W_at('crack'); storm_(t, (0, 3, 0), 4); dadwall('fear'); [grow(o, 1) for o in (CRW, CRB)]; grow(CRF, ease(t, c - .03, c + .14)); grow(CRW2, ease(t, c, c + .2)); burst(SHARD, t, c, (.1, 5.1, 2.8), .045, 1.8, 1.6, 8, 1.1, 5)
    rim((0, 5.2, 2.7), 190, (.6, .85, 1), (1.8, -.6, 1.6)); key((0, 5, 2.7), 42, (.9, .95, 1)); shot((.12, 2.55 + .25 * ease(t, c, c + .1), 2.62), (.02, 5.3, 2.62), 42, .02); kick(t, c, .12)
@S(8)
def _(t, u, L):                                                            # ear on the stone
    storm_(t, (0, 0, 0), 5); dadwall('shut'); [grow(o, 1) for o in (CRW, CRB, CRF, CRW2)]; h = W_at('i\'ve', 2); tavi.at(.52, 4.86, -.62).f('shut' if t < h else 'awe').nod(0, .10, .24); tavi.arm('L', 1.5, .25, .3).arm('R', .5, .2, .5); tavi.body.scale = (1, 1, 1 + .01 * math.sin(t * 3)); [setattr(o, 'location', (0, 0, -900)) for o in RAIN[:180]]
    rim((.5, 4.8, 1.6), 150, (.6, .85, 1), (1.6, -.2, 1.5)); key((.5, 4.8, 1.5), 40, (1, .92, .85)); shot((-.55 + .05 * u, 1.75 + .12 * u, 1.72), (.30, 5.0, 1.80), 40, .03, 3.15, 1.4)
@S(9)
def _(t, u, L):                                                            # nobody ever told him
    storm_(t, (0, 0, 0), 5); dadwall('shut'); [grow(o, 1) for o in (CRB, CRF)]; k = ease(u, .9, 1.5); tavi.at(.10, 3.9, .05).f('worry' if u < 1.1 else 'awe').idle(t).nod(-.06 * k); [setattr(o, 'location', (0, 0, -900)) for o in RAIN[:200]]
    rim((.1, 3.9, 1.5), 170, (.6, .85, 1), (1.5, 1.2, 1.5)); key((.1, 3.9, 1.5), 48, (1, .92, .85)); shot((.0, 1.15 + .22 * u, 1.55), (.06, 3.9, 1.60), 44, 0, 2.6 - .22 * u, 1.6)
@S(10)
def _(t, u, L):                                                            # back to back
    n = W_at('next'); storm_(t, (0, 2, 0)); dadwall('brave'); [grow(o, 1) for o in (CRW, CRB, CRF, CRW2)]; bigwave(24, 1); k = ease(t, CUTS[10] + .25, n)
    if t < n: tavi.at(lerp(.6, 1.55, k), lerp(4.2, 5.05, k), lerp(pi, 0, k)).f('brave').walk(t * 8, .4 * (1 - k))
    else: brace(tavi, 1.55); tavi.nod(-.04, .30 * ease(t, n + .3, n + .7))
    rim((1, 5, 2), 330, (.6, .85, 1), (2.4, -.3, 2.6)); key((1, 5, 1.5), 80, (1, .94, .88)); shot((.95, -.4 + .25 * u, 1.35), (.68, 5.4, 2.05), 30, -.02); shake(t, .012)
@S(11)
def _(t, u, L):                                                            # stone climbs
    storm_(t, (1.5, 3, 0), 3); dadwall('brave'); brace(tavi, 1.55, name='fear'); q = W_at('knees'); z = -.05 + .42 * ease(t, W_at('feet'), W_at('feet') + .7) + .72 * ease(t, q, q + .75); petr(tavi, z); up = ease(t, q - .15, q + .5); rim((1.55, 5, .8), 210, (.6, .85, 1), (1.6, -.6, 1.6)); key((1.55, 5, .8), 62, (1, .94, .88)); shot((1.05 + .1 * up, 2.2 - .35 * up, .42 + .65 * up), (1.55, 5.0, .46 + .74 * up), 40, .02, 2.95 + .3 * up, 2.0)
@S(12)
def _(t, u, L):                                                            # the baker
    c = W_at('came', 2); storm_(t, (0, 2, 0)); dadwall('brave'); [grow(o, 1) for o in (CRB, CRF, CRW)]; brace(tavi, 1.55, name='awe' if t > c else 'fear'); petr(tavi, 1.05); tavi.nod(0, -.45 * ease(t, c, c + .2)); bigwave(23, 1)
    slam(baker, t, c, -1.62, -4.4); t > W_at('no') and baker.f('yell' if (t * 5) % 1 < .55 else 'brave'); burst(DUST[:12], t, c, (-1.62, 4.8, 1.6), .50, 1.8, 1.2, 0, 1.2, 8, True); rim((-1, 5, 2), 330, (.6, .85, 1), (-2.4, -.3, 2.6)); key((-.8, 5, 1.6), 85, (1, .94, .88)); shot((-.75, -.15 + .2 * u, 1.3), (-.48, 5.4, 1.95), 31, .02); shake(t, .012); kick(t, c, .13)
@S(13)
def _(t, u, L):                                                            # the mayor
    c = W_at('mayor') + .1; storm_(t, (1, 2, 0)); dadwall('brave'); brace(tavi, 1.55, name='awe'); petr(tavi, 1.05); slam(mayor, t, c, 2.62, 5.2, 'grit' if False else 'angry'); mayor.nod(0, 0, -.10 * (t > c)); rim((2.2, 5, 2), 300, (.6, .85, 1), (2.2, -.3, 2.4)); key((2.2, 5, 1.6), 85, (1, .94, .88)); shot((2.5, .6 + .15 * u, 1.25), (2.12, 5.3, 1.62), 33, -.03); shake(t, .012); kick(t, c, .15)
@S(14)
def _(t, u, L):                                                            # everybody
    e = W_at('everybody'); storm_(t, (0, 0, 0), 8); dadwall('brave'); brace(tavi, 1.55); petr(tavi, 1.05); brace(baker, -1.62); brace(mayor, 2.62, name='angry'); bigwave(21, 1.03)
    for i, f in enumerate(folk[:7]): x = (-2.55, 3.55, -3.5, 4.5, -4.45, 5.4, -5.4)[i]; slam(f, t, e + i * .155, x, x * 1.5); kick(t, e + i * .155, .05)
    brace(folk[7], 6.3); rim((0, 4, 2), 620, (.6, .85, 1), (0, 1.5, 5)); key((0, 4, 1.5), 210, (1, .94, .88), (-3, -6, 3)); shot((.2, -1.6 - .5 * u, 1.3), (.25, 5.4, 2.35), 20); shake(t, .012)
@S(15)
def _(t, u, L):                                                            # WE'VE GOT IT
    storm_(t, (0, 0, 0), 9); haze(300); k = u / L; dadwall('yell'); town(t, 'yell'); [f.nod(-.16 + .05 * math.sin(t * 31 + i)) for i, f in enumerate(folk + [baker, mayor, tavi])]; bigwave(lerp(20, 15.5, k), 1.06); spray(t, lerp(20, 15.5, k) - 12, 22, 24); WAVEM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .3
    rim((0, 4, 2), 700, (.6, .85, 1), (0, 1.5, 5)); key((0, 4, 1.5), 260, (1, .94, .88), (-3, -6, 2)); shot((.3, -1.5 - .5 * u, .6), (.15, 7, 4.7), 16, .02 * k); shake(t, .035)
@S(16)
def _(t, u, L):                                                            # it hits; then quiet under water
    h = W_at('hit'); storm_(t, (0, 0, 0), 8); dadwall('yell'); town(t, 'shut'); k = ease(t, CUTS[16], h + .06); bigwave(lerp(15, 1.5, k), 1.06 - .25 * k, 1); rim((0, 4, 2), 600, (.6, .85, 1), (0, 1.5, 5)); key((0, 4, 1.5), 220, (1, .94, .88), (-3, -6, 2)); shot((.3, -2.0, .6), (.15, 7, 4.7 - 1.5 * k), 16); shake(t, .05)
    if t > h - .04: v = t - h; cam.location.z = 30; sheet(v + .04, lerp(.20, -.24, ease(v, .25, 1.35))); [setattr(o, 'location', (0, 0, -900)) for o in RAIN]
def soaked(t): WET.outputs[0].default_value = 1.15; drips(t, [(0, 5.2, 2.6)] + [(f.root.location.x, f.root.location.y, 1.9) for f in folk + [baker, mayor, tavi]])
@S(17)
def _(t, u, L):                                                            # it stopped
    mood('gale', 'after', .55 + .45 * ease(u, .2, 1.3)); haze(300); dadwall('shut'); [grow(o, 1) for o in (CRW, CRB, CRF, CRW2)]; nm = ('shut', 'awe')[u > .75]; town(t, nm); [f.f('shut' if u < .45 + .07 * i else ('awe', 'happy', 'shock')[i % 3]) for i, f in enumerate(folk + [baker, mayor, tavi])]; soaked(t); rim((0, 4, 2), 520, (1, .78, .5), (3, 1, 5)); key((0, 4, 1.5), 170, (1, .92, .82), (-3, -6, 2)); shot((.2, -1.7 + .3 * u, 1.45), (.25, 5.4, 2.2), 20)
@S(18)
def _(t, u, L):                                                            # pop. a button. a brown coat.
    p, b, c = W_at('pop'), W_at('button'), W_at('brown'); mood('after'); dadwall('shut' if t < c + .5 else 'worry'); brace(tavi, 1.55, name='awe'); petr(tavi, 1.05 - 1.2 * ease(t, p, c)); tavi.nod(0, -.5); brace(baker, -1.62, name='shock'); WET.outputs[0].default_value = 1.1; grow(CRB, 1 - ease(t, c, c + .2)); grow(CRF, 1 - ease(t, b - .25, b)); grow(CRW, 1); petr(dad, 9 if t < p else lerp(2.3, -1, ease(t, b - .1, c + .6)))
    v = t - p; BTNF.location = (.10 * v, 5.15 - 2.6 * v, 1.45 + 1.0 * v - .7 * v * v) if 0 < v < 1.5 else (0, 0, -900); BTNF.rotation_euler = (v * 9 + 1.5, v * 5, 0); burst(SHARD, t, b, (0, 5.15, 1.7), .13, 2.0, 1.7, 8, 1.5, 11); burst(SHARD[:14], t, c, (0, 5.0, 2.3), .15, 1.8, 1.2, 8, 1.5, 12); burst(DUST[:9], t, c, (0, 4.9, 1.6), .42, 1.3, .8, 0, 1.4, 13, True)
    rim((0, 5.2, 2), 210, (1, .78, .5), (2.4, -.5, 2.4)); key((0, 5, 1.9), 80, (1, .95, .88)); k = ease(t, b, c + .3); shot((.18, 1.75 - .8 * k, 1.55 + .2 * k), (.10, 5.3, 1.55 + .45 * k), 36, .01); kick(t, c, .05)
@S(19)
def _(t, u, L):                                                            # two very stiff arms
    a = W_at('arms'); mood('after'); k = ease(u, .1, 1.1); WET.outputs[0].default_value = 1.1; petr(dad, -1); dad.at(0, lerp(DY, 4.5, k), 0).f('worry' if t < a else 'shock').walk(u * 6, .16 * (k < 1)); st = ease(u, .2, a - CUTS[19]); dad.arm('L', .1, lerp(1.25, 1.55, st) + .03 * math.sin(t * 40) * (t < a), 0).arm('R', .1, lerp(1.25, 1.55, st) + .03 * math.sin(t * 40 + 1) * (t < a), 0); dad.nod(.05, .35 * math.sin(u * 2.4)); brace(tavi, 1.75, name='joy'); tavi.lean(0); tavi.at(1.75, 4.6, -.7); BACKW.location.z = 1.7
    baker.at(-2.1, 4.5, .6).f('awe'); rim((0, 4.6, 2.2), 260, (1, .78, .5), (2.4, 1.0, 2.4)); key((0, 4.6, 2), 95, (1, .95, .88)); burst(DUST[:6], t, a, (0, 4.4, 2.3), .3, 1.4, .6, 0, .9, 15, True); shot((.25, -.5 + .15 * u, 1.55), (.16, 4.8, 1.92), 31)
@S(20)
def _(t, u, L):                                                            # you got tall
    mood('after'); WET.outputs[0].default_value = 1.0; petr(dad, -1); q = W_at('said', 2); dad.at(-.88, 4.0, .85).kneel().f('worry' if u < .25 else ('happy' if t < q else 'joy')).nod(.16, .12); dad.arm('L', .3, .1, .3).arm('R', 1.15, -.10, .35); tavi.at(.92, 3.75, -.80).f('cry' if u < 1.3 else 'joy').idle(t).nod(-.14); tavi.arm('L', .9, 0, .4)
    rim((0, 3.8, 1.8), 260, (1, .74, .45), (1.0, 2.6, 2.0)); key((0, 3.7, 1.6), 85, (1, .94, .86), (-.6, -3, 1.4)); shot((.05, -.75 + .22 * u, 1.45), (.02, 3.8, 1.50), 35, 0, 4.5 - .22 * u, 2.4)
@S(21)
def _(t, u, L):                                                            # everyone round the couch
    mood('after'); WET.outputs[0].default_value = .6; n = W_at('turns'); pete(0, -6, 0, 'shut' if t < n + .2 else 'half_' if False else ('shut' if t < n + .2 else 'guilty')); PB.scale.z = 1; CAT.location = (.95, -6.15, .76); CAT.rotation_euler = (0, 0, .35); CATH.rotation_euler = (0, 0, -.2); petr(dad, -1); dad.at(-2.05, -5.2, .55).f('worry' if t < n + .5 else 'meh').nod(.18, 0); dad.arm('R', .9, .0, .5); tavi.at(-1.25, -6.95, 2.5).f('brave').nod(.05)
    for f, x, y, r_ in ((baker, 2.2, -5.0, -.5), (mayor, 1.2, -4.4, -.2), (folk[0], .1, -4.3, 0), (folk[3], -1.0, -4.3, .2), (folk[2], 2.9, -6.0, -.8)): f.at(x, y, r_).f('worry' if t < n + .6 else 'meh').idle(t).nod(.18, 0)
    rim((0, -6, 1.4), 280, (1, .78, .5), (1.5, 3, 3)); key((0, -6, 1.4), 120, (1, .95, .88)); shot((.45, -13.4 + .25 * u, 1.9), (.0, -5.6, 1.40), 34)
@S(22)
def _(t, u, L):                                                            # working
    w_ = W_at('working'); mood('after'); z = t > w_ + .45; pete(0, -6, 0, 'smug' if not z else 'shut'); br = math.sin((t - w_ - .5) * 2.9) if z else 0; PB.scale.z = 1 + .020 * br; MOUS.location = (0, .14, .90 + .03 * max(0, br)); MOUS.scale = (1 + .05 * br, 1, 1); CAT.location = (.95, -6.15, .76); CAT.rotation_euler = (0, 0, .2); CATH.rotation_euler = (.15 * z, 0, .15); rim((0, -6, 1.4), 220, (1, .78, .5), (1.8, 2, 2.4)); key((0, -6, 1.2), 88, (1, .95, .88)); dad.at(-2.5, -4.5, .5).f('meh'); petr(dad, -1); baker.at(2.5, -4.5, -.5).f('meh'); shot((.0, -9.9 + .10 * u, 1.25), (.04, -6, 1.15), 42, 0, 3.9, 2.6)
def pose(t):
    i = max(k for k in range(len(SH)) if CUTS[k] <= t + 1e-6); SH[i](t, t - CUTS[i], CUTS[i + 1] - CUTS[i]); c = Vector(cam.location)
    for o in RAIN:
        if (o.location - c).length < 2.4: o.location.z = -900
    for o in DUST:
        if (o.location - c).length < 1.6 + 1.4 * o.scale.x: o.location.z = -900
run(pose)
