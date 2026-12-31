# Rank Zero, Part 5: "What zero really means".
# blender -b --factory-startup --python part5.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os
PART, END, SETS = 5, 37.0, {0, 900}
CUTS = [0, 2.7, 5.8, 7.3, 9.2, 10.6, 13.0, 16.6, 19.9, 22.6, 24.4, 27.2, 29.8, END + 1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
GL = light((0, 2.5, 2.6), 0, (1, .8, .35), .3, 'POINT')
STORM = light((0, 18, 7), 0, (1, .2, .25), 8, target=(0, 6, 1.5))
BOOM = light((0, 7.4, 3.1), 0, (1, .85, .5), .2, 'POINT')
SPOT = [(-1.9, 1.2), (2.0, 2.0), (-2.4, 3.4), (2.5, 4.4), (-2.0, 6.0), (2.2, 6.8), (-2.6, 8.4), (2.6, 9.2), (-2.1, 10.8), (2.3, 11.8), (-2.5, 13.4), (2.5, 14.6)]
PAIR = [(-1.5, 2.0, 1.3), (-.4, 2.3, -1.3), (.9, 3.4, 1.3), (2.0, 3.6, -1.3), (-2.3, 5.0, 1.3), (-1.2, 5.2, -1.3), (1.2, 6.4, 1.3), (2.3, 6.2, -1.3), (-1.8, 8.0, 1.3), (-.7, 8.2, -1.3), (.6, 9.6, 1.3), (1.7, 9.4, -1.3)]

def plates(k):
    for f in FIGS:
        if f.num: f.plate.scale = (k,) * 3
def infinity(t, g):
    kip.rank('∞'); kip.num.scale = (1.05 + .25 * g + .05 * math.sin(t * 20),) * 3; GL.data.energy = 250 + 900 * g
    for i, o in enumerate(SHARD):
        a = i * 1.1 + t * 2.2; o.location = (.9 * math.cos(a), 3 + .9 * math.sin(a), ((t * 1.3 + i * .31) % 2.8)); o.rotation_euler = (t * 3 + i, t * 2, i); o.scale = (.6 * g,) * 3
def dusk_crowd(t, dark):
    for i, f in enumerate(crowd):
        x, y = SPOT[i]; f.at(x, y, math.atan2(-x, -(8 - y))); f.rank('1' if not dark else ''); f.head.rotation_euler[0] = -.3

def pose(t):
    plates(1); GL.data.energy = STORM.data.energy = BOOM.data.energy = 0; staff.location = (0, 0, -200)
    for o in SHARD: o.scale = (1, 1, 1)
    if t < 16.6: STORM.data.energy = 2500
    if t < 2.7:                                                          # Kip looks up
        kip.at(0, 3, math.pi); kip.head.rotation_euler[0] = -.2; inf = .9 <= t < 1.0 or 1.7 <= t < 1.85 or 2.4 <= t
        kip.rank('∞' if inf else '0'); kip.num.scale = (1 + .2 * inf,) * 3; GL.data.energy = 120 * inf
        shot((.3, 5.5 - t * .1, 1.8), (0, 3, 2.0), 50, 3)
    elif t < 5.8:                                                        # I stopped holding back
        kip.at(0, 3, math.pi); warden.at(0, 8, 0); dusk_crowd(t, False); k = ease(t, 2.9, 5.6)
        inf = int(t * (4 + 10 * k)) % 2 == 0; kip.rank('∞' if inf else '0'); kip.num.scale = (1 + .25 * k,) * 3; GL.data.energy = 300 * k
        kip.armL.rotation_euler[1] = -.5 * k; kip.armR.rotation_euler[1] = .5 * k
        shot((1.2, -2.2 + (t - 2.7) * .25, 1.3), (0, 5.2, 2.1), 30, 3)
        if k > .5: shake(t, .012)
    elif t < 7.3:                                                        # my number flickered
        kip.at(0, 3, math.pi); inf = int(t * 16) % 2 == 0; kip.rank('∞' if inf else '0'); kip.num.scale = (1.25,) * 3; GL.data.energy = 300
        shot((.25, 5.9 - (t - 5.8) * .15, 2.2), (0, 3, 2.33), 58, 3); shake(t, .012)
    elif t < 10.6:                                                       # then it burned
        kip.at(0, 3, math.pi); g = ease(t, 7.5, 8.9); infinity(t, g); kip.armL.rotation_euler[1] = -.9 * g; kip.armR.rotation_euler[1] = .9 * g
        if t < 9.2: shot((.25, 5.6 - (t - 7.3) * .2, 2.15), (0, 3, 2.3), 50, 3)
        else: shot((.5, 6.0 - (t - 9.2) * .2, .6), (0, 3, 2.25), 26, 3)
        shake(t, .015 * g)
    elif t < 13.0:                                                       # the Warden pulls
        warden.at(0, 8, 0); warden.armL.rotation_euler[0] = warden.armR.rotation_euler[0] = -1.5; warden.root.rotation_euler[0] = -.12
        warden.root.location.x = .03 * math.sin(t * 50); kip.at(0, 3, math.pi); infinity(t, 1)
        shot((-1.4, 1.0, 1.5 + (t - 10.6) * .05), (0, 8, 2.3), 34, 3); shake(t, .01)
    elif t < 16.6:                                                       # his counter shakes and shatters
        warden.at(0, 8, 0); warden.armL.rotation_euler[0] = warden.armR.rotation_euler[0] = -1.5; warden.head.rotation_euler[0] = -.3 * ease(t, 14.5, 15.6)
        j = ease(t, 13.1, 15.8); tb = 15.95
        if t < tb:
            warden.num.location.x = .07 * j * math.sin(t * 90); warden.num.location.z = 2.30 + .05 * j * math.sin(t * 71); warden.num.scale = (1 + .2 * j,) * 3
        else:
            u = t - tb; warden.rank(''); warden.plate.scale = (0, 0, 0); BOOM.data.energy = 900 * math.exp(-u * 7)
            for i, o in enumerate(SHARD):
                a = i * 2.4; o.location = (math.cos(a) * 2.6 * u, 7.6 - .6 * u * (i % 3), 3.05 + (math.sin(a) * 2.2 + 1.2) * u - 4.5 * u * u); o.rotation_euler = (u * 9 + i, u * 7, i); o.scale = (1.8,) * 3
        shot((.5, 4.6 + (t - 13.0) * .1, 2.6), (0, 8, 2.95), 50, 3); shake(t, .006 + .02 * j * (t < tb) + .05 * (tb <= t < tb + .3))
    elif t < 19.9:                                                       # every number goes dark
        k = ease(t, 16.9, 19.3); warden.at(0, 8, 0, -.5); warden.rank(''); warden.plate.scale = (0, 0, 0); warden.head.rotation_euler[0] = .5
        kip.at(0, 3, math.pi); kip.rank('')
        for i, f in enumerate(crowd):
            x, y = SPOT[i]; f.at(x, y, math.atan2(-x, -(8 - y))); off = k * 13 > i + 1
            f.rank('' if off else '1'); f.plate.scale = ((1 - ease(t, 16.9 + i * .18 + .25, 16.9 + i * .18 + .7)),) * 3
        kip.plate.scale = (1 - ease(t, 18.6, 19.2),) * 3; STORM.data.energy = 2500 * (1 - k)
        shot((0, -5.0 + (t - 16.6) * .3, 4.6), (0, 7, 1.6), 26, 3)
    elif t < 29.8:                                                       # morning
        plates(0)
        for f in FIGS:
            if f.num: f.rank('')
        tn = ease(t, 20.2, 21.6)
        for i, f in enumerate(crowd):
            x, y, r = PAIR[i]; f.at(x, y + 4 * (t >= 24.4), r * tn); f.head.rotation_euler[0] = -.3 * (1 - tn)
        if t < 22.6: shot((.4, -2.6 + (t - 19.9) * .25, 1.5), (.3, 4, 1.5), 30, 1)
        elif t < 24.4: shot((-.95, -.3 + (t - 22.6) * .12, 1.6), (-.95, 2.15, 1.7), 50, 1)
        else:
            kip.at(.75, 1.6, -.7); vessa.at(-.75, 1.7, .7); tamsin2.at(2.6, 5.5, -.3); staff.location = (3.1, 5.3, 0)
            if t < 27.2:
                vessa.head.rotation_euler[2] = .25; shot((-.2, -2.3 + (t - 24.4) * .15, 1.6), (0, 1.65, 1.6), 38, 1)
            else:
                kip.head.rotation_euler[1] = .12 * ease(t, 27.5, 28.2); kip.head.rotation_euler[0] = -.12 * ease(t, 28.5, 29.0)
                shot((.45, -1.4 + (t - 27.2) * .12, 1.7), (.75, 1.6, 1.78), 52, 1)
    else:                                                                # another town
        u = ease(t, 29.8, 35.5); shot((899.5, -9 + 4 * u, 1.3 + 4.2 * u), (902.5, 44, 9.5 + 1.5 * u), 48 + 30 * u, 4)

run(pose)
