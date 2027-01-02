# The Sleeping Giant, Part 5. Same command as part1.py.
import os
END = 37.6
CUTS = [0, 1.1, 3.2, 5.05, 6.15, 7.2, 9.3, 11.0, 12.35, 14.05, 15.9, 17.75, 20.1, 21.5, 23.05, 25.7, 27.15, 28.3, 30.15, 31.8, END + 1]
_d = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(_d, 'lib.py'), encoding='utf-8').read()); exec(open(os.path.join(_d, 'lib2.py'), encoding='utf-8').read())
VIO = (.8, .35, 1)
def dark(k=.25, win=0): mood('dead'); BG.inputs[1].default_value *= k; sun.data.energy *= k * .7; CLN.inputs['Emission Strength'].default_value = .1 * k; WIN.inputs['Emission Strength'].default_value = win
def hoardfar(t, x=0, y=-190, s=1.65):
    hoard.at(x, y, pi, -48.5 - VALLEY.location.z * -1); hoard.root.scale = (s,) * 3; return hoard
# two eyes on a far mountain
FEYE = [ball((0, 0, -900), (4.6, 1.6, 3.6), mat((1, .55, .10), .3, 9), None, 32) for _ in (0, 1)]; FPUP = [ball((0, 0, -900), (1.0, .5, 1.8), INKM, None, 20) for _ in (0, 1)]
KIDS = []                                                               # the freed giants
for i in range(14):
    c = [((.34, .36, .30), (.2, .45, .1)), ((.52, .40, .22), (.7, .5, .14)), ((.44, .26, .18), None), ((.38, .40, .46), (.2, .45, .12)), ((.5, .34, .26), None)][i % 5]; g = Giant(1.5 + .5 * (i % 4), c[0], c[1], [(1, .7, .15), (.4, .9, 1), (1, .8, .3), (.5, 1, .5)][i % 4], 200 + 9 * i, .95 + .05 * (i % 3)); KIDS.append(g); GIANTS.append(g)
FLY = [put(HEADS[i % 4], (0, 0, -900)) for i in range(26)]
_r5 = reset
def reset(t):
    _r5(t)
    for o in FEYE + FPUP + FLY: o.location = (0, 0, -900)
def up(d):
    stand(d); hill_eyes(1, (0, -.05)); CLG.outputs[0].default_value = .7; lantern_hang(1, 0); LANL.data.energy = 400
def lanterns(t, spots, k=1):
    for i, (x, y, z) in enumerate(spots): lan(i, x, y, z, k, t, 26)

def pose(t):
    if t < 1.1:                                                          # it was Dorn
        dark(.16); x, y = .2, -14.6; dorn.at(x, y, .0).f('sad').idle(t).arm('L', 1.35, -.30, .95).arm('R', .1, .1, .2).nod(.16); h = hand(dorn, 'L'); fl = 1 + .12 * math.sin(t * 27); MATCH.location = (h[0] + .02, h[1] - .06, h[2] + .20); MATCH.scale = (1.2, 1.2, 1.7 * fl); lan(1, h[0] + .02, h[1] - .12, h[2] + .56, 0, t); LANS[1][0].scale = (.001,) * 3; LANS[1][2].data.energy = 9 * fl
        rim((x, y, 1.8), 110, (.5, .65, 1), (1.6, 2, 1.6)); key((x, y, 1.7), 10, (1, .7, .5), (-.6, -1.8, -.4)); shot((x + .1, y - lerp(2.6, 2.3, t), 1.72), (x, y, 1.80), 40)
    elif t < 3.2:                                                        # I broke my promise
        u = t - 1.1; dark(.18); x, y = .2, -14.6; dorn.at(x, y, -.2).f('sad' if u < 1.1 else 'cry').idle(t).nod(.22 + .1 * ease(u, 1.0, 1.5), .15 * math.sin(t * 1.5)).arm('L', 1.35, -.30, .95).arm('R', .1, .1, .2); h = hand(dorn, 'L'); MATCH.location = (h[0] + .02, h[1] - .06, h[2] + .20); MATCH.scale = (1.2, 1.2, 1.7); LANS[1][0].location = (h[0], h[1] - .12, h[2] + .56); LANS[1][0].scale = (.001,) * 3; LANS[1][2].data.energy = 9 * (1 + .1 * math.sin(t * 25))
        bastion.at(-2.4, -6.5, .1); bastion.petrify(1.1); oren.at(x + 1.55, y - 1.0, pi + .7).kneel(); rim((x, y, 1.8), 170, (.5, .65, 1), (1.6, 2, 1.6)); key((x, y, 1.5), 22, (1, .72, .5), (-.6, -2.4, -.2)); shot((x + .9, y - 4.0 + u * .3, 1.15), (x + .05, y, 1.95), 31, .02)
    elif t < 5.05:                                                       # let me help keep yours
        u = t - 3.2; dark(.2); x, y = .1, -11.4; z = ground(x, y); on = pop(t, 4.05, .3); dorn.at(x - .78, y, pi / 2 - .5).f('brave' if u < 1 else 'calm').idle(t).arm('R', 1.35, -.12, .35).arm('L', .9, -.3, .9).nod(.22); oren.at(x + .82, y, -pi / 2 + .5).f('cry' if u < .95 else 'awe').idle(t).nod(-.08).arm('L', 1.3, -.1, .35).arm('R', 1.0, -.3, .7); lan(0, x + .05, y - .32, z + 1.48, on, t, 60)
        if u < 1.0: MATCH.location = (x - .12, y - .36, z + 1.18); MATCH.scale = (1.1, 1.1, 1.5); LANS[1][0].location = (x - .12, y - .42, z + 1.3); LANS[1][0].scale = (.001,) * 3; LANS[1][2].data.energy = 5
        rim((x, y, 1.6), 190, (.5, .65, 1), (1.4, 2.4, 1.6)); key((x, y, 1.4), 24 + 22 * on, (1, .72, .5), (.2, -3, .3)); shot((x + .1, y - 3.7 + u * .2, 1.5), (x, y, 1.72), 33)
    elif t < 6.15:                                                       # one lantern
        u = t - 5.05; dark(.15); oren.at(-2.3, -13.0, .1).arm('L', 2.0, .25, .2); h_ = hand(oren, 'L'); lanterns(t, [(h_[0] - .02, h_[1] - .16, h_[2] - .06)]); LANS[0][0].scale = (1.5,) * 3; LANS[0][2].data.energy = 260; dorn.at(-3.5, -13.0, .1); pim.at(-1.3, -12.8, -.1); haze(500); shot((-1.6, -28 + u * 1.2, 3.6), (-1.6, -8, 3.2), 32)
    elif t < 7.2:                                                        # then ten
        u = t - 6.15; dark(.26); sp = [(-1.5, -6.9, .15), (1.4, -7.0, -.15), (-2.8, -5.6, .3), (2.8, -5.5, -.3), (-.2, -5.6, 0), (-4.0, -4.2, .3), (3.9, -4.3, -.3), (1.1, -4.2, 0)]; villagers(t, sp, ('calm', 'happy', 'calm', 'joy')); L = []
        for i, c in enumerate(crowd): c.arm('L', 1.75, .10, .3).arm('R', .1, .1, .2); h = hand(c, 'L'); k = pop(t, 6.2 + i * .09, .2); lan(i, h[0], h[1] - .10, h[2] + .08, k, t, 34)
        baker.at(.1, -7.6, 0).f('happy').arm('L', 1.8, .1, .3); h = hand(baker, 'L'); lan(8, h[0], h[1] - .1, h[2] + .08, 1, t); rim((0, -6, 1.8), 240, (.45, .6, 1), (2, 4, 3)); key((0, -7, 1.4), 60, (1, .66, .38), (0, -4, -.2)); shot((.2, -12.6 + u * .4, 1.2), (0, -6, 1.9), 26)
    elif t < 9.3:                                                        # then every window in the village
        u = t - 7.2; k = ease(u, .15, 1.5); dark(.30 + .15 * k, 14 * k); haze(500); r = random.Random(3)
        for i in range(16): x, y = r.uniform(-13, 13), r.uniform(-12, 4); q = pop(t, 7.25 + i * .07, .2); lan(i, x, y, ground(x, y) + 1.5 + .06 * math.sin(t * 5 + i), q, t, 150); LANS[i][0].scale = (1.6,) * 3
        for i, c in enumerate(crowd): c.at(r.uniform(-9, 9), r.uniform(-11, 3), r.uniform(-.6, .6)).f('joy').idle(t).arm('L', 1.8, .1, .2)
        for g, x, y in ((moss_, 2, 15), (hay, -8.5, 14.5), (pot, 13, 14)): g.at(x, y, 0); g.petrify(0)
        key((0, 2, 5), 1500 * k, (1, .62, .3), (0, -16, 6)); shot((-3 + u, -31 + u * 1.6, 9.5 - u * .6), (0, 2, 3.0), 28)
    elif t < 11.0:                                                       # and the stone cracked
        u = t - 9.3; dark(.55, 9); lantern_hang(1, t); LANL.data.energy = 900; cr = ease(u, .15, .95); CLV.outputs[0].default_value = lerp(.12, -.95, ease(u, .55, 1.25)); CLG.outputs[0].default_value = 1 + 5 * cr; EYEK.outputs[0].default_value = 1.8; op = ease(u, .95, 1.2); hill_eyes(op, (0, -.05)); BIGL.data.energy = 30000; BIGL.data.color = (.7, .75, 1); haze(900)
        burst(SHARD, t, 10.2, (0, -34, -10), 1.3, 15, 6, 12, 2, seed=4); burst(DUST, t, 10.2, (0, -33, -14), 2.6, 16, 2, life=2, ring=True, seed=5); shot((0, -88 + 10 * ease(u, .8, 1.6), -14), (0, -24, -13), 30); shake(t, .05 + .28 * math.exp(-abs(u - 1.0) * 3))
    elif t < 12.35:                                                      # my giant stood up
        u = t - 11.0; mood('dead', 'dawn', ease(u, -.3, .8)); d = lerp(6, 125, ease(u, -.25, 1.45)); up(d); titan.arm('L', .3, .25, .5); titan.arm('R', .3, .25, .5); WIN.inputs['Emission Strength'].default_value = 5; haze(1500); BIGL.data.energy = 0
        burst(DUST, t, 11.0, (0, -60, -48 - d), 9, 60, 4, life=2.4, ring=True, seed=6); rim((0, -20, -60), 260000, (1, .62, .3), (110, 60, 60)); key((0, -20, -70), 200000, (1, .8, .62), (-90, -130, 20)); shot((-34, -188, -40 - d), (0, -10, lerp(-20, -52, ease(u, 0, 1.3))), 19, .02); shake(t, .5 * (1 - u / 1.4) + .1)
    elif t < 14.05:                                                      # with our whole village on its head
        u = t - 12.35; mood('dawn'); up(125); background(t); villagers(t, [(-2.6, -12.4, .3), (2.4, -12.2, -.3), (-4.0, -10.4, .3), (4.2, -10.0, -.3), (.9, -10.4, 0)], ('shock', 'joy', 'awe', 'joy')); oren.at(-.65, -16.9, .15).f('awe' if u < .9 else 'joy').idle(t).arm('L', 2.5, .6, .3).arm('R', 2.5, .6, .3); pim.at(-1.75, -16.4, .2).f('joy').idle(t).arm('L', 2.7, .5, .2).arm('R', 2.7, .5, .2); dorn.at(2.0, -16.4, -.2).f('shock').idle(t)
        for o, th, d, z in CLOUDS: q = th + t * .02; o.location = (d * .62 * math.cos(q), d * .62 * math.sin(q), z * .45 - 52 - u * 6)
        haze(900); LANL.data.energy = 60; rim((0, -17, 2), 420, (1, .7, .4), (3, 3, 3)); key((0, -16, 1.8), 160, (1, .88, .76), (-2, -7, 1)); shot((-9 + u * 3, -47 - u * 5, 9 + u * 3.5), (0, -10, lerp(.5, -4, u / 1.7)), 25); shake(t, .05)
    elif t < 15.9:                                                       # the Collector's giant swung
        u = t - 14.05; mood('dawn', 'storm', .35); up(125); hoardfar(t, 20, -138, 1.75); sw = ease(u, .55, 1.5); hoard.arm('L', lerp(.2, 2.15, sw), .10, lerp(1.7, .10, sw)); hoard.arm('R', .4, .5, 1.0); hoard.body.rotation_euler = (lerp(-.08, .10, sw), 0, lerp(.45, -.30, sw)); hoard.head.rotation_euler[0] = -.25; titan.arm('L', .2, .3, .5); titan.arm('R', .5 * ease(u, 1.0, 1.8), .25, .7); haze(1300)
        rim((14, -150, -110), 260000, VIO, (70, -60, 60)); key((14, -150, -110), 120000, (1, .7, .75), (-90, 30, 30)); shot((-160 + u * 8, -104, -92), (24, -86, -88), 25, .03); shake(t, .4 * sw)
    elif t < 17.75:                                                      # mine caught it with one hand
        u = t - 15.9; mood('dawn', 'storm', .25); up(125); hoardfar(t, 20, -118, 1.75); hoard.arm('L', 2.1, .04, .06); hoard.arm('R', .6, .5, 1.0); hoard.body.rotation_euler = (.06 - .10 * ease(u, .5, 1.6), 0, 0); hoard.head.rotation_euler[0] = -.35; c = ease(u, 0, .16); titan.arm('L', .15, .3, .4); titan.arm('R', 1.22, -.02, .08); hill_eyes(.8, (.05, .30)); haze(1300); BIGL.location = (-60, -110, -10); BIGL.data.energy = 60000; BIGL.data.color = (1, .85, .7); aim(BIGL, (0, -20, -30))
        bpy.context.view_layer.update(); H = titan.elb[1].matrix_world @ Vector((0, -.05, -1.02)); F = hoard.elb[0].matrix_world @ Vector((0, -.05, -1.02)); hoard.root.location += H - F + Vector((0, -2 - 5 * ease(u, .5, 1.6), 0)); fl = math.exp(-max(0, u - .02) * 6); burst(DUST, t, 15.92, tuple(H), 11, 95, 20, life=1.7, ring=True, seed=9); burst(SHARD, t, 15.92, tuple(H), 3.5, 60, 26, 30, 1.9, seed=2); rim((14, -100, -90), 160000 + 1500000 * fl, (1, .75, .5), (60, 20, 60)); key((0, -90, -90), 120000, (1, .8, .7), (-90, -60, 30))
        shot((-150 - u * 5, -92, -84), (34, -70, -74), 27, -.03); shake(t, 1.6 * fl + .08)
    elif t < 20.1:                                                       # take your promises back!
        u = t - 17.75; mood('dawn'); up(125); x, y = -.4, -18.7; oren.at(x, y, .15).f('yell' if u < 1.75 else 'brave').lean(.16 - .22 * ease(u, 0, .3)).nod(-.10 + .05 * math.sin(t * 16) * (u < 1.7)).arm('R', 2.95 * ease(u, 0, .35), .18, .05).arm('L', .5, .5, .5); h = hand(oren, 'R'); lan(0, h[0], h[1] - .05, h[2] + .02, 1.3, t, 70); LANS[0][0].scale = (1.1,) * 3; dorn.at(x + 1.6, y + 1.1, -.1).f('brave').idle(t); pim.at(x - 1.4, y + .9, .15).f('yell').idle(t).arm('L', 2.6, .4, .2)
        for o, th, d, z in CLOUDS: q = th + t * .02; o.location = (d * math.cos(q), d * math.sin(q), z * .7 - 40)
        rim((x, y, 1.8), 380, (1, .65, .35), (1.8, 2.4, 1.8)); key((x, y, 1.6), 120, (1, .86, .74), (-1.5, -4, .3)); shot((x + .5 - u * .1, y - lerp(4.6, 3.3, ease(u, .1, 1.9)), 1.0), (x + .1, y, 1.95), 30, .04)
    elif t < 21.5:                                                       # and everybody did
        u = t - 20.1; mood('dawn'); up(125); villagers(t, [(-1.25, -9.4, .1), (1.2, -9.6, -.1), (-2.6, -8.0, .2), (2.6, -8.1, -.2), (-.1, -8.0, 0), (-3.9, -6.6, .3), (3.8, -6.6, -.3), (1.3, -6.4, 0)], ('yell', 'yell', 'yell', 'angry')); baker.at(.0, -10.6, 0).f('yell').idle(t)
        for i, c in enumerate(crowd + [baker]): j = abs(math.sin(t * 8 + i)); c.root.location.z += .16 * j; c.arm('RL'[i % 2], 2.6 + .35 * j, .2, .4).arm('LR'[i % 2], .4, .4, .6).nod(-.15); q = (t - 20.2) * 1.3 - .05 * i; o = SPARK[i]
        embers(t, (0, -9, 1.2), 3.5, .05, 40, 2.6); rim((0, -9, 2), 420, (1, .65, .35), (3, 4, 3)); key((0, -9.5, 1.6), 100, (1, .86, .74), (-1.5, -5, .2)); shot((-.3, -15.0 + u * .5, .8), (0, -8, 2.0), 25, -.05); shake(t, .02)
    elif t < 23.05:                                                      # his giant fell apart
        u = t - 21.5; mood('dawn'); up(125); hoardfar(t, 20, -122, 1.75); f_ = ease(u, .25, 1.5); hoard.arm('L', 2.1 - 1.5 * f_, .2 + .6 * f_, .3); hoard.arm('R', .6 + 1.0 * f_, .5 + .6 * f_, .5); hoard.body.rotation_euler = (-.25 * f_, .12 * math.sin(t * 14) * f_, 0); hoard.head.rotation_euler = (-.35 - .5 * f_, 0, .3 * f_); hoard.root.location.z -= 62 * f_ ** 2; hoard.petrify(0); r = random.Random(12); titan.arm('L', .2, .3, .5); titan.arm('R', .5, .25, .7); haze(1300)
        for i, o in enumerate(FLY): q = max(0, u - .15 - .035 * i); a_ = r.uniform(0, 6.28); sp = r.uniform(20, 58); o.location = (6 + sp * math.cos(a_) * q, -128 + abs(sp * math.sin(a_)) * -q, -100 + r.uniform(-20, 30) + r.uniform(20, 55) * q - 26 * q * q); o.scale = (r.uniform(9, 14) * (q > 0) + .001,) * 3; o.rotation_euler = (q * r.uniform(-3, 3), q * r.uniform(-3, 3), .4)
        burst(SHARD, t, 21.7, (6, -126, -100), 5, 55, 40, 40, 1.8, seed=2); burst(DUST, t, 22.2, (6, -120, -165), 16, 70, 12, life=2.0, ring=True, seed=7); rim((6, -126, -100), 300000, (1, .62, .3), (80, -50, 60)); key((6, -126, -100), 200000, (1, .82, .72), (-70, 80, 20)); shot((-92 + u * 5, -42, -112), (8, -126, -112), 24, .02); shake(t, .5 * f_)
    elif t < 25.7:                                                       # a hundred little ones, all running home
        u = t - 23.05; mood('dawn'); r = random.Random(17)
        for i, g in enumerate(KIDS): x0 = r.uniform(-4.4, 4.4); y0 = 4 + (i % 7) * 1.7 + r.uniform(-.4, .4); sp = r.uniform(4.2, 5.4); y = y0 - u * sp + 1.0; g.at(x0, y, r.uniform(-.15, .15)).walk(t * r.uniform(11, 14) + i, .7); g.root.location.z += .22 * abs(math.sin(t * 12 + i)) * g.h * .4; g.arm('L', 2.6 + .3 * math.sin(t * 12 + i), .5, .2); g.arm('R', 2.6 - .3 * math.sin(t * 12 + i), .5, .2); (g.root.location.__setitem__(2, -900) if y < -12.5 else None)
        moss_.at(1.2, 10 - u * 1.9, 0).walk(t * 6); moss_.wave(t); hay.at(-5.5, 11 - u * 1.8, 0).walk(t * 6.4 + 1); pot.at(6.8, 11.5 - u * 1.8, 0).walk(t * 6 + 2); crowd[2].at(-3.3, -8.6, .9).f('joy').arm('L', 2.6, .5, .2).arm('R', 2.6, .5, .2).idle(t); crowd[6].at(3.2, -8.9, -.9).f('joy').arm('L', 2.6, .5, .2).arm('R', 2.6, .5, .2).idle(t); crumb.at(.5, -10.2 - u * .25, 0).walk(t * 16, .6); crumb.root.scale = (1.6,) * 3
        burst(DUST[:20], t, 23.0, (0, -2, .1), .6, 5, .4, life=2.8, ring=True); rim((0, -4, 4), 1100, (1, .7, .4), (5, 6, 4)); shot((.3, -14.4 - u * .35, .75), (0, 0, 3.4), 22, .02); shake(t, .035)
    elif t < 27.15:                                                      # then a man came up the path
        u = t - 25.7; mood('dawn'); sun.rotation_euler = (math.radians(80), 0, math.radians(-128)); d = 9.5 - u * 1.9; dad.at(-19 - d, -6.2 - d * .12, pi / 2 - .1).walk(u * 6.5, .5).f('calm'); lantern_hang(1, t); oren.at(-13.8, -5.2, -pi / 2 - .15).f('shock').idle(t); rim((-19 - d, -7, 2), 420, (1, .6, .25), (-3, 1, 2)); key((-19 - d, -7, 1.6), 70, (1, .85, .75), (5, -2, 1)); shot((-11.3, -7.0, 1.35), (-24, -6.7, 1.5), 36); embers(t, (-20, -6.6, .2), 3, .014, 30, .6)
    elif t < 28.3:                                                       # squinting at the light
        u = t - 27.15; mood('dawn'); x, y = -17.5, -6.5; dad.at(x, y, .35).f('meh' if u < .7 else 'awe').idle(t).nod(-.05, .1).arm('R', 2.05 - .8 * ease(u, .6, .95), -.40 + .2 * ease(u, .6, .95), 1.35).arm('L', .1, .1, .2); z = ground(x, y); rim((x, y, 2), 380, (1, .6, .28), (-1.8, 2.2, 1.6)); key((x, y, 2), 90 + 12 * math.sin(t * 9), (1, .72, .42), (1.4, -2.8, .2)); shot((x + .5, y - 2.9 + u * .15, z + 2.05), (x + .02, y, z + 2.12), 38)
    elif t < 30.15:                                                      # you kept it lit
        u = t - 28.3; mood('dawn'); x, y = -15.6, -8.6; z = ground(x, y); dad.at(x - .75, y, pi / 2 - .5).kneel().f('calm' if u < 1.1 else 'joy').idle(t).nod(.08).arm('R', 1.35, .0, .25).arm('L', .3, .1, .4); oren.at(x + .72, y, -pi / 2 + .5).f('cry').idle(t).nod(-.05).arm('L', .95, -.35, 1.0).arm('R', .95, -.35, 1.0); h = (hand(oren, 'L') + hand(oren, 'R')) / 2; lan(0, h[0] - .06, h[1] - .12, h[2] + .10, 1, t, 45)
        rim((x, y, 1.6), 420, (1, .6, .28), (-2.2, 2.6, 1.6)); key((x, y, 1.5), 95, (1, .82, .68), (.6, -4, .8)); shot((x + .4 - u * .15, y - 4.3 + u * .2, 1.45), (x, y, 1.55), 34, 0, 4.2, 3)
    elif t < 31.8:                                                       # I promised, I said
        u = t - 30.15; mood('dawn'); x, y = -15.6, -8.6; z = ground(x, y); hg = ease(u, .75, 1.05); oren.at(x + lerp(.62, .28, hg), y + .02, -pi / 2 + lerp(.55, .95, hg)).f('brave' if u < .35 else ('happy' if hg < .5 else 'joy')).idle(t).nod(-.05, .1).arm('L', 1.5 * hg + .3, -.1, .3).arm('R', 1.5 * hg + .3, .1, .5); dad.at(x - .62, y + .05, pi / 2 - .75).kneel().f('joy' if hg > .5 else 'calm').idle(t).nod(.12, -.1).arm('R', 1.45, .15 - .3 * hg, .3 + .6 * hg).arm('L', 1.0, -.2, .9); lan(0, x + .1, y - .95, z + .52, 1, t, 40)
        rim((x, y, 1.6), 420, (1, .6, .28), (-2.2, 2.6, 1.6)); key((x, y, 1.5), 85, (1, .82, .68), (.6, -4, .8)); shot((x + .25, y - 3.4 + u * .15, 1.5), (x - .05, y, 1.55), 36); embers(t, (x, y, .2), 1.6, .012, 30, .5)
    else:                                                                # far away, another hill opened its eyes
        u = t - 31.8; mood('sunset', 'night', ease(u, .2, 2.0) * .85); MXX, MYY, MZZ = -120, -250, 38; k = ease(u, 1.75, 2.05) * .3 + ease(u, 2.5, 2.8) * .7; k *= 1 - .95 * math.exp(-((u - 3.9) / .08) ** 2)
        for s_, e, p in zip((-1, 1), FEYE, FPUP): e.location = (MXX + s_ * 16, MYY - s_ * 6.8, MZZ); e.rotation_euler = (0, 0, -.42); e.scale = (2.1, 2, max(.02, k) * 2.1); p.location = (MXX + s_ * 16 + 1.3, MYY - s_ * 6.8 + 3.1, MZZ); p.rotation_euler = (0, 0, -.42); p.scale = (2.1, 2, max(.02, k) * 2.1)
        for o in FEYE + FPUP: o.location.z = o.location.z if k > .03 else -900
        haze(700); x, y = -5.2, -17.4; dad.at(x - .75, y, -.42).idle(t); oren.at(x + .55, y - .1, -.42).idle(t); pim.at(x + 1.7, y + .1, -.42).idle(t); oren.nod(0, .25 * (1 - ease(u, 2.0, 2.4))); lan(0, x + .05, y - .45, ground(x, y) + 1.05, 1, t, 45); dad.arm('R', .5, .5, .5); lz = ease(u, .3, 3.4)
        rim((x, y, 1.6), 260, (1, .55, .3), (-1.5, -3, 2)); BIGL.location = (-60, -160, 60); BIGL.data.energy = 160000 * k; BIGL.data.color = (1, .5, .15); aim(BIGL, (-120, -270, 10)); shot((x + 3.2 - .9 * lz, y + 7.0 - 1.2 * lz, 2.6), (MXX - 8, MYY, lerp(18, 24, lz)), lerp(30, 38, lz)); shake(t, .03 * (1.7 < u < 3.4))
run(pose)
