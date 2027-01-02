# The Quiet One, Part 5. blender -b --factory-startup --python part5.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os, sys
PART = 5; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py'), encoding='utf-8').read())

Y = 6
def light_(y, e=420, k=72): rim((0, y, 1.7), e, (.7, .66, 1), (2, 3, 2.6)); key((0, y, 1.6), k, (1, .88, .80), (-2, -4, 1.2))
def sky(): mood('snowdusk'); haze(700); mountain('one')
def roof(y, z): drift_.location = (0, y + .3, z - 1.5)
def feathers(t, c, S=8, n=320, k=1): snowfall(t, c, S, .060 * k, .55, .25, n)
ALL = [folk[i] for i in range(8)]
@S('')
def _(t, u, L):
    sky(); snowwave(38, 1); bo.at(0, Y, 0).f('blow' if .25 < u < .8 else 'fear').idle(t).nod(.04); throat(bo); light_(Y, 280, 46); shot((.06, Y - 2.5 + .12 * u, 1.38), (0, Y, 1.54), 38, 0, 2.3, 2.3); snowfall(t, (0, Y - 1, 0), 5, .024, .6)
@S('One whisper')
def _(t, u, L):
    sky(); snowwave(34.5 - .6 * ease(u, 0, L), 1 + .02 * ease(u, 0, L)); throat(bo.at(0, Y, pi)).nod(-.24); light_(Y, 360, 52); shot((.3, Y - 5.0 + .35 * u, .75), (0, Y + 11, 9.2), 20, .03); shake(t, .010); snowfall(t, (0, Y - 2, 0), 7, .03, .7, .2)
@S('Then somebody')
def _(t, u, L):
    sky(); k = ease(u, .75, 1.15); bo.at(-.25, Y, .0).f('sad' if k < .4 else 'shock').idle(t).nod(.12 * (1 - k), .75 * k); throat(bo); light_(Y, 290, 50); shot((.15, Y - 3.0 + .1 * u, 1.35), (.05, Y, 1.5), 36, 0, 2.8, 2.4); snowfall(t, (0, Y - 1, 0), 5, .024, .6)
@S('HEY')
def _(t, u, L):
    sky(); y = 3; on = u < qe('HEY') - CUTS[3] + .15; crake.at(.25, y, -.05).f('yell' if on else 'brave'); on and holler(crake, t * 1.6); cup(crake) if on else crake.idle(t); bo.at(-1.35, y + 1.6, -.6).f('shock'); light_(y, 440, 74); shout(t, CUTS[3] + .03, (.2, y - .5, 1.65), 0, 5, 0, 1.6, 2.1, .6, .13, .8, .18); shot((.05, y - 4.0 - .2 * ease(u, 0, .3) + .1 * u, 1.15), (.05, y, 1.72), 32, .02); snowfall(t, (0, y - 1, 0), 6, .026, .6)
@S('Then Grandma')
def _(t, u, L):
    sky(); y = 2; g = folk[2]; g.at(0, y, .1).f('yell'); holler(g, t * 1.7); cup(g); crake.at(1.3, y + 1.3, -.2).f('yell'); holler(crake, t * 1.5, 2); light_(y, 400, 68); shout(t, CUTS[4] + .02, (.05, y - .5, 1.35), .1, 4, 0, 1.6, 1.9, .6, .13, .8, .18); shot((.15, y - 3.3 + .15 * u, 1.15), (.12, y, 1.48), 34, -.02); snowfall(t, (0, y - 1, 0), 5, .024, .6)
@S('Then everyone')
def _(t, u, L):
    sky(); y = 0; crowd(t, [(-1.5, y, .25), (1.55, y - .1, -.3), (.05, y + .3, 0), (-2.8, y + 1.3, .35), (2.9, y + 1.3, -.4), (-.8, y + 1.9, .1), (.75, y - 1.1, 0), (1.0, y + 2.1, -.1)], ('yell',))
    for i, c in enumerate(ALL): holler(c, t * 1.4, i * 1.9); cup(c); i < 3 and shout(t, CUTS[5] + .05 + .12 * i, (c.root.location.x, y - .6, 1.4), c.root.rotation_euler[2], 3, 3 * i, 1.6, 1.3, .4, .11, .7, .2)
    light_(y, 480, 88); shot((.1, y - 5.4 + .3 * u, 1.05), (0, y, 1.6), 28, .03); snowfall(t, (0, y - 2, 0), 6, .026, .6)
@S('The whole city')
def _(t, u, L):                                                            # every voice against one mountain
    sky(); k = ease(u, .3, L); snowwave(35 + 3.5 * k, 1 - .05 * k); y = 2; crowd(t, [(-1.5, y, pi - .1), (1.6, y + .2, pi + .1), (-2.9, y + 1.3, pi - .1), (2.9, y + 1.2, pi + .1), (-.75, y + 2.4, pi), (1.1, y + 2.9, pi), (-3.9, y + 2.9, pi), (3.9, y + 3.0, pi)], ('yell',)); bo.at(.05, y + .9, pi); wren.at(-.1, y + 4.3, pi)
    for i, c in enumerate(ALL + [bo]): holler(c, t * 1.3, i * 2.1); c.arm('LR'[i % 2], 2.5 + .3 * math.sin(t * 9 + i), .4, .2)
    light_(y, 460, 70); WSX.inputs[0].default_value = .13; [wave(t, CUTS[6] + .05 + .5 * j, ((-1, 1.2, 0, 0)[j], y + 4, 2.0), pi, 's', 3 * j, 3, 9, 4.0, 1.1, .8, .16, 6.0) for j in range(3)]; shot((.1, y - 6.3 + .35 * u, 1.9), (0, y + 12, 7.6), 20, 0); shake(t, .012); snowfall(t, (0, y - 2, 0), 8, .03, .6)
@S('And it came down')
def _(t, u, L):                                                            # like feathers
    mood('snowdusk', 'snowgold', .55 * ease(u, 0, L)); haze(700); mountain('one'); k = ease(u, 0, L * 1.1); snowwave(37.5 + 9 * k, max(.02, .96 - .62 * k)); y = 3; crowd(t, [(-1.55, y, pi - .9), (1.6, y + .1, pi + 1.0), (-2.9, y + 1.6, pi - .4), (2.9, y + 1.5, pi + .4)], ('joy', 'awe')); [c.nod(-.28) for c in folk[:4]]; bo.at(0, y + .4, pi * .98).nod(-.2); bo.arm('L', 1.0, .8, .2).arm('R', 1.0, .8, .2); light_(y, 420, 66); shot((.15, y - 6.0 + .3 * u, 1.1), (0, y + 10, 6.4), 22); feathers(t, (0, y - 2, 0), 7)
@S('Then the King')
def _(t, u, L):
    mood('snowdusk', 'snowgold', .4); haze(700); mountain('one'); y = 2; yk = y + 3.0 - 1.7 * u; king.at(.15, yk, .0).f('smug').walk(u * 8, .5); king.nod(-.08); crowd(t, [(-1.9, y - .6, .9), (2.0, y - .4, -.9), (-2.9, y + 1.2, 1.1), (3.0, y + 1.3, -1.1)], ('shock', 'meh', 'worry')); light_(yk, 480, 84); shot((.3, y - 5.6, .8), (.1, yk, 2.05), 28, .03); feathers(t, (0, y - 2, 0), 6, 200, .8)
@S('I saved you')
def _(t, u, L):
    mood('snowdusk', 'snowgold', .4); y = 1.5; k = ease(u, .1, .55); king.at(0, y, .03).f('joy' if u > .5 and u < 1.3 else 'smug').idle(t).nod(-.12).arm('L', 1.35 * k, .95 * k, .3).arm('R', 1.35 * k, .95 * k, .3); light_(y, 420, 72); crowd(t, [(-2.4, y + 1.7, .6), (2.5, y + 1.8, -.6)], ('meh',)); shot((.1, y - 4.9 + .2 * u, 1.25), (0, y, 2.3), 31, 0); feathers(t, (0, y - 1, 0), 5, 160, .7)
@S('And he leaned')
def _(t, u, L):                                                            # one more whisper would do it
    mood('snowdusk', 'snownight', .4 * ease(u, 0, L)); y = 1.5; k = ease(u, .15, 1.4); bo.at(-.85, y, .95).f('fear').idle(t).nod(-.16).lean(-.10 * k); king.at(.75, y + .1, -.90).f('smug' if u < 1.1 else 'blow').lean(.50 * k).nod(-.12 * k); king.root.location.z -= .22 * k; wren.at(-1.75, y + 1.3, .5).f('brave'); hold(wren); light_(y, 380, 58); shot((-.1, y - 4.7 + .3 * u, 1.2), (-.05, y, 1.85), 31, -.03); feathers(t, (0, y - 1, 0), 5, 120, .6)
@S('So Wren')
def _(t, u, L):
    mood('snownight'); y = 1.5; k = ease(u, .45, 1.25); scarfdown(k); wren.at(0, y, 0).f('brave').nod(.04 * (1 - k)); g = ease(u, .2, .45) * (1 - ease(u, 1.3, 1.6)); wren.arm('R', 1.75 * g - .55 * k * g, 0, 1.35 * g, .55 * g).arm('L', .1, .1, .2); king.at(1.5, y + 2.3, -.3).f('meh'); rim((0, y, 1.4), 260, (.55, .72, 1)); key((0, y, 1.3), 42, (.95, .94, 1)); shot((.05, y - 2.9 + .25 * u, 1.18), (0, y, 1.36), 38, 0, 2.5, 2.3); snowfall(t, (0, y - 1, 0), 5, .018, .5)
@S('One word')
def _(t, u, L):
    mood('snownight'); storm(0); y = 1.5; scarfdown(1); up = ease(u, q('Straight') - CUTS[12] - .1, q('Straight') - CUTS[12] + .4); wren.at(0, y, .25).f('brave').nod(-.50 * up); rim((0, y, 1.5), 320, (.55, .72, 1)); key((0, y, 1.3), 44, (.95, .94, 1)); shot((.25, y - 2.9, .55), (0, y + .3 * up, 1.55 + .30 * up), 31, .04); snowfall(t * .4, (0, y - 1, 0), 5, .018)
@S('Enough')
def _(t, u, L):
    mood('snownight'); y = 1.5; scarfdown(1); wren.at(0, y, .1).f('blow').nod(-.40); rim((0, y, 1.4), 260, (.55, .72, 1)); key((0, y, 1.3), 40, (.95, .94, 1)); shot((.06, y - 2.1, .95), (0, y, 1.45), 40, .02, 1.9, 2.3); snowfall(CUTS[13] * .4, (0, y - 1, 0), 4, .014); WQX.inputs[0].default_value = .6 * (1 - ease(u, .2, .72))
    for i, o in enumerate(QR[:3]):
        w_ = t - CUTS[13] - .1 - i * .10
        if w_ > 0: o.location = (.02, y - .62 - .2 * w_, 1.49 + .3 * w_); o.scale = (.03 + .8 * w_,) * 3; o.rotation_euler = (pi / 2 - .3, 0, 0)
@S('And the sky')
def _(t, u, L):                                                            # from one end to the other
    k = ease(t, Q['SKYT'], Q['SKYT'] + 1.3); mood('snownight'); haze(900); mountain('one'); storm(.002 + .62 * k ** 1.3); MOON.location = (0, 500, 520); sun.data.energy = .85 + 2.2 * k; y = 0; scarfdown(1); wren.at(0, y, pi).nod(-.5); rim((0, y, 1.5), 300, (.6, .78, 1), (.5, 3, 4)); key((0, y, 1.3), 30, (.9, .94, 1), (-2, -4, 1)); shot((0, y - 4.2 - .3 * u, .5), (0, y + 20, 18), 16); shake(t, .035 * (t > Q['SKYT']) * math.exp(-1.6 * max(0, t - Q['SKYT']))); snowfall(t, (0, y, 0), 7, .024, .5)
@S('He took off')
def _(t, u, L):
    mood('snownight'); MOON.location = (0, 500, 520); crowned(0); y = 1.5; k = ease(u, .1, .9); king.at(1.45, y + .1, -.95).f('guilty' if u < 1.2 else 'sad').kneel().nod(.30 * k); king.arm('L', lerp(2.2, .75, k), 0, .55, .35).arm('R', lerp(2.2, .75, k), 0, .55, .35); wren.at(-1.15, y - .05, .75).f('calm').idle(t).nod(-.05); bpy.context.view_layer.update(); hnd = (king.elbows[0].matrix_world @ Vector((0, 0, -.48)) + king.elbows[1].matrix_world @ Vector((0, 0, -.48))) / 2; CROWN2.location = hnd + Vector((0, 0, .02)); CROWN2.rotation_euler = (.15, 0, -1.0); CROWN2.scale = (1.25, 1.15, 1.25); bo.at(-.2, y + 1.9, .1).f('joy').idle(t); crowd(t, [(2.3, y + 2.2, -.4), (3.3, y + 1.2, -.7), (-2.3, y + 2.2, .4)], ('happy', 'joy')); rim((0, y, 1.8), 430, (.6, .76, 1)); key((0, y, 1.6), 70, (1, .92, .88)); shot((.0, y - 5.9 + .25 * u, 1.35), (.12, y, 1.6), 31); snowfall(t, (0, y - 2, 0), 6, .026, .5)
RY, RZ = 20, 8.6
@S('That night')
def _(t, u, L):                                                            # a roof above the lanterns
    mood('snownight'); haze(900); mountain('one'); MOON.location = (-60, 760, 300); roof(RY, RZ); wren.at(.1, RY, pi - .15, RZ).nod(-.10 + .05 * math.sin(t)); rim((0, RY, RZ + 1), 200, (.55, .74, 1), (1.6, 2.4, 2)); key((0, RY, RZ + .9), 34, (.95, .93, 1)); shot((-.5 + .12 * u, RY - 5.2 + .2 * u, RZ + 1.5), (.1, RY + 8, RZ + 3.0), 27); snowfall(t, (0, RY, 0), 6, .001); [setattr(o.location, 'z', o.location.z + RZ - 1) for o in FL]; [setattr(o, 'scale', (.022,) * 3) for o in FL]
@S('For the first time')
def _(t, u, L):
    mood('snownight'); haze(900); mountain('one'); roof(RY, RZ); k = ease(u, .1, .7); b_ = ease(u, 1.0, L); scarfdown(k); wren.at(0, RY, .05, RZ).f('calm' if u < 1.0 else 'shut').idle(t).nod(-.22 * b_).lean(-.10 * b_); wren.body.scale = (1 + .06 * b_, 1 + .1 * b_, 1 + .04 * b_); cup(wren) if u > 1.55 else 0; rim((0, RY, RZ + 1.3), 260, (.55, .74, 1)); key((0, RY, RZ + 1.2), 42, (1, .94, .90)); shot((.1, RY - 2.9 + .15 * u, RZ + 1.15), (0, RY, RZ + 1.36), 37, 0, 2.6, 2.3)
@S('GOODNIGHT BO')
def _(t, u, L):
    mood('snownight'); haze(900); mountain('one'); roof(RY, RZ); scarfdown(1); on = t < qe('GOODNIGHT BO') + .12; wren.at(0, RY, 0, RZ).f('yell' if on else 'joy'); on and wren.lean(.08 + .04 * math.sin(t * 23)).nod(-.14 + .04 * math.sin(t * 29)); cup(wren) if on else wren.idle(t); shout(t, CUTS[18] + .03, (0, RY - .5, RZ + 1.2), 0, 5, 0, 1.5, 1.8, .55, .13, .8, .22); rim((0, RY, RZ + 1.3), 320, (.55, .74, 1)); key((0, RY, RZ + 1.2), 54, (1, .94, .90)); shot((.1, RY - 3.5 - .2 * ease(u, 0, .4), RZ + .95), (0, RY, RZ + 1.35), 33, .02)
@S('And behind')
def _(t, u, L):                                                            # the half that still stands, and the dark beyond it
    mood('snownight'); haze(900); sun.data.energy = 3.0; mountain('one'); MOON.location = (-60, 760, 300); lamps(.3); shot((.0, 49 + 1.5 * u, 1.0), (14, 330, 92), 32 + 1.2 * u); snowfall(t, (0, 56, 0), 7, .02, .5)
@S('something whispered')
def _(t, u, L):                                                            # two pale eyes, higher than the peaks
    mood('snownight'); haze(900); g = Q['B'].at('Goodnight', 2); sun.data.energy = lerp(3.0, 1.2, ease(t, g - .9, g)); mountain('one'); lamps(.3); k = ease(t, g - 1.0, g - .3); bl = 1 - (0 < (t - g - 1.3) < .16); SHADOW.location = (48, 560, -40 + 30 * ease(u, 0, 2.2)); SHEYE.inputs['Emission Strength'].default_value = 3.2 * k * bl
    WQX.inputs[0].default_value = .45 * math.exp(-.9 * max(0, t - g))
    for i, o in enumerate(QR[:3]):
        w_ = t - g - .05 - .22 * i
        if 0 < w_ < 1.9: d = w_ / 1.9; o.location = (lerp(48, 4, d), lerp(540, 70, d ** .8), lerp(150, 16, d)); o.scale = (14 + 34 * d,) * 3; o.rotation_euler = (pi / 2 - .2, 0, 0)
    shot((.0, 51.5 + .25 * u, 1.0), (18, 330, 98), 33.5 + .5 * u); g < t and shake(t, .010 * math.exp(-1.2 * (t - g))); snowfall(t if t < g else g + (t - g) * .4, (0, 58, 0), 7, .02, .5)
run(lambda t: (pose(t), clear()))
