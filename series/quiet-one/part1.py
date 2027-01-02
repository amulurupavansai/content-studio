# The Quiet One, Part 1. blender -b --factory-startup --python part1.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os
END = 44.4
CUTS = [0, 1.95, 3.8, 5.6, 7.75, 9.25, 10.5, 11.9, 14.3, 16.8, 18.2, 20.4, 23.0, 25.25, 27.15, 29.05, 30.3, 32.0, 33.2, 35.0, 37.15, 38.95, 40.5, END + 1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city.py'), encoding='utf-8').read())
def crowd_(t, pts, faces=('yell', 'laugh', 'yell', 'joy')):
    for i, (c, (x, y, r_)) in enumerate(zip(folk, pts)): c.at(x, y, r_).f(faces[i % len(faces)]).idle(t)
def holler(c, t, i=0): c.lean(-.06 + .10 * math.sin(t * 9 + i)); c.nod(-.12 + .08 * math.sin(t * 13 + i)); c.root.location.z += .03 * abs(math.sin(t * 9 + i)); return c
MP = (0, 330)

def pose(t):
    if t < 1.95:                                                         # a city that shouts
        mood('snow'); crowd_(t, [(-2.3, -4.6, .5), (2.1, -5.2, -.5), (-3.6, -1.5, .6), (3.7, -2.0, -.7), (-.9, -1.0, .2), (1.2, -.2, -.1), (.1, -6.9, .1), (-1.9, 2.8, .2)])
        for i, c in enumerate(folk): holler(c, t, i * 1.7); c.arm('LR'[i % 2], 2.3 + .4 * math.sin(t * 8 + i), .3, .3)
        for i, c in enumerate(folk[:4]): wave(t, .15 + .32 * i, (c.root.location.x, c.root.location.y - .4, 1.6 * c.h), c.root.rotation_euler[2], 's', 3 * i, 3, 2.2, .7, .9, .15, .18)
        rim((0, -4, 1.5), 500, (1, .85, .7)); shot((-.3 + t * .22, -12.6 + t * .9, .62 + t * .1), (.1, 4, 5.0 - t * .3), 20); snowfall(t, (0, -7, 0))
    elif t < 3.8:                                                        # the harder it hits: granny and the snowman
        u = t - 1.95; mood('snow'); g = folk[2]; x, y = -.75, -2; g.at(x, y, pi / 2 - .55).f('smug' if u < .55 else 'blow' if u < 1.15 else 'calm').lean(.20 * ease(u, .2, .6)).arm('R', 1.35, -.45, 1.5).nod(.04); hit = 1.02
        if u < hit: SMAN.location = (1.0, y - .25, 0); SMAN.rotation_euler = (0, 0, -.9)
        else: burst(PUFF[:34], t, 1.95 + hit, (1.1, y - .2, 1.0), .55, 6.5, 3.2, life=1.5, ring=True, seed=5); burst(SHARD[:0], t, 0, (0, 0, 0))
        wave(t, 1.95 + .72, (x + .35, y - .32, 1.50), pi / 2 - .35, 'q', 0, 3, 4.6, .9, .5); rim((0, y, 1.4)); key((-.2, y, 1.5), 55); shot((.2 + u * .1, y - 4.5 + u * .25, 1.25), (.15, y, 1.22), 33); snowfall(t, (0, -4, 0), 6)
        if u > hit: shake(t, .09 * math.exp(-(u - hit) * 4))
    elif t < 5.6:                                                        # shout, and nothing happens
        u = t - 3.8; mood('snow'); b = folk[3]; x, y = -.95, -1; b.at(x, y, pi / 2 - .45).f('yell'); holler(b, t * 1.6); b.lean(.25 + .05 * math.sin(t * 24)); b.arm('L', .3, .7, .4).arm('R', .3, .7, .4)
        k = folk[6]; k.at(.80, y - .15, -pi / 2 + .75).f('meh').idle(t).nod(-.22); wave(t, 3.95, (x + .45, y - .35, 1.78), pi / 2 - .25, 's', 0, 7, 2.0, .55, .75, .14, .20); rim((0, y, 1.5)); key((0, y, 1.4), 55); shot((.05, y - 4.3 + u * .2, 1.15), (-.05, y, 1.27), 33); snowfall(t, (0, -3, 0), 6)
    elif t < 7.75:                                                       # talk, and hats fly off
        u = t - 5.6; mood('snow'); y = -2; pts = [(-1.5, y, .75), (-.1, y + 1.0, .05), (1.5, y, -.75), (3.0, y + 1.8, -.6), (-3.0, y + 1.8, .6)]; crowd_(t, pts, ('calm',)); sp = [0, 2, 1, 3, 4]
        for j, i in enumerate(sp): t0 = 6.25 + .22 * j; hatfly(i, t, t0, 1 if i % 2 else -1); folk[i].f('happy' if t < t0 else 'shock'); t > t0 and folk[i].arm('L', 2.5, .4, .7).arm('R', 2.5, .4, .7)
        wave(t, 6.12, (-1.1, y - .4, 1.55), pi / 2, 'q', 0, 2, 5, 1.3, .5, .1, .12); wave(t, 6.5, (1.1, y - .4, 1.55), -pi / 2, 'q', 2, 2, 5, 1.3, .5, .1, .12); rim((0, y, 1.6)); key((0, y, 1.5), 70); shot((.1, y - 5.6 + u * .2, .95), (0, y, 1.95 + .25 * ease(u, .7, 1.2)), 27); snowfall(t, (0, -5, 0), 7)
    elif t < 9.25:                                                       # but whisper
        u = t - 7.75; mood('snowdusk'); c = folk[5]; c.at(0, -1, .30).f('smug' if u < .5 else 'blow').nod(.05, .12).lean(.10 * ease(u, .3, 1.0)).arm('R', 1.75, -.62, 1.55); rim((0, -1, 1.7), 260, (.65, .6, 1)); key((0, -1, 1.7), 34, (1, .78, .66)); shot((.35, -3.0 + u * .32, 1.62), (.02, -1, 1.68), 42, .03, 1.9, 2.4); wave(t, 8.95, (.05, -1.5, 1.62), .2, 'q', 0, 3, 3.5, 1.0, .4, .04, .08); snowfall(t * .5, (0, -2, 0), 4, .014)
    elif t < 10.5:                                                       # and you can break a wall
        u = t - 9.25; mood('snowdusk'); WALLS[0].at(0, 2, 0, t, 9.62, (0, 1.35), 2.9, 12, -1); WALLS[1].at(6.6, 2, 0); WALLS[2].at(-6.6, 2, 0); burst(PUFF[:40], t, 9.62, (0, 1.4, 1.2), .7, 7, 2.2, life=1.6, ring=True, seed=3); rim((0, 2, 1.5), 700, (.6, .7, 1), (2, 3.5, 3)); key((0, 1, 1.4), 120, (1, .75, .6), (-3, -5, 2)); shot((.8, -6.4 + u * .3, 1.0), (0, 2, 1.75), 27, .04); snowfall(t, (0, -3, 0), 6)
        if u > .37: shake(t, .16 * math.exp(-(u - .37) * 3.5))
        wave(t, 9.36, (0, -2.4, 1.4), pi, 'q', 0, 3, 14, 2.4, .5, .3, .05)
    elif t < 11.9:                                                       # so everybody shouts
        u = t - 10.5; mood('snow'); crowd_(t, [(-1.55, -4, .35), (.2, -3.6, 0), (1.75, -4.2, -.4), (-2.9, -2.4, .5), (3.0, -2.5, -.5), (-.7, -1.7, .1), (.85, -5.3, -.2), (1.2, -1.2, -.2)], ('yell',))
        for i, c in enumerate(folk): holler(c, t * 1.2, i * 2.1); c.arm('L', 1.9, -.25, 1.5).arm('R', 1.9, -.25, 1.5); i < 4 and wave(t, 10.55 + .2 * i, (c.root.location.x, c.root.location.y - .5, 1.45 * c.h), c.root.rotation_euler[2], 's', 3 * i, 3, 2.4, .7, .8, .12, .2)
        rim((0, -4, 1.6), 450); key((0, -4, 1.5), 90); shot((.1, -9.1 + u * .5, .8), (0, -3, 1.55), 25, -.04); snowfall(t, (0, -6, 0), 7)
    elif t < 14.3:                                                       # even at dinner
        u = t - 11.9; mood('snowdusk'); ty = -1.0; TABLE.location = (0, ty, ground(0, ty)); big = u > 1.05; pts = [(-1.15, ty + .95, .25), (0.0, ty + 1.0, 0), (1.15, ty + .95, -.25), (-2.25, ty + .1, 1.35), (2.25, ty + .1, -1.35)]; crowd_(t, pts, ('happy', 'yell', 'happy', 'laugh', 'joy')); f = folk[1]
        f.f('yell' if big else 'calm'); f.nod(-.15 if big else .1)
        if big: holler(f, t * 1.5); f.arm('R', 1.5, .1, .1).arm('L', 1.5, .2, .2); f.lean(.2)
        else: f.arm('R', .9, -.1, 1.0).arm('L', .9, -.1, 1.0)
        for i in (0, 2, 3, 4): folk[i].arm('L', .9, -.1, 1.1).arm('R', .9, -.1, 1.1); big and folk[i].nod(-.05, [.5, 0, -.5, -.3, .3][i])
        SALT.location = (1.4, ty - .25, ground(0, ty) + .88); wave(t, 13.0, (0, ty + .45, 1.50), 0, 's', 0, 5, 1.5, .42, .8, .10, .26); WSX.inputs[0].default_value = .2; rim((0, ty + .8, 1.5), 260, (.7, .55, 1)); key((0, ty, 1.3), 48, (1, .66, .36), (0, -1.5, .9)); shot((.15, ty - 4.7 + u * .28, 1.75), (0, ty + .6, 1.35), 30); snowfall(t, (0, -4, 0), 6)
    elif t < 16.8:                                                       # I'm Bo
        u = t - 14.3; mood('snowgold'); y = -3; bo.at(0, y, .05).f('happy' if u < .85 else 'yell').idle(t); hi = ease(u, .1, .35) - ease(u, .8, .95); bo.arm('R', 2.5 * hi + .3, .3 + .25 * math.sin(t * 14) * hi, .3)
        if u > .85: holler(bo, t * 1.4); bo.arm('L', 1.95, -.22, 1.5).arm('R', 1.95, -.22, 1.5); wave(t, 15.2, (0, y - .45, 1.30), 0, 's', 0, 6, 1.7, .50, .8, .10, .24); WSX.inputs[0].default_value = .2
        rim((0, y, 1.5), 300, (1, .6, .4)); key((0, y, 1.5), 55); shot((.35 - u * .1, y - 3.5 - .35 * ease(u, .8, 1.1), 1.15), (0, y, 1.35), 35); snowfall(t, (0, y - 2, 0), 5)
    elif t < 18.2:                                                       # so I'm the weakest: not even the bird moves
        u = t - 16.8; mood('snowgold'); y = -3; FEN[0].location = (.75, y, ground(.75, y)); FEN[1].location = (3.35, y, 0); FEN[2].location = (-3.5, y + .6, 0); BIRD.location = (.62, y - .02, ground(.7, y) + 1.05); BIRD.rotation_euler = (0, 0, -.5 + .25 * (u > .9)); bo.at(-.55, y - .35, pi / 2 - .5).f('yell' if u < .85 else 'sad').lean(.15 if u < .85 else 0); u < .85 and holler(bo, t * 1.7); bo.arm('L', .4, .5, .3).arm('R', .4, .5, .3); wave(t, 16.82, (-.18, y - .55, 1.45), pi / 2 - .3, 's', 0, 5, 1.6, .5, .6, .1, .16); rim((0, y, 1.4), 260, (1, .6, .4)); key((0, y, 1.4), 48); shot((.15, y - 3.2, 1.32), (.02, y, 1.38), 37); snowfall(t, (0, y - 1, 0), 5)
    elif t < 20.4:                                                       # that's Wren
        u = t - 18.2; mood('snownight'); y = -4; wren.at(0, y, 0).idle(t); wren.arm('L', .55, -.15, 1.1).arm('R', .55, -.15, 1.1); ph = [(-3.4 + u * 1.5, y + 1.7, pi / 2), (3.6 - u * 1.4, y + 2.4, -pi / 2), (-4.4 + u * 1.6, y + 3.2, pi / 2), (4.9 - u * 1.6, y + 1.4, -pi / 2)]
        for i, (x, yy, r_) in enumerate(ph): folk[i].at(x, yy, r_).f('yell').walk(t * 7 + i)
        rim((0, y, 1.3), 240, (.5, .7, 1)); key((0, y, 1.3), 46, (.9, .9, 1)); shot((0, y - 4.6 + u * .55, 1.15), (0, y, 1.35), 32, 0, 4.2 - u * .5, 2.0); snowfall(t, (0, y - 2, 0), 6, .026)
    elif t < 23.0:                                                       # they call her Nothing
        u = t - 20.4; mood('snownight'); y = -4; lk = ease(u, 1.15, 1.45); wren.at(0, y, 0).f('calm' if u < 1.2 else 'sad').idle(t).nod(.10 * lk, 0); k = [(-1.35, y + .75, .85), (1.35, y + .7, -.85), (-2.3, y + 1.6, .7), (2.4, y + 1.5, -.7)]; crowd_(t, k, ('smug', 'laugh', 'laugh', 'laugh'))
        for i, c in enumerate(folk[:4]): u > 1.0 and (c.lean(-.08 + .08 * math.sin(t * 15 + i)), c.arm('LR'[(i + 1) % 2], 1.45, .0, .1))
        rim((0, y, 1.4), 220, (.5, .7, 1)); key((0, y, 1.4), 42, (.9, .9, 1)); shot((.1, y - 2.5 + u * .12, 1.22), (0, y, 1.40), 36, 0, 2.3, 2.2); snowfall(t, (0, y - 1, 0), 5, .018)
    elif t < 25.25:                                                      # Crake leaned in close
        u = t - 23.0; mood('snowdusk'); y = -6; k = ease(u, .8, 2.0); bo.at(.62, y, -.55).f('worry' if u < 1.4 else 'fear').idle(t).lean(-.12 * k).nod(-.12 * k); crake.at(lerp(-1.7, -.52, ease(u, .1, 1.1)), y + .1, .95).f('smug'); u < 1.1 and crake.walk(u * 8, .4); crake.lean(.26 * k).nod(.05, .1); rim((0, y, 1.8), 330, (.85, .5, 1), (-1.6, 2.2, 1.8)); key((0, y, 1.6), 50, (1, .8, .7)); shot((.2, y - 4.3 + u * .35, 1.0), (.05, y, 1.62), 33, .04); snowfall(t, (0, y - 2, 0), 5)
    elif t < 27.15:                                                      # "Bye, Bo"
        u = t - 25.25; mood('snowdusk'); y = -6; bo.at(.66, y + .05, -.25).f('fear').idle(t).nod(-.05, .05); crake.at(-.55, y + .10, .62).f('smug' if u < .12 or u > 1.0 else 'blow').lean(.22).nod(.02, .12); crake.arm('R', .2, .1, .3); rim((0, y, 1.9), 210, (.85, .5, 1), (-1.4, 2.0, 1.4)); key((0, y, 1.8), 30, (1, .8, .7)); shot((.06, y - 2.75 + u * .18, 1.52), (.04, y, 1.68), 38, .05, 2.5, 2.4); wave(t, 26.50, (-.22, y - .42, 1.66), pi / 2 - .15, 'q', 0, 4, .9, .30, .6, .03, .08); snowfall(t * .4, (0, y - 1, 0), 4, .013)
    elif t < 29.05:                                                      # I went through three walls
        u = t - 27.15; mood('snowdusk'); ys = [-2, 4.5, 11]; v = 11.5; yb = -6.5 + v * max(0, u - .10); tt = [27.25 + (w + 6.3) / v for w in ys]
        for W_, w, h_ in zip(WALLS, ys, tt): W_.at(0, w, 0, t, h_, (0, 1.35), 2.7, 13, 1)
        bo.at(0, yb, .0, .35 + .25 * math.sin(min(1, u / 1.7) * pi)).f('yell' if u > .15 else 'shock'); bo.lean(-.75, .25 * math.sin(t * 11), .3 * math.sin(t * 7)).arm('L', 1.9, .5, .2).arm('R', 1.9, .5, .2); bo.lL.rotation_euler[0] = bo.lR.rotation_euler[0] = -1.15; bo.kL.rotation_euler[0] = .3 + .3 * math.sin(t * 30); bo.kR.rotation_euler[0] = .3 - .3 * math.sin(t * 30)
        for j, h_ in enumerate(tt): burst(PUFF[20 * j:20 * j + 20], t, h_, (0, ys[j] + 1.2, .5), .30, 6, 2.0, life=.9, ring=True, seed=3 + j)
        rim((0, yb, 1.5), 380, (.7, .8, 1), (2, 3, 2)); key((0, yb, 1.4), 90, (1, .92, .85), (-1.5, -4, 1.2)); cy = yb - 4.2 - .5 * ease(u, .2, 1.2); shot((.35, cy, 1.45), (0, yb + 1, 1.30), 25, .05 * math.sin(t * 6)); snowfall(t, (0, yb - 2, 0), 6)
        if any(0 < t - h_ < .25 for h_ in tt): shake(t, .03)
    elif t < 30.3:                                                       # he leaned in again
        u = t - 29.05; mood('snowdusk'); y = 15; bo.at(.62, y - .2, -.1, .05).sit(.22).f('cry').nod(-.35).lean(-.15).arm('L', -.5, .5).arm('R', -.5, .5); crake.at(-.62, y + .75 - .25 * ease(u, 0, .9), .45).f('smug').lean(.42 * ease(u, .2, 1.1)).nod(.18).arm('L', -.3, .3).arm('R', -.3, .3)
        r = random.Random(3)
        for o, *_ in WALLS[0].b[:46]: o.location = (r.uniform(-3, 3), y + r.uniform(-1.4, 3), .14); o.rotation_euler = (r.uniform(0, 3), 0, r.uniform(0, 3))
        rim((0, y + .6, 2), 420, (.85, .5, 1), (-2, 2.2, 2)); key((0, y, 1.5), 60, (1, .8, .7), (1.5, -3, .4)); shot((.35, y - 3.7 + u * .15, .55), (-.05, y + .3, 1.35), 28, -.05); snowfall(t, (0, y - 2, 0), 5)
    elif t < 32.0:                                                       # Wren stepped in front of me
        u = t - 30.3; mood('snowdusk'); y = 15; k = ease(u, .25, 1.0); bo.at(.75, y + .55, .5, .05).sit(.22).f('shock').nod(-.15, -.4).arm('L', -.5, .5).arm('R', -.5, .5); wren.at(lerp(2.3, .05, k), y - .25, lerp(-pi / 2, pi - .35, ease(u, .7, 1.1))).f('brave'); u < 1.0 and wren.walk(u * 11, .55); crake.at(-.55, y - 2.0, pi - .15).f('smug').lean(.1).nod(.15)
        wren.root.rotation_euler[2] = lerp(-pi / 2, -.20, ease(u, .7, 1.05)); rim((0, y, 1.5), 380, (.7, .6, 1), (-2, 2.4, 2)); key((.2, y - .2, 1.3), 52, (.95, .9, 1), (.6, -3.4, .6)); shot((.95, y - 4.9 + u * .25, 1.35), (.10, y - .3, 1.42), 35, 0, 4.4 - u * .2, 2.2); crake.root.location.x = -.75; snowfall(t, (0, y - 2, 0), 5)
    elif t < 33.2:                                                       # she didn't say a word
        u = t - 32.0; mood('snowdusk'); y = 15; wren.at(0, y, 0).f('brave').idle(t); rim((0, y, 1.4), 220, (.6, .7, 1)); key((0, y, 1.3), 34, (.95, .92, 1)); shot((.06, y - 2.0 + u * .15, 1.22), (0, y, 1.36), 42, 0, 1.75, 2.0); bo.at(.95, y + 1.5, .1, .05).sit(.22).f('shock'); snowfall(t * .6, (0, y - 1, 0), 4, .013)
    elif t < 35.0:                                                       # she just sighed
        u = t - 33.2; mood('snowdusk', 'snownight', .8 * ease(u, .3, 1.0)); y = 15; k = ease(u, .15, .55); scarfdown(k); wren.at(0, y, 0).f('calm' if u < .15 else 'smallsigh' if u > .85 else 'shut').nod(-.10 * ease(u, .2, .7) + .14 * ease(u, .85, 1.3)); rim((0, y, 1.4), 170, (.6, .75, 1)); key((0, y, 1.3), 24, (.9, .92, 1)); shot((.04, y - 1.75 + u * .1, 1.18), (0, y, 1.33), 44, 0, 1.45, 2.0); wave(t, 34.12, (0, y - .5, 1.16), 0, 'q', 0, 2, .8, .30, .85, .02, .22, 0, .75 * math.exp(-4 * max(0, t - 34.12))); burst(PUFF[:7], t, 34.10, (0, y - .5, 1.14), .07, .35, .25, life=.9, ring=True); snowfall(33.2 + (t - 33.2) * .15 if u < .9 else 33.335, (0, y - 1, 0), 4, .013)
    elif t < 37.15:                                                      # every window in the city broke
        u = t - 35.0; mood('snownight'); y = 15; t0 = 35.15; bust = t - t0; WIN.inputs['Emission Strength'].default_value = 6 * (1 - ease(u, .15, .5)) + .15; lamps(1 - .8 * ease(u, .3, .7)); wren.at(0, y, .0).f('calm'); scarfdown(1); bo.at(.95, y + 1.0, .2, .05).sit(.22).f('shock').arm('L', 2.2, .3, .8).arm('R', 2.2, .3, .8)
        cz = max(0, bust); crake.at(-.9 - cz * 1.5, y - 2.6 - 6.5 * cz, pi, .2 + 8.5 * cz - 2.2 * cz * cz).f('shock').lean(-.9, cz * 5, cz * 3).arm('L', 2.4, .9).arm('R', 2.4, .9); shatter(t, t0, 6, 44, 6.5); wave(t, t0, (0, y - .5, 1.2), 0, 'q', 0, 3, 7, 5.5, 1.9, .2, .28, 0, .75 * math.exp(-2.6 * max(0, bust - .1))); burst(PUFF[:44], t, t0, (0, y + 3.0, .1), .75, 17, 1.6, life=2.0, ring=True, seed=8)
        rim((0, y, 1.5), 500, (.5, .7, 1), (2, 3, 3)); key((0, y, 1.3), 60, (.85, .92, 1)); shot((.5, y - 8.4 - u * .7, .75), (0, y + 2, 3.3), 20, .05); shake(t, .14 * math.exp(-max(0, bust) * 1.6) + .015)
    elif t < 38.95:                                                      # then I looked up
        u = t - 37.15; mood('snownight'); WIN.inputs['Emission Strength'].default_value = .15; y = 15; bo.at(0, y, pi - .5 + .5, .05); bo.root.rotation_euler[2] = lerp(.9, -.15, ease(u, .2, .9)); bo.sit(.22).f('awe').nod(-.38 * ease(u, .4, 1.1)).arm('L', -.4, .5).arm('R', -.4, .5); rim((0, y, 1.0), 200, (.5, .7, 1)); key((0, y, .9), 36, (.85, .9, 1)); shot((.5, y - 2.9 + u * .12, .62), (.02, y, .98), 40, -.03, 2.6, 2.4)
        r = random.Random(6)
        for o in GL[:70]: o.location = (r.uniform(-3, 3), y + r.uniform(-2.5, 4), .05); o.rotation_euler = (pi / 2 + r.uniform(-.2, .2), 0, r.uniform(0, 6)); o.scale = (r.uniform(.6, 1.3),) * 3
        snowfall(t, (0, y - 1, 0), 5, .016)
    elif t < 40.5:                                                       # the one that's split in half
        u = t - 38.95; mood('snownight'); WIN.inputs['Emission Strength'].default_value = .15; lamps(.25); haze(900); sun.data.energy = 3.6; MOON.location = (4, 760, 290); shot((0, 49 + u * 5, .9 + u * .5), (0, 330, 98), 31); snowfall(t, (0, 57 + u * 5, 0), 7, .02)
    else:                                                                # a finger to her lips
        u = t - 40.5; mood('snownight'); WIN.inputs['Emission Strength'].default_value = .15; lamps(.3); haze(800); y = 52; scarfdown(1); k = ease(u, .35, 1.0); FING.hide_render = False; wren.at(-.02, y, -.06).f('calm').idle(t).nod(.02, .06 * k, .08 * k); wren.arm('R', lerp(.3, .96, k), 0, lerp(.2, 1.50, k), .86 * k).arm('L', .1, .1, .2); rim((0, y, 1.4), 210, (.5, .72, 1)); key((0, y, 1.3), 30, (.95, .92, 1), (-1.6, -3, .8)); shot((.05, y - 3.3 + u * .22, .70), (.02, y + .2, 1.55), 31, 0); snowfall(t, (0, y - 1, 0), 5, .018)
FACES['smallsigh'] = ('half', (0, -.2), .25, .02, 'blow', '')
run(lambda t: (pose(t), clear()))
