# The Quiet One, Part 4. blender -b --factory-startup --python part4.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os, sys
PART = 4; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py'), encoding='utf-8').read())

def gale(t, c, S=8): snowfall(t * 1.3, c, S, .028, 1.6, 2.2)
def light_(y, e=420, k=72): rim((0, y, 1.7), e, (.7, .66, 1), (2, 3, 2.6)); key((0, y, 1.6), k, (1, .88, .80), (-2, -4, 1.2))
def sky(): mood('snowdusk'); haze(700); mountain('one')
def rings_up(t, t0, p, n=5, al=.15): WSX.inputs[0].default_value = al; wave(t, t0, p, pi, 's', 0, n, 9, 3.2, 1.0, .6, .16, 5.0)      # towards the wave, climbing
WY = lambda t: 62 - 26 * ease(t, 0, CUTS[10])                                # where the crest hangs: it comes, slows, and stops
@S('')
def _(t, u, L):
    mood('snowdusk'); haze(850); mountain('one'); avalanche(t, -2.2, (10, 235, 14), 120, 17, 20); y = 20; crowd(t, [(-2.2, y - 1.0, .4), (2.4, y - 1.4, -.4), (-3.4, y + 1.2, .3), (3.5, y + .8, -.3), (-.9, y + 2.2, .1), (1.2, y + 2.6, -.1)], ('fear', 'shock'))
    for i, c in enumerate(folk[:6]): c.root.location.y -= u * 2.4; c.walk(t * 13 + i, .8).arm('L', 2.5, .4, .4).arm('R', 2.5, .4, .4)
    bo.at(.1, y - 4.6, pi).nod(-.12); light_(y - 3); shot((.2, y - 10 + .3 * u, 1.0), (.1, y + 12, 7.2), 23, .02); shake(t, .03); gale(t, (0, y - 4, 0))
@S('The King ran')
def _(t, u, L):
    sky(); snowwave(64, .9); y = 8; yk = y - 2.6 * u; king.at(.1, yk, .05).f('fear').walk(u * 15, .95); king.arm('L', 1.9 + .4 * math.sin(t * 17), .95, .2).arm('R', 1.9 + .4 * math.cos(t * 17), .95, .2).lean(.22).nod(-.12); CAPE.rotation_euler = (.65 + .12 * math.sin(t * 14), 0, 0); [c.at(x, yk + 3.4 + .7 * i, .05).f('fear').walk(t * 13 + i, .8) for i, (c, x) in enumerate(zip(folk[:4], (-2.3, 2.4, -1.2, 1.5)))]; light_(yk, 500, 86); shot((.3, yk - 5.3, .85), (.05, yk, 1.95), 27, .05); shake(t, .03); gale(t, (0, yk - 2, 0))
@S('Somebody whispered')
def _(t, u, L):
    sky(); y = 2; w_ = u > q('Please') - CUTS[2] - .05; c = folk[0]; c.at(0, y, .04).f('blow' if w_ else 'fear').idle(t).nod(.06); c.arm('L', .55, 0, 1.75, .62).arm('R', .55, 0, 1.75, .62); folk[2].at(-1.15, y + .9, .35).f('fear'); folk[7].at(1.15, y + 1.0, -.35).f('worry'); light_(y, 300, 48); shot((.06, y - 2.6 + .12 * u, 1.48), (0, y, 1.58), 38, 0, 2.4, 2.4); wave(t, q('Please') + .05, (0, y - .5, 1.38), 0, 'q', 0, 3, .9, .32, .6, .03, .1, 0, .6); gale(t, (0, y - 1, 0), 5)
@S('And it got bigger')
def _(t, u, L):
    sky(); k = ease(u, 0, .8); snowwave(WY(t), .55 + .42 * k); y = 4; crowd(t, [(-1.7, y, pi), (1.8, y + .3, pi), (-.4, y + 1.0, pi)], ('fear',)); light_(y, 380, 60); shot((.1, y - 6.5, 1.0), (0, y + 12, 8.2 + 1.4 * k), 21, -.03); shake(t, .05 * (1 - .5 * u)); gale(t, (0, y - 2, 0))
    for i, o in enumerate(PUFF[:30]): r = random.Random(i); v = u - r.uniform(0, .4); v > 0 and (setattr(o, 'location', (r.uniform(-26, 26), WY(t) - 20 - 5 * v, r.uniform(16, 27) - 3 * v)), setattr(o, 'scale', (1.2 + 2.6 * v * r.uniform(.5, 1),) * 3))
@S('Because quiet')
def _(t, u, L):                                                            # nobody dares to breathe
    sky(); y = 0; pts = [(-1.25, y, .2), (.0, y + .5, 0), (1.3, y - .05, -.25), (-2.5, y + 1.5, .3), (2.6, y + 1.5, -.35), (.7, y + 2.0, -.1)]; crowd(t, pts, ('fear', 'shock', 'worry')); g = ease(u, .2, .6)
    for i, c in enumerate(folk[:6]): c.arm('L', 1.25 * g, 0, 1.75 * g, .62 * g).arm('R', 1.25 * g, 0, 1.75 * g, .62 * g); c.nod(0, .25 * math.sin(t * 2 + i * 2))
    light_(y, 400, 76); shot((.15, y - 5.0 + .22 * u, 1.25), (.05, y, 1.62), 30); gale(t, (0, y - 2, 0), 6)
@S("So what's")
def _(t, u, L):
    sky(); y = 2; bo.at(.55, y, -.45 + .35 * ease(u, .3, 1)).f('worry').idle(t).nod(.02, .2 * math.sin(u * 3), .10); wren.at(-.62, y + .1, .7).f('awe').idle(t); hold(wren); light_(y, 330, 56); shot((.05, y - 3.5 + .15 * u, 1.4), (0, y, 1.42), 36, 0, 3.3, 2.6); gale(t, (0, y - 1, 0), 5)
@S("I didn't think")
def _(t, u, L):
    sky(); snowwave(WY(t), 1); y = 4; bo.at(0, y, pi).nod(-.24).lean(-.10); light_(y, 360, 54); shot((.25, y - 4.6 + .2 * u, .8), (.0, y + 12, 8.6), 21, .02); shake(t, .018); gale(t, (0, y - 1, 0))
@S('I was just scared')
def _(t, u, L):
    sky(); y = 4; bo.at(0, y, .03).f('fear' if u < .7 else 'cry').idle(t).nod(-.10, .03 * math.sin(t * 34)); throat(bo); light_(y, 260, 42); shot((.05, y - 2.35 + .15 * u, 1.45), (0, y, 1.56), 39, .02, 2.1, 2.3); gale(t, (0, y - 1, 0), 5)
@S('So I screamed')
def _(t, u, L):
    sky(); y = 4; k = ease(u, .1, L); bo.at(0, y, .0).f('shut').nod(-.28 * k).lean(-.18 * k).arm('L', -.35 * k, .3, .4).arm('R', -.35 * k, .3, .4); bo.body.scale = (1 + .08 * k, 1 + .13 * k, 1 + .06 * k); light_(y, 300, 50); shot((.12, y - 3.3 - .2 * k, .95), (0, y, 1.45), 36, -.03 * k); gale(t, (0, y - 1, 0), 5)
@S('AAAAAH')
def _(t, u, L):
    sky(); y = 4; bo.at(0, y, 0).f('yell').lean(.12 + .04 * math.sin(t * 27)).nod(-.18 + .05 * math.sin(t * 33)).arm('L', .5, 1.05, .2).arm('R', .5, 1.05, .2); light_(y, 420, 70); shout(t, CUTS[9] + .02, (0, y - .5, 1.4), 0, 6, 0, 1.6, 2.2, .6, .13, .8, .2); shot((.1, y - 3.6 - .8 * ease(u, 0, .5), .9), (0, y, 1.5), 30, .03); shake(t, .02); gale(t, (0, y - 1, 0), 6)
@S('And the snow slowed')
def _(t, u, L):                                                            # the rings climb and the wave brakes
    sky(); k = ease(u, .1, L); snowwave(36 - 1.6 * k, 1 - .03 * math.sin(u * 6) * (1 - k)); y = 2; bo.at(0, y, pi).f('yell').lean(.10 + .03 * math.sin(t * 25)).nod(-.2).arm('L', .5, 1.05, .2).arm('R', .5, 1.05, .2); light_(y, 380, 58); rings_up(t, CUTS[10] - .25, (0, y + .8, 1.5), 7, .15); shot((.1, y - 6.0, .8), (0, y + 12, 8.0), 20, -.02); shake(t, .02 * (1 - k)); snowfall(t, (0, y - 1, 0), 8, .028, 1.2, 1.0)
@S('Like it hit')
def _(t, u, L):                                                            # a soft dent
    sky(); d = math.exp(-2.2 * u) * math.sin(u * 8); snowwave(33 + 2.2 * d, 1 + .05 * d, 1); light_(10, 200, 30); shot((.0, -1, 5.0), (0, 20, 19.5), 24, .02); snowfall(t, (0, 4, 4), 9, .035, .8, .3)
    for i, o in enumerate(PUFF[:36]): r = random.Random(i + 3); an = i * 2.4; w_ = 3 + 5.5 * (1 - math.exp(-2.2 * u)) * r.uniform(.6, 1); o.location = (w_ * math.cos(an), 11.5 - .6 * u, 19 + .7 * w_ * math.sin(an)); o.scale = (max(.01, 1.5 * r.uniform(.6, 1.2) * math.exp(-.5 * u) * ease(u, 0, .25)),) * 3
@S('My whole life')
def _(t, u, L):                                                            # small, and laughed at
    mood('snowgold'); y = -2; bo.at(0, y, 0); little(bo); bo.f('yell' if u < .9 else 'sad').nod(.0 if u < .9 else .2); u < .9 and holler(bo, t * 1.6); u < .9 and shout(t, CUTS[12], (0, y - .35, .9), 0, 4, 0, 1.2, .9, .3, .18, .6, .2)
    pts = [(-1.15, y + .35, .9), (1.2, y + .3, -.9), (-.75, y + 1.25, .3), (.8, y + 1.3, -.3), (-2.3, y + 1.2, .7), (2.4, y + 1.3, -.7)]; crowd(t, pts, ('smug', 'laugh', 'meh', 'laugh')); [c.nod(.22) for c in folk[:6]]; folk[1].arm('R', 1.75, -.55, 1.55); folk[3].lean(-.08 + .08 * math.sin(t * 15)); rim((0, y, 1.6), 340, (1, .62, .42)); key((0, y, 1.3), 66); shot((.1, y - 4.0 + .2 * u, 1.05), (0, y, 1.35), 31); snowfall(t, (0, y - 1, 0), 6)
@S("It's not weak")
def _(t, u, L):                                                            # one flake, caught
    sky(); y = 4; soft = u > q("It's soft") - CUTS[13] - .05; k = ease(u, .15, .7); bo.at(0, y, .05).f('calm' if soft else 'brave').idle(t).nod(.20 * ease(u, q("It's soft") - CUTS[13] - .2, q("It's soft") - CUTS[13] + .2)); bo.arm('L', .75 * k, 0, .95 * k, .45 * k).arm('R', .75 * k, 0, .95 * k, .45 * k); light_(y, 300, 52); shot((.15, y - 2.9 + .15 * u, 1.38), (0, y, 1.42), 38, 0, 2.6, 2.3); snowfall(t, (0, y - 1, 0), 4, .035, .45, .1)
@S('So I kept going')
def _(t, u, L):
    sky(); snowwave(33, 1); y = 1 + 1.8 * u; bo.at(.0, y, pi).walk(u * 10, .5).nod(-.16); wren.at(-2.0, 2.8, pi - .3).f('awe'); crowd(t, [(2.3, 2.9, pi), (3.2, 4.4, pi), (-3.2, 4.2, pi)], ('awe',)); light_(y, 400, 62); shot((.5, -4.4 + 1.2 * u, .7), (.1, 14, 7.4), 21); snowfall(t, (0, 0, 0), 7, .026, .9, .3)
@S('STOP STOP STOP')
def _(t, u, L):                                                            # three shouts, three shoves
    sky(); St = Q['STOPS']; n = max([i for i in range(3) if t >= St[i] - .06] + [0]); v = t - St[n]; push = n + ease(v, .05, .4); snowwave(33 + 1.5 * push, 1 + .04 * math.exp(-4 * max(0, v)) * (v > 0)); y = 5; front = n == 1
    bo.at(0, y, 0 if front else pi).f('yell').lean(.06 + .16 * math.exp(-5 * max(0, v))).nod(-.20).arm('L', .5, 1.05, .2).arm('R', .5, 1.05, .2); light_(y, 420, 68); snowfall(t, (0, y - 2, 0), 7, .028, .8, .2)
    if front: shout(t, St[1], (0, y - .5, 1.4), 0, 4, 0, 1.8, 2.4, .6, .14, .8, .14); shot((-.1, y - 3.4 - .3 * ease(v, 0, .3), .95), (0, y, 1.5), 31, -.03)
    else: rings_up(t, St[n], (0, y + .8, 1.5), 4, .17); shot((.35 if n == 0 else -.5, y - 5.6 + .6 * n, .75), (0, y + 12, 8.2), 20, .03 if n else -.02)
@S('It was working')
def _(t, u, L):
    sky(); y = 1; crowd(t, [(-1.3, y + .2, .25), (1.35, y + .2, -.25), (-2.5, y + 1.5, .3), (2.6, y + 1.6, -.35), (.9, y + 2.1, -.1)], ('joy', 'awe', 'happy')); wren.at(0, y, 0).f('awe').nod(-.16); hold(wren); [c.nod(-.14) for c in folk[:5]]; light_(y, 400, 76); shot((.1, y - 4.5 + .25 * u, .95), (0, y, 1.55), 31); snowfall(t, (0, y - 1, 0), 6, .03, .6, .1)
@S('The whole mountain')
def _(t, u, L):                                                            # a mountain, held up by one voice
    sky(); snowwave(37.5 + .25 * math.sin(t * 2), 1); y = 6; bo.at(0, y, pi).nod(-.24).lean(.02).arm('L', .35, .5, .2).arm('R', .35, .5, .2); light_(y, 380, 56); shot((.2 - .15 * u, y - 13 + .5 * u, 1.9), (0, y + 12, 8.6), 19 + .5 * u, 0); snowfall(t, (0, y - 7, 0), 9, .03, .45, .1)
@S('Then my voice')
def _(t, u, L):
    sky(); y = 6; c_ = q('cracked') - CUTS[18]; b_ = u > c_ + .1; bo.at(0, y, .02).f('yell' if not b_ else 'shock'); (not b_) and bo.lean(.08 + .03 * math.sin(t * 27)).nod(-.14); b_ and throat(bo).nod(.08); light_(y, 300, 52); WSX.inputs[0].default_value = .13
    for i in range(4): u_ = t - (CUTS[18] - .1 + .2 * i); g = max(0, 1 - ease(u, c_, c_ + .3)); o = SR_[i]; (0 < u_ < .8 and g > 0) and (setattr(o, 'location', (0, y - .5 - u_, 1.4)), setattr(o, 'scale', ((.6 + 1.6 * u_) * g + .001,) * 3), setattr(o, 'rotation_euler', (pi / 2, 0, 0)))
    shot((.08, y - 3.1 + .3 * ease(u, c_, c_ + .5), 1.3), (0, y, 1.5), 36, .02, 2.8, 2.6); snowfall(t, (0, y - 1, 0), 5, .024, .6)
@S('One more try')
def _(t, u, L):
    sky(); k = ease(u, 0, L); snowwave(34.5 - 1.0 * k, 1 + .02 * k); y = 6; throat(bo.at(0, y, pi)).nod(-.22); light_(y, 380, 54); shot((.35, y - 3.5, .7), (0, y + 11, 8.6), 21, .03 * k); shake(t, .010 + .012 * k); snowfall(t, (0, y - 1, 0), 7, .03, .8, .2)
@S('and it would')
def _(t, u, L):
    sky(); snowwave(40, 1); y = 6; bo.at(0, y, .0).f('fear' if u < L * .55 else 'worry').idle(t).nod(-.02, .025 * math.sin(t * 30)); throat(bo); wren.at(-1.15, y + 1.3, .3).f('fear'); hold(wren); light_(y, 300, 46); shot((.05, y - 3.5 + .42 * ease(u, 0, L), 1.25), (0, y, 1.52), 35, 0, 3.0, 2.6); snowfall(t, (0, y - 1, 0), 5, .024, .6)
run(lambda t: (pose(t), clear()))
