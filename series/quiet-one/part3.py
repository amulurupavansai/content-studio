# The Quiet One, Part 3. blender -b --factory-startup --python part3.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os, sys
PART = 3; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py'), encoding='utf-8').read())

Y = BY - 3.0
def ring_people(t, faces, skip=0): crowd(t, [(-2.6, Y + .5, .9), (2.9, Y + .3, -.9), (-3.4, Y + 1.9, .8), (3.6, Y + 2.0, -.8), (-2.0, Y + 2.2, .5), (-4.2, Y + .9, .9), (4.3, Y + .9, -.9), (2.4, Y + 2.6, -.5)], faces)
@S('')
def _(t, u, L):                                                            # a small boy and a tall King
    mood('snowdusk'); bell(0, BY, t); ring_people(t, ('shock', 'fear', 'awe')); bo.at(-.78, Y, .95).f('brave' if u < L * .6 else 'worry').idle(t).nod(-.26); king.at(.95, Y + .15, -.75).f('angry').idle(t).nod(.24).lean(.10); rim((0, Y, 2), 480, (.85, .55, 1), (2.2, 3, 2.8)); key((0, Y, 1.9), 84, (1, .86, .76), (-2.4, -4, 1)); shot((-.1 + u * .08, Y - 5.6 + u * .3, .95), (.05, Y, 2.0), 29, .02); snowfall(t, (0, Y - 2, 0), 6)
@S('Then whisper')
def _(t, u, L):
    mood('snowdusk'); k = ease(u, 0, .8); king.at(0, Y, 0).f('smug').nod(.10).lean(.20 * k); king.arm('L', .1, .1, .2).arm('R', .1, .1, .2); rim((0, Y, 2.5), 320, (.85, .5, 1)); key((0, Y, 2.3), 50, (1, .84, .78), (-1.4, -3.4, -.6)); shot((.14, Y - 3.6 + u * .15, 1.35), (0, Y - .2, 2.42), 34, .04); snowfall(t, (0, Y - 1, 0), 5)
@S("Here's the problem")
def _(t, u, L):
    mood('snowdusk'); bo.at(0, Y, .03).f('fear').idle(t).nod(.0, .22 * math.sin(u * 5)); rim((0, Y, 1.5), 260, (.85, .55, 1)); key((0, Y, 1.5), 46, (1, .88, .78)); shot((.08, Y - 2.7 + u * .12, 1.45), (0, Y, 1.55), 38, 0, 2.5, 2.4); snowfall(t, (0, Y - 1, 0), 5, .018); ring_people(t, ('shock', 'worry'))
@S("I can't whisper")
def _(t, u, L):                                                            # he tries
    mood('snowdusk'); bo.at(0, Y, .0).f('blow' if u < .55 else 'guilty').nod(.05).lean(.10 * ease(u, 0, .4) * (1 - ease(u, .5, .7))).arm('R', 1.60, -.50, 1.6); rim((0, Y, 1.5), 240, (.85, .55, 1)); key((0, Y, 1.5), 42, (1, .88, .78)); shot((-.10, Y - 2.15 + u * .1, 1.5), (0, Y, 1.58), 38, -.02, 1.95, 2.4); shout(t, CUTS[3] + .12, (0, Y - .5, 1.38), 0, 2, 0, 1.0, 1.0, .35, .16, .5, .2); snowfall(t, (0, Y - 1, 0), 5, .018)
@S('I never could')
def _(t, u, L):                                                            # five years old, already the loudest
    mood('snow'); y = -3; bo.at(-.5, y, .55); little(bo); bo.f('yell'); holler(bo, t * 1.7); cup(bo); SMAN.location = (.75, y + .3, ground(.75, y)); SMAN.rotation_euler = (0, 0, -.5); SMAN.scale = (.8,) * 3; shout(t, CUTS[4] + .05, (-.35, y - .3, .95), .55, 4, 0, 1.6, 1.2, .25, .2, .7, .3); rim((0, y, 1)); key((0, y, 1), 48); shot((.1, y - 3.3 + u * .15, 1.0), (.08, y, .92), 34); snowfall(t, (0, y - 1, 0), 5)
@S('I leaned in')
def _(t, u, L):
    mood('snowdusk'); bell(0, BY, t); y = BY - 1.9; k = ease(u, .25, 1.2); bo.at(-.30, y - .5 + .5 * k, pi - .16).walk(u * 8, .35 * (1 - ease(u, .5, .8))); bo.f('worry' if u < 1.1 else 'brave').lean(.22 * k).nod(-.12 * k); king.at(1.75, y - 2.2, pi - .55).f('smug'); crowd(t, [(-1.7, y - 2.4, pi), (.55, y - 3.3, pi), (-3.0, y - 2.8, pi - .2), (-.7, y - 3.8, pi)], ('worry', 'awe')); rim((0, y, 1.8), 330, (.75, .6, 1), (-2, -2.6, 2.4)); key((0, y, 1.5), 60, (1, .84, .72), (1.4, 3.4, .5)); shot((.75, BY + 3.2 - u * .1, 1.15), (-.15, y + .5, 1.85), 29); snowfall(t, (0, y, 0), 5)
@S('HELLO')
def _(t, u, L):
    mood('snowdusk'); bell(0, BY, t); y = BY - 1.9; bo.at(-.30, y, pi - .16).f('yell').lean(.24 + .04 * math.sin(t * 25)).nod(-.16 + .05 * math.sin(t * 31)); bo.arm('L', .4, .9, .3).arm('R', .4, .9, .3); king.at(1.75, y - 2.2, pi - .55).f('meh'); crowd(t, [(-1.7, y - 2.4, pi), (.55, y - 3.3, pi), (-3.0, y - 2.8, pi - .2), (-.7, y - 3.8, pi)], ('shock',)); shout(t, CUTS[6] + .05, (-.25, y + .55, 1.55), pi - .16, 5, 0, 1.0, 1.9, .35, .15, .7, .15); rim((0, y, 1.8), 330, (.75, .6, 1), (-2, -2.6, 2.4)); key((0, y, 1.5), 66, (1, .84, .72), (1.4, 3.4, .5)); shot((.70, BY + 2.9 - u * .2, 1.1), (-.18, y + .5, 1.80), 29, .03); shake(t, .012); snowfall(t, (0, y, 0), 5)
@S("It didn't even")
def _(t, u, L):                                                            # the bird on the beam is not impressed
    mood('snowdusk'); bell(0, BY, t); BIRD.location = (.55, BY - .25, ground(0, BY) + 4.61); hop = max(0, math.sin((u - .55) * 9)) * (.55 < u < .9); BIRD.location.z += .07 * hop; BIRD.rotation_euler = (0, 0, -.5 + .7 * (u > .7)); BIRD.scale = (1.7,) * 3; rim((0, BY, 3.6), 300, (.8, .6, 1), (2, 2.6, 2)); key((0, BY, 3.4), 64, (1, .82, .68), (-2, -3.6, .2)); shot((.25, BY - 5.0 + u * .15, 2.9), (.1, BY, 3.62), 36, .03); snowfall(t, (0, BY - 2, 0), 6)
@S('The whole city')
def _(t, u, L):
    mood('snowdusk'); y = Y; pts = [(-1.35, y, .3), (.15, y + .35, 0), (1.55, y - .1, -.35), (-2.7, y + 1.5, .4), (2.9, y + 1.4, -.45), (-.75, y + 2.0, .1), (.95, y - .9, -.1), (1.2, y + 2.3, -.1)]; crowd(t, pts, ('laugh', 'laugh', 'joy'))
    for i, c in enumerate(folk): c.lean(-.10 + .12 * math.sin(t * 15 + i * 1.7), .05 * math.sin(t * 6 + i)); c.nod(-.1); i % 2 and c.arm('R', 1.45, 0, .1); i % 2 or c.arm('L', .55, -.1, 1.5).arm('R', .55, -.1, 1.5)
    bell(0, BY + 1.6, t); rim((0, y, 1.8), 450, (.85, .6, 1)); key((0, y, 1.7), 84, (1, .86, .74)); shot((.1, y - 5.0 + u * .3, 1.15), (.05, y, 1.72), 29, -.03); snowfall(t, (0, y - 2, 0), 6)
@S('But the King')
def _(t, u, L):
    mood('snowdusk', 'snownight', .4); k = ease(u, .2, L); king.at(0, Y, .06).f('meh').nod(.10); king.idle(t * .4); rim((0, Y, 2.5), 270, (.75, .5, 1)); key((0, Y, 2.4), 36, (1, .84, .8)); shot((.06, Y - 3.3 + .35 * k, 2.3), (0, Y, 2.55), 38, 0, 2.9, 2.4); snowfall(t * .5, (0, Y - 1, 0), 5, .015)
    for c, x in ((folk[1], -1.9), (folk[3], 1.95)): c.at(x, Y + 1.8, 0).f('laugh').lean(-.08 + .1 * math.sin(t * 15 + x))
@S('He sent')
def _(t, u, L):
    mood('snownight'); king.at(.9, Y + .6, -.1).f('angry').nod(.05).arm('L', 1.5 * ease(u, .1, .4), 1.2 * ease(u, .1, .4), .05); king.arm('R', .1, .1, .2); bo.at(-.55, Y + .8, .1).f('guilty').idle(t); bell(0, BY + 1.0, t)
    for i, (x, r_) in enumerate(((-2.0, -.5), (-3.1, -.9), (2.8, .8), (-1.1, -.25), (3.7, 1.0), (-4.2, -1.1), (.4, .1), (2.0, .35))): c = folk[i]; v = .2 + u * 1.15; c.at(x + math.sin(r_) * v, Y - .6 - math.cos(r_) * v, r_).f('sad').walk(t * 9 + i, .5); c.nod(.18)
    rim((0, Y, 1.8), 420, (.55, .68, 1)); key((0, Y, 1.8), 66, (.95, .9, 1)); shot((.1, Y - 6.6 - u * .15, 1.55), (0, Y, 1.95), 27); snowfall(t, (0, Y - 3, 0), 7)
@S('Then he bent')
def _(t, u, L):
    mood('snownight'); k = ease(u, .05, 1.0); bo.at(-.72, Y, .85).f('fear').idle(t).nod(-.10 - .10 * (1 - k)).lean(-.10 * k); king.at(.80, Y + .1, -.95).f('smug').lean(.62 * k).nod(-.18 * k); king.root.location.z -= .28 * k; rim((0, Y, 1.9), 380, (.55, .68, 1), (1.9, 2.6, 2.4)); key((0, Y, 1.7), 52, (.98, .9, .95)); shot((.0, Y - 4.4 + u * .3, 1.25), (.02, Y, 1.85), 32, .03); snowfall(t, (0, Y - 1, 0), 5)
@S('I never split')
def _(t, u, L):                                                            # the secret, close
    mood('snownight'); king.at(0, Y, .18).f('smug' if u > L * .55 else 'meh').lean(.18).nod(.08, .06 * math.sin(t * 2)).arm('R', 1.30, -.55, 1.75); rim((0, Y, 2.5), 260, (.55, .68, 1)); key((0, Y, 2.3), 38, (1, .88, .86), (-1.6, -3, -.3)); shot((.10, Y - 3.7 + u * .15, 2.0), (.0, Y - .2, 2.42), 37, .02, 3.3, 2.4); snowfall(t * .6, (0, Y - 1, 0), 4, .014)
@S('I just found')
def _(t, u, L):                                                            # years ago: a man without a crown, and a broken mountain
    mood('snowgold'); haze(900); crowned(0); y = 49; king.at(-1.0, y, pi).nod(-.20 * ease(u, .2, .8)); k = ease(u, .45, 1.0); king.arm('L', .9 * k, .9 * k, .2).arm('R', .9 * k, .9 * k, .2); rim((0, y, 2.5), 260, (1, .6, .4), (2, 2, 2)); key((0, y, 2), 46, (1, .85, .75)); shot((.35, y - 8.2 + u * .35, 1.0), (.25, y + 8, 5.4), 26); snowfall(t, (0, y, 0), 6)
@S('And took')
def _(t, u, L):
    mood('snowgold'); crowned(0); y = 49; k = ease(u, .05, .55); king.at(0, y, 0).f('smug').nod(.06 - .14 * ease(u, .5, .9)); king.arm('L', 2.75 - .1 * k, -.02, .35).arm('R', 2.75 - .1 * k, -.02, .35); u > .68 and king.arm('L', lerp(2.65, .2, ease(u, .68, 1.0)), .15, .3).arm('R', lerp(2.65, .2, ease(u, .68, 1.0)), .15, .3); bpy.context.view_layer.update(); c = king.head.matrix_world @ Vector((0, 0, .66 + .42 * (1 - k))); CROWN2.location = c; CROWN2.rotation_euler = king.head.matrix_world.to_euler(); rim((0, y, 2.9), 330, (1, .6, .4)); key((0, y, 2.6), 54, (1, .88, .76)); shot((.10, y - 4.4 + u * .2, 2.0), (0, y, 2.72), 33, 0); snowfall(t, (0, y - 1, 0), 5)
@S("But I've been")
def _(t, u, L):                                                            # practice: one breath, one wall
    mood('snowdusk'); th = CUTS[15] + .60; y = 0; king.at(-.85, y, pi / 2 + .55 - 1.9 * ease(u, 1.0, 1.35)).f('blow' if u < .95 else 'smug').lean(.14).nod(.05); WALLS[0].at(1.0, y + 2.4, 0, t, th, (-.1, 1.5), 2.6, 11, 1); WALLS[1].at(7.6, y + 2.4, 0); WALLS[2].at(-5.6, y + 2.4, 0); wave(t, th - .22, (-.35, y + .5, 2.25), pi - .5, 'q', 0, 3, 9, 2.0, .4, .2, .06, 0, .7); burst(PUFF[:36], t, th, (1.0, y + 2.6, 1.0), .6, 6, 2.2, life=1.4, ring=True, seed=3); [setattr(o.location, 'z', -900) for o in PUFF[:36] if o.location.y < y + 1.7]; rim((0, y + 1, 1.8), 560, (.7, .6, 1), (2, 3.4, 3)); key((0, y, 1.8), 96, (1, .82, .74), (-2.4, -4, 1.4)); shot((.5, y - 5.6 + u * .2, 1.25), (.1, y + .6, 2.0), 29, .03); snowfall(t, (0, y - 1, 0), 6)
    if t > th: shake(t, .04 * math.exp(-(t - th) * 3.5))
@S('He turned')
def _(t, u, L):
    mood('snownight'); haze(900); sun.data.energy = 2.6; y = 49; k = ease(u, .1, .9); king.at(1.0, y, lerp(pi * .35, pi, k)).f('smug').nod(-.16 * k); bo.at(-1.45, y - .3, pi + .15).nod(-.14); MOON.location = (4, 760, 290); rim((0, y, 2.4), 250, (.55, .72, 1), (2, 2, 2)); key((0, y, 2), 40, (.9, .92, 1)); shot((.1, y - 7.8 + u * .35, .95), (.0, y + 8, 5.6), 25); snowfall(t, (0, y, 0), 7)
@S('And he whispered')
def _(t, u, L):
    mood('snownight'); y = 49; king.at(0, y, .35).f('smug' if u < .4 else 'shut').nod(-.10 * ease(u, .3, 1)).lean(-.10 * ease(u, .3, 1)); rim((0, y, 2.5), 300, (.55, .72, 1), (1.6, 2.2, 1.8)); key((0, y, 2.4), 32, (.95, .9, 1)); shot((.05, y - 2.9 + u * .18, 2.25), (.02, y, 2.55), 39, .03, 2.5, 2.4); snowfall(t * .5, (0, y - 1, 0), 4, .014)
@S('Fall')
def _(t, u, L):
    mood('snownight'); y = 49; king.at(0, y, .35).f('blow').nod(.05).lean(.08); rim((0, y, 2.5), 280, (.55, .72, 1), (1.6, 2.2, 1.8)); key((0, y, 2.4), 30, (.95, .9, 1)); shot((.22, y - 2.95, 2.3), (.10, y - .1, 2.46), 43, .03, 2.6, 2.4); wave(t, CUTS[18] + .08, (.20, y - .75, 2.32), .35, 'q', 0, 3, 1.0, .35, .6, .04, .09, 0, .7); snowfall(t * .2, (0, y - 1, 0), 4, .014)
@S('For one second')
def _(t, u, L):                                                            # silence
    mood('snownight'); haze(900); sun.data.energy = 3.2; y = 49; king.at(2.05, y, pi).nod(-.14); bo.at(-1.75, y - .2, pi).nod(-.14); mountain('fall', 0); MOON.location = (4, 760, 290); rim((0, y, 2), 200, (.55, .72, 1), (2, 2, 2)); key((0, y, 2), 32, (.9, .92, 1)); shot((0, y - 9.5, 1.3), (0, y + 30, 16), 29); snowfall(CUTS[19] + (t - CUTS[19]) * .25, (0, y - 3, 0), 7)
@S('Then the other')
def _(t, u, L):
    t0 = Q['FALLT']; v = max(0, t - t0); mood('snownight', 'snowdusk', .5); haze(850); sun.data.energy = 2.9; y = 49; k = min(1, v / 3.6) ** 1.7; mountain('fall', k); avalanche(t, t0 + .35, (34, 268, 16), 100, 15, 27); MOON.location = (4, 760, 290); king.at(2.05, y, pi).nod(-.14 - .1 * ease(v, 0, .5)).lean(-.16 * ease(v, .2, .8)); bo.at(-1.75, y - .2, pi).nod(-.2).lean(-.14 * ease(v, .2, .7)); v > .5 and bo.arm('L', 1.9, .6, .6).arm('R', 1.9, .6, .6); rim((0, y, 2), 200, (.6, .68, 1), (2, 2, 2)); key((0, y, 2), 34, (.95, .9, 1)); shot((.1, y - 9.5 + .25 * u, 1.3), (1.5, y + 30, 15), 28); shake(t, .05 * min(1, v * 2) * math.exp(-.35 * v)); snowfall(t, (0, y - 3, 0), 7)
run(lambda t: (pose(t), clear()))
