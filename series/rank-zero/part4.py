# Rank Zero, Part 4: "Rank 99 versus rank 0".
# blender -b --factory-startup --python part4.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os
PART, END, SETS = 4, 39.0, {0, 500}
CUTS = [0, 3.3, 5.2, 7.2, 10.5, 13.3, 16.2, 17.45, 18.4, 19.0, 21.1, 23.3, 24.7, 27.3, 30.0, 31.6, 34.7, 35.7, END + 1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
REDL = light((495, -5, 3.5), 0, (1, .12, .1), 4, target=(498.9, -1, 2.2))
HIT = light((0, 4.4, 1.9), 0, (1, .85, .5), .2, 'POINT')
STORM = light((0, 16, 7), 0, (1, .2, .25), 8, target=(0, 4, 1.5))
SPOT = [(-1.9, 1.2), (2.0, 2.0), (-2.4, 3.4), (2.5, 4.4), (-2.0, 6.0), (2.2, 6.8), (-2.6, 8.4), (2.6, 9.2), (-2.1, 10.8), (2.3, 11.8), (-2.5, 13.4), (2.5, 14.6)]

def smeared():
    vessa.rank('91', paint=True); vessa.num.scale = (1.56, 1, .81); vessa.num.location.x = .1; vessa.num.location.z = 2.22
def fly(i, body, a, b, k, size=1.0, m=None):
    o = FLY[i]; o.data.body = body; o.location = [lerp(p, q, k) for p, q in zip(a, b)]; o.location.z += .5 * math.sin(k * math.pi); o.scale = (size,) * 3
    if m: o.data.materials[0] = m
    to_cam(o)
def town(t, wx, wy):
    """The crowd in the street; their numbers drain towards the Warden at (wx, wy)."""
    d = ease(t, 13.5, 19.5)
    for i, f in enumerate(crowd):
        x, y = SPOT[i]; f.at(x, y, math.atan2(wx - x, -(wy - y))); n = max(1, round(int(f.rank0) * (1 - .93 * d)))
        f.rank(str(n)); f.head.rotation_euler[0] = -.3 * min(1, d * 3)
        f.num.scale = (1 + .08 * math.sin(t * 30 + i) * (0 < d < 1),) * 3
        if 0 < d < 1:
            k = ((t - 13.5) * .55 + i * .37) % 1
            fly(i, str(n), (x, y, 2.5 * f.h), (wx, wy, 3.1), k, .8 * (1 - .6 * k), rank_mat(str(n)))

def pose(t):
    hall_lights(0); REDL.data.energy = HIT.data.energy = STORM.data.energy = 0; lantern.location = staff.location = (0, 0, -200); LAN.data.energy = 0
    if t < 10.5:                                                         # the hall
        hall_lights(1); REDL.data.energy = 600
        warden.at(498.9, -1, math.pi / 2); kip.at(501.1, -1, -math.pi / 2); vessa.at(501.9, -.2, -math.pi / 2); smeared()
        warden.armR.rotation_euler[0] = -1.5 * ease(t, 3.6, 4.4)
        if t < 3.3: shot((500, -8.2 + t * .4, 1.7), (500, -1, 2.1), 28, 2)
        elif t < 5.2: shot((501.3, -3.6 + (t - 3.3) * .15, 1.5), (498.9, -1, 2.4), 40, 2)
        elif t < 7.2:
            j = ease(t, 5.3, 6.15)
            if t < 6.15: vessa.num.location.x = .1 + .06 * j * math.sin(t * 80); vessa.num.location.z = 2.22 + .04 * j * math.sin(t * 67)
            else:
                vessa.rank(''); k = ease(t, 6.15, 7.6); fly(0, '91', (501.9, -.25, 2.3), (500.3, -.7, 2.7), k, 1.5, rank_mat('paint'))
            vessa.head.rotation_euler[0] = -.25
            shot((500.3, 1.0, 1.9), (501.9, -.2, 2.1), 44, 2)
            if t >= 6.15 and t < 6.5: shake(t, .03)
        else:
            vessa.rank(''); vessa.head.rotation_euler[0] = .4 * ease(t, 8.6, 9.3); k = ease(t, 7.2, 9.5)
            if t < 9.5: fly(0, '91', (500.8, -.6, 2.6), (498.9, -1, 3.05), k, 1.5 - k, rank_mat('paint'))
            p = math.exp(-max(0, t - 9.5) * 4) * (t >= 9.5); REDL.data.energy = 600 + 5000 * p
            warden.num.scale = (1 + .5 * p,) * 3; warden.armR.rotation_euler[0] = -1.5 * (1 - ease(t, 9.6, 10.2))
            shot((500.4, -6.8 + (t - 7.2) * .15, 1.6), (499.9, -1, 2.3), 30, 2)
            if 9.5 <= t < 9.8: shake(t, .04)
    elif t < 13.3:                                                       # he walks outside
        u = t - 10.5; wy = 13 - u * 1.6; warden.at(0, wy, 0).walk(u * 3.4, .3); town(t, 0, wy); STORM.data.energy = 1500
        shot((.4, 1.5 - u * .3, .8), (0, wy, 2.4), 30, 3)
    elif t < 16.2:                                                       # numbers start falling
        warden.at(0, 7, 0); warden.armL.rotation_euler[0] = warden.armR.rotation_euler[0] = -2.7 * ease(t, 13.3, 13.9)
        town(t, 0, 7); STORM.data.energy = 2500; shot((0, -4.6 + (t - 13.3) * .3, 4.2), (0, 7, 2.0), 28, 3)
        shake(t, .01)
    elif t < 19.0:                                                       # sixty, forty, ten
        f, was, now, tb, x = [(crowd[9], '74', '60', 16.48, -1.2), (crowd[5], '49', '40', 17.52, 1.2), (crowd[3], '36', '10', 18.44, -.6)][(t >= 17.45) + (t >= 18.4)]
        f.at(x, 3, .3 * (1 if x < 0 else -1)); f.rank(now if t >= tb else was); f.head.rotation_euler[0] = -.4
        f.num.scale = (1 + .5 * math.exp(-max(0, t - tb) * 7) * (t >= tb),) * 3; STORM.data.energy = 2500
        if t >= tb: fly(0, was, (x, 3, 2.5 * f.h), (0, 9, 5), ease(t, tb, tb + .7), .7, rank_mat(was))
        shot((x * .6, .4 + (t - CUTS[6 + (t >= 17.45) + (t >= 18.4)]) * .12, 1.75), (x, 3, 2.0), 52, 3)
        if tb <= t < tb + .15: shake(t, .03)
    else:
        STORM.data.energy = 2500; wy = 5
        if t < 21.1:                                                     # never supposed to happen
            town(t, 0, 7); warden.at(0, 7, 0); warden.armL.rotation_euler[0] = warden.armR.rotation_euler[0] = -2.7
            kip.at(.8, -2.4, math.pi); vessa.at(-.9, -3.0, math.pi); vessa.rank('')
            shot((0, -5.9 + (t - 19.0) * .2, 1.6), (0, 5, 2.0), 30, 3)
        elif t < 27.3:                                                   # the hit
            warden.at(0, wy, 0); run = min(1, (t - 21.1) / 1.6); back = ease(t, 23.0, 23.5) * .5
            kip.at(0, -2.6 + run * 6.6 - back, math.pi)
            if run < 1: kip.walk((t - 21.1) * 13, .7)
            kip.armR.rotation_euler[0] = -1.55 * ease(t, 22.55, 22.72) * (1 - .6 * ease(t, 24.9, 25.5)); h = math.exp(-max(0, t - 22.72) * 11) * (t >= 22.72); HIT.data.energy = 3000 * h
            if t < 23.3:
                shot((2.5, -4.0 + (t - 21.1) * 1.6, 1.5), (0, 4.6, 1.8), 30, 3)
                if 22.72 <= t < 23.0: shake(t, .06)
            elif t < 24.7:
                warden.head.rotation_euler[0] = .28; shot((1.9, 2.0 - (t - 23.3) * .08, 2.3), (0, wy, 2.35), 34, 3)
            else:
                warden.head.rotation_euler[0] = .28; warden.armR.rotation_euler[0] = -1.1 * ease(t, 24.9, 25.4); kip.head.rotation_euler[0] = -.4 + .75 * ease(t, 26.6, 27.2)
                shot((-1.0, 2.5, 1.15 + (t - 24.7) * .04), (.1, wy, 2.65), 26, 3)
        elif t < 30.0:                                                   # and I believed him
            kip.at(0, 3.5, math.pi); kip.head.rotation_euler[0] = .35; k = ease(t, 27.5, 29.6); kip.num.scale = (1 - .45 * k,) * 3
            shot((.4, 6.2 - (t - 27.3) * .12, 1.7), (0, 3.5, 1.85), 50, 3)
        elif t < 35.7:                                                   # the lamp keeper
            staff.location = (-2.9, 1.25, 0)
            if t < 31.6:
                tamsin.at(-2.4, 1.5, .25); tamsin.armL.rotation_euler[0] = tamsin.armR.rotation_euler[0] = -2.6 * ease(t, 30.8, 31.5)
                shot((-1.5, -2.0 + (t - 30.0) * .2, 1.5), (-2.4, 1.5, 1.6), 44, 3)
            else:
                tamsin2.at(-2.4, 1.5, .25); on = t >= 33.95; tamsin2.rank('0' if on else '')
                tamsin2.num.scale = (1 + .6 * math.exp(-max(0, t - 33.95) * 5) * on,) * 3
                tamsin2.armL.rotation_euler[0] = tamsin2.armR.rotation_euler[0] = -2.6 * (1 - ease(t, 31.6, 32.1))
                if t < 34.7: shot((-1.7, -1.5 + (t - 31.6) * .12, 1.75), (-2.4, 1.5, 1.95), 46, 3)
                else: shot((-1.9, -1.1, 1.75), (-2.4, 1.5, 1.9), 52, 3)
        else:                                                            # Kip looks up
            kip.at(0, 3.5, math.pi); kip.head.rotation_euler[0] = .35 - .55 * ease(t, 35.9, 36.8)
            inf = 37.4 <= t < 37.52 or 37.9 <= t < 38.1 or 38.45 <= t
            kip.rank('∞' if inf else '0'); kip.num.scale = (.55 + .45 * ease(t, 36.2, 37.2) + .25 * inf,) * 3
            shot((.3, 5.9 - (t - 35.7) * .1, 1.8), (0, 3.5, 2.0), 50, 3)

run(pose)
