# Set pieces for The Quiet One, Parts 2 to 5: the King, the great bell, Wren's chalk words, the mountain in halves, the snow wave, the storm ceiling.
# Loaded right after city.py.
WST.scale = (1, 1, .80); WST.location.z = -.02                            # the scarf's tail stays out of the hood

# ---------- the King ----------
BFUR = D.materials.new('blackfur'); _s = NT(BFUR); _v = _s.obj(); _n = _s.noise(_v, 24, 6, .7); _s.base(_s.mix(_n, (.012, .012, .022), (.10, .10, .15))); _s.set(Roughness=.8, Sheen_Weight=.35); _s.bump(_n, 1.0, .05)
king = Toon((.90, .74, .64), (.55, .58, .66), (.34, .34, .38), cloth((.16, .05, .10)), cloth((.06, .06, .10)), leather((.05, .05, .07)), 1.62)
coat(king, (.17, .045, .09), None, 1.15); hair_flat((.34, .34, .38), king.head, long=True); remesh([tuft((-.30 + i * .12, -.33, -.06 - .05 * (1 - abs(i - 2.5) / 2.5)), .30 * (1.3 - abs(i - 2.5) * .2), .2, pi - .1, 0) for i in range(6)] + [box((.39 * sx, -.14, .10), (.1, .36, .36), INKM, .3) for sx in (-1, 1)] + [box((.13 * sx, -.37, .225), (.20, .06, .055), INKM, .4, None, 1, (0, .22 * sx, 0)) for sx in (-1, 1)], hairmat((.34, .34, .38)), king.head)
CAPE = box((0, .26, .06), (1.46, .30, 1.36), BFUR, .30, king.body, .66); [box((.50 * sx, -.02, .06), (.20, .62, 1.34), BFUR, .35, king.body, .8) for sx in ()]; furball(ring(.50, .40, .68, 26) + ring(.56, .44, .56, 28), .135, king.body, BFUR, 7); furball([(x / 12 * .66, .26, -.58) for x in range(-12, 13)], .15, king.body, BFUR, 8)
ball((0, -.50, .58), (.075, .04, .075), mat((.45, .03, .06), .1, .5), king.body); torus((0, -.49, .58), .085, .022, IRON, king.body, (pi / 2, 0, 0))
CIRON = metal((.20, .21, .26), .30)
def _crown():
    cyl((0, 0, .07), .43, .15, CIRON, n=32, r2=.45); torus((0, 0, .0), .435, .03, IRON); torus((0, 0, .145), .45, .025, IRON)
    for i in range(9):
        a_ = i * 2 * pi / 9 - pi / 2; h_ = .44 if i % 2 == 0 else .28; cyl((.44 * math.cos(a_), .44 * math.sin(a_), .13 + h_ / 2), .085, h_, CIRON, None, .006, 4, rot=(0, 0, a_)); ball((.455 * math.cos(a_), .455 * math.sin(a_), .07), (.032, .032, .032), mat((.45, .03, .06), .1, .8), seg=10)
CROWNM = prop(_crown); CROWN = put(CROWNM, (0, 0, .66), 0, (1, .92, 1), king.head); CROWN2 = put(CROWNM, (0, 0, -900))
FIGS.append(king)
def crowned(k): CROWN.hide_render = not k

# ---------- the great bell on its frame, hung low enough to lean into ----------
BSTONE = rockmat((.34, .33, .38), None, 2.2)
def _frame():
    for sx in (-1, 1):
        box((1.75 * sx, 0, 2.1), (.34, .40, 4.3), DARKW, .10); box((1.75 * sx, 0, .12), (.9, 1.5, .28), BSTONE, .25); [box((1.75 * sx, .5 * sy, .75), (.16, .18, 1.5), DARKW, .12, rot=(.55 * sy, 0, 0)) for sy in (-1, 1)]; box((1.2 * sx, 0, 3.72), (.16, .2, 1.3), DARKW, .12, rot=(0, .8 * sx, 0))
    box((0, 0, 4.25), (4.6, .46, .42), DARKW, .12); box((0, 0, 4.53), (4.8, .66, .18), SNOW, .45); [torus((.35 * sx, 0, 4.0), .13, .04, IRON, rot=(pi / 2, 0, 0)) for sx in (-1, 1)]
BFRAME = put(prop(_frame), (0, 0, -900))
def _bigbell():
    pr = [(0, 0), (.30, -.02), (.52, -.12), (.62, -.35), (.68, -.75), (.76, -1.15), (.92, -1.50), (1.12, -1.78), (1.16, -1.90), (1.06, -1.93), (.90, -1.72), (.60, -1.2), (.0, -.9)]; n = 48; V, F = [], []
    for r_, z_ in pr: V += [(r_ * math.cos(i * 2 * pi / n), r_ * math.sin(i * 2 * pi / n), z_) for i in range(n)]
    for j in range(len(pr) - 1): F += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    me = D.meshes.new('bell'); me.from_pydata(V, [], F); m = metal((.62, .36, .14), .30); me.materials.append(m); o = col(D.objects.new('bell', me)); smooth(o); b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 1
    [torus((0, 0, z_), r_, .035, BRASS) for r_, z_ in ((.655, -.42), (.70, -.72), (1.02, -1.60))]; torus((0, 0, .12), .17, .06, IRON, rot=(pi / 2, 0, 0)); ball((0, 0, -1.86), (.20, .20, .22), IRON); cyl((0, 0, -1.4), .04, .9, IRON, n=8)
    for i in range(8): a_ = i * pi / 4; box((.735 * math.cos(a_), .735 * math.sin(a_), -.98), (.05, .16, .16), BRASS, .2, rot=(0, .1, a_ + .0))
BELL = put(prop(_bigbell), (0, 0, -900))
def bell(x, y, t, hits=(), amp=.10):
    """The bell in its frame at (x, y), swinging after each time in hits."""
    g = ground(x, y); BFRAME.location = (x, y, g); BELL.location = (x, y, g + 3.88); s_ = sum(amp * math.exp(-1.5 * (t - h_)) * math.sin(7.5 * (t - h_)) for h_ in hits if t > h_); BELL.rotation_euler = (s_, 0, 0)
BSNOW = put(CAPB.copy() if False else CAPB, (0, 0, -900))

# ---------- chalk words on Wren's slate ----------
CHALK = mat((.96, .97, 1), .9, .55); _font = D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'PatrickHand-Regular.ttf')) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'PatrickHand-Regular.ttf')) else None
def chalk(txt, size, x, z):
    """Words as separate meshes so that they can appear one at a time."""
    L = []
    c = D.curves.new('t', 'FONT'); c.body = txt; c.size = size; c.extrude = .0012; c.offset = .0010; c.align_x = 'CENTER'
    if _font: c.font = _font
    o = col(D.objects.new('t', c)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = D.meshes.new_from_object(e); D.objects.remove(o); me.materials.clear(); me.materials.append(CHALK)
    q = put(me, (x, -.040, z), (pi / 2, 0, 0), 1, SLATE); q.hide_render = True; return q
CH1 = [chalk('I was five.', .088, 0, .050), chalk('I said', .088, -.02, -.028), chalk('goodnight.', .088, 0, -.106)]
def chalked(k):
    for i, o in enumerate(CH1): o.hide_render = i >= k

# ---------- the mountain: whole, and as two halves ----------
WHOLE = peak(0, 330, 175, 205, 3.1, 0, 200)
def _half(side):
    me = SPLIT.data.copy()
    for v in me.vertices:
        if v.co.x * side < 0: v.co.z = -80
    for p in me.polygons: pass
    o = col(D.objects.new('half', me)); return o
HALFL, HALFR = _half(-1), _half(1)
for o in (HALFL, HALFR):                                                    # turn them about their feet
    for v in o.data.vertices: v.co.y -= 330
    o.location.y = 330
def mountain(kind, k=0):
    """'split' as in Part 1, 'whole' before Wren, 'fall' with k 0..1 for the right half coming down, 'one' when it is gone."""
    SPLIT.hide_render = kind != 'split'; WHOLE.hide_render = kind != 'whole'; HALFL.hide_render = kind not in ('fall', 'one'); HALFR.hide_render = kind != 'fall'
    HALFR.location = (14 * k, 330 - 60 * k, -150 * k * k); HALFR.rotation_euler = (.55 * k, .20 * k, 0)
RUB = [put(CL[i % 4], (0, 0, -900)) for i in range(26)]; RUBM = D.materials.new('rub'); _s = NT(RUBM); _v = _s.obj(); _n = _s.noise(_v, 1.6, 9, .68); _s.base(_s.mix(_s.ramp(_n, [(.36, (0, 0, 0)), (.60, (1, 1, 1))]), (.36, .44, .68), (.90, .93, 1))); _s.set(Roughness=1, Emission_Color=(.45, .52, .8, 1), Emission_Strength=.08); _s.bump(_n, 1.0, .5)
for i in range(4): me = CL[i].copy(); me.materials.clear(); me.materials.append(RUBM); [setattr(o, 'data', me) for o in RUB[i::4]]
def avalanche(t, t0, c=(50, 250, 20), spread=90, size=16, speed=26):
    """Boiling snow at the mountain's foot, growing towards the city."""
    r = random.Random(5); u = t - t0
    for i, o in enumerate(RUB):
        a_, b_, q, w = r.uniform(-1, 1), r.random(), r.uniform(.6, 1.3), r.uniform(0, 6); k = max(0, u - .5 * b_)
        if k > 0: g = min(1, k * .8); o.location = (c[0] + a_ * spread * (.4 + .6 * g), c[1] - speed * k * (.6 + .6 * b_), c[2] * (.2 + b_) + 7 * k); o.scale = (size * q * (.3 + g),) * 3; o.rotation_euler = (.25 * k, 0, w + .1 * k)

def cavity(o, vals):
    at = o.data.attributes.new('cav', 'FLOAT', 'POINT'); at.data.foreach_set('value', vals); return o
def cav(s): a_ = s.n('Attribute'); a_.attribute_name = 'cav'; return a_.outputs['Fac']

# ---------- the snow wave that hangs over the roofs ----------
def _wave(W=170, H=34, nx=460, ny=260, seed=2):
    P = [(95, -2), (60, 7), (34, 19), (14, 29), (2, 33.5), (-9, 33), (-17, 28), (-19.5, 22.5), (-16, 20), (-10, 19.5), (-5, 16), (-2.5, 10), (-4, 4), (-9, -1)]
    def cr(v):
        f = v * (len(P) - 1); i = min(len(P) - 2, int(f)); u = f - i; g = lambda j: P[max(0, min(len(P) - 1, j))]; a_, b_, c_, d_ = g(i - 1), g(i), g(i + 1), g(i + 2)
        return tuple(.5 * (2 * b_[k] + (c_[k] - a_[k]) * u + (2 * a_[k] - 5 * b_[k] + 4 * c_[k] - d_[k]) * u * u + (3 * b_[k] - a_[k] - 3 * c_[k] + d_[k]) * u ** 3) for k in (0, 1))
    def bil(q): d = mnoise.voronoi(q)[0]; return math.sqrt(max(0, 1 - min(1, d[0] * 1.15) ** 2))
    C_ = []
    def f(u, v):
        x = (u - .5) * W; y, z = cr(v); y1, z1 = cr(min(1, v + .004)); y0, z0 = cr(max(0, v - .004)); ty, tz = y1 - y0, z1 - z0; L = math.hypot(ty, tz) or 1; ny_, nz_ = tz / L, -ty / L
        hx_ = 1 + .16 * mnoise.noise(Vector((x * .035, seed, 0))) + .07 * mnoise.noise(Vector((x * .11, seed, 3))); q = Vector((x, y * 1.0, z)); w = ss(.12, .45, v)
        q = q + 2.2 * Vector((mnoise.noise(q * .13), mnoise.noise(q * .13 + Vector((7, 0, 0))), mnoise.noise(q * .13 + Vector((0, 9, 0))))); b1, b2, b3 = bil(q * .15 + Vector((seed, 0, 0))), bil(q * .37), bil(q * .95); d = w * (4.6 * b1 + 1.9 * b2 + .75 * b3) + (1 - w) * 1.2 * mnoise.noise(q * .08); C_.append(1 - w + w * (.50 * b1 + .32 * b2 + .18 * b3) ** 1.6); push = 5 * mnoise.noise(Vector((x * .05, 9, seed)))
        return (x, y * hx_ - ny_ * 0 + ny_ * -d + push * w, z * hx_ + nz_ * -d * -1)
    return cavity(grid(nx, ny, f, WAVEM), C_)
def _wavemat():
    m = D.materials.new('wavesnow'); s = NT(m); v = s.obj(); n = s.noise(v, .5, 8, .65); k = s.ramp(cav(s), [(.25, (0, 0, 0)), (.85, (1, 1, 1))]); s.base(s.mix(k, (.16, .24, .48), s.mix(n, (.70, .78, .93), (.93, .95, 1)))); s.link(s.mix(k, (.02, .035, .10), (.30, .36, .58)), s.b.inputs['Emission Color']); s.set(Roughness=.8, Subsurface_Weight=.12, Subsurface_Scale=.8, Emission_Strength=.45); s.b.inputs['Subsurface Radius'].default_value = (.3, .6, 1); s.bump(n, .9, .8); return m
WAVEM = _wavemat(); SWAVE = _wave(); SWAVE.location.z = -900
def snowwave(y, k=1, sx=1):
    """The wave's crest at street position y, k of its full height."""
    SWAVE.location = (0, y, -1.5); SWAVE.scale = (sx, .55 + .45 * k, k)

# ---------- the storm ceiling that splits open ----------
def _stormmat():
    m = D.materials.new('storm'); s = NT(m); v = s.obj(); n = s.noise(v, .03, 8, .6); x = s.xyz(v)[0]; n3 = s.noise(v, .12, 6, .65); e = s.ramp(s.math('ADD', s.math('DIVIDE', x, 60), s.math('MULTIPLY', s.math('SUBTRACT', n3, .5), .5)), [(.0, (1, 1, 1)), (.14, (.22, .22, .22)), (.40, (0, 0, 0))]); global SPLITK; SPLITK = s.n('Value').outputs[0]; e = s.math('MULTIPLY', e, SPLITK); k = s.ramp(cav(s), [(.2, (0, 0, 0)), (.9, (1, 1, 1))]); s.base(s.mix(n, (.05, .06, .11), (.22, .24, .36))); s.set(Roughness=1)
    s.bump(n3, 1, 4); c = s.mix(e, s.mix(k, (.012, .015, .04), (.10, .11, .20)), s.mix(k, (.25, .36, .70), (.85, .92, 1))); s.link(c, s.b.inputs['Emission Color']); s.b.inputs['Emission Strength'].default_value = .55; return m
STORMM = _stormmat()
def _ceil(seed):
    C_ = []
    def f(u, v):
        X, Y = u ** 1.6 * 420, -140 + v * 640; q = Vector((X * .018 + seed, Y * .018, seed)); rag = 9 * mnoise.noise(Vector((Y * .03, seed, 0))) + 4 * mnoise.noise(Vector((Y * .10, seed, 1))) if u < .5 else 0; q = q + .5 * Vector((mnoise.noise(q * 1.1), mnoise.noise(q * 1.1 + Vector((5, 0, 0))), 0)); d1, d2, d3 = (math.sqrt(max(0, 1 - min(1, 1.1 * mnoise.voronoi(q * m_)[0][0]) ** 2)) for m_ in (1, 2.6, 6)); C_.append((.5 * d1 + .3 * d2 + .2 * d3) ** 1.5); rag -= 7 * d2 + 3 * d3 if u < .5 else 0
        return (X + rag * (1 - min(1, u * 4)), Y, 126 - 28 * d1 - 11 * d2 - 5 * d3 + 30 * (1 - min(1, u * 14)) ** 2)
    return cavity(grid(230, 380, f, STORMM), C_)
CEIL = [_ceil(3), _ceil(8)]
def storm(k=None):
    if k is not None: SPLITK.node.outputs[0].default_value = min(1, k * 8); [setattr(o, 'hide_render', True) for o, *_ in CLOUDS]
    else: [setattr(o, 'hide_render', False) for o, *_ in CLOUDS]
    """None: no ceiling. 0: closed. 1: split wide open."""
    for i, o in enumerate(CEIL): sx = 1 if i else -1; o.hide_render = k is None; o.scale = (sx, 1, 1); o.location = (sx * (-2 + 72 * (k or 0)), 0, 0)
drift_ = rock((0, 0, -900), (3.4, 1.6, 1.62), SNOW, 5, None, box_=.5, amp=.05, freq=.6, sub=5)          # a snowy roof ridge to stand on
DAIS = put(prop(lambda: [box((0, .2, .10), (3.6, 3.0, .22), BSTONE, .2), box((0, .2, .31), (3.0, 2.4, .22), BSTONE, .2), box((0, .2, .52), (2.4, 1.9, .22), BSTONE, .2)]), (0, 0, -900))
# something enormous on the far side of the mountain: a dark shape against the stars, and two pale eyes
SHM = D.materials.new('shadow'); _s = NT(SHM); _s.base((.004, .006, .018)); _s.set(Roughness=1, Emission_Color=(.010, .018, .055, 1), Emission_Strength=1); SHADOW = empty((0, 0, -900)); _o = remesh([box((0, 0, 60), (150, 70, 150), INKM, .35), box((0, 0, 165), (105, 60, 92), INKM, .38)] + [cyl((x * sx, 0, z), r_, h_, INKM, None, r_ * .5, 10, rot=(0, a_ * sx, 0)) for sx in (-1, 1) for x, z, r_, h_, a_ in ((44, 218, 6, 52, .75), (76, 250, 5, 52, .35), (62, 252, 4.5, 40, -.25), (92, 236, 4.5, 40, 1.0), (88, 280, 4, 36, -.1))], SHM, SHADOW, 3.0, 3)
_e = D.materials.new('sheye'); _s = NT(_e); _s.base((.8, .9, 1)); _s.set(Emission_Color=(.62, .82, 1, 1), Emission_Strength=0); SHEYE = _s.b; [ball((23 * sx, -33, 168), (8.5, 3, 5.0), _e, SHADOW, 20) for sx in (-1, 1)]; NOHAZE += [SHM, _e]
HIDE += [SHADOW, drift_, DAIS, BFRAME, BELL, CROWN2, SWAVE, BSNOW] + RUB
def _r2(t):
    mountain('split'); storm(None); chalked(0); crowned(1); CROWN2.rotation_euler = (0, 0, 0); CROWN2.scale = (1.62, 1.5, 1.62); SWAVE.scale = (1, 1, 1); wren.root.scale = (wren.h,) * 3; SLATE.scale = (1, 1, 1); WST.scale = (1, 1, .80); CAPE.rotation_euler = (.04 * math.sin(t * 1.9), 0, 0)
RESETS.append(_r2)
