# Rank Zero, Part 2: "The test that only a zero can fail".
# blender -b --factory-startup --python part2.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os
PART, END, SETS = 2, 42.0, {400, 500, 600, 700}
CUTS = [0, 2.0, 4.2, 9.9, 12.5, 14.1, 17.5, 18.6, 21.5, 24.0, 26.3, 29.5, 32.4, 34.1, 36.2, END + 1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())

YARD = [(-2.6, .6), (2.7, .4), (-3.6, 1.8), (3.5, 1.7), (-2.9, 3.0), (3.0, 3.1), (-4.6, .2), (4.7, .5), (-4.4, 3.2), (4.5, 3.0), (-1.9, -3.9), (2.1, -4.3)]
def yard(t, laugh=0, skip=()):
    for i, f in enumerate(crowd):
        if i in skip: continue
        x, y = YARD[i]; f.at(600 + x, y, math.atan2(-x, 2.2 - y) if y > -2 else math.pi)
        f.head.rotation_euler[0] = -.25 - .3 * laugh
        f.root.location.z += laugh * .09 * abs(math.sin(t * 13 + i * 1.3))
        f.armL.rotation_euler[0] = f.armR.rotation_euler[0] = -laugh * (.5 + .4 * math.sin(t * 13 + i))

def punch(f, t, t_hit):
    f.armR.rotation_euler[0] = -1.55 * ease(t, t_hit - .22, t_hit) * (1 - .8 * ease(t, t_hit + .25, t_hit + .7))
    f.root.location.y += .18 * ease(t, t_hit - .22, t_hit) * (1 - ease(t, t_hit + .25, t_hit + .7))

def pose(t):
    staff.location = lantern.location = (0, 0, -200); disp.data.body = ''; disp.scale = (1, 1, 1); CGL.data.energy = 0; hall_lights(0); LAN.data.energy = 0
    for sg in CRACK: sg.location.z = sg['z'] - 300
    door7.rotation_euler = (0, 0, 0); WARM7.data.energy = 0
    if t < 9.9:                                                          # Kip and the lamp keeper
        kip.at(400.4, 0, .0 if t < 2.0 or t >= 4.2 else .9); tamsin.at(401.85, 0, -.9); staff.location = (402.3, -.25, 0)
        tamsin.head.rotation_euler[0] = -.1
        if t < 2.0:
            kip.head.rotation_euler[0] = .25 * (1 - ease(t, .3, 1.2)); shot((400.4, -4.3 + t * .15, 1.7), (400.4, 0, 1.9), 44, 0)
        elif t < 4.2:
            kip.head.rotation_euler[0] = -.15; tamsin.armL.rotation_euler[0] = -.9 * ease(t, 2.6, 3.2)
            shot((401.15, -5.4 + (t - 2.0) * .2, 1.5), (401.15, 0, 1.6), 36, 0)
        else:
            n = '0' if t < 4.5 else '97' if t < 5.1 else '98' if t < 5.9 else '99' if t < 9.0 else '0'
            if 4.5 <= t < 4.62 or 5.1 <= t < 5.18 or 5.9 <= t < 5.98: n = ''
            kip.rank(n); kip.head.rotation_euler[0] = -.35 * ease(t, 4.3, 5.0)
            j = ease(t, 7.2, 8.9) * (t < 9.0)
            kip.num.scale = (1 + .12 * j * math.sin(t * 70) + .35 * math.exp(-max(0, t - 9.0) * 6) * (t >= 9.0),) * 3
            kip.num.location.x = .05 * j * math.sin(t * 91)
            shot((400.4, -4.0 + (t - 4.2) * .12, 1.95), (400.4, 0, 2.1), 50, 0)
            if 9.0 <= t < 9.25: shake(t, .03)
    elif t < 12.5:                                                       # "you vanish"
        tamsin.at(400.3, 0, -.2); staff.location = (400.8, -.12, 0); tamsin.head.rotation_euler[0] = -.12
        tamsin.head.rotation_euler[2] = .15 * math.sin((t - 9.9) * 1.2)
        shot((400.2, -3.0 + (t - 9.9) * .12, 1.45), (400.3, 0, 1.55), 55, 0)
    elif t < 14.1:                                                       # the Warden
        hall_lights(.1); warden.at(500, .8, 0); warden.head.rotation_euler[0] = .12
        shot((500, -4.8 + (t - 12.5) * .5, .85), (500, .8, 2.3), 30, 2)
    elif t < 17.5:                                                       # into the yard
        u = t - 14.1; yard(t); kip.at(600, -5.6 + u * 1.15, math.pi).walk(u * 7, .45)
        shot((600, -9.2 + u * .25, 2.3), (600, 2, 2.3), 30, 1)
    elif t < 18.6:                                                       # "Lose."
        yard(t); kip.at(600, -1.6, 0); kip.head.rotation_euler[0] = .2 * (1 - ease(t, 17.6, 18.0))
        shot((600.4, -4.6 + (t - 17.5) * .15, 1.7), (600, -1.6, 1.9), 48, 1)
    elif t < 21.5:                                                       # how the stone works
        yard(t, skip=(2, 10, 11)); f = crowd[2]; f.at(600, .85, math.pi); punch(f, t, 19.9)
        kip.at(600 + 1.7, -1.5, math.pi)
        if t >= 19.9: disp.data.body = '58'; disp.data.materials[0] = rank_mat('58'); CGL.data.energy = 60 * math.exp(-(t - 19.9) * 5)
        shot((600 - 2.9, -6.4 + (t - 18.6) * .15, 1.8), (600, 2, 2.5), 32, 1)
        if 19.9 <= t < 20.1: shake(t, .02)
    elif t < 24.0:                                                       # Vessa hits it
        yard(t, skip=(10, 11)); vessa.at(600, .85, math.pi); punch(vessa, t, 22.25); kip.at(600 - 1.7, -1.5, math.pi)
        if t >= 22.25:
            disp.data.body = '91'; disp.data.materials[0] = rank_mat('91'); disp.scale = (1 + .5 * math.exp(-(t - 22.25) * 6),) * 3
            CGL.data.energy = 400 * math.exp(-(t - 22.25) * 4)
        shot((600 + 2.9, -6.4 + (t - 21.5) * .15, 1.8), (600, 2, 2.5), 32, 1)
        if 22.25 <= t < 22.55: shake(t, .05)
    elif t < 26.3:                                                       # one finger
        yard(t); disp.scale = (1, 1, 1); kip.at(600, .95, math.pi); kip.armR.rotation_euler[0] = -1.5 * ease(t, 24.0, 24.45)
        kip.head.rotation_euler[0] = -.1; vessa.at(602.4, 0, math.radians(-120))
        shot((597.9 + (t - 24.0) * .1, -.1, 1.5), (599.75, 1.45, 1.45), 44, 1)
    elif t < 29.5:                                                       # nothing; everyone laughs
        lg = ease(t, 28.2, 28.6); yard(t, lg); kip.at(598.9, .5, .5); kip.head.rotation_euler[0] = .35 * ease(t, 27.4, 28.2)
        vessa.at(602.4, 0, math.radians(-120)); vessa.head.rotation_euler[0] = -.2 * lg
        disp.data.body = '- -'; disp.data.materials[0] = rank_mat('x')
        shot((600, -8.0 + (t - 26.3) * .2, 1.9), (600, 2, 2.6), 30, 1)
    elif t < 32.4:                                                       # the crack
        k = ease(t, 30.35, 31.9); disp.data.body = '- -'; disp.data.materials[0] = rank_mat('x')
        for i, sg in enumerate(CRACK):
            if i < k * 12: sg.location.z = sg['z']
        CGL.data.energy = 50 * k
        shot((600.25, -2.4 + (t - 29.5) * .12, 2.1), (600, 1.7, 2.25), 36, 1)
        if 30.35 <= t < 32.0: shake(t, .012 + .02 * (t < 30.6))
    elif t < 34.1:                                                       # only Vessa saw
        for sg in CRACK: sg.location.z = sg['z']
        CGL.data.energy = 50; yard(t, 1); kip.at(598.9, .5, .5); kip.head.rotation_euler[0] = .35
        vessa.at(602.4, 0, math.radians(-120)); vessa.head.rotation_euler[2] = .45 * ease(t, 33.0, 33.6); vessa.head.rotation_euler[0] = .08
        shot((600.7 + (t - 32.4) * .1, 1.5, 1.7), (602.4, 0, 1.9), 50, 1)
    else:                                                                # at my door
        WARM7.data.energy = 140; d = ease(t, 34.3, 35.0); door7.rotation_euler = (0, 0, -1.95 * d)
        kip.at(700 - .25, -1.9, math.pi); vessa.at(700, 1.15, 0); vessa.head.rotation_euler[0] = .08
        if t < 36.2: shot((700.6, -5.0 + (t - 34.1) * .2, 1.75), (700, 1.15, 1.5), 30, 0)
        else:
            if (38.95 <= t < 39.15) or (39.45 <= t < 41.3): vessa.rank('0'); vessa.num.scale = (1.15,) * 3
            vessa.head.rotation_euler[0] = .08 - .14 * ease(t, 38.4, 39.0)
            shot((700.1, -1.5 + (t - 36.2) * .06, 1.65), (700, 1.15, 1.95), 40, 0)

run(pose, [(400, 0, 12.5), (700, 34.1, END + 1)])
