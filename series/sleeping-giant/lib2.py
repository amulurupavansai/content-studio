# Extra cast and props for Parts 2 to 5. Run after lib.py.
MATCH = ball((0, 0, -900), (.03, .03, .06), LANG)
# the Collector: tall hat, monocle, and a coat that is not his
PURP = (.24, .06, .34); collector = Toon((.86, .80, .78), (.62, .18, .85), (.10, .06, .12), cloth(PURP), cloth((.09, .07, .12)), leather((.08, .05, .07)), 1.32)
hair_flat((.12, .09, .14), collector.head, long=True); _HM = cloth((.07, .05, .09)); cyl((0, .02, .74), .60, .06, _HM, collector.head, n=32); cyl((0, .02, 1.12), .36, .78, _HM, collector.head, .41, 32); cyl((0, .02, .84), .375, .13, cloth((.55, .10, .60)), collector.head, .38, 32); box((.0, -.38, .84), (.12, .04, .16), GOLD, .3, collector.head)
torus((.13, -.37, .37), .115, .014, GOLD, collector.head, (pi / 2, 0, 0)); [cyl((.24 + .015 * i, -.36, .27 - .05 * i), .006, .05, GOLD, collector.head, n=6) for i in range(5)]
for sx in (-1, 1): remesh([tuft((.07 * sx, -.37, .235), .2, .07, 0, 1.35 * sx), tuft((.2 * sx, -.37, .27), .16, .05, 0, .75 * sx)], hairmat((.10, .07, .12)), collector.head, .012, 3)
box((0, .02, .06), (.86, .56, 1.08), COAT, .12, collector.body, .92); box((0, -.275, .32), (.2, .02, .72), cloth(PURP), .1, collector.body); CPATCH = box((-.24, -.275, .22), (.17, .02, .17), knit((.15, .50, .16)), .1, collector.body, rot=(0, .12, 0)); stitches(collector.body, [(-.24 + dx, -.288, .22 + dz, v) for dx, dz, v in ((-.07, .085, 0), (0, .09, 0), (.07, .085, 0), (-.07, -.085, 0), (0, -.09, 0), (.07, -.085, 0), (-.09, 0, 1), (.09, 0, 1))])
box((0, .06, .76), (.86, .60, .22), cloth((.55, .10, .60)), .4, collector.body); [ball((-.3 + .15 * i, -.29, -.16), (.05, .05, .05), mat([(.9, .3, 1), (.4, .8, 1), (1, .7, .2)][i % 3], .1, 1.2), collector.body, 12) for i in range(5)]
FIGS.append(collector)
CCAPE = box((0, .34, .0), (.86, .06, 1.5), cloth((.16, .04, .22)), .4, collector.body)
# a jar with a small sad giant in it
def glassmat():
    m = D.materials.new('glass'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; [N.remove(n) for n in list(N)]; o, mx, tr, gl, lw = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeBsdfGlossy'), N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .25; gl.inputs['Roughness'].default_value = .05; tr.inputs[0].default_value = (.9, .95, 1, 1)
    L.new(lw.outputs['Facing'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
JAR = empty((0, 0, -900)); cyl((0, 0, .22), .2, .44, glassmat(), JAR, .2, 32); cyl((0, 0, .47), .17, .08, leather((.45, .25, .12)), JAR); torus((0, 0, .43), .2, .018, GOLD, JAR); torus((0, 0, .02), .2, .018, GOLD, JAR); JARL = light((0, 0, .2), 0, (.8, .5, 1), .1, 'POINT', parent=JAR)
jarling = Giant(.36, (.42, .40, .50), None, (.8, .5, 1), 91, .95); GIANTS.append(jarling)
BOOK = empty((0, 0, -900)); box((0, 0, 0), (.62, .46, .07), leather((.30, .07, .10)), .15, BOOK); [box((.15 * sx, 0, .045), (.28, .42, .04), mat((.92, .87, .74), .8), .1, BOOK, rot=(0, -.08 * sx, 0)) for sx in (-1, 1)]; [box((.15 * sx, .13 - i * .06, .072), (.2, .012, .004), mat((.6, .2, .9), .5, 2.5), 0, BOOK, rot=(0, -.08 * sx, 0)) for sx in (-1, 1) for i in range(5)]
# the Hoard: a giant built from other people's giants
def _hd(seed, c, glow):
    def b():
        M = rockmat(c, None, 1.3); rock((0, 0, 0), (.60, .5, .52), M, seed, None, sub=3); rock((0, -.42, .2), (.5, .16, .12), M, seed + 1, None, sub=3); rock((0, -.36, -.32), (.42, .2, .15), M, seed + 2, None, sub=3); [ball((.24 * sx, -.47, .03), (.12, .07, .09), mat(glow, .3, 4), seg=14) for sx in (-1, 1)]
    return b
HEADS = [prop(_hd(100 + 7 * i, c, g)) for i, (c, g) in enumerate((((.34, .30, .40), (.75, .3, 1)), ((.42, .30, .30), (.9, .4, 1)), ((.28, .34, .36), (.6, .4, 1)), ((.45, .38, .28), (.8, .35, .9))))]
HOARD_H = 62; hoard = Giant(HOARD_H, (.20, .16, .26), None, (.70, .16, 1), 33, 1.12); GIANTS.append(hoard); HOARDH = []
def _hoard():
    r = random.Random(21); S = hoard
    for i in range(24):
        th, z = r.uniform(-1.35, 1.35), r.uniform(.05, 1.45); R_ = 1.0 if z > .45 else .82; p = (1.12 * R_ * math.sin(th) * 1.05, -.70 * R_ * math.cos(th) ** .6 if math.cos(th) > 0 else 0, z); HOARDH.append(put(HEADS[i % 4], p, (r.uniform(-.2, .2), r.uniform(-.35, .35), th * .8), r.uniform(.24, .40), S.body))
    for sx, a_, e_ in ((-1, S.arms[0], S.elb[0]), (1, S.arms[1], S.elb[1])):
        for q, par in (((0, -.36, .05), a_), ((.3 * sx, -.1, -.1), a_), ((0, -.26, -.55), a_), ((0, -.36, -.2), e_), ((.3 * sx, -.12, -.35), e_), ((0, -.40, -.75), e_)): HOARDH.append(put(HEADS[r.randrange(4)], q, (0, r.uniform(-.3, .3), .9 * sx if abs(q[0]) > .1 else 0), r.uniform(.22, .33), par))
    for sx, l in zip((-1, 1), S.legs): [HOARDH.append(put(HEADS[r.randrange(4)], q, (0, 0, 0), .26, l)) for q in ((0, -.36, -.1), (.02, -.42, -.65))]
    for i in range(9): t = -pi / 2 + (i - 4) * .36; cyl((.46 * math.cos(t), .06 + .42 * math.sin(t), 1.12 + .08 * (i % 2)), .11, .62 + .2 * (i % 2), IRON, S.head, .01, 6, rot=(-.25 * math.sin(t), .25 * math.cos(t), 0))
    for i in range(13): u = i / 12 * 2 - 1; torus((u * .92, -.80 + .22 * u * u, 1.35 - .62 * (1 - u * u)), .085, .024, IRON, S.body, (pi / 2 * (i % 2), 0, pi / 2 * (1 - i % 2) + .3))
_hoard()
def hoard_at(x, y, rot=pi, z=-48.5): hoard.at(x, y, rot, z); return hoard
# the cage on the Hoard's chest
CAGE = empty((0, 0, -900)); cyl((0, 0, .0), 1.25, .16, IRON, CAGE, n=32); cyl((0, 0, 3.7), 1.25, .3, IRON, CAGE, .35, 32); torus((0, 0, 4.1), .3, .06, IRON, CAGE, (pi / 2, 0, 0)); [cyl((1.14 * math.cos(i * pi / 6), 1.14 * math.sin(i * pi / 6), 1.85), .04, 3.6, IRON, CAGE, n=10) for i in range(12)]; torus((0, 0, 2.78), 1.14, .04, IRON, CAGE)
# more lanterns
_lm = LAN.children[0].data if LAN.children[0].type == 'MESH' and LAN.children[0] is not FLAME else [c for c in LAN.children if c.type == 'MESH' and c is not FLAME][0].data
LANS = []
for i in range(16): e = empty((0, 0, -900)); put(_lm, (0, 0, 0), 0, 1, e); f_ = put(FLAME.data, (0, 0, -.34), 0, 1, e); l_ = light((0, 0, -.33), 0, (1, .55, .18), .1, 'POINT', parent=e) if i < 7 else None; LANS.append((e, f_, l_))
def lan(i, x, y, z, k=1.0, t=0, e=40): o, f_, l_ = LANS[i]; o.location = (x, y, z); f_.scale = (max(.001, k),) * 3; (setattr(l_.data, 'energy', e * k * (1 + .08 * math.sin(t * 21 + i))) if l_ else None)
def hand(f, side): """World position of a figure's hand."""; bpy.context.view_layer.update(); return (f.eL if side == 'L' else f.eR).matrix_world @ Vector((0, -.05, -.42))
# steam and rope
STEAM = [ball((0, 0, -900), (1, 1, 1), dustmat(), seg=16)]; STEAM[0].data.materials[0].node_tree.nodes['Diffuse BSDF'].inputs[0].default_value = (.95, .97, 1, 1); STEAM += [put(STEAM[0].data, (0, 0, -900)) for _ in range(19)]
def steam(t, c, size=.5, up=2.2, spread=.4):
    r = random.Random(6)
    for o in STEAM: ph, a_ = r.random(), r.uniform(0, 6.3); u = (t * r.uniform(.5, .8) + ph) % 1; o.location = (c[0] + math.cos(a_ + u) * spread * (.5 + u), c[1] + math.sin(a_ + u) * spread * (.5 + u), c[2] + u * up); z = size * (.35 + u) * (1 - u ** 3); o.scale = (max(.001, z),) * 3
ROPEM = wood((.62, .48, .28), 3); ROPE = [cyl((0, 0, 0), .020, 1.0, ROPEM, n=10) for _ in range(4)]
def rope(i, a_, b_): o = ROPE[i]; a_, b_ = Vector(a_), Vector(b_); d = b_ - a_; o.location = (a_ + b_) / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, d.length)
def lip(x, y):
    """Height of the rounded cliff edge at y."""
    z = 0.0
    while z > -12 and wall(x, z) > y: z -= .1
    return z
KNIFE = empty((0, 0, -900)); box((0, 0, .13), (.05, .012, .26), mat((.8, .82, .88), .15, 0, 1), .2, KNIFE, .4); box((0, 0, -.06), (.06, .04, .13), WOOD, .3, KNIFE)
# ---------- standing up: the head stays where it is and the whole valley sinks ----------
VALLEY = empty(); TITAN_H = 173
def _valley():
    for o in list(sc.collection.objects):
        if o.type != 'MESH' or o.parent: continue
        me = o.data; m0 = me.materials[0] if me.materials else None
        if m0 == MTM or (o.location.z < -40 and o.location.z > -60) or ((me in TREES or me is PINE) and o.location.z < -5): o.parent = VALLEY
_valley()
def _g2(u, v):
    x, y = -46 + 92 * u, -34 + 92 * v; cx, cy = 0, 2; d = math.hypot((x - cx) / 27, (y - cy) / (22 if y < 2 else 30))
    if d > 1: k = (1 + (d - 1) * .42) / d; X, Y = cx + (x - cx) * k, cy + (y - cy) * k
    else: X, Y = x, y
    return (X, Y, max(-52, ground(x, y)) if d <= 1.02 else -52 * (1 - math.exp(-((d - 1) * 2.4) ** 1.5)) + (ground(X, Y) if d < 1.1 else 0) * 0)
HILL2 = grid(200, 200, _g2, GRM); HILL2.location.z = -900
titan = Giant(TITAN_H, (.50, .40, .31), (.17, .42, .06), (1, .36, .05), 57, 1.0); GIANTS.append(titan)
for o in list(titan.head.children): o.hide_render = True
def stand(d):
    """d: how far the hill has risen, 0 to 125 metres."""
    VALLEY.location.z = -d; on = d > .01; HILL.location.z = -900 if on else 0; HILL2.location.z = 0 if on else -900
    if on: titan.root.location = (0, 8, -48 - 125 + 15); titan.root.rotation_euler = (0, 0, 0)
    for o, th, dd, z in CLOUDS: o.location.z -= d * .85
for o in list(sc.collection.objects):                                   # grass that would hang off the cliff edge
    if o.type == 'MESH' and o.data in GP and (abs(o.rotation_euler[0]) > .3 or o.location.y < -20.3): o.location.z = -900
for g_ in (hoard, titan): g_.petrify = (lambda k, g_=g_: setattr(g_.V.outputs[0], 'default_value', -9))    # these stand far below the village, where the stone line would grey them
MOODS['dawn'] = (3.0,) + MOODS['dawn'][1:]
_reset = reset
def reset(t):
    _reset(t); stand(0)
    for o in [JAR, BOOK, CAGE, KNIFE, MATCH] + STEAM + ROPE + [q[0] for q in LANS]: o.location = (0, 0, -900)
    for q in LANS:
        q[0].scale = (1, 1, 1)
        if q[2]: q[2].data.energy = 0
    JARL.data.energy = 0; hoard.root.scale = (1, 1, 1); CCAPE.rotation_euler = (.10 + .05 * math.sin(t * 2.2), 0, 0); CLV.outputs[0].default_value = -9; CAGE.scale = (1, 1, 1); CAGE.rotation_euler = (0, 0, 0)
    for o, (x, y, k, rt) in zip(HOUSEO, HP): o.rotation_euler = (0, 0, rt); o.location = (x, y, ground(x, y) - .15)
    for d in DUCKS: d.scale = (1, 1, 1)
def villagers(t, spots, faces=('joy', 'happy', 'calm', 'joy')):
    for i, (c, (x, y, rt)) in enumerate(zip(crowd, spots)): c.at(x, y, rt).f(faces[i % len(faces)]).idle(t)
def background(t, bast=True):
    moss_.at(2.0, 14.5, .1).idle(t); hay.at(-8.5, 13.5, -.1).idle(t); pot.at(13, 13, .15).idle(t)
    if bast: bastion.at(-17.5, 9.5, .35).idle(t)
