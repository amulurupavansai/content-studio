# The Quiet One, Part 2. blender -b --factory-startup --python part2.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os, sys
PART = 2; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py'), encoding='utf-8').read())

@S('')
def _(t, u, L):                                                            # every window in the city
    mood('snownight'); dark(); y = 15; litter(130, (0, y), 5, 6); wren.at(0, y, 0).f('guilty').idle(t); scarfdown(.55); wren.arm('L', .1, .05, .2).arm('R', .1, .05, .2); bo.at(1.0, y + .25, -.45).f('shock').nod(-.05, -.45)
    crowd(t, [(-2.6, y + 2.4, .75), (2.9, y + 2.6, -.8), (-4.0, y + 4.4, .7), (4.3, y + 4.8, -.7), (-1.3, y + 4.6, .25), (1.5, y + 5.0, -.25), (-3.2, y + .3, 1.2), (3.3, y + .5, -1.25)], ('shock', 'fear', 'awe'))
    rim((0, y, 1.4), 330, (.5, .7, 1)); key((0, y, 1.4), 60, (.85, .92, 1)); shot((.2, y - 7.2 + u * .75, 1.0 + .1 * u), (0, y + .5, 1.9), 26); snowfall(t, (0, y - 2, 0), 7)
@S('With a sigh')
def _(t, u, L):
    mood('snownight'); dark(); y = 15; scarfdown(1); wren.at(0, y, .05).f('guilty' if u < L * .62 else 'sad').idle(t).nod(.10 * ease(u, .2, .7), .10 * ease(u, .2, .7)); rim((0, y, 1.4), 200, (.5, .7, 1)); key((0, y, 1.3), 36, (.92, .94, 1)); shot((.1, y - 2.2 + u * .12, 1.2), (0, y, 1.38), 40, 0, 1.95, 2.2); wave(t, q('sigh') + .1, (0, y - .5, 1.16), 0, 'q', 0, 2, .6, .25, .7, .02, .2, 0, .5 * math.exp(-4 * max(0, t - q('sigh') - .1))); snowfall(t * .6, (0, y - 1, 0), 4, .013)
@S('I asked her how')
def _(t, u, L):
    mood('snownight'); dark(.15); y = 15; k = ease(u, q('She wrote') - CUTS[2] - .05, q('wrote') - CUTS[2] + .15); x0, r0 = -.62, .62
    bo.at(.66, y, -.72).f('worry' if k < .5 else 'awe').idle(t).nod(.02 + .16 * k, -.18); bo.arm('L', .9 * (1 - k), .1, .9).arm('R', .1, .1, .2); wren.at(x0, y, r0 - .25 * k).f('calm').idle(t).nod(.26 * k, .10 * (1 - k)); scarfdown(0); SLATE.rotation_euler = (-.55 * k - .1, 0, 0); SLATE.location = (0, -.37 - .05 * k, .18 + .03 * k)
    hold(wren); k > .5 and wren.arm('L', .36 + .08 * math.sin(t * 27), 0, 1.1, .68 + .12 * math.sin(t * 19))
    rim((0, y, 1.4), 250, (.5, .7, 1)); key((0, y, 1.3), 44, (.95, .92, 1)); shot((.15, y - 3.7 + u * .18, 1.35), (.02, y, 1.25), 36, 0, 3.6, 2.8); litter(60, (0, y + 1)); snowfall(t, (0, y - 1, 0), 5, .018)
@S('I was five')
def _(t, u, L):                                                            # her own words, in chalk
    mood('snownight'); y = 15; WST.scale = (0, 0, 0); wren.at(0, y, 0).f('calm'); hold(wren); SLATE.rotation_euler = (-.16, 0, 0); SLATE.location = (0, -.40, .16); SLATE.scale = (1.25, 1, 1.25); chalked((t > q('I was five') - .05) + (t > q('I said') - .05) + (t > q('goodnight') - .05)); rim((0, y, 1.0), 60, (.5, .7, 1)); key((0, y - .3, .8), 15, (.95, .95, 1), (-.9, -2.2, 1.1)); shot((.05 - u * .02, y - 2.05 + u * .10, .78), (0, y - .3, .64), 44, .03); snowfall(t, (0, y - 1, 0), 3, .012)
@S('She split')
def _(t, u, L):                                                            # five years old, on a roof, in front of a whole mountain
    hit = Q['SPLITT']; mood('snownight'); haze(900); sun.data.energy = 3.4; done = t > hit; mountain('split' if done else 'whole'); MOON.location = (4, 760, 290) if done else (0, 0, -900); y = 49; z = 1.6; drift_.location = (0, y + .3, .1)
    wren.at(0, y, pi, z); wren.root.scale = (.62,) * 3; SLATE.location.z = -50; WST.scale = (0, 0, 0); wren.nod(-.10); wren.arm('L', .1, .15, .2).arm('R', .1, .15, .2)
    if done: shake(t, .05 * math.exp(-(t - hit) * 2.5))
    a_ = t - (hit - .75)
    for i, o in enumerate(QR[:4]):                                          # one small ring that grows all the way to the peak
        w_ = a_ - i * .07
        if 0 < w_ < .75: d = w_ / .75; o.location = (0, y + 1 + 280 * d ** 2, z + 1.1 + 95 * d ** 2); s_ = .12 + 40 * d ** 2; o.scale = (s_,) * 3; o.rotation_euler = (pi / 2 - .33, 0, 0)
    WQX.inputs[0].default_value = .8; rim((0, y, z + .8), 90, (.55, .75, 1), (1.5, 2, 2)); key((0, y, z + .6), 16, (.9, .95, 1)); shot((.0, y - 3.4 - .25 * u, z + .55), (0, y + 8, z + 3.3), 24); snowfall(t, (0, y + 1, 0), 6, .018)
    if done: shake(t, .05 * math.exp(-(t - hit) * 2.5)); [setattr(o, 'location', (random.Random(i).uniform(-26, 26), 322 + 3 * (i % 3), 40 + i * 7 - 110 * (t - hit) ** 2)) or setattr(o, 'scale', (.01 + 6 * math.sin(pi * min(1, (t - hit) / .6)) * random.Random(i + 9).uniform(.5, 1.1),) * 3) for i, o in enumerate(RUB[:18])]
@S('by saying')
def _(t, u, L):
    mood('snownight'); dark(1.5); lamps(.4); y = 49; z = 1.6; drift_.location = (0, y + .3, .1); k = ease(u, .25, .55); wren.at(0, y, 0, z); wren.root.scale = (.62,) * 3; SLATE.location.z = -50; WST.scale = (0, 0, 0); scarfdown(1); wren.f('shock').nod(-.04).arm('L', lerp(.2, 1.62, k), -.45 * k, 1.45 * k + .1).arm('R', lerp(.2, 1.62, k), -.45 * k, 1.45 * k + .1); rim((0, y, z + .8), 130, (.55, .75, 1), (1.3, 2, 1.6)); key((0, y, z + .7), 26, (.95, .95, 1), (-1.2, -2.6, .8)); shot((.05, y - 2.4 + u * .15, z + .72), (0, y, z + .86), 38, 0, 2.1, 2.2); snowfall(t, (0, y - 1, 0), 4, .014)
@S('But the King')
def _(t, u, L):
    mood('snowdusk'); y = -2; king.at(0, y, 0).f('smug').idle(t).nod(-.08); DAIS.location = (0, y, ground(0, y)); king.root.location.z += .62; k = ease(u, .1, .8); king.arm('L', 1.0 * k, .9 * k, .5).arm('R', 1.0 * k, .9 * k, .5); pts = [(-2.0, y - 2.2, pi - .5), (2.1, y - 2.2, pi + .5), (-2.9, y - .9, pi - 1.0), (2.9, y - .9, pi + 1.0), (-1.5, y - 3.5, pi - .3), (1.6, y - 3.6, pi + .3)]; crowd(t, pts, ('calm',)); [c.kneel().nod(.28) for c in folk[:6]]; [setattr(c.body.location, 'z', .34) for c in folk[:6]]
    rim((0, y, 2.6), 520, (.85, .5, 1), (2, 2.4, 2.6)); key((0, y, 2.4), 95, (1, .84, .76)); shot((.25 - u * .1, y - 7.9 + u * .3, 2.15), (0, y, 2.35), 29); snowfall(t, (0, y - 3, 0), 7)
@S('He says HE')
def _(t, u, L):
    mood('snowdusk'); y = -2; k = ease(u, .15, .5); king.at(0, y, .05).f('smug').idle(t).nod(-.10 * k).arm('R', 1.5 * k, -.52 * k, 1.75 * k).arm('L', .1, .1, .2); rim((0, y, 2.5), 330, (.85, .5, 1)); key((0, y, 2.4), 52, (1, .84, .76)); shot((.12, y - 3.9 + u * .2, 1.9), (0, y, 2.42), 38, .02, 3.5, 2.4); snowfall(t, (0, y - 2, 0), 5)
@S('And he just heard')
def _(t, u, L):
    mood('snowdusk'); dark(.3); y = -2; k = ease(u, .35, .62); king.at(0, y, .1).f('meh' if k < .5 else 'angry').nod(.02 + .06 * k, -.55 + .55 * k); rim((0, y, 2.6), 280, (.6, .65, 1)); key((0, y, 2.5), 36, (1, .84, .8)); shot((.05, y - 2.9 + .35 * ease(u, .4, L), 2.45), (0, y, 2.62), 40, .03, 2.3, 2.4); snowfall(t, (0, y - 1, 0), 4, .013)
    r = random.Random(4)
    for i, o in enumerate(GL[:26]): v = u - r.uniform(-.4, .9); x, yy, e = r.uniform(-1.9, 1.9), y + r.uniform(.5, 1.6), r.uniform(-7, 7); z_ = 5 - 1.0 * v - 2.2 * v * v; o.location = (x, yy, z_) if v > 0 and z_ > 0 else (0, 0, -900); o.rotation_euler = (e * v, 5 * v, e); o.scale = (.45,) * 3
@S('So everyone')
def _(t, u, L):                                                            # the great bell
    mood('snowdusk'); bell(0, BY, t, (CUTS[9] + .1,), .07); king.at(3.1, BY + .3, -.55).f('angry').idle(t); pts = [(-.55, BY - 1.5, pi - .3), (-1.35, BY - 2.3, pi - .6), (-2.15, BY - 3.1, pi - .6), (-2.95, BY - 3.9, pi - .6), (-3.3, BY - .6, 2.2), (-4.2, BY - 1.6, 2.0)]; crowd(t, pts, ('worry',))
    rim((0, BY, 2.4), 560, (.8, .6, 1), (2.4, 3, 3)); key((0, BY - 1, 2), 110, (1, .82, .7), (-3, -4, 2)); shot((.9 - u * .2, BY - 8.6 + u * .55, 2.1), (.1, BY, 2.3), 27); snowfall(t, (0, BY - 4, 0), 7)
@S('Whoever cracks')
def _(t, u, L):
    mood('snowdusk'); bell(0, BY, t, (CUTS[9] + .1,), .05); k = ease(u, .1, L); king.at(1.15, BY - 1.75, -.25).f('angry').nod(.12).lean(.16 * k); king.arm('L', 1.9, .1, .3); rim((0, BY + .6, 2.6), 430, (.9, .45, .8), (-2, 2.6, 2.4)); key((0, BY, 2.3), 62, (1, .76, .66), (1.5, -4, -.6)); shot((-.3 + .15 * k, BY - 6.1 + .25 * u, 1.3), (.45, BY - .8, 2.55), 29, -.04); snowfall(t, (0, BY - 2, 0), 5)
@S('One by one')
def _(t, u, L):                                                            # seen from behind the bell: one face after another
    D_ = [Q['D1'], Q['D2'], Q['D3']]; n = sum(t >= d - .10 for d in D_); who = [folk[0], folk[2], folk[7], folk[4]][n]; mood('snowdusk'); bell(0, BY, t, [d + .12 for d in D_], .10); who.at(-.50, BY - 1.75, pi - .28).lean(.14).nod(-.04); who.f('worry' if n == 0 else 'blow'); who.h < .9 and setattr(who.root.location, 'z', .35)
    for i, c in enumerate([c for c in folk if c is not who][:4]): c.at(-1.5 + .62 * i + .1 * (i % 2), BY - 3.3 - 1.15 * i, pi - .1 + .1 * i).f(('fear', 'worry')[i % 2]).idle(t)
    n and wave(t, D_[n - 1], (-.40, BY - 1.25, 1.62), pi - .28, 'q', 0, 2, 2.6, .8, .3, .05, .08, 0, .5); rim((0, BY - 1.5, 1.8), 300, (.75, .6, 1), (-2, -2.6, 2.4)); key((0, BY - 1.5, 1.6), 60, (1, .82, .7), (1.6, 3.2, .8)); shot((.75, BY + 3.3 - u * .08, 1.25), (-.22, BY - 1.2, 1.90), 29); snowfall(t, (0, BY - 1, 0), 5)
@S('Then it was')
def _(t, u, L):
    mood('snowdusk', 'snownight', .6); bell(0, BY, t); k = ease(u, 0, .9); wren.at(0, BY - 2.9 + 1.25 * k, pi).walk(u * 9, .45 * (1 - ease(u, .7, .95))); king.at(1.75, BY + 2.0, -.35).f('angry'); crowd(t, [(-2.6, BY - 2.2, 2.0), (2.7, BY - 2.0, -2.0), (-3.4, BY - .8, 1.7), (3.6, BY - .5, -1.7)], ('worry',)); rim((0, BY - 1.5, 1.6), 380, (.6, .7, 1), (2, 3, 3)); key((0, BY - 1.5, 1.6), 70, (1, .88, .84), (-2, -4, 1.4)); shot((.3, BY - 6.4 + u * .25, .75), (.1, BY, 2.25), 27, .03); snowfall(t, (0, BY - 3, 0), 6)
@S('Her hands')
def _(t, u, L):
    mood('snowdusk', 'snownight', .6); y = BY - 1.65; j = lambda f, p: .030 * math.sin(t * f + p); wren.at(0, y, 0).f('worry'); WST.scale = (0, 0, 0); SLATE.rotation_euler = (-.1 + j(41, 0), j(37, 1), 0); hold(wren, .30 + j(47, 2), 1.05 + j(53, 3)); rim((0, y, .9), 90, (.6, .7, 1)); key((0, y - .3, .9), 20, (1, .90, .86), (-1.2, -2.4, .9)); shot((.32 + j(13, 0) * .2, y - 1.75 + u * .08, 1.02), (.02, y - .25, .88), 42, .04, 1.45, 2.0); snowfall(t, (0, y - 1, 0), 3, .012)
@S('If she whispers')
def _(t, u, L):                                                            # her face under the rim of the bell
    mood('snowdusk', 'snownight', .7); bell(0, BY, t); y = BY - 1.45; k = ease(u, .15, L * .7); scarfdown(k); wren.at(0, y, pi).f('worry' if u < L * .55 else 'fear').idle(t).nod(-.14, .03 * math.sin(t * 31)); [c.at(x, yy, pi).f('fear') for c, x, yy in ((folk[1], -1.25, y - 2.4), (folk[3], 1.35, y - 2.8), (folk[5], .2, y - 3.9))]; rim((0, y, 1.4), 240, (.6, .7, 1), (-1.8, -2.4, 2.2)); key((0, y, 1.3), 40, (1, .88, .84), (1.2, 2.6, .3)); shot((.30, y + 2.15 - u * .14, .98), (-.02, y + .25, 1.52), 31, -.03); snowfall(t, (0, y, 0), 4, .014)
@S('So I stepped')
def _(t, u, L):
    mood('snowdusk'); bell(0, BY, t); y = BY - 2.3; k = ease(u, .12, .85); wren.at(1.05, y + .5, pi - .4).f('shock').nod(0, .9 * k); wren.root.rotation_euler[2] = lerp(pi - .4, -.55, k); bo.at(-.25 + .1 * k, lerp(y + .9, y - .55, k) - .2, 0).f('brave').walk(u * 11, .5 * (1 - ease(u, .8, 1.0))); k > .98 and bo.idle(t); king.at(-1.6, BY + 1.5, .2).f('angry'); crowd(t, [(-2.7, y - .4, 1.1), (3.0, y - .2, -1.1), (-3.3, y + 1.0, 1.0), (2.9, y + 1.3, -1.0)], ('shock', 'awe')); rim((0, y, 1.5), 420, (.8, .6, 1), (2, 3, 2.6)); key((0, y - .6, 1.5), 72, (1, .86, .74), (-1.8, -3.6, 1)); shot((.3, y - 5.0 + u * .22, .95), (.05, y, 1.72), 31, .02); snowfall(t, (0, y - 2, 0), 6)
@S('And I did')
def _(t, u, L):                                                            # the deepest breath in the city
    mood('snowdusk'); y = BY - 2.9; k = ease(u, .35, L); bo.at(0, y, .03).f('brave' if u < .5 else 'shut').nod(-.24 * k).lean(-.16 * k).arm('L', -.35 * k, .25 + .2 * k, .4).arm('R', -.35 * k, .25 + .2 * k, .4); bo.body.scale = (1 + .07 * k, 1 + .12 * k, 1 + .05 * k); bell(0, BY, t); rim((0, y, 1.5), 300, (.85, .6, 1)); key((0, y, 1.5), 50, (1, .88, .76)); shot((.15, y - 3.1 - .15 * k, 1.1), (0, y, 1.45), 36, -.02 * k, 2.8, 2.6); snowfall(t, (0, y - 1, 0), 5, .018)
@S('IT WAS ME')
def _(t, u, L):
    mood('snowdusk'); y = BY - 2.9; e_ = Q['end']('IT WAS ME') - CUTS[17]; on = u < e_ + .25; bell(0, BY, t, (CUTS[17] + .3,), .05); bo.at(0, y, 0).f('yell' if on else 'worry' if u > e_ + .9 else 'brave')
    if on: bo.lean(.10 + .05 * math.sin(t * 17)).nod(-.18 + .05 * math.sin(t * 23)).arm('L', .5, 1.0, .2).arm('R', .5, 1.0, .2)
    else: bo.idle(t).arm('L', .1, .15, .2).arm('R', .1, .15, .2)
    shout(t, CUTS[17] + .1, (0, y - .5, 1.4), 0, 4, 0, 1.6, 2.2, .62, .14, .8, .36); k = ease(u, e_ + .2, e_ + .8); king.at(1.35, BY + .2, -.35).f('angry').nod(.16).lean(.10 + .16 * k); wren.at(-1.35, y + .9, .55).f('shock'); crowd(t, [(-2.7, y + .3, .9), (2.8, y + .2, -.9), (-3.3, y + 1.9, .8), (3.5, y + 2.0, -.8)], ('shock', 'fear', 'awe')); hatfly(1, t, CUTS[17] + 99)
    rim((0, y, 1.8), 460, (.85, .55, 1), (2, 3, 2.8)); key((0, y, 1.7), 80, (1, .86, .74), (-2, -4, 1.2)); shot((.1, y - 4.9 - .5 * ease(u, 0, .4) + .12 * u, .72), (.05, y + .3, 1.98), 28, .03); snowfall(t, (0, y - 2, 0), 6)
run(lambda t: (pose(t), clear()))
