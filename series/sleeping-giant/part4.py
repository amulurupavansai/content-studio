# The Sleeping Giant, Part 4. Same command as part1.py.
import os
END = 36.8
CUTS = [0, 1.45, 3.2, 4.6, 6.6, 8.1, 9.5, 10.75, 12.3, 13.7, 15.2, 16.5, 18.1, 19.3, 20.45, 21.35, 23.75, 25.6, 28.0, 29.7, 31.45, END + 1]
_d = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(_d, 'lib.py'), encoding='utf-8').read()); exec(open(os.path.join(_d, 'lib2.py'), encoding='utf-8').read())
VIO = (.8, .35, 1); LX, LY, LH = LOOK[0] + .82, LOOK[1], LZ + 2.66
def ropes(k=1):
    """The rope that holds the lantern: over the arm of the post and down to a cleat."""
    rope(0, (LX, LY, LH - .02), (LX, LY, LZ + 2.84)); rope(1, (LX, LY - .02, LZ + 2.85), (.16, LY - .15, LZ + 2.85)); rope(3, (.16, LY - .15, LZ + 2.86), (.16, LY - .15, LZ + 1.10))
def pet(z):
    """Grey stone climbs the cliff to height z (-48 at the foot, 2 at the top)."""
    CLV.outputs[0].default_value = z / 60 / 1.25 + .06
SHADE = mat((.012, .012, .02), .9); FACE_ = dorn.skull.data.materials[0]
def edge(x): return ground(x, -20.6)

def pose(t):
    ropes(); dorn.skull.data.materials[0] = SHADE if t >= 31.45 else FACE_
    if t < 1.45:                                                         # if my lantern goes out
        mood('storm'); lantern_hang(1 - .55 * math.exp(-((t - .95) / .13) ** 2), t * 1.6); LAN.rotation_euler = (.10 * math.sin(t * 5), .22 * math.sin(t * 4), 0); lz = LZ + 2.24; oren.at(LX + .80, LY + .62, -.45, LZ + .30).f('worry').idle(t).nod(-.12); rim((LX + .6, LY, 2), 130, VIO, (1.4, 1.8, 1)); key((LX + .5, LY, 2), 20, (1, .75, .7))
        shot((LX - .15, LY - 2.05 + t * .15, lz + .02), (LX + .28, LY, lz - .02), 37, .05, 2.0, 2.8); embers(t, (LX, LY, lz - .5), .6, .008, 16, .9)
    elif t < 3.2:                                                        # my giant turns to stone
        u = t - 1.45; mood('storm'); lantern_hang(1, t); background(t); hill_eyes(1 - .85 * math.exp(-((u - .9) / .09) ** 2), (.05, -.2 * ease(u, .2, .8))); CLG.outputs[0].default_value = 1.8; BIGL.data.energy = 26000; BIGL.data.color = (1, .55, .7); haze(900); shot((-14 + u * 2, -92 + u * 4, -20), (0, -24, -11.5), 29); LANL.data.energy = 900
    elif t < 4.6:                                                        # and the Collector knew it
        u = t - 3.2; mood('storm'); x, y = -2.6, -18.4; collector.at(x, y, pi).f('smug').idle(t).nod(.10, .10 - .35 * ease(u, .3, .8)); lantern_hang(1, t); rim((x, y, 2.2), 330, VIO, (1.5, -2, 1.4)); key((x, y, 2.1), 60, (1, .75, .6), (-1.4, 2.4, -.3)); shot((x - .1, y + 2.75 - u * .25, 1.8), (x, y, 2.32), 38, -.04)
    elif t < 6.6:                                                        # crush the hill
        u = t - 4.6; mood('storm'); x, y = -2.6, -18.4; p = ease(u, .1, .4); collector.at(x, y, pi).f('yell' if .15 < u < 1.35 else 'smug').idle(t).arm('L', 1.9 * p, .55, .1).arm('R', -.2, .5, 1.0).nod(-.05); hoard_at(3, -62, pi, -31).idle(t); hoard.head.rotation_euler[0] = .30; hoard.arm('L', .3 + .9 * ease(u, .9, 1.9), .4, .9); hoard.arm('R', .4, .4, .6)
        rim((x, y, 2), 420, VIO, (1.8, -2.4, 2)); key((x, y, 1.8), 130, (1, .75, .8), (1.6, 3.4, .2)); shot((x - .5, y + 5.2 - u * .2, .8), (x + .3, y - 2, 3.4), 24, .05); shake(t, .02 + .04 * (u > 1))
    elif t < 8.1:                                                        # his giant swung
        u = t - 6.6; mood('storm'); hoard_at(17, -66, pi - .25, -48.5); sw = ease(u, .45, 1.25); hoard.arm('L', lerp(2.7, 1.45, sw), .10, lerp(1.1, .05, sw)); hoard.arm('R', .2, .5, .5); hoard.body.rotation_euler = (lerp(-.14, .22, sw), 0, lerp(.35, -.30, sw)); hoard.legs[0].rotation_euler[0] = -.35 * sw; hoard.head.rotation_euler[0] = .1
        lantern_hang(1, t); LANL.data.energy = 900; background(t); hill_eyes(1, (-.15, -.1)); CLG.outputs[0].default_value = 1.4; BIGL.data.energy = 20000; haze(800); rim((10, -66, 6), 24000, VIO, (24, -30, 16)); key((10, -60, 0), 9000, (.9, .55, .8), (-40, -20, 4)); shot((-62 + u * 3, -92 + u * 2, -16), (3, -44, -12.5), 27, .03); shake(t, .1 * sw)
    elif t < 9.5:                                                        # half the cliff broke off
        u = t - 8.1; mood('storm'); hoard_at(4, -58, pi, -36); hoard.arm('L', 1.5, .05, .05); hoard.arm('R', .2, .5, .5); hoard.head.rotation_euler[0] = .25; hoard.body.rotation_euler[0] = .2 - .1 * ease(u, .3, 1.2); lantern_hang(1, t); LAN.rotation_euler = (.5 * math.sin(t * 9), .5 * math.cos(t * 8), 0)
        oren.at(-1.6, -15.6, .3).f('fear').lean(-.3 * ease(u, 0, .2)).arm('L', 2.4, .6, .3).arm('R', 2.4, .6, .3); pim.at(2.9, -18.7, .1).f('shock').arm('L', 2.6, .6, .3).arm('R', 2.6, .6, .3); pim.lean(.35 * ease(u, .5, 1.2)); pim.root.location.z -= 1.6 * ease(u, .7, 1.4) ** 2; pim.root.location.y -= 1.2 * ease(u, .6, 1.4)
        burst(SHARD, t, 8.13, (3.2, -20.0, .4), .75, 6, 9, 13, 2.0, seed=3); burst(DUST, t, 8.13, (3.6, -21.0, .0), 1.0, 7, 1.2, life=2.0, ring=True, seed=8); rim((2, -19, 2), 500, VIO, (-3, -3, 3)); key((1, -18, 2), 260, (1, .75, .7), (-2, 6, 3)); shot((-2.4, -8.6, 2.1), (1.6, -22, 2.7), 25, .10); shake(t, .30 * math.exp(-u * 2.4) + .02)
    elif t < 10.75:                                                      # and Pim went with it
        u = t - 9.5; mood('storm'); z = 1.0 - 3.0 * u - 3.4 * u * u; x, y = 3.0, -29.5; pim.at(x, y, .2 + u * .5, z).f('fear').arm('L', 2.7, .7 + .3 * math.sin(t * 22), .3).arm('R', 2.7, .7 - .3 * math.sin(t * 22), .3); pim.lean(-.25, .15 * math.sin(t * 7), 0); pim.lL.rotation_euler[0] = -.9 + .5 * math.sin(t * 20); pim.lR.rotation_euler[0] = -.4 - .5 * math.sin(t * 20); pim.kL.rotation_euler[0] = pim.kR.rotation_euler[0] = .9
        r = random.Random(2)
        for i, o in enumerate(SHARD): o.location = (x + r.uniform(-3.4, 3.4), y + r.uniform(-1.6, 1.6) + (.8 if i % 3 else -1.2), z + r.uniform(-3.2, 4.2) - u * r.uniform(-1, 1.6)); o.scale = (r.uniform(.12, .5),) * 3; o.rotation_euler = (t * r.uniform(-5, 5), t * r.uniform(-5, 5), i)
        CUP.location = (x - .85, y - .3, z + 2.0 + .2 * u); CUP.rotation_euler = (.5 * math.sin(t * 6), t * 3, 0); crumb.at(x - .70, y - .35, 0, z + 2.35 + .25 * u); crumb.arm('L', 2.6, .5); crumb.arm('R', 2.6, .5); rim((x, y, z + 1.5), 330, VIO, (2, -1.6, 2.4)); key((x, y, z + 1), 190, (1, .8, .75), (-1.4, -4, -1)); shot((x - .5, y - 3.7, z - .1), (x - .05, y, z + 1.2), 27, .06 * math.sin(t * 5))
    elif t < 12.3:                                                       # hanging over the edge
        u = t - 10.75; mood('storm'); x = 3.0; z = -5.2 + .05 * math.sin(t * 9); y = wall(x, z + .1) - .35; pim.at(x, y, .12 * math.sin(t * 3), z).f('fear').idle(t).arm('L', 3.0, .02, .02).arm('R', 2.2 - .9 * ease(u, .5, .7), .75, .5); pim.lean(.04, .10 * math.sin(t * 3), 0).nod(-.22, .25 * math.sin(t * 2.4)); pim.lL.rotation_euler[0] = -.4 + .4 * math.sin(t * 9); pim.lR.rotation_euler[0] = -.4 - .4 * math.sin(t * 9); pim.kL.rotation_euler[0] = pim.kR.rotation_euler[0] = .7
        h = hand(pim, 'L'); rope(2, (h[0] - .5, h[1] + .05, h[2] + .03), (h[0] + .6, h[1] + .5, h[2] + .12)); r = random.Random(5)
        for i, o in enumerate(SHARD[:14]): q = (u * .8 + i / 14) % 1; o.location = (x + r.uniform(-2.2, 2.2), y - .6 + r.uniform(-.8, .6), z + 3.2 - 22 * q * q); o.scale = (r.uniform(.05, .16),) * 3
        haze(300); rim((x, y, z + 1.4), 260, VIO, (-2, -1.4, 2.6)); key((x, y, z + 1.4), 110, (1, .82, .75), (1.2, -3.2, 1.6)); shot((x + 1.3, y - 3.6, z + 2.7 - u * .15), (x + .05, y, z + 1.15), 29, .10)
    elif t < 13.7:                                                       # I had one rope
        u = t - 12.3; mood('storm'); lantern_hang(1, t); k = ease(u, .15, 1.0); oren.at(-1.15, LY + .35, .95).f('shock' if u > .3 else 'fear').nod(.05, -.5 * ease(u, .1, .3) + .2); rim((0, LY, 1.8), 220, VIO, (-1.6, 2, 1.6)); key((0, LY, 1.4), 70, (1, .8, .72)); shot((lerp(.15, .35, k), LY - lerp(3.2, 2.2, k), 1.55), (lerp(-.5, .12, k), LY, lerp(1.6, LZ + 1.45, k)), 34, .03)
    elif t < 15.2:                                                       # it was holding up the lantern
        u = t - 13.7; mood('storm'); lantern_hang(1, t); k = ease(u, .1, 1.1); rim((.4, LY, 2), 150, VIO, (-1.6, 2, 1.6)); key((.4, LY, 1.8), 40, (1, .8, .72)); shot((.45, LY - 2.4, lerp(1.4, 2.15, k)), (lerp(.12, LX - .1, k), LY, lerp(LZ + 1.25, LZ + 2.35, k)), lerp(40, 44, k), 0, 2.4, 3)
    elif t < 16.5:                                                       # six years
        u = t - 15.2; mood('sunset'); x, y = -15.5, -9; z = ground(x, y); little.at(x, y, 0).f('sad').idle(t).nod(.05).arm('L', 1.0, -.45, 1.0).arm('R', 1.0, -.45, 1.0); lantern(x, y - .48, z + .86, 1, t, .9); rim((x, y, 1.2), 260, (1, .4, .18), (-1.8, 2, 1)); key((x, y, 1.1), 30, (1, .75, .65)); shot((x + .1, y - 2.9 + u * .35, 1.12), (x, y, 1.02), 42, 0, 2.6, 2.2); [setattr(o, 'location', (0, 0, -900)) for o in ROPE]
    elif t < 18.1:                                                       # two thousand nights
        u = (t - 16.5) / 1.6; ph = u * 2; k = ph % 1; seq = ['night', 'dawn', 'day', 'sunset', 'night']; i = min(3, int(k * 4)); mood(seq[i], seq[i + 1], k * 4 - i, 160 * (k - .5) if .2 < k < .85 else 0); lantern_hang(1, t); oren.at(-.60, LY - .10, .45).f('calm').nod(-.2, -.1); oren.root.scale = (lerp(.7, 1, u),) * 3
        for o, th, d, z in CLOUDS: q = th + u * 1.3; o.location = (d * math.cos(q), d * math.sin(q), z)
        key((0, LY, 1.4), 26, (1, .85, .75)); shot((.30, LY - 3.0 + u * .3, 1.55), (-.12, LY, 1.75), 35)
    elif t < 19.3:                                                       # I didn't even think
        u = t - 18.1; mood('storm'); x, y = -.75, LY - .25; oren.at(x, y, .5).f('brave').idle(t).nod(.02); g = ease(u, .3, .55); oren.arm('R', lerp(.6, 1.15, g), -.30, lerp(.6, 1.25, g)).arm('L', .4, .2, .6); h = hand(oren, 'R'); KNIFE.location = (h[0], h[1] - .10, h[2] + .02); KNIFE.rotation_euler = (.5, .3, 0); lantern_hang(1, t)
        rim((x, y, 1.6), 200, VIO); key((x, y, 1.6), 60, (1, .82, .72)); shot((x + .3, y - 2.5 + u * .3, 1.45), (x + .1, y, 1.72), 38, .05)
    elif t < 20.45:                                                      # I cut it
        u = t - 19.3; mood('storm'); c = u > .38; fl = max(0, u - .38); lantern(LX, LY, LH - 7.5 * fl * fl, 1, t, 1.25); LAN.rotation_euler = (.4 * fl, .8 * fl, 0); mx, my, mz = .16, LY - .15, LZ + 1.98
        if c:
            w_ = .22 * math.exp(-fl * 4) * math.sin(fl * 34); q = min(1, fl * 5); rope(3, (mx, my, LZ + 2.86), (mx + w_ + .05, my - .06, lerp(mz, LZ + 2.55, q))); rope(2, (mx, my, LZ + 1.10), (mx - .10 - w_, my - .10, lerp(mz, LZ + 1.72, q))); rope(0, (LX, LY, LZ + 2.72), (LX, LY, LZ + 2.85))
        s_ = ease(u, .22, .42); KNIFE.location = (lerp(-.45, .62, s_), LY - .24, lerp(LZ + 2.20, LZ + 1.80, s_)); KNIFE.rotation_euler = (0, 1.2, 0); oren.at(-.98, LY + .05, .75).f('yell').arm('R', lerp(2.2, 1.7, s_), -.12, .1); burst(SPARK[:14], t, 19.68, (mx, my, mz), .012, 1.2, 1.2, 4, .5)
        rim((.4, LY, 2), 180, VIO, (-1.6, 2, 1.6)); key((.4, LY, 1.8), 40, (1, .85, .75)); shot((.40, LY - 2.9, LZ + 1.95), (.14, LY, LZ + 1.98), 33, -.05)
        if .38 < u < .55: shake(t, .02)
    elif t < 21.35:                                                      # I caught Pim
        u = t - 20.45; mood('storm'); x = 3.0; yo = -22.2; zo = lip(x, yo) - .05; jl = .30 * math.exp(-max(0, u - .22) * 7) * math.cos(max(0, u - .22) * 24) * (u > .22); oren.at(x, yo, .0, zo).f('yell' if u < .45 else 'brave').lean(.62).arm('L', 1.35, -.14, .05).arm('R', 1.35, -.14, .05).nod(-.25); oren.lL.rotation_euler[0] = -1.0; oren.kL.rotation_euler[0] = .9; oren.lR.rotation_euler[0] = .6
        pz = zo - 3.75 - .7 * (1 - ease(u, 0, .22)) - jl; yp = wall(x, pz + .1) - .35; pim.at(x, yp, .15, pz).f('fear' if u < .5 else 'awe').arm('L', 3.0, -.02, .02).arm('R', 3.0, -.02, .02).nod(-.35); pim.lL.rotation_euler[0] = -.5; pim.lR.rotation_euler[0] = .2; h1, h2 = (hand(oren, 'L') + hand(oren, 'R')) / 2, (hand(pim, 'L') + hand(pim, 'R')) / 2; rope(2, h1, h2); [setattr(ROPE[i], 'location', (0, 0, -900)) for i in (0, 1, 3)]
        rim((x, yp, zo), 300, VIO, (-2.4, -2, 2.4)); key((x, yp, zo - 1), 150, (1, .82, .72), (2.4, -4.0, 1.2)); shot((x + 3.0, yp - 5.4, zo - .4), (x - .05, (yo + yp) / 2, zo - .75), 29, .05); shake(t, .05 * (u < .35))
    elif t < 23.75:                                                      # and the lantern fell all the way down
        u = t - 21.35; mood('storm'); [setattr(ROPE[i], 'location', (0, 0, -900)) for i in (0, 1, 3)]; z = -2.0 - 5.5 * u - 5.2 * u * u; y = -33.5 - u * 1.2; lantern(.8, y, z, 1 - .3 * ease(u, 1.2, 2.3), t, 1.4); LAN.rotation_euler = (t * 2.6, t * 1.7, 0); LANL.data.energy = 320; rope(2, (.8, y, z), (.8 + .25 * math.sin(t * 7), y + .1, z + 1.1)); hill_eyes(.75, (0, .25)); CLG.outputs[0].default_value = 1.2
        lag = ease(u, .9, 2.4) * 10; haze(330); shot((.8 + 1.2 * math.sin(u * .7), y - 4.6, z + 2.0 + lag), (.8, y + .4, z - .1 + lag * .25), lerp(32, 26, ease(u, .9, 2.4)), .25 * math.sin(u * 2.0))
    elif t < 25.6:                                                       # then everything went dark
        u = t - 23.75; x, y, z = 0, -52, -47.9; hit = u > .10; on = 1 - ease(u, .10, .42); mood('storm', 'dead', ease(u, .1, .6)); sun.data.energy *= lerp(1, .22, ease(u, .1, .7)); BG.inputs[1].default_value *= lerp(1, .30, ease(u, .1, .7)); WIN.inputs['Emission Strength'].default_value = 0; [setattr(ROPE[i], 'location', (0, 0, -900)) for i in range(4)]
        lantern(x, y, z + (.62 if not hit else .42), on, t, 1.4); LAN.rotation_euler = (.3, 0, 0) if not hit else (.2, 1.35, .3); LANL.data.energy = 130 * on; burst(SHARD[:12], t, 23.85, (x, y, z + .3), .07, 2.6, 2.6, 8, 1.0); burst(SPARK, t, 23.85, (x, y, z + .3), .03, 3.0, 3.2, 6, .9); burst(DUST[:8], t, 23.85, (x, y, z + .1), .35, 1.2, .5, life=1.6, ring=True)
        rim((x, y, z + .4), 120 * (1 - .55 * ease(u, .3, .8)), (.5, .65, 1), (1.4, 2, 1.6)); shot((x + .4, y - 3.3 + u * .12, z + .85), (x, y, z + .45), 36, .06); shake(t, .05 * (hit and u < .3))
    elif t < 28.0:                                                       # the hill turned grey from the bottom up
        u = t - 25.6; mood('dead'); BG.inputs[1].default_value *= .62; sun.data.energy *= .55; WIN.inputs['Emission Strength'].default_value = 0; k = ease(u, .15, 2.3); z = lerp(-50, -4, k); pet(z); hill_eyes(.75 - .2 * k, (0, -.1)); EYEK.outputs[0].default_value = 1.2 * (1 - .6 * k); CLG.outputs[0].default_value = 1.8; BIGL.data.energy = 26000; BIGL.data.color = (.6, .75, 1); haze(900); [setattr(ROPE[i], 'location', (0, 0, -900)) for i in range(4)]
        for L in EYEL: L.data.energy *= 1 - .7 * k
        shot((0, -98 + u * 4, lerp(-34, -14, k)), (0, -24, lerp(-26, -12, k)), 29); shake(t, .05)
    elif t < 29.7:                                                       # and its eyes closed
        u = t - 28.0; mood('dead'); BG.inputs[1].default_value *= .62; sun.data.energy *= .5; WIN.inputs['Emission Strength'].default_value = 0; pet(lerp(-6, 6, ease(u, 0, .8))); k = 1 - ease(u, .35, 1.3); hill_eyes(.55 * k, (0, -.05)); EYEK.outputs[0].default_value = .5 * k; BIGL.data.energy = 24000; BIGL.data.color = (.6, .75, 1); haze(1200); [setattr(ROPE[i], 'location', (0, 0, -900)) for i in range(4)]
        for L in EYEL: L.data.energy *= .3
        shot((3.5, -64 + u * 1.2, -15), (3.5, -26, -15.2), 26)
    elif t < 31.45:                                                      # I broke my promise
        u = t - 29.7; mood('dead'); BG.inputs[1].default_value *= .30; sun.data.energy *= .22; CLN.inputs['Emission Strength'].default_value = .03; WIN.inputs['Emission Strength'].default_value = 0; x, y = -1.6, -17.2; oren.at(x, y, .05).kneel().f('cry').lean(.12).nod(.22).arm('L', .5, -.1, .5).arm('R', .5, -.1, .5); pim.at(x + .72, y + .16, -.8).f('sad').lean(.15).nod(.2).arm('L', 1.25, -.1, .5).arm('R', .9, -.2, .8); [setattr(ROPE[i], 'location', (0, 0, -900)) for i in range(4)]
        rim((x, y, 1.2), 130, (.55, .7, 1), (1.6, 2.2, 1.8)); key((x, y, 1.1), 42, (.62, .72, 1), (-1.6, -3, 1.2)); shot((x + .3, y - 4.0 + u * .3, 1.15), (x + .22, y, 1.15), 34)
    else:                                                                # behind me, somebody struck a match
        u = t - 31.45; mood('dead'); BG.inputs[1].default_value *= .05; sun.data.energy *= .015; CLN.inputs['Emission Strength'].default_value = .012; WIN.inputs['Emission Strength'].default_value = 0; x, y = -1.6, -17.2; on = pop(t, 33.42, .25); lift = ease(u, 1.8, 2.1); oren.at(x - .35, y, .05).kneel().f('cry' if u < 2.15 else 'shock').idle(t).nod(.15 - .15 * lift, .5 * ease(u, 2.5, 2.9)).arm('L', .5, -.1, .5).arm('R', .5, -.1, .5); [setattr(ROPE[i], 'location', (0, 0, -900)) for i in range(4)]
        MX, MY, MZ = x + .72, y + 2.7, 1.55 + ground(x, y); fl = on * (1 + .12 * math.sin(t * 27)); MATCH.location = (MX, MY, MZ) if on > .02 else (0, 0, -900); MATCH.scale = (1.3 * max(.01, on),) * 2 + (1.6 * max(.01, fl),); KNIFE.location = (0, 0, -900); burst(SPARK[:12], t, 33.42, (MX, MY, MZ), .010, .7, .7, 2, .4)
        dorn.at(MX + .10, MY + .78, .0).arm('L', 1.45, -.12, .35).nod(.35).f('shut'); dorn.arm('R', .2, .1, .2); lan(0, MX, MY - .05, MZ + .36, 0.0, t); LANS[0][0].location = (0, 0, -900); LANL.data.energy = 0; q = LANS[1][2]; LANS[1][0].location = (MX, MY - .04, MZ + .36); LANS[1][0].scale = (.001,) * 3; q.data.energy = 1.3 * fl
        rim((x, y, 1.2), 30, (.55, .7, 1), (-1.6, 1.4, 1.8)); key((x, y, 1.1), 11, (.6, .72, 1), (-1.6, -3, 1.2)); shot((x + .35, y - 3.4 + u * .12, 1.2), (x + .18, y, 1.32), 34, 0, lerp(3.2, 5.6, ease(u, 2.0, 2.5)), 3.2)
run(pose)
