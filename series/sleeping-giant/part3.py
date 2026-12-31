# The Sleeping Giant, Part 3. Same command as part1.py.
import os
END = 36.7
CUTS = [0, 2.2, 4.2, 5.45, 7.95, 10.5, 11.95, 13.7, 15.0, 16.85, 18.35, 20.3, 22.05, 24.45, 26.95, 28.5, 30.0, 32.15, 33.3, END + 1]
_d = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(_d, 'lib.py'), encoding='utf-8').read()); exec(open(os.path.join(_d, 'lib2.py'), encoding='utf-8').read())
CX, CY = -2.6, -18.6; CZ = ground(CX, CY)
def coll(t, fc='smug', x=CX, y=CY, rot=pi): return collector.at(x, y, rot).f(fc).idle(t)
VIO = (.8, .35, 1)

def pose(t):
    if t < 2.2:                                                          # swear to me
        mood('storm'); hoard_at(8, -60, pi, -40).idle(t); hoard.head.rotation_euler[0] = .3; coll(t, 'smug' if t < .35 or t > 1.5 else 'happy').arm('L', lerp(.3, 1.5, ease(t, .1, .55)), -.05, .15).arm('R', .5, -.2, 1.3).lean(.14 * ease(t, 0, .6)); collector.nod(.02, .05)
        rim((CX, CY, 2), 420, VIO, (1.8, -2.4, 2)); key((CX, CY, 1.9), 130, (1, .78, .8), (1.4, 3.4, .2)); shot((CX + .35, CY + 4.2 - t * .25, .95), (CX + .25, CY, 2.25), 28, .06)
    elif t < 4.2:                                                        # and nobody gets crushed
        u = t - 2.2; mood('storm'); hoard_at(0, -64, pi, -27); up = ease(u, .1, .9); hoard.arm('L', 2.2 * up + .3, .1, .5 * up); hoard.arm('R', .4, .3, .4); hoard.head.rotation_euler[0] = .35; hoard.body.rotation_euler[0] = .10 * up
        villagers(t, [(-1.5, -9.0, .1), (1.5, -9.2, -.1), (-2.9, -7.8, .1), (2.9, -7.8, -.2), (.1, -8.0, 0)]); [c.lean(-.12).nod(-.5).arm('L', 2.4, .3, .8).arm('R', 2.4, .3, .8) for c in crowd[:5]]
        rim((0, -9, 1.6), 380, VIO, (0, -5, 3)); key((0, -8, 1.5), 60, (1, .7, .7), (2, 4, 2)); shot((.2, -3.0 - u * .2, .8), (0, -30, lerp(7, 13, up)), 20); shake(t, .03)
    elif t < 5.45:                                                       # so they lined up
        u = t - 4.2; mood('storm'); xs = [(baker, 0), (crowd[0], 1.15), (crowd[1], 2.3), (crowd[2], 3.4), (crowd[3], 4.6), (crowd[4], 5.7), (crowd[5], 6.8)]
        for i, (f, dx) in enumerate(xs): f.at(CX + 2.2 + dx - .35 * ease(u, .2, .7), -9.0 + .15 * (i % 2), -pi / 2 + .55).f('sad' if i % 2 else 'worry').idle(t).nod(.25); f.walk(u * 8 * (u < .7), .25) if u < .7 else None
        coll(t, x=CX + .2, y=-9.4, rot=pi / 2 + .1).hips(); rim((2, -9, 1.6), 420, VIO, (2, 3, 2.5)); key((2, -9, 1.5), 170, (1, .78, .78), (0, -5, 1)); shot((CX - .5 + u * .5, -13.9, 1.5), (CX + 2.7 + u * .5, -9, 1.65), 25)
    elif t < 7.95:                                                       # one by one, they promised to obey him
        u = t - 5.45; mood('storm'); x, y = -.3, -9.4; f = [baker, crowd[1], crowd[3]][min(2, int(u / .84))]; v = u % .84; coll(t, 'smug', x - .95, y, pi / 2 - .35).arm('R', 1.25, -.25, .7).arm('L', 1.0, -.45, 1.1).nod(.18); f.at(x + .85, y, -pi / 2 + .35).kneel().f('sad').nod(-.05 + .25 * ease(v, .3, .5)).arm('L', 1.55, -.1, .3).arm('R', .3, .1, .4)
        z = ground(x, y); BOOK.location = (x - .02, y - .28, z + 1.32); BOOK.rotation_euler = (.5, 0, .1); embers(t, (x, y - .3, z + 1.3), .35, .014, 26, .7); [setattr(o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', 5) for o in SPARK[:1]]
        rim((x, y, 1.7), 330, VIO, (1.5, 2.6, 1.8)); key((x, y, 1.4), 60 + 90 * math.exp(-((v - .5) / .12) ** 2), VIO, (0, -2.4, .3)); shot((x + .1 - u * .1, y - 4.1, 1.45), (x, y, 1.62), 34)
    elif t < 10.5:                                                       # their giants walked away
        u = t - 7.95; mood('storm'); 
        for g, x, y0, ph in ((moss_, -4.6, 3.0, 0), (hay, 3.4, 5.5, 1), (pot, .2, 9.5, 2), (small[1], 1.2, -2.5, .5), (small[0], -1.6, -1.2, 1.5)): g.at(x, y0 - u * 2.3, .0).walk(u * 4.2 + ph); g.head.rotation_euler[0] = .35; g.eyeN.inputs['Emission Color'].default_value = (.7, .2, 1, 1); g.eyeN.inputs['Base Color'].default_value = (.6, .2, .9, 1)
        crowd[2].at(-3.2, -9.2, pi - .5).f('cry').arm('R', 1.7, .1, .2); crowd[6].at(2.6, -9.8, pi + .3).f('cry').arm('L', 1.9, .2, .2); rim((0, 0, 8), 3500, VIO, (4, 6, 4)); key((0, -3, 4), 900, (1, .7, .7), (4, -8, 0)); shot((.2, -14.4 - u * .4, 1.0), (0, 0, 5.0), 21); shake(t, .05 * max(0, math.sin(u * 4.2)) ** 6 + .01)
    elif t < 11.95:                                                      # and climbed into his
        u = t - 10.5; mood('storm'); hoard_at(0, -85); hoard.arm('L', .6, .5, .8); hoard.arm('R', .6, .5, .8); hoard.head.rotation_euler[0] = .2; gl = math.exp(-((u - 1.0) / .2) ** 2); haze(700)
        for i, g in enumerate((moss_, hay, pot, small[0], small[1], small[2])): k = min(1, max(0, u * 1.25 - i * .10)); z0 = -46 + 10 * (i % 2); an = i * 1.05 - 2.6; g.at(lerp(math.sin(an) * 20, 0, k), lerp(-55, -76, k), pi, lerp(z0, -20 + 3 * (i % 3), k) + 14 * math.sin(k * pi)); g.root.rotation_euler[1] = u * 3 + i; q = max(.001, 1 - .75 * k) * (k < .98); g.root.scale = (max(.001, q),) * 3; g.arm('L', 2.5, .5); g.arm('R', 2.5, .5); g.V.outputs[0].default_value = -9
        for o in HOARDH[:0]: pass
        rim((0, -85, 8), 22000 + 70000 * gl, (.75, .3, 1), (-26, 24, -10)); key((0, -85, -8), 9000, (.9, .55, .8), (20, 34, 0)); hoard.root.scale = (1 + .10 * ease(u, .9, 1.2),) * 3; shot((6, -38, -26), (0, -85, -14), 25); shake(t, .06 + .2 * gl)
    elif t < 13.7:                                                       # then it was Pim's turn
        u = t - 11.95; mood('storm'); x, y = -.2, -9.6; coll(t, 'smug', x - .8, y, pi / 2 - .3).hips().nod(.28); collector.lean(.05); pim.at(x + .85, y, -pi / 2 + .35).f('worry').idle(t).nod(-.38).arm('L', 1.0, -.3, 1.0).arm('R', 1.0, -.3, 1.0); z = ground(x, y); h = (x + .52, y - .28); CUP.location = (*h, z + .88); crumb.at(*h, 0, z + .91); crumb.head.rotation_euler = (-.2, 0, -.6)
        hoard_at(-6, 40, 0, -34); rim((x, y, 1.7), 380, VIO, (1.6, 2.6, 1.8)); key((x, y, 1.5), 120, (1, .8, .78), (.5, -4, .6)); shot((x + .5, y - 5.0 + u * .3, .8), (x + .05, y, 1.72), 32, .03)
    elif t < 15.0:                                                       # no
        u = t - 13.7; mood('storm'); x, y = 1.0, -15.0; z = ground(x, y); pim.at(x, y, .0).f('angry').idle(t).nod(0, .32 * math.sin(u * 13) * (u < .55)).arm('L', 1.0, -.38, 1.05).arm('R', 1.0, -.38, 1.05); CUP.location = (x, y - .44, z + .86); crumb.at(x, y - .44, 0, z + .89); crumb.arm('L', .2, .9, 1.6); crumb.arm('R', .2, .9, 1.6); crumb.head.rotation_euler = (0, 0, .4 * math.sin(u * 13) * (u < .55))
        rim((x, y, 1.4), 260, VIO); key((x, y, 1.3), 75, (1, .85, .8)); shot((x + .1, y - 2.7 + u * .2, 1.15), (x, y, 1.30), 42, 0, 2.5, 2.5)
    elif t < 16.85:                                                      # I already promised the ducks
        u = t - 15.0; mood('storm'); x, y = 1.0, -15.0; z = ground(x, y); pim.at(x, y, .0).f('brave').idle(t).arm('L', 1.0, -.38, 1.05).arm('R', 1.0, -.38, 1.05); CUP.location = (x, y - .44, z + .86); crumb.at(x, y - .44, 0, z + .89)
        for i, d in enumerate(DUCKS): px = x + (i - 4) * .52; py = y - .75 - .18 * (i % 2); st = ease(u, .05 * i, .05 * i + .18); d.location = (px, py, ground(px, py) + .02 + .25 * math.sin(st * pi)); d.rotation_euler = (-.1, .0, -.12 * (i - 4) * .5); d.scale = (max(.001, st) * 1.15,) * 3
        rim((x, y, 1.2), 320, VIO); key((x, y, 1.0), 150, (1, .85, .8), (-1, -5, .8)); shot((x, y - 5.6 + u * .3, .55), (x, y, 1.02), 32)
    elif t < 18.35:                                                      # so he picked up her teacup
        u = t - 16.85; mood('storm'); x, y = -.2, -9.6; z = ground(x, y); k = ease(u, .15, .95); coll(t, 'smug', x - .5, y, pi / 2 - .95).nod(.12 - .1 * k, -.1).arm('L', lerp(1.1, 1.75, k), -.12, lerp(.4, 1.0, k)).arm('R', -.1, .2, .2); h = hand(collector, 'L'); CUP.location = (h[0] + .05, h[1] - .16, h[2] - .06); crumb.at(h[0] + .05, h[1] - .16, -.6, h[2] - .02); crumb.idle(t)
        pim.at(x + 1.5, y + .35, -.75).f('shock').arm('L', 2.1, .1, .3).arm('R', 2.1, .1, .3).nod(-.4); rim((x, y, 2), 330, VIO, (1.6, 2.2, 1.6)); key((x, y, 1.9), 100, (1, .8, .78), (.8, -3.4, .4)); shot((x + .45, y - 3.9 + u * .2, 1.7), (x + .15, y, 2.02), 32)
    elif t < 20.3:                                                       # and her tiny giant bit him
        u = t - 18.35; mood('storm'); x, y = -.2, -9.6; b = u > .98; coll(t, 'smug' if not b else ('yell' if u < 1.5 else 'fear'), x - .5, y, .12).arm('L', 1.62, -.42, 1.15).arm('R', .2, .2, .3).nod(.05, -.2 * b); collector.lean(-.12 * ease(u, .98, 1.1)); j = .018 * math.sin(t * 50) * b; h = hand(collector, 'L'); cx, cy, cz = h[0] + .22 + j, h[1] - .10, h[2] - .02 + abs(j)
        CUP.location = (cx, cy, cz - .10); hop = ease(u, .75, .95); crumb.at(cx - .10 * hop, cy - .02, -.5 - .9 * hop, cz - .06 + .06 * hop); crumb.body.rotation_euler[0] = .55 * hop; crumb.head.rotation_euler[0] = .3 * hop + .25 * math.sin(t * 40) * b; crumb.arm('L', 1.6 * hop, .2, .6); crumb.arm('R', 1.6 * hop, .2, .6)
        rim((x, y, 2), 300, VIO, (1.6, 2.2, 1.6)); key((x, y, 1.9), 60, (1, .82, .8), (.5, -2.6, .3)); shot((h[0] + .55, h[1] - 2.25, h[2] + .20), (h[0] + .30, h[1], h[2] + .22), 38, .0, 2.25, 3.5)
        if b: shake(t, .012)
    elif t < 22.05:                                                      # that's when I saw his coat
        u = t - 20.3; mood('storm'); x, y = 1.0, -14.6; oren.at(x, y, .12).f('worry' if u < .75 else 'shock').idle(t); rim((x, y, 1.6), 260, VIO); key((x, y, 1.6), 75, (1, .85, .8)); shot((x + .12, y - lerp(3.3, 1.75, ease(u, .3, 1.5)), 1.55), (x, y, 1.62), 40)
    elif t < 24.45:                                                      # brown leather, one green patch
        u = t - 22.05; mood('storm'); x, y = -.7, -9.6; coll(t, 'smug', x, y, .0).arm('L', .1, .55, .3).arm('R', .1, .35, .2); z = ground(x, y); k = ease(u, .5, 1.45); px, pz = x - .24 * 1.32, z + (.62 + .22) * 1.32
        rim((x, y, 1.6), 200, VIO); key((x, y, 1.4), 60, (1, .85, .75), (-1.4, -2.2, .6)); shot((lerp(x + .5, px + .05, k), y - lerp(2.3, 1.45, k), lerp(z + 1.75, pz + .05, k)), (lerp(x + .2, px, k), y - .3, lerp(z + 1.55, pz, k)), 44, 0, lerp(2.0, 1.1, k), 3.5)
    elif t < 26.95:                                                      # I knew that patch. It was my dad's
        u = t - 24.45; mood('sunset'); x, y = -15.5, -9.0; z = ground(x, y); dad.at(x - .30, y, pi / 2 - 1.1).kneel().f('calm' if u < 1.6 else 'joy').idle(t).nod(.10, .25); little.at(x + .85, y - .1, -pi / 2 + .55).f('happy').idle(t).nod(-.15); dad.arm('L', .4, .1, .4).arm('R', 1.5, .05, .1); little.arm('L', 1.0, -.3, .9).arm('R', .8, -.3, .9); lantern(x + .62, y - .52, z + .92, 1, t, .9)
        rim((x, y, 1.3), 330, (1, .42, .18), (-2.2, 2.6, 1.4)); key((x, y, 1.2), 75, (1, .72, .6), (.4, -3.4, .8)); k = ease(u, .9, 2.3); shot((x + .35 - .3 * k, y - lerp(4.1, 2.6, k), 1.25), (lerp(x + .15, x - .3, k), y, lerp(1.35, 1.2, k)), 38, 0, lerp(4.1, 2.6, k), 3)
    elif t < 28.5:                                                       # where is he?
        u = t - 26.95; mood('storm'); x, y = 1.0 - .45 * ease(u, .05, .6), -9.2; oren.at(x, y, -pi / 2 + .85).f('yell' if .05 < u < .75 else 'angry').walk(u * 8 if u < .55 else 0, .4 * (u < .55)).nod(-.2, 0); oren.arm('L', .3, .3, .6).arm('R', .3, .3, .6); coll(t, 'smug', x - 2.2, y + .3, pi / 2 - .4).nod(.2); rim((x, y, 1.6), 300, VIO); key((x, y, 1.6), 100, (1, .84, .8)); shot((x - .1, y - 4.1 + u * .2, 1.25), (x - .85, y, 1.78), 29, -.05)
    elif t < 30.0:                                                       # the Collector smiled
        u = t - 28.5; mood('storm'); x, y = -.6, -9.6; coll(t, 'meh' if u < .5 else ('smug' if u < 1.0 else 'joy'), x, y, .1).nod(.12, -.04); rim((x, y, 2.2), 330, VIO, (1.5, 2, 1.4)); key((x, y, 2.1), 50, (1, .75, .8), (.8, -2.4, -.9)); shot((x + .1, y - lerp(2.9, 2.05, ease(u, .1, 1.4)), 1.75), (x + .02, y, 2.32), 38, .04)
    elif t < 32.15:                                                      # your father made me a promise too
        u = t - 30.0; mood('storm'); x, y = -.2, -9.4; coll(t, 'smug' if u % .7 < .35 else 'happy', x - .75, y, pi / 2 - .45).lean(.42 * ease(u, 0, .5)).nod(.05).arm('L', .9, -.2, 1.3).arm('R', .2, .4, 1.5); oren.at(x + .85, y, -pi / 2 + .45).f('shock' if u > 1.3 else 'angry').idle(t).nod(-.18); lantern_hang(1, t)
        rim((x, y, 1.8), 340, VIO, (1.5, 2.4, 1.6)); key((x, y, 1.6), 95, (1, .8, .78), (.4, -3.6, .5)); shot((x + .15, y - 3.9 + u * .25, 1.5), (x, y, 1.78), 33)
    elif t < 33.3:                                                       # he promised he'd never
        u = t - 32.15; mood('storm'); hoard_at(0, -85).idle(t); hoard.arm('L', .3, .3, .4); hoard.arm('R', .3, .3, .4); haze(700); bpy.context.view_layer.update(); CAGE.location = (0, -62.5, -20.0); CAGE.rotation_euler = (0, .06 * math.sin(t * 2), .26); CAGE.scale = (1.5,) * 3; dad.at(0, -62.5, pi, -19.85).f('sad'); dad.root.scale = (1.7,) * 3; k = ease(u, 0, 1.1); LANS[0][0].location = (0, 0, -900)
        rim((0, -85, 8), 22000, (.75, .3, 1), (-26, 24, -10)); key((0, -62, -18), 900, (1, .7, .45), (3, 7, 1)); rope(0, (0, -62.5, -13.9), (0, -66, -6.0)); shot((lerp(6, 1.6, k), lerp(-36, -50, k), lerp(-24, -18.6, k)), (0, -66, lerp(-10, -16.8, k)), lerp(24, 32, k))
    else:                                                                # go home
        u = t - 33.3; mood('storm'); hoard_at(0, -85).idle(t); haze(700); CAGE.location = (0, -62.5, -20.0); CAGE.rotation_euler = (0, .05 * math.sin(t * 2), .26); CAGE.scale = (1.5,) * 3; dad.at(.0, -61.9, pi - .05, -19.85).f('sad' if u < .75 else 'shock').idle(t).nod(.25 * (1 - ease(u, .5, .8)) - .12).arm('L', 1.75, .12, .35).arm('R', 1.75, .12, .35); dad.root.scale = (1.7,) * 3; PACK.location = (0, .45, .4)
        rim((0, -62, -17), 1600, (.75, .3, 1), (-3, -4, 2)); key((0, -62, -17), 330 + 40 * math.sin(t * 9), (1, .62, .28), (1.2, 6, 1.2)); shot((.35, -54.2 - u * .28, -17.3), (0, -62, -16.75), 40, .02)
run(pose)
