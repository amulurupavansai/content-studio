# The Sleeping Giant, Part 2. Same command as part1.py.
import os
END = 38.2
CUTS = [0, 2.4, 4.45, 6.4, 8.55, 11.15, 13.5, 15.1, 16.95, 18.65, 19.8, 22.3, 23.5, 25.2, 27.85, 29.85, 31.1, 32.9, 34.85, END + 1]
_d = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(_d, 'lib.py'), encoding='utf-8').read()); exec(open(os.path.join(_d, 'lib2.py'), encoding='utf-8').read())

def pose(t):
    if t < 2.4:                                                          # one enormous eye
        mood('night'); hill_eyes(.05 + .95 * ease(t, .1, .75) * (1 - .85 * math.exp(-((t - 1.55) / .08) ** 2)), (-.25 + .3 * ease(t, 1.7, 2.0), -.1)); CLG.outputs[0].default_value = 1.6; BIGL.data.energy = 26000; haze(1500)
        shot((6.0 - t * .5, -49 - t * 2.2, -16.5), (9.0, -26, -14.9), 30); shake(t, .05 * (t < .8))
        burst(SHARD, t, .15, (9.5, -31, -11), .5, 5, 1, 12, 2.2, seed=4)
    elif t < 4.45:                                                       # the village is on its head
        u = t - 2.4; mood('night'); background(t); lantern_hang(1, t); hill_eyes(1, (0, -.22)); CLG.outputs[0].default_value = 1.8; BIGL.data.energy = 45000; haze(1100); k = ease(u, 0, 1.9); shot((lerp(20, 10, k), lerp(-74, -112, k), lerp(-20, -7, k)), (0, -20, lerp(-13, -10, k)), 30)
    elif t < 6.4:                                                        # only Pim and I saw
        u = t - 4.45; mood('night'); y = -19.2; z = ground(0, -19.2)
        for f, x, fc, sd in ((oren, -.52, 'awe', .1), (pim, .55, 'fear', -.12)): f.at(x, y, sd, z).f(fc).lean(.38).idle(t).nod(.35 - .1 * math.sin(t * 2), .12 * math.sin(t * 1.7 + x)); f.arm('L', 1.5, .2, .2).arm('R', 1.5, .2, .2)
        key((0, y, 1.2), 210 * (1 + .12 * math.sin(t * 6)), (1, .42, .10), (.3, -3.6, -1.3)); rim((0, y, 1.4), 170, (.45, .6, 1), (1.4, 2.4, 1.8)); lantern_hang(1, t); shot((.3, y - 4.6 + u * .25, .75), (0, y, 1.35), 36, .05)
    elif t < 8.55:                                                       # the well was boiling
        u = t - 6.4; mood('dawn'); x, y = WELL; z = ground(x, y); steam(t, (x, y, z + 1.0), .42, 2.8, .5); crowd[0].at(x - 1.75, y - .7, .9).f('shock').arm('L', 2.5, .4, .4).arm('R', 2.5, .4, .4).lean(-.22 * ease(u, .2, .4)); crowd[0].root.location.x -= .35 * ease(u, .2, .5)
        crowd[1].at(x + 1.75, y - .5, -.7).f('awe').idle(t).nod(.2); burst(SPARK[:0], t, 0, (0, 0, 0)); r = random.Random(1)
        for i, o in enumerate(DUCKS[:3]): o.location = (x + (i - 1) * .38, y + .05 * i, z + 1.0 + .12 * abs(math.sin(t * 11 + i * 2))); o.rotation_euler = (0, .2 * math.sin(t * 13 + i), .5 * (i - 1))
        rim((x, y, 1.6), 260, (1, .7, .4)); key((x, y, 1.5), 90, (1, .92, .85)); shot((x + .7 - u * .15, y - 5.0 + u * .2, 1.6), (x, y, 1.75), 32)
    elif t < 11.15:                                                      # the houses leaned every time it breathed
        u = t - 8.55; mood('dawn'); b = math.sin(u * 3.1 - .5); a_ = .13 * b
        for o, (x, y, k, rt) in zip(HOUSEO, HP): o.rotation_euler = (.0, a_ * (1 + .25 * math.sin(x)), rt); o.location.z += .25 * b * .5
        villagers(t, [(-1.8, -4.8, .2), (1.6, -5.4, -.3), (-3.2, -3.2, .5), (3.2, -3.4, -.4), (.2, -2.9, 0)], ('shock', 'fear', 'worry', 'shock'))
        for i, c in enumerate(crowd[:5]): c.lean(0, a_ * 2.2, 0); c.root.location.x += b * .5; c.arm('L', .3, 1.3 + .3 * b, .2).arm('R', .3, 1.3 - .3 * b, .2)
        moss_.at(5.5, 15, 0).idle(t); moss_.body.rotation_euler[1] = a_; pot.at(-9, 15, 0).idle(t); pot.body.rotation_euler[1] = a_; shot((.2, -11.8 + u * .3, 1.3), (0, 2, 2.9), 25, a_ * .75)
    elif t < 13.5:                                                       # you? a giant?
        u = t - 11.15; mood('day'); dorn.at(.15, -7.0, .05).f('laugh' if u < 1.5 else 'smug').idle(t).hips(); dorn.lean(-.10 + .06 * math.sin(t * 15) * (u < 1.5)).nod(-.15)
        villagers(t, [(-1.5, -5.6, .2), (1.75, -5.4, -.2), (-2.6, -4.6, .3), (2.9, -4.6, -.3), (-.5, -4.6, 0)], ('joy', 'laugh', 'joy', 'laugh')); bastion.at(-1.0, 3.5, .05).idle(t); bastion.head.rotation_euler[0] = .35
        rim((0, -7, 1.8)); key((0, -7, 1.7), 110); shot((.7 - u * .2, -11.0 + u * .25, 1.1), (.1, -7, 1.95), 31, -.03)
    elif t < 15.1:                                                       # where are you hiding it?
        u = t - 13.5; mood('day'); x, y = -.3, -7; dorn.at(x + .95, y, -.75).f('smug').lean(.28, 0, 0).nod(.12, .15 * math.sin(u * 7)); dorn.arm('L', 1.5, -.2, .6).arm('R', 2.2, .1, 1.6); oren.at(x - .75, y - .1, .75).f('meh').idle(t).nod(.05, -.15)
        oTAIL.rotation_euler = (-1.1 * ease(u, .25, .5), .3, 0); pim.at(x - 1.7, y + 1.0, .4).f('angry').idle(t).hips(); rim((x, y, 1.6)); key((x, y, 1.6), 110); shot((x + .1, y - 3.7 + u * .15, 1.4), (x + .08, y, 1.62), 32)
    elif t < 16.95:                                                      # under your feet
        u = t - 15.1; mood('day'); x, y = -.3, -7; oren.at(x, y, .1).f('brave').idle(t).nod(.02); p = ease(u, .15, .32); oren.arm('R', .65 * p, .28 * p, .05).arm('L', .1, .15, .2); oren.lean(.05 * p); pim.at(x - 1.0, y + .8, .15).f('smug').idle(t); rim((x, y, 1.6)); key((x, y, 1.5), 120)
        k = ease(u, .75, 1.35); shot((x + .75, y - 3.0, lerp(1.55, .55, k)), (x + .15 * k, y - .1, lerp(1.62, .45, k)), 36)
    elif t < 18.65:                                                      # the hill hiccuped
        u = t - 16.95; mood('day'); v = max(0, t - 17.82); j = max(0, 4.6 * v - 9 * v * v) if v < .52 else 0; s2 = max(0, 1.6 * (v - .52) - 6 * (v - .52) ** 2) if .52 < v < .8 else 0; up = j + s2
        fs = ('smug', 'joy', 'laugh', 'joy') if v <= 0 else ('shock', 'fear', 'shock', 'fear'); villagers(t, [(-2.1, -6.2, .2), (2.3, -6.0, -.2), (-3.3, -4.6, .3), (3.6, -4.8, -.3), (-.9, -4.4, 0), (1.2, -3.8, 0)], fs); dorn.at(.95, -7.2, -.2).f('laugh' if v <= 0 else 'shock').hips(); oren.at(-.75, -7.3, .15).f('meh')
        for i, c in enumerate(crowd[:6] + [dorn, oren]):
            c.root.location.z += up * (.8 + .4 * math.sin(i * 3)); 
            if up > 0: c.arm('L', .4, 1.9, .3).arm('R', .4, 1.9, .3); c.lean(.0, .25 * math.sin(i * 2) * up); c.lL.rotation_euler[0] = -.5; c.lR.rotation_euler[0] = .4
        for o, (x, y, k, rt) in zip(HOUSEO, HP): o.location.z += up * .45; o.rotation_euler = (0, .06 * math.sin(x * 3) * up, rt)
        burst(DUST[:20], t, 17.86, (0, -5, .1), .8, 5, .6, life=1.2, ring=True); shot((0, -13.2, 1.2), (0, -4, 2.6), 26)
        if 0 < v < .35: shake(t, .14 * (1 - v * 2.6))
        if .5 < v < .75: shake(t, .07)
    elif t < 19.8:                                                       # nobody laughed
        u = t - 18.65; mood('day'); villagers(t, [(-1.15, -7.0, .1), (1.2, -7.0, -.1), (-2.2, -5.8, .2), (2.3, -5.8, -.2), (.55, -5.3, 0)], ('shock', 'fear', 'shock', 'fear')); dorn.at(.02, -7.3, 0).f('shock'); [c.nod(.12, .0) for c in crowd[:5]]; dorn.nod(.15); crowd[1].head.rotation_euler[1] = .3
        rim((0, -7, 1.7)); key((0, -7, 1.6), 110); shot((0, -11.6 + u * .5, 1.35), (0, -7, 1.75), 32)
    elif t < 22.3:                                                       # down in the valley, a horn blew
        u = t - 19.8; mood('day', 'storm', ease(u, .2, 1.7)); hoard_at(-14, -175 + u * 9, pi, -42).walk(u * 4.5, .35); hoard.idle(t); haze(lerp(520, 300, ease(u, .2, 1.7))); lantern_hang(1, t); oren.at(-1.75, -18.7, .1).f('worry').idle(t); pim.at(-2.7, -18.5, .0).idle(t); dorn.at(2.5, -18.6, -.1).idle(t); crowd[3].at(3.8, -18.2, -.2).idle(t)
        rim((0, -18.8, 1.6), 150, (1, .4, .45), (-2, -3, 2)); shot((-.4, -12.8 - u * .25, 1.9), (-1.2, -60, 2.0), 28); shake(t, .02 + .05 * max(0, math.sin(u * 4.5)) ** 8)
    elif t < 23.5:                                                       # the Collector
        u = t - 22.3; mood('storm'); hoard_at(6, -58, pi, -40); hoard.head.rotation_euler[0] = .25; x, y = -2.6, -18.8; collector.at(x, y, 0, LZ + .05).f('smug').idle(t).arm('L', .5, .5, 1.2).arm('R', -.1, .3, .1).nod(-.1); collector.root.rotation_euler[2] = pi; shot((x + .4, y + 3.8 - u * .5, .75), (x + .3, y, 2.3), 26, .07)
        rim((x, y, 2), 420, (.8, .35, 1), (1.8, -2.4, 2)); key((x, y, 1.8), 120, (1, .75, .8), (1.6, 3, .2)); JAR.location = (0, 0, -900)
    elif t < 25.2:                                                       # he takes people's promises
        u = t - 23.5; mood('storm'); x, y = -2.6, -18.8; z = LZ + .05; collector.at(x, y, pi, z).f('smug' if u < .8 else 'joy').nod(.18, -.22).arm('R', 1.65, -.30, .95).arm('L', .6, -.2, 1.3); bpy.context.view_layer.update(); h = hand(collector, 'R'); JAR.location = (h[0], h[1] + .10, h[2] + .02 + .03 * math.sin(t * 9)); JAR.rotation_euler = (0, .12 * math.sin(t * 9), 0)
        jarling.at(h[0], h[1] + .10, pi, h[2] + .05 + .03 * math.sin(t * 9)); jarling.arm('L', 1.4, .1, .8); jarling.arm('R', 1.4, .1, .8); jarling.head.rotation_euler = (.1, 0, .25 * math.sin(t * 7)); JARL.data.energy = 7
        rim((x, y, 2), 260, (.8, .35, 1), (1.6, -2, 1.6)); key((x, y, 1.9), 55, (1, .8, .85), (1.4, 2.6, .3)); shot((h[0] + .55, h[1] + 2.35 - u * .15, h[2] + .30), (h[0] * .62 + x * .38, h[1], h[2] + .36), 38, 0, 2.3, 2.8)
    elif t < 27.85:                                                      # made of everyone else's
        u = t - 25.2; mood('storm'); hoard_at(0, -98).idle(t); k = ease(u, .1, 2.4); hoard.arm('L', .3, .25, .5); hoard.arm('R', .3, .25, .5); haze(700); rim((0, -98, 8), 45000, (.75, .3, 1), (-30, -20, 14)); key((0, -98, -8), 10000, (.9, .55, .8), (20, 34, 0)); shot((lerp(12, 4, k), -44, lerp(-30, -14, k)), (0, -98, lerp(-24, 5, k)), 25); shake(t, .03)
    elif t < 29.85:                                                      # Dorn's giant stepped up to fight
        u = t - 27.85; mood('storm'); hoard_at(5, -66, pi, -36).idle(t); st = ease(u, .15, .55); bastion.at(-2.2, -13.2 - 2.4 * st, .0).walk(st * 3.1, .5); bastion.arm('R', -.7 * ease(u, .7, 1.2), .35, 1.7); bastion.arm('L', 1.1 * ease(u, .5, .9), .15, 1.5); dorn.at(1.6, -9.6, .1).f('brave').hips()
        burst(DUST[:16], t, 28.42, (-2.2, -15.6, .1), .9, 4, .7, life=1.2, ring=True); rim((-2, -15, 9), 4200, (1, .35, .3), (-6, -6, 3)); key((-2, -14, 6), 700, (1, .7, .55), (5, 9, 0)); shot((3.4, -2.6, .9), (.2, -24, 7.0), 21, .03)
        if .5 < u < .85: shake(t, .10)
    elif t < 31.1:                                                       # and Dorn ran
        u = t - 29.85; mood('storm'); y = -9.5 - u * 3.6 + 2.0; dorn.at(.2 + .1 * math.sin(u * 9), y, .0).f('fear').walk(u * 17, .95); dorn.arm('L', 2.9, .75 + .2 * math.sin(u * 17), .2).arm('R', 2.9, .75 - .2 * math.sin(u * 17), .2); hoard_at(5, 70, 0, -44); rim((0, y, 1.8), 300, (1, .35, .35)); key((0, y, 1.6), 130, (1, .8, .75)); shot((-.3, y - 3.9, 1.2), (.15, y, 1.75), 31, .06 * math.sin(u * 17)); shake(t, .03)
    elif t < 32.9:                                                       # he'd promised to guard the gate
        u = t - 31.1; mood('storm'); dorn.at(-10.6 - u * 3.6, 1.2, -pi / 2).walk(u * 17, .95).arm('L', 2.4, .5, .5).arm('R', 2.4, .5, .5); KNIFE.location = (0, 0, -900); shot((-6.8 + u * .3, .6, 1.2), (-14.2, 1.5, 2.3), 28, -.03); key((-13, 1.5, 2), 160, (1, .7, .6), (4, -3, 2)); burst(DUST[:12], t, 31.1, (-14.6, 1.5, .1), .5, 1.6, .4, life=1.5, ring=True)
    elif t < 34.85:                                                      # his giant turned to stone
        u = t - 32.9; mood('storm', 'dead', .7 * ease(u, .5, 1.7)); sw = ease(u, .1, .55); bastion.at(-2.2, -15.6, .1); bastion.body.rotation_euler[2] = .35 * sw; bastion.body.rotation_euler[0] = .12 * sw; bastion.arm('R', lerp(-.7, 1.65, sw), .15, lerp(1.7, .1, sw)); bastion.arm('L', .8, .2, 1.6); bastion.legs[0].rotation_euler[0] = -.45; bastion.legs[1].rotation_euler[0] = .35; bastion.petrify(ease(u, .5, 1.75) * 1.02)
        rim((-2, -15, 9), 3500, (1, .4, .4), (-6, -6, 3)); key((-2, -15, 6), 900, (.9, .75, .85), (7, -9, 0)); shot((6.5, -27.5, 1.6), (-1.6, -16, lerp(5.2, 7.0, ease(u, .4, 1.8))), 23, -.03); burst(SHARD, t, 34.1, (-2, -15.6, 7), .14, 2, 1, 8, 1.6)
    else:                                                                # mid-punch
        u = t - 34.85; mood('dead'); bastion.at(-1.6, -15.6, .0); bastion.body.rotation_euler = (.12, 0, .35); bastion.arm('R', 1.65, .15, .1); bastion.arm('L', .8, .2, 1.6); bastion.legs[0].rotation_euler[0] = -.45; bastion.legs[1].rotation_euler[0] = .35; bastion.petrify(1.1)
        oren.at(2.6, -16.6, -.35).f('shock').nod(-.4, -.4); pim.at(3.7, -16.4, -.3).f('fear').nod(-.35, -.4); rim((-2, -15, 9), 2500, (.8, .35, 1), (-7, -8, 3)); key((-1, -15, 6), 800, (.75, .75, 1), (6, -10, 0)); embers(t, (0, -17, 0), 6, .02, 40, 1.0); shot((2.0 - u * .2, -27.5 - u * .5, 1.5), (.2, -15.6, 6.4), 22, 0); shake(t, .02)
run(pose)
