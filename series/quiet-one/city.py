# The city of Hush: snow, houses, lanterns, the split mountain, breakable walls, voice waves, and the cast of The Quiet One.
import os, math
def ground(x, y): return .10 * math.sin(x * .31 + 1) * math.cos(y * .27) + .05 * math.sin(x * .9 + y * .7) + max(0, abs(x) - 16) * .05
exec(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kit.py')) else os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf-8').read())

# ---------- snow ----------
def snowmat(path=False):
    m = D.materials.new('snow'); s = NT(m); v = s.obj(); n = s.noise(v, .9, 8, .6); n2 = s.noise(v, 6, 4)
    c = s.mix(n, (.50, .60, .78), (.80, .86, .95))
    if path:                                                                # trodden street down the middle
        x, y, z = s.xyz(v); p = s.ramp(s.math('ADD', s.math('SUBTRACT', s.math('ABSOLUTE', x), 2.9), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), 2.6)), [(.0, (1, 1, 1)), (.5, (0, 0, 0))])
        vo = s.n('TexVoronoi', feature='DISTANCE_TO_EDGE'); s.link(v, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 1.5; st = s.ramp(vo.outputs[0], [(.02, (.13, .15, .21)), (.07, (.36, .38, .46))]); c = s.mix(p, c, s.mix(s.ramp(n2, [(.40, (0, 0, 0)), (.54, (1, 1, 1))]), st, (.66, .74, .88)))
    s.base(c); s.set(Roughness=.72, Subsurface_Weight=.15, Subsurface_Scale=.1); s.b.inputs['Subsurface Radius'].default_value = (.3, .6, 1); s.bump(s.math('ADD', n, s.math('MULTIPLY', n2, .3)), .6, .10); return m
SNOW = snowmat(); STREET = snowmat(True); ICE = mat((.62, .82, 1), .08)
grid(200, 260, lambda u, v: (-60 + 120 * u, -60 + 190 * v, ground(-60 + 120 * u, -60 + 190 * v)), STREET)
box((0, 120, -3.0), (1600, 1600, 1), SNOW, 0)
def drift(loc, size, seed): o = rock(loc, size, SNOW, seed, None, box_=.1, amp=.16, freq=.9, sub=4); return o

# ---------- houses with snow on the roof ----------
PLS[:] = [(.16, .38, .46), (.62, .20, .16), (.78, .50, .16), (.36, .20, .40), (.66, .60, .50)]; ROOF[:] = [(.16, .12, .18), (.10, .16, .26), (.22, .10, .10), (.12, .14, .22), (.20, .14, .12)]
WIN.inputs['Emission Strength'].default_value = 2
def _snowhouse(k, floors):
    H = 2.9 * floors; RH, d, w = 2.3, 4.0, 4.6; ang = math.atan2(RH, d / 2); ln = math.hypot(RH, d / 2) + .5; fn = _house(k, floors=floors)
    def b():
        fn(); r = random.Random(k + 40)
        for sy in (-1, 1): box((0, sy * (ln / 2 - .06) * math.cos(ang), H + .42 + RH - (ln / 2 - .06) * math.sin(ang) + .22), (w + .8, ln * .98, .26), SNOW, .45, rot=(-sy * ang, 0, 0), seg=4)
        cyl((0, 0, H + .42 + RH + .24), .22, w + .8, SNOW, rot=(0, pi / 2, 0)); box((w * .28, .7, H + RH + 1.66), (.84, .84, .26), SNOW, .45)
        for i in range(15):
            x = -w / 2 - .25 + i * (w + .5) / 14; L = r.uniform(.15, .55); cyl((x, -d / 2 - .36, H + .22 - L / 2), .045, L, ICE, None, .004, 8, rot=(pi, 0, 0))
        for sx in (-1, 1): box((sx * w * .27, -d / 2 - .28, .55 + .88 + (floors - 1) * 2.9), (1.1, .26, .12), SNOW, .45)
    return b
SH = [prop(_snowhouse(k, f)) for k, f in ((0, 2), (1, 1), (2, 2), (3, 1), (4, 2), (1, 2))]
HOUSEO = []; _r = random.Random(4)
for i in range(13):
    y = -17 + i * 5.9
    for sx in (-1, 1): k = (i * 2 + (sx > 0)) % 6; s_ = _r.uniform(.96, 1.10); HOUSEO.append(put(SH[k], (sx * (9.5 + _r.uniform(-.2, .5)), y + (1.5 if sx > 0 else 0), -.12), sx * -pi / 2 + _r.uniform(-.05, .05), s_))
for i in range(26): x = _r.choice((-1, 1)) * _r.uniform(17, 50); HOUSEO.append(put(SH[i % 6], (x, _r.uniform(-20, 75), ground(x, 0) - .2), _r.uniform(-.4, .4) + (pi / 2 if x < 0 else -pi / 2) * (i % 2), _r.uniform(1, 1.3)))
for i in range(7): HOUSEO.append(put(SH[(i * 5) % 6], (-20 + i * 6.6, -38 - (i % 2) * 2, -.1), pi + _r.uniform(-.1, .1), 1.1))
for i in range(40): sx = _r.choice((-1, 1)); drift((sx * _r.uniform(5.6, 7.0), _r.uniform(-20, 55), -.15), (_r.uniform(.6, 1.3), _r.uniform(.8, 1.8), _r.uniform(.25, .6)), i % 7)
def _snowpine():
    cyl((0, 0, .6), .2, 1.4, DARKW)
    for i in range(5): cyl((0, 0, 1.3 + i * .72), 1.25 - i * .23, 1.05, leafmat((.05, .17, .13)), None, .05, 14); cyl((0, 0, 1.55 + i * .72), .98 - i * .19, .72, SNOW, None, .03, 14)
SPINE = prop(_snowpine)
for i in range(170): x, y = _r.choice((-1, 1)) * _r.uniform(24, 160), _r.uniform(-60, 190); put(SPINE, (x, y, (ground(x, y) if abs(x) < 60 and -60 < y < 130 else -2.5) - .1), _r.uniform(0, 6), _r.uniform(1.2, 2.6))
for x, y, s_ in ((-5.9, -9, 1.0), (6.1, 12, 1.1), (-6.0, 24, 1.2), (5.9, -20, 1.0)): put(SPINE, (x, y, ground(x, y) - .1), x, s_)
# street lamps and strings of lanterns
GLOW = mat((1, .50, .13), .4, 2.6); LAMPL = []
def _lamp(): cyl((0, 0, 1.7), .06, 3.4, IRON, n=10); cyl((0, 0, .12), .16, .26, IRON, n=10); box((0, 0, 3.55), (.34, .34, .46), GLOW, .15); box((0, 0, 3.86), (.5, .5, .12), IRON, .3); box((0, 0, 3.97), (.46, .46, .14), SNOW, .45); box((0, 0, 3.28), (.42, .42, .07), IRON, .2)
LAMPM = prop(_lamp)
for i in range(7):
    for sx in (-1, 1): y = -14 + i * 9 + (4 if sx > 0 else 0); put(LAMPM, (4.7 * sx, y, ground(4.7 * sx, y) - .05)); i < 4 and LAMPL.append(light((4.3 * sx, y, 3.3), 0, (1, .55, .22), .3, 'POINT'))
def _string(seed):
    def b():
        r = random.Random(seed); q = [(-7.4 + 14.8 * i / 16, 6.6 - 1.7 * (1 - (i / 8 - 1) ** 2)) for i in range(17)]
        for (x0, z0), (x1, z1) in zip(q, q[1:]): cyl(((x0 + x1) / 2, 0, (z0 + z1) / 2), .018, math.hypot(x1 - x0, z1 - z0), INKM, n=6, rot=(0, math.atan2(x1 - x0, z1 - z0), 0))
        for i, (x, z) in enumerate(q[1:-1]): ball((x, 0, z - .22), (.15, .15, .19), mat([(1, .42, .08), (1, .20, .07), (1, .62, .16)][(i + seed) % 3], .5, 1.7), seg=12); cyl((x, 0, z - .03), .06, .05, IRON, n=8)
    return b
STR = [prop(_string(k)) for k in range(3)]; [put(STR[i % 3], (0, -12 + i * 8.5, 0), _r.uniform(-.12, .12)) for i in range(8)]
# the clock tower and the King's black keep, off the street so the mountain stays in view
def _clock():
    BR = plaster((.48, .20, .17)); box((0, 0, 7), (4, 4, 14), BR, .03); [box((0, 0, z), (4.5, 4.5, .4), STONE, .2) for z in (.4, 6, 11.4, 14)]; cyl((0, -2.08, 12.7), 1.05, .16, mat((.95, .88, .70), .5, .6), rot=(pi / 2, 0, 0), n=32); torus((0, -2.14, 12.7), 1.07, .1, BRASS, rot=(pi / 2, 0, 0)); box((0, -2.2, 13.05), (.09, .05, .8), INKM, .2); box((.25, -2.2, 12.7), (.6, .05, .09), INKM, .2)
    cyl((0, 0, 16.3), 3.3, 4.4, mat((.10, .15, .24), .6), None, .08, 4, rot=(0, 0, pi / 4)); cyl((0, 0, 17.2), 2.3, 2.9, SNOW, None, .05, 4, rot=(0, 0, pi / 4)); [box((0, -2.03, z), (.8, .1, 1.3), WINM, .1) for z in (3, 8.6)]
put(prop(_clock), (-16, 30, 0), .15)
def _keep():
    K = rockmat((.10, .10, .15), None, 1.2)
    for x, h_, r_ in ((0, 34, 3.4), (-5, 24, 2.6), (5.2, 27, 2.6), (-9, 16, 2.2), (9.4, 18, 2.2)): cyl((x, abs(x) * .2, h_ / 2), r_, h_, K, None, r_ * .82, 12); cyl((x, abs(x) * .2, h_ + 3), r_ * 1.15, 7, mat((.05, .05, .10), .5), None, .05, 12); [box((x + .1, abs(x) * .2 - r_ * .9, h_ * q), (.7, .3, 1.6), mat((.55, .75, 1), .3, 4), .2) for q in (.5, .72, .9)]
    box((0, 1, 6), (22, 5, 12), K, .05)
KEEP = put(prop(_keep), (21, 84, 0), -.15)

# ---------- the split mountain ----------
def mountsnow():
    m = D.materials.new('peak'); s = NT(m); v = s.obj(); n = s.noise(v, .05, 8, .66); nz = s.xyz(s.n('NewGeometry').outputs['Normal'])[2]
    f = s.ramp(s.math('ADD', nz, s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .7)), [(.34, (0, 0, 0)), (.50, (1, 1, 1))]); s.base(s.mix(f, s.mix(n, (.05, .06, .11), (.24, .25, .34)), s.mix(n, (.52, .62, .82), (.84, .89, .97)))); s.set(Roughness=.85); s.bump(n, .8, 2.5); return m
MSN = mountsnow()
def peak(cx, cy, R, H, seed, split=0, n=150):
    def f(u, v):
        X, Y = u * 2 - 1, v * 2 - 1; d = math.hypot(X, Y); q = Vector((X * 2.4 + seed, Y * 2.4, seed)); z = H * max(0, 1 - d) ** 1.08 * (1 + .32 * (mnoise.ridged_multi_fractal(q, 1, 2, 6, 1, 2) - 1.1))
        if split:
            c = .030 * math.sin(Y * 9 + 1) + .02 * mnoise.noise(Vector((Y * 7, 2, 0))) + .010 * mnoise.noise(Vector((z * .2, 5, Y * 3))); k = abs(X - c) * R; z = min(z, H * .10 + max(0, k - 4.0 - .03 * H) * 15 + 7 * mnoise.noise(Vector((X * 40, Y * 20, 0))))
        return (cx + X * R, cy + Y * R, -3 + z)
    return grid(n, n, f, MSN)
SPLIT = peak(0, 330, 175, 205, 3.1, 1, 260)
for i, (x, y, R, H) in enumerate(((-230, 300, 140, 120), (235, 320, 150, 130), (-330, 120, 150, 130), (330, 110, 150, 140), (-120, 440, 150, 150), (150, 460, 160, 150), (-200, -250, 150, 110), (190, -260, 150, 120), (0, -330, 170, 120))): peak(x, y, R, H, 7 + i * 3.7, n=70)
clouds(34, 12, 90, 190)

MOON = ball((0, 0, -900), (44, 44, 44), mat((1, .95, .80), .9, 1.6), seg=40); NOHAZE.append(MOON.data.materials[0])
# ---------- moods for a white world ----------
MOODS['snow'] = (2.5, (1, .92, .80), (34, -42), (.50, .76, 1), (.13, .42, .95), (.02, .13, .58), .62, (.50, .70, .98), 560, 1.6, 0, (.6, .78, 1, .12))
MOODS['snowgold'] = (2.7, (1, .58, .30), (15, -60), (1, .58, .34), (.62, .34, .52), (.10, .13, .46), .55, (.90, .52, .46), 480, 3.5, .2, (1, .5, .45, .12))
MOODS['snowdusk'] = (1.0, (.80, .52, .95), (20, -52), (.85, .34, .46), (.24, .15, .48), (.03, .04, .20), .55, (.42, .24, .50), 430, 5, .8, (.5, .28, .55, .12))
MOODS['snownight'] = (.85, (.50, .66, 1), (38, -40), (.07, .18, .40), (.02, .06, .22), (.004, .012, .065), .75, (.06, .14, .33), 470, 6, 2.2, (.10, .20, .45, .14))
def lamps(k): [setattr(l.data, 'energy', 90 * k) for l in LAMPL]
_mood = mood
def mood(n, n2=None, k=0, az=0): _mood(n, n2, k, az); q = {'snow': 0, 'snowgold': .5, 'snowdusk': 1, 'snownight': 1}; lamps(lerp(q.get(n, 1), q.get(n2 or n, 1), k))

# ---------- moving things ----------
FLAKEM = mat((.92, .96, 1), .6, .35); FL = [ball((0, 0, -900), (1, 1, 1), FLAKEM, seg=6)]; FL += [put(FL[0].data, (0, 0, -900)) for _ in range(319)]; _fr = random.Random(77); FLP = [(_fr.random(), _fr.random(), _fr.random(), _fr.uniform(.6, 1.3), _fr.uniform(0, 6.3)) for _ in FL]
def snowfall(t, c, S=9, size=.022, v=1.1, wind=.3, n=320):
    """Flakes around the point c in a box 2S wide."""
    for o, (a_, b_, d_, k, ph) in zip(FL[:n], FLP):
        x = ((a_ * 2 * S + wind * t * k + .25 * math.sin(t * 1.3 * k + ph) - c[0]) % (2 * S)) - S; y = ((b_ * 2 * S - c[1]) % (2 * S)) - S; z = (d_ * S * 1.2 - t * v * k) % (S * 1.2); o.location = (c[0] + x, c[1] + y, z); q = size * k * (0 if (Vector(o.location) - cam.location).length < 1.0 else 1); o.scale = (max(.0005, q),) * 3
PUFFM = dustmat(); PUFFM.node_tree.nodes['Diffuse BSDF'].inputs[0].default_value = (.86, .91, 1, 1)
PUFF = [ball((0, 0, -900), (1, 1, 1), PUFFM, seg=18)]; PUFF += [put(PUFF[0].data, (0, 0, -900)) for _ in range(59)]
# breakable walls of stone bricks
BRM = [rockmat(c, None, 2.4) for c in ((.34, .30, .36), (.44, .34, .32), (.28, .30, .38))]; BRK = []
for m_ in BRM: me = rockmesh((.30, .19, .165), len(BRK) + 2, box_=1.0, amp=.05, freq=2, sub=3); me.materials.append(m_); BRK.append(me)
CAPB = prop(lambda: box((0, 0, 0), (.64, .48, .16), SNOW, .45))
class Wall:
    def __init__(s, nx=11, nz=9, seed=1):
        r = random.Random(seed); s.b = []
        for j in range(nz):
            for i in range(nx + j % 2): s.b.append((put(BRK[r.randrange(3)], (0, 0, -900)), ((i - (nx - 1 + j % 2) / 2) * .605, 0, .17 + j * .335), r.uniform(-.03, .03), r.random(), r.random()))
        for i in range(nx): s.b.append((put(CAPB, (0, 0, -900)), ((i - (nx - 1) / 2) * .605, 0, .17 + nz * .335 - .08), 0, r.random(), r.random()))
        WALLS.append(s)
    def at(s, x, y, rot=0, t=0, t0=99, hit=(0, 1.2), R=2.3, v=9, d=1):
        """Stands at (x, y). At t0 it is hit at hit=(sideways, height); bricks within R fly off along the wall's +y (d=1) or -y."""
        c_, s_ = math.cos(rot), math.sin(rot); gz = ground(x, y); u = t - t0
        for o, (bx, by, bz), tw, q, w in s.b:
            dx, dz = bx - hit[0], bz - hit[1]; k = math.hypot(dx, dz) / R; X, Y, Z, E = bx, by, bz, (0, 0, tw)
            if u > 0 and (k < 1 or (dz > 0 and abs(dx) < R * .9)):
                k = min(k, 1); sp = v * (1.15 - .75 * k) * (.7 + .6 * q); X += dx * 1.9 * u * (.6 + w); Y += d * sp * u; Z += (1.5 + 3.5 * w * (1 - k) + dz * .8) * u - 6.5 * u * u; E = (u * 9 * (q - .5), u * 9 * (w - .5), tw + u * 6 * (q - w))
                if Z < .14: Z = .14
            o.location = (x + X * c_ - Y * s_, y + X * s_ + Y * c_, gz + Z); o.rotation_euler = (E[0], E[1], E[2] + rot)
WALLS = []; [Wall(seed=i) for i in range(3)]
# voice waves: a shout is a fat soft yellow ring that fades, a whisper is a thin bright one that does not
def wavemat(c, e, al):
    m = D.materials.new('wave'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; [N.remove(n) for n in list(N)]; o, mx, tr, em = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*c, 1); em.inputs[1].default_value = e; mx.inputs[0].default_value = al; L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m, mx
WQ, WQX = wavemat((.55, .85, 1), 5, .8); WS, WSX = wavemat((1, .80, .30), 1.3, .3); NOHAZE += [WQ, WS]
QR = [torus((0, 0, -900), 1, .022, WQ) for _ in range(7)]; SR_ = [torus((0, 0, -900), 1, .13, WS) for _ in range(12)]
def wave(t, t0, p, ang, kind='q', i0=0, n=3, v=6, grow=1.6, life=.9, r0=.08, gap=.10, tilt=0, al=.8):
    """Rings leaving the mouth at p in direction ang (0 is -y, turning towards +x)."""
    dx, dy = math.sin(ang), -math.cos(ang); WQX.inputs[0].default_value = al if kind == 'q' else .8
    for i, o in enumerate((QR if kind == 'q' else SR_)[i0:i0 + n]):
        u = t - t0 - i * gap
        if 0 < u < life: o.location = (p[0] + dx * v * u, p[1] + dy * v * u, p[2] + tilt * u); q = (r0 + grow * u) * (1 if kind == 'q' else min(1, 4 * (life - u) / life)); o.scale = (q, q, q); o.rotation_euler = (pi / 2, 0, ang)
GLASSM = mat((.70, .88, 1), .05, 1.1); GL = [boxes([((0, 0, 0), (.26, .014, .36), None)], GLASSM)]; GL += [put(GL[0].data, (0, 0, -900)) for _ in range(139)]
def shatter(t, t0, y0=-12, y1=30, v=5):
    """Every window along the street bursts inwards."""
    r = random.Random(9); u = t - t0
    for i, o in enumerate(GL):
        sx = 1 if i % 2 else -1; y, z, w, q, e = r.uniform(y0, y1), r.choice((1.9, 4.8)) + r.uniform(-.5, .5), r.uniform(.3, 1), r.uniform(.5, 1.5), r.uniform(-9, 9); u_ = u - max(0, (y - y0) / 75)
        if u_ > 0: o.location = (sx * 7.1 - sx * v * w * u_, y + e * .12 * u_, max(.04, z + 1.5 * w * u_ - 4.9 * u_ * u_)); o.rotation_euler = (e * u_, q * 5 * u_, e); o.scale = (q,) * 3
HIDE += FL + PUFF + QR + SR_ + GL + [b[0] for w_ in WALLS for b in w_.b]

# ---------- cast ----------
FUR = D.materials.new('fur'); _s = NT(FUR); _v = _s.obj(); _n = _s.noise(_v, 26, 6, .7); _s.base(_s.mix(_n, (.90, .86, .82), (1, 1, .98))); _s.set(Roughness=1, Sheen_Weight=.5); _s.bump(_n, 1.0, .05)
def furball(pts, r, parent, m=None, seed=1): q = random.Random(seed); return remesh([ball((x + q.uniform(-.015, .015), y + q.uniform(-.015, .015), z + q.uniform(-.015, .015)), (r * q.uniform(.85, 1.15),) * 3, INKM, seg=10) for x, y, z in pts], m or FUR, parent, .022, 1)
def ring(rx, ry, z, n, cy=0): return [(rx * math.cos(i * 2 * pi / n), cy + ry * math.sin(i * 2 * pi / n), z) for i in range(n)]
def coat(f, c, trim=None, L=1.0): M = cloth(c, .8); o = box((0, 0, .36 - .30 * L), (.88, .60, .62 * L), M, .18, f.body, .90); trim and furball(ring(.44, .30, .36 - .60 * L, 22), .075, f.body, trim); return o
def ushanka(f, c):
    h = empty((0, 0, 0), f.head); M = cloth(c, 1.2); box((0, .03, .76), (.88, .80, .30), M, .35, h); [box((.445 * sx, .05, .36), (.10, .44, .52), M, .4, h) for sx in (-1, 1)]; box((0, .40, .44), (.84, .12, .50), M, .4, h)
    furball(ring(.45, .42, .66, 26, .02), .085, h); furball([(-.30 + .1 * i, -.40, .76) for i in range(7)], .10, h, seed=3); [furball([(.455 * sx, -.10 + .1 * i, .14 + .1 * (i % 2)) for i in range(4)], .09, h, seed=4) for sx in (-1, 1)]; return h
bo = Toon((.86, .58, .40), (.35, .20, .08), (.12, .06, .03), cloth((.86, .52, .08)), cloth((.16, .20, .34)), leather((.24, .12, .06)), 1.0); coat(bo, (.86, .52, .08), FUR); ushanka(bo, (.72, .07, .06))
for i in range(5): box((-.28 + .14 * i, -.365, .585), (.13, .07, .13), hairmat((.16, .07, .03)), .4, bo.head, .3, rot=(0, .3 * (i - 2), 0))
for k in range(3): box((0, -.245 - .03 * (k == 0), .46 - .22 * k), (.24, .05, .06), leather((.3, .15, .06)), .4, bo.body)
furball(ring(.34, .27, .74, 18), .10, bo.body); [furball(ring(.13, .15, -.19, 9), .05, e) for e in bo.elbows]
wren = Toon((.95, .76, .66), (.30, .62, .85), (.20, .22, .30), cloth((.62, .72, .84)), cloth((.30, .36, .50)), leather((.40, .44, .54)), .90); coat(wren, (.66, .76, .88), FUR, 1.15)
box((0, .05, .70), (.94, .84, .26), cloth((.72, .80, .92)), .4, wren.head); box((0, .36, .32), (.94, .20, .84), cloth((.72, .80, .92)), .4, wren.head); [box((.45 * sx, .06, .32), (.10, .72, .84), cloth((.72, .80, .92)), .4, wren.head) for sx in (-1, 1)]
furball([(.44 * math.cos(a_), -.36, .34 + .41 * math.sin(a_)) for a_ in [i * 2 * pi / 26 for i in range(26)]], .095, wren.head, seed=6)
for i in range(5): box((-.27 + .135 * i, -.362, .60), (.13, .05, .16), hairmat((.46, .50, .62)), .4, wren.head, .4, rot=(0, .28 * (i - 2), 0))
for sx in (-1, 1): box((.31 * sx, -.34, .30), (.09, .06, .46), hairmat((.46, .50, .62)), .45, wren.head, .6)
WSC = empty((0, 0, .12), wren.head); _k = knit((.20, .46, .74), 8); remesh([box((0, -.02, 0), (.86, .78, .23), INKM, .45)], _k, WSC, .022, 4); WST = empty((.24, -.36, .02), wren.body); box((0, -.04, .40), (.20, .08, .74), _k, .35, WST)
furball(ring(.33, .26, .76, 18), .09, wren.body); [furball(ring(.13, .15, -.19, 9), .05, e) for e in wren.elbows]
SLATE = empty((0, -.34, .18), wren.body); box((0, 0, 0), (.44, .05, .34), WOOD, .15, SLATE); box((0, -.02, 0), (.36, .03, .26), mat((.05, .07, .09), .7), .1, SLATE); [cyl((.16 * sx, .02, .32), .010, .36, leather((.3, .2, .1)), SLATE, n=6, rot=(0, -.25 * sx, 0)) for sx in (-1, 1)]
FING = box((.02, -.03, -.53), (.085, .095, .22), mat((.95, .76, .66), .45), .45, wren.eR); FING.hide_render = True
def scarfdown(k): WSC.location.z = .12 - .26 * k
crake = Toon((.94, .78, .66), (.50, .62, .15), (.05, .05, .06), cloth((.08, .30, .20)), cloth((.10, .11, .14)), leather((.08, .07, .09)), 1.20); coat(crake, (.08, .30, .20), None, 1.2); hair_spiky((.05, .06, .09), crake.head, 12, 24, 1.1)
furball([p for p in ring(.46, .36, .70, 24) + ring(.50, .40, .60, 24) if p[1] > -.22] + [(.30 * q, -.30, .56 - .0 * q) for q in (-1, 1)], .12, crake.body, hairmat((.20, .15, .17)), 5); belt(crake.body, (.10, .07, .05), False); [ball((.0, -.315, .62 - .18 * i), (.035, .025, .035), BRASS, crake.body, 12) for i in range(4)]
SKN = [(1, .76, .58), (.6, .38, .25), (.9, .64, .46), (.42, .26, .17), (1, .82, .68), (.75, .5, .34)]; CTS = [(.55, .12, .14), (.14, .32, .55), (.52, .36, .10), (.28, .42, .20), (.45, .20, .46), (.16, .42, .44), (.70, .32, .12), (.30, .32, .42)]; folk = []; HATS = []
for i in range(8):
    c = Toon(SKN[i % 6], [(.3, .45, .7), (.4, .25, .1), (.25, .5, .3)][i % 3], [(.10, .05, .04), (.5, .3, .12), (.5, .5, .5)][i % 3], (knit if i % 3 == 0 else cloth)(CTS[i]), cloth([(.2, .18, .2), (.16, .2, .32), (.3, .22, .16)][i % 3]), leather((.18, .10, .07)), [1.04, 1.1, .96, 1.14, 1.0, 1.06, .74, 1.02][i]); coat(c, CTS[i], FUR if i % 2 else None); HC = [(.12, .07, .05), (.55, .32, .12), (.55, .55, .57)][i % 3]
    hair_flat(HC, c.head, long=i in (2, 4)); i % 4 == 3 and beard_(HC, c.head, .26); scarf([(.85, .25, .15), (.9, .75, .3), (.3, .6, .8), (.8, .8, .75)][i % 4], c.body, i % 2 == 0)
    h = empty((0, 0, 0), c.head); K_ = knit(CTS[(i + 3) % 8], 8)
    if i % 2: cyl((0, .02, .76), .60, .06, cloth(dk(CTS[(i + 3) % 8], .7)), h, n=28); cyl((0, .02, .95), .37, .38, cloth(dk(CTS[(i + 3) % 8], .7)), h, .33, 28); torus((0, .02, .82), .37, .035, cloth((.8, .6, .2)), h)
    else: remesh([box((0, .03, .78), (.90, .80, .28), INKM, .45), ball((0, .03, .90), (.40, .36, .22), INKM)], K_, h, .024, 4); furball([(.0, .03, 1.16), (.05, 0, 1.18), (-.05, .05, 1.18), (0, .06, 1.22)], .10, h, seed=i)
    folk.append(c); HATS.append(h)
def hatfly(i, t, t0, side=1, seed=0):
    u = t - t0
    if u > 0: HATS[i].location = (side * 1.3 * u, .25 * u, 2.6 * u - 2.4 * u * u); HATS[i].rotation_euler = (1.5 * u, side * 3.2 * u, 2 * u)
FIGS += [bo, wren, crake] + folk
# the dinner table
TABLE = empty((0, 0, -900))
def _table():
    box((0, 0, .80), (3.4, 1.15, .10), WOOD, .2); [box((1.5 * sx, .42 * sy, .4), (.14, .14, .8), DARKW, .1) for sx in (-1, 1) for sy in (-1, 1)]; box((0, 0, .86), (.9, 1.2, .03), cloth((.70, .10, .10)), .1)
    for sx in (-1, 0, 1): cyl((1.1 * sx, -.28, .88), .20, .03, mat((.86, .86, .82), .3), None, .23, 24); ball((1.1 * sx, -.28, .92), (.12, .10, .06), mat([(.62, .30, .10), (.75, .48, .14), (.35, .45, .12)][sx + 1], .6), seg=14)
    cyl((0, .2, 1.02), .24, .28, metal((.35, .36, .42)), None, .28, 24); torus((0, .2, 1.16), .28, .025, IRON); ball((0, .2, 1.14), (.25, .25, .06), mat((.80, .36, .08), .4)); [cyl((.62 * sx, .22, 1.02), .035, .28, mat((.95, .92, .85), .6), n=10) for sx in (-1, 1)]; [ball((.62 * sx, .22, 1.22), (.03, .03, .06), GLOW, seg=10) for sx in (-1, 1)]
put(prop(_table), (0, 0, 0), 0, 1, TABLE); SALT = empty((0, 0, -900)); cyl((0, 0, .08), .06, .16, mat((.9, .9, .92), .2), SALT, .05, 16); cyl((0, 0, .18), .055, .05, metal((.8, .8, .85), .2), SALT, .035, 16)
SMAN = empty((0, 0, -900)); rock((0, 0, .42), (.56, .54, .48), SNOW, 2, SMAN, box_=.05, amp=.05); rock((0, 0, 1.12), (.40, .39, .36), SNOW, 3, SMAN, box_=.05, amp=.05); rock((0, 0, 1.64), (.29, .28, .27), SNOW, 4, SMAN, box_=.05, amp=.05); [ball((.10 * sx, -.26, 1.70), (.035, .03, .035), INKM, SMAN, 10) for sx in (-1, 1)]; cyl((0, -.36, 1.62), .05, .26, mat((1, .42, .06), .6), SMAN, .006, 10, rot=(pi / 2, 0, 0)); [ball((0, -.385 + .02 * i, 1.0 + .16 * i), (.035, .03, .035), INKM, SMAN, 10) for i in range(3)]; torus((0, 0, 1.40), .27, .07, knit((.8, .15, .12)), SMAN)
def _bird(): ball((0, 0, .13), (.12, .16, .12), mat((.75, .16, .10), .7)); ball((0, -.11, .24), (.085, .085, .085), mat((.30, .22, .18), .7), seg=14); cyl((0, -.21, .24), .025, .07, mat((1, .6, .1), .4), None, .003, 8, rot=(pi / 2, 0, 0)); box((0, .18, .14), (.08, .18, .03), mat((.25, .18, .15), .7), .2); [ball((.05 * sx, -.17, .27), (.018, .018, .022), INKM, seg=8) for sx in (-1, 1)]; [cyl((.04 * sx, 0, .01), .008, .07, mat((.5, .3, .1), .6), n=6) for sx in (-1, 1)]
BIRD = put(prop(_bird), (0, 0, -900)); FENCE = prop(_fence); FEN = [put(FENCE, (0, 0, -900)) for _ in range(3)]
HIDE += [TABLE, SALT, SMAN, BIRD, MOON] + FEN
def mouth(f):
    """World position of a figure's mouth."""
    bpy.context.view_layer.update(); return f.head.matrix_world @ Vector((0, -.42, .19))
def clear(r=1.9):
    """Nothing that flies may cover the lens: hide bricks, puffs and glass right in front of the camera."""
    c = cam.location
    for o in [b[0] for w_ in WALLS for b in w_.b] + GL + SHARD:
        if (o.location - c).length < r: o.location.z = -900
    for o in PUFF:
        if (o.location - c).length < r + o.scale.x: o.location.z = -900
def _r1(t):
    for h in HATS: h.location = (0, 0, 0); h.rotation_euler = (0, 0, 0)
    WSX.inputs[0].default_value = .3; scarfdown(0); FING.hide_render = True; SLATE.location = (0, -.34, .18); SLATE.rotation_euler = (-.12, 0, 0); WST.rotation_euler = (.05 * math.sin(t * 2.3), .06 * math.sin(t * 1.7), 0); SMAN.scale = (1, 1, 1); SMAN.rotation_euler = (0, 0, 0)
    for o in HOUSEO: o.location.z = o.get('z0', o.location.z)
for o in HOUSEO: o['z0'] = o.location.z
RESETS.append(_r1)
