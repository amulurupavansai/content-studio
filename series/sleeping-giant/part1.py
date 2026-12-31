# The Sleeping Giant, Part 1. blender -b --factory-startup --python part1.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os
END = 43.4
CUTS = [0, 2.55, 4.15, 5.95, 7.7, 9.65, 11.7, 13.55, 14.85, 17.1, 19.8, 22.45, 23.55, 26.25, 27.1, 28.65, 29.9, 31.5, 33.7, 35.55, 37.5, 39.1, END + 1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
MATCH = ball((0, 0, -900), (.03, .03, .06), LANG)

def villagers(t, spots, faces=('joy', 'happy', 'calm', 'joy'), look=None):
    for c, (x, y, rt) in zip(crowd, spots): c.at(x, y, rt).f(faces[crowd.index(c) % len(faces)]).idle(t)
def background(t):
    """Giants standing around the village."""
    moss_.at(2.0, 14.5, .1).idle(t); hay.at(-8.5, 13.5, -.1).idle(t); pot.at(13, 13, .15).idle(t); bastion.at(-17.5, 9.5, .35).idle(t)
def lookout(t, k=1): lantern_hang(k, t)

def pose(t):
    MATCH.location = (0, 0, -900)
    if t < 2.55:                                                         # everybody has a giant
        mood('day'); background(t); moss_.at(.9, 5.0, 0).idle(t); moss_.wave(t); pot.wave(t + .4, 'L'); hay.wave(t + 1)
        small[0].at(-3.1, -2.6, .3).idle(t).wave(t, 'L'); small[1].at(3.6, -1.6, -.2).idle(t).wave(t + .5); small[2].at(1.6, -5.6, -.3).walk(t * 7)
        villagers(t, [(-1.9, -6.2, .2), (2.5, -6.6, -.2), (-3.5, -5.0, .3), (3.9, -4.6, -.3), (-.6, -3.6, 0), (.9, -2.4, 0), (.75, -7.3, -.1), (-5, -3, .3)])
        for i, c in enumerate(crowd[:4]): c.arm('RL'[i % 2], 2.7, .25 + .25 * math.sin(t * 9 + i), .3)
        shot((-.5 + t * .15, -12.6 + t * 1.1, .75 + t * .12), (.3, 2, 4.2 + t * .5), 20)
    elif t < 4.15:                                                       # bigger: a giant sets its foot down and we look up
        u = t - 2.55; mood('day'); st = ease(u, .1, .42); moss_.at(0, 3, .0); moss_.legs[0].rotation_euler[0] = -.75 * (1 - st); moss_.head.rotation_euler[0] = .35; moss_.arm('L', .2, .3); moss_.arm('R', .4, .3)
        crowd[1].at(.9, -4.2, pi - .3).f('awe').nod(-.5); burst(DUST[:14], t, 2.97, (-1.4, 1.2, .2), .8, 3, .8, life=1.1, ring=True)
        z = ease(u, .25, 1.35); shot((1.9, -8.6, .7), (lerp(-.6, 0, z), 3, lerp(1.6, 7.6, z)), 21); rim((0, 3, 9), 3000, (1, .85, .6), (4, 5, 3))
        if .42 < u < .75: shake(t, .07 * (1 - (u - .42) * 3))
    elif t < 5.95:                                                       # Pim and the ducks
        u = t - 4.15; mood('day'); px, py = PONDC[0] - 1.9, PONDC[1] - 4.35; pim.at(px, py, .5).f('happy').idle(t).arm('R', 1.3 + .5 * math.sin(u * 9), .1, .5).arm('L', .9, -.2, 1.1).nod(.15, .3)
        r = random.Random(4)
        for i, d in enumerate(DUCKS): x, y = px + 1.2 + .55 * (i % 3) - .4 * (i // 3) + r.uniform(-.1, .1), py - .75 + .55 * (i // 3) + r.uniform(-.1, .1); d.location = (x, y, ground(x, y) + .07 * abs(math.sin(t * 9 + i * 2))); d.rotation_euler = (.12 * math.sin(t * 11 + i), 0, -1.0 + .3 * math.sin(i))
        for i, o in enumerate(SPARK[:0]): pass
        rim((px, py, 1.4)); key((px, py, 1.4), 70); shot((px + 1.5, py - 4.0 + u * .25, 1.15), (px + .62, py, 1.0), 38, 0, 4.2, 2.8)
    elif t < 7.7:                                                        # the teacup
        u = t - 5.95; mood('day'); px, py = 7.4, -13.4; z = ground(px, py) + 1.05; box_ = CUP; CUP.location = (px, py - .09, z - .06); up = pop(t, 6.25, .4)
        crumb.at(px, py - .09, 0, z - .06 - .16 + .20 * up); crumb.body.rotation_euler[1] = .1 * math.sin(t * 6); crumb.wave(t * 1.4, 'R') if u > .6 else None; crumb.arm('L', .4, .5, .6)
        pim.at(px - .62, py + .85, .5).f('joy').idle(t); rim((px, py, z), 40, (1, .85, .6), (.7, 1, .8)); key((px, py, z), 5, (1, .95, .9), (-.7, -1, .5)); shot((px + .18 - u * .06, py - 1.35, z + .27), (px - .02, py, z + .17), 58, 0, 1.28, 2.0)
    elif t < 9.65:                                                       # Dorn at the gate
        u = t - 7.7; mood('gold'); dorn.at(-11.2, 1.3, pi / 2 - .15).f('smug').idle(t).crossed().nod(-.12, -.05); rim((-11.2, 1.3, 1.8), 500, (1, .6, .3), (-2.2, 1.6, 2)); key((-11.2, 1.3, 1.6), 130, (1, .9, .8), (3, -2, 1)); shot((-7.7 + u * -.25, .7, .75), (-11.2, 1.3, 1.75), 30, .05)
    elif t < 11.7:                                                       # taller than the tower
        u = t - 9.65; mood('gold'); k = ease(u, .15, 1.3); bastion.at(-16.0, -3.6, .62).idle(t); bastion.arm('L', .1, .55, .9); bastion.arm('R', .1, .55, .9); bastion.head.rotation_euler[0] = .3; dorn.at(-11.9, -6.8, .55).f('smug').crossed().nod(-.2)
        rim((-16, -3.6, 11), 5000, (1, .55, .25), (3, 6, 3)); shot((-10.4, -13.3, .6), (lerp(-13, -16.4, k), -3, lerp(2.2, 7.6, k)), 21, -.04)
    elif t < 13.55:                                                      # a broken promise: the pie
        u = t - 11.7; mood('day'); bx, by = -1.6, 4.35; z = ground(bx, by); bite = ease(u, .55, .85); baker.at(bx, by, 0).f('worry' if u < .5 else 'guilty').idle(t).arm('R', 1.35, -.42, 1.0 + .75 * bite).arm('L', 1.1, -.35, 1.35).nod(.1 * bite, .25 * math.sin(u * 5) * (u < .5))
        PIE.location = (bx + .12, by - .62, z + 1.02 + .20 * bite); PIE.rotation_euler = (.35 + .6 * bite, 0, 0); hay.at(-2.6, 9.4, -.05); hay.head.rotation_euler[0] = .35; hay.brow.location.z = .56
        rim((bx, by, 1.6)); key((bx, by, 1.5), 90); shot((bx + .5, by - 3.6 + u * .2, 1.25), (bx - .05, by, 1.75), 30)
    elif t < 14.85:                                                      # and it turns to stone
        u = t - 13.55; mood('day', 'dead', .8 * ease(u, .1, .9)); k = ease(u, .0, .95); hay.at(-1.2, 4.6, 0); hay.petrify(k); hay.arm('L', 1.2 * (1 - k) + .5, .5, 1.0); hay.arm('R', 1.5 * (1 - k * .4), .4, .9); hay.head.rotation_euler[0] = .3; hay.body.rotation_euler[0] = .1 * k
        baker.at(1.8, -2.2, pi - .7).f('shock').arm('L', 2.4, .5, .4).arm('R', 2.4, .5, .4).nod(-.45); burst(SHARD, t, 14.35, (-1.2, 3.2, 5), .16, 2.4, 1, 9, 1.4); burst(DUST[:16], t, 14.4, (-1.2, 3.4, .3), 1.0, 3.6, .7, life=1.6, ring=True)
        shot((2.6, -7.4, .9), (-.6, 4.6, 4.6 + .3 * u), 23, .03)
        if u > .8: shake(t, .05)
    elif t < 17.1:                                                       # and mine never showed up
        u = t - 14.85; mood('day'); y0 = -3.2
        for f, g, x, fc in ((crowd[2], small[1], -2.3, 'happy'), (pim, None, 1.25, 'calm'), (crowd[6], small[2], 2.4, 'joy')): f.at(x, y0, 0).f(fc).idle(t); g and g.at(x, y0 + 1.9 + g.h * .1, 0).idle(t)
        small[0].at(-3.6, y0 + 2.2, .2).idle(t); oren.at(0, y0 - .25, 0); lk = ease(u, .35, .6) - ease(u, 1.15, 1.4); sh = ease(u, 1.45, 1.65); oren.f('worry' if u < 1.3 else 'meh').idle(t).nod(0, -2.2 * lk * .45, .1 * sh).lean(0, 0, -.7 * lk).arm('L', .7 * sh + .1, .1 + .75 * sh, 1.2 * sh + .1).arm('R', .7 * sh + .1, .1 + .75 * sh, 1.2 * sh + .1)
        CUP.location = (1.25, y0 - .42, ground(1.25, y0) + .92); crumb.at(1.25, y0 - .42, 0, ground(1.25, y0) + .95); crumb.idle(t); pim.arm('L', 1.0, -.3, 1.0).arm('R', 1.0, -.3, 1.0)
        rim((0, y0, 1.5)); key((0, y0, 1.5), 110); shot((0, -8.6 + u * .4, 1.35), (0, y0, 1.75), 28)
    elif t < 19.8:                                                       # six years ago
        u = t - 17.1; mood('sunset'); d = 6.5 + u * 1.0; dx, dy = -19 - d, -6.2 - d * .12; dad.at(dx, dy, -pi / 2 + .1).walk(u * 6, .45); dad.f('sad'); wv = ease(u, 1.5, 1.8)
        little.at(-17.2, -6.0, -pi / 2 - .1).f('sad').idle(t).arm('R', 2.6 * wv, .2 + .3 * math.sin(t * 9) * wv, .3); lantern(-17.35, -5.72, ground(-17.2, -6) + .98, 1, t, .9); little.arm('L', 1.0, .1, .2)
        shot((-13.4 - u * .25, -7.6, 1.35), (-24, -6.2, 1.25), 34); rim((-17.2, -6, 1), 160, (1, .45, .2), (-2.5, 1.5, 1.5))
    elif t < 22.45:                                                      # keep this lantern lit
        u = t - 19.8; mood('sunset'); x, y = -15.5, -9.0; z = ground(x, y); dad.at(x - .62, y, pi / 2 - .35).kneel().f('calm' if u < 1.6 else 'shut').idle(t).nod(.12, .1); little.at(x + .60, y, -pi / 2 + .35).f('sad').idle(t).nod(-.18, -.1); g = ease(u, .1, .7)
        dad.arm('L', 1.2, .1, .4).arm('R', .9 + .2 * g, -.1, .5); little.arm('R', 1.35 * g, -.1, .3).arm('L', 1.2 * g, -.1, .5); lantern(x + .08, y - .3, z + 1.22, 1, t, 1.0)
        rim((x, y, 1.3), 330, (1, .42, .18), (-2.2, 2.6, 1.4)); key((x, y, 1.2), 45, (1, .7, .6), (1, -3, .8)); shot((x + .5 - u * .2, y - 4.3 + u * .15, 1.35), (x, y, 1.42), 36, 0, 4.3, 2.5)
    elif t < 23.55:                                                      # I promised
        u = t - 22.45; mood('sunset'); x, y = -15.5, -9; z = ground(x, y); little.at(x, y, 0).f('cry' if u < .55 else 'brave').idle(t).nod(.22 * math.sin(ease(u, .35, .8) * pi)).arm('L', 1.0, -.45, 1.0).arm('R', 1.0, -.45, 1.0); lantern(x, y - .48, z + .86, 1, t, .9)
        rim((x, y, 1.2), 260, (1, .4, .18), (-1.8, 2, 1)); key((x, y, 1.1), 30, (1, .75, .65)); shot((x + .1, y - 2.15 + u * .1, 1.12), (x, y, 1.06), 46, 0, 1.9, 2.2)
    elif t < 26.25:                                                      # no giant, no promise
        u = t - 23.55; mood('dusk'); lookout(t); oren.at(-.75, -17.9, .95).f('worry' if u < 1.4 else 'sad').idle(t).nod(.1); dorn.at(1.75, -17.5, -.85).f('angry').idle(t); pt = ease(u, .3, .5); dorn.arm('L', 1.5 * pt, -.15, .1 + .1 * math.sin(t * 10) * pt).arm('R', -.2, .7).nod(.1); dorn.eR.rotation_euler = (0, 1.35, 0)
        villagers(t, [(-2.4, -14.4, .15), (3.4, -14.6, -.2), (-3.4, -13.4, .3), (2.2, -13.7, -.1), (-.2, -13.6, 0), (4.3, -13.2, -.3), (.95, -14.7, 0)], ('meh', 'smug', 'happy', 'meh')); bastion.at(-3.2, -4.5, .1).idle(t); bastion.head.rotation_euler[0] = .4
        rim((.6, -17.6, 1.8), 330, (.9, .5, 1), (-1.5, 3, 2)); key((.6, -17.6, 1.6), 70, (1, .8, .75)); shot((.15, -22.3 + u * .2, 1.15), (.45, -17.6, 2.05), 26)
    elif t < 27.1:                                                       # liar
        u = t - 26.25; mood('dusk'); dorn.at(1.3, -17.9, -.12).f('smug' if u < .06 else 'yell').lean(.12, 0, 0).nod(.05); lookout(t); rim((1.3, -17.9, 2), 300, (.9, .45, 1), (1.8, 2, 1.6)); key((1.3, -17.9, 1.9), 60, (1, .75, .55), (-1.6, -2, .4)); shot((1.05, -20.0 + u * .35, 1.55), (1.3, -17.9, 1.95), 38, .12)
        if u < .25: shake(t, .015)
    elif t < 28.65:                                                      # he blew it out
        u = t - 27.1; out = ease(u, .55, .72); mood('dusk', 'night', out); lantern_hang(1 - out, t * (1 + 3 * (u > .3))); LAN.rotation_euler = (.25 * ease(u, .35, .6) * math.cos(u * 6), 0, 0); lx, lz = LOOK[0] + .82, LZ + 2.24
        dorn.at(lx + .72, LOOK[1] + .42, -1.0, LZ + .12).f('smug' if u < .28 else 'blow' if u < .85 else 'smug').lean(.10 + .1 * ease(u, .2, .5)); dorn.nod(-.12, -.05); burst(DUST[:5], t, 27.72, (lx, LOOK[1], lz + .05), .09, .15, .6, life=1.1, ring=True)
        rim((lx + .7, -17.2, 2), 120, (.7, .5, 1), (1.5, 1.8, 1)); key((lx, -17.6, 2), 22, (.8, .8, 1)); shot((lx - .28, LOOK[1] - 1.85, lz + .0), (lx + .3, LOOK[1], lz - .05), 38, 0, 1.9, 2.2)
    elif t < 29.9:                                                       # everybody laughed
        u = t - 28.65; mood('night'); villagers(t, [(-1.1, -14.9, .1), (.95, -15.0, -.1), (-2.2, -13.8, .2), (2.1, -13.9, -.2), (-.1, -13.6, 0), (3.1, -13, -.3), (.0, -15.5, 0), (-3.2, -13, .3)], ('laugh', 'joy', 'laugh', 'laugh'))
        for i, c in enumerate(crowd): c.lean(-.12 + .12 * math.sin(t * 17 + i * 2), .05 * math.sin(t * 9 + i)); c.root.location.z += .05 * abs(math.sin(t * 17 + i)); c.nod(-.25); c.arm('RL'[i % 2], 1.7, -.2, .2); c.arm('LR'[i % 2], .9, -.4, 1.4)
        rim((0, -14.5, 2), 420, (.5, .6, 1), (2, 3, 2.4)); key((0, -14.6, 1.6), 150, (1, .78, .6), (-1.6, -4, -.6)); shot((.1, -17.3 + u * .3, .8), (0, -13.9, 1.55), 21, -.07)
    elif t < 31.5:                                                       # so I lit it again
        u = t - 29.9; mood('night'); on = pop(t, 30.75, .3); lantern_hang(on, t); lx, lz = LOOK[0] + .82, LZ + 2.24; m = ease(u, .1, .7); oren.at(lx - .78, LOOK[1] - .12, .85, LZ + .35).f('brave').nod(-.18).arm('R', 2.15, -.05, .5 - .2 * m).arm('L', 1.0, 0, 1.0)
        hx, hz = lerp(lx - .3, lx - .06, m), lerp(lz - .25, lz - .02, m); MATCH.location = (hx, LOOK[1] - .16, hz) if u < .95 else (0, 0, -900); LANL.data.energy += 9 * (u < .95)
        rim((lx - .7, -17.7, 2), 110, (.45, .6, 1), (-1.2, 1.8, 1.4)); key((lx - .6, -17.6, 2), 14, (.6, .7, 1)); shot((lx + .12, LOOK[1] - 2.35 + u * .12, lz + .05), (lx - .38, LOOK[1], lz - .05), 38, 0, 2.3, 2.5)
        if u > .85: embers(t, (lx, LOOK[1], lz - .1), .25, .012, 14, .5)
    elif t < 33.7:                                                       # two thousand nights: the sky spins, he grows, the tally climbs
        u = (t - 31.5) / 2.2; ph = u * 5.0; k = ph % 1; seq = ['night', 'dawn', 'day', 'sunset', 'night']; i = min(3, int(k * 4)); mood(seq[i], seq[i + 1], k * 4 - i, 160 * (k - .5) if .2 < k < .85 else 0); lantern_hang(1, t); g = u; f = little if u < .5 else oren
        f.at(-.75, -17.75, .25).sit(.36 if f is oren else .40).f('calm' if int(ph) % 2 else 'brave').nod(-.12, .1 * math.sin(ph * 3)); f.root.scale = (lerp(.62, 1.0, g),) * 3; f.arm('L', .7, -.1, .6).arm('R', .7, -.1, .6)
        for o, th, d, z in CLOUDS: q = th + u * 1.6; o.location = (d * math.cos(q), d * math.sin(q), z)
        n = int(len(TALLY) * min(1, u * 1.08))
        for j, o in enumerate(TALLY): o.scale = (1, 1, 1) if j < n else (0, 0, 0)
        rim((0, -17.6, 1.6), 130, (1, .7, .5), (-1.4, 2, 1.8)); key((0, -17.6, 1.4), 45, (1, .85, .75)); shot((.25, -22.1 + u * .5, 1.35), (-.08, -17.6, 1.75), 29)
    elif t < 35.55:                                                      # the ground went warm
        u = t - 33.7; mood('night'); w = ease(u, .25, 1.1) * (.75 + .25 * math.sin(t * 7)); WARM.outputs[0].default_value = 4 * w; x, y = -.4, -13.9; oren.at(x, y, .25).kneel().f('awe').lean(.42).nod(.10).arm('L', 1.0, .05, .1).arm('R', .6, .2, .5); lantern(x + .62, y - .35, ground(x, y) + .60, 1, t, 1.05)
        rim((x, y, 1), 140, (.45, .6, 1), (-1.4, 2, 1.8)); embers(t, (x, y - .6, .05), 1.6, .016, 40, .55) if u > .6 else None; key((x, y - .3, .1), 60 * w, (1, .45, .12), (.2, -1.2, .3)); shot((x + .9, y - 3.7 + u * .1, 1.0), (x + .1, y - .4, .72), 30, .04)
        if u > .5: shake(t, .008)
    elif t < 37.5:                                                       # every bell rang by itself
        u = t - 35.55; mood('night'); BELL.rotation_euler = (0, .75 * math.sin(u * 5.6), 0); x, y = BT; crowd[0].at(x - 3.6, y - 6.2, pi - .3).f('shock').nod(-.5).arm('L', 2.3, .3, .8).arm('R', 2.3, .3, .8); crowd[3].at(x + 1.0, y - 6.0, pi + .3).nod(-.5)
        for i, d in enumerate(DUCKS): q = u * 7 - 3 - i * .5; d.location = (x - 6 + q + i * .5, y - 2 + .6 * (i % 3) + q * .15, BTZ + 5.2 + q * .45 + .5 * (i % 2)); d.rotation_euler = (.3, .35 * math.sin(t * 22 + i), pi / 2 + .15); d.scale = (1.5,) * 3
        rim((x, y, 7), 900, (.5, .65, 1), (3, 3, 3)); key((x, y, 6.5), 700, (1, .7, .4), (-2.5, -6, -4)); shot((x - 2.2, y - 11.5, .8), (x - .1, y, 5.7), 34, .08 * math.sin(t * 5)); shake(t, .03)
    elif t < 39.1:                                                       # and under the whole village
        u = t - 37.5; k = ease(u, -.3, 1.7); mood('night'); lantern_hang(1, t); oren.at(-.6, -17.9, .1).f('awe').idle(t); pim.at(.55, -18.5, -.1).f('fear').idle(t); background(t)
        shot((0, lerp(-25.5, -47, k), lerp(2.6, -5, k)), (0, -18, lerp(1.7, -9.5, k)), 27); rim((0, -18, 1.5), 160, (.5, .65, 1), (-1.5, 2, 2)); key((0, -18, 1.5), 90, (1, .8, .7), (0, -4, 1)); shake(t, .03); CLG.outputs[0].default_value = 2.2 * ease(u, .5, 1.6); BIGL.data.energy = 30000
    else:                                                                # the hill opens its eyes
        u = t - 39.1; mood('night'); lantern_hang(1, t); background(t); o1 = ease(u, .72, 1.15) * .35 + ease(u, 1.25, 1.75) * .65; hill_eyes(o1 * (1 - .9 * math.exp(-((u - 3.0) / .09) ** 2)), (.25 * ease(u, 2.1, 2.5) - .25 * ease(u, 3.2, 3.5), -.18 * ease(u, 2.0, 2.6)))
        CLG.outputs[0].default_value = 1.6 + .5 * math.sin(t * 5); BIGL.data.energy = 45000; haze(1100); burst(DUST[:14], t, 39.85, (-9.5, -31, -12), 2.4, 7, 1, life=2.2, ring=True, seed=3); burst(DUST[14:], t, 40.35, (9.5, -31, -12), 2.4, 7, 1, life=2.2, ring=True, seed=5); burst(SHARD, t, 39.9, (0, -31, -10), 1.0, 9, 2, 12, 3, seed=7)
        shot((0, -80 - u * 4.6, -16 + u * 2.2), (0, -24, -12.2), 30)
        if .72 < u < 2.6: shake(t, .22 * (1 - (u - .72) / 1.9))
run(pose)
