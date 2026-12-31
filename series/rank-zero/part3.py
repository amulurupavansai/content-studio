# Rank Zero, Part 3: "My rival's number is a lie".
# blender -b --factory-startup --python part3.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
import os
PART, END, SETS = 3, 37.0, {500, 700}
CUTS = [0, 2.3, 4.4, 6.2, 7.6, 10.2, 13.3, 16.0, 18.5, 22.1, 25.8, 28.6, 30.5, 32.2, 33.3, END + 1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
REDL = light((500, -10, 3.5), 0, (1, .12, .1), 4, target=(500, -4, 2.2))
TGL = light((500, 3.6, 2.68), 0, (1, .8, .3), .1, 'POINT')

def smeared(k=1):
    vessa.rank('91', paint=True); vessa.num.scale = (1 + .35 * k, 1, 1 - .12 * k); vessa.num.location.x = .06 * k; vessa.num.location.z = 2.30 - .05 * k

def pose(t):
    lantern.location = (0, 0, -200); LAN.data.energy = 0; hall_lights(0); REDL.data.energy = 0; TGL.data.energy = 0
    door7.rotation_euler = (0, 0, -1.95); WARM7.data.energy = 0
    if t < 13.3:                                                         # inside Kip's doorway
        WARM7.data.energy = 140; kip.at(699.2, -2.6, .75); vessa.at(700.7, -1.6, -.75)
        if t < 2.3:                                                      # her number
            vessa.num.scale = (1 + .04 * math.sin(t * 9),) * 3
            shot((700.1, -4.5 + t * .2, 1.75), (700.7, -1.6, 1.9), 46, 0)
        elif t < 4.4:                                                    # the sleeve
            u = ease(t, 2.5, 3.0); w = ease(t, 3.0, 4.3)
            vessa.armR.rotation_euler[0] = -2.9 * u; vessa.armR.rotation_euler[1] = .35 * math.sin(t * 16) * u
            if t > 3.2: smeared(w)
            shot((699.95, -6.2 + (t - 2.3) * .15, 1.6), (699.95, -2.1, 1.55), 34, 0)
        elif t < 6.2:                                                    # smeared
            k = ease(t, 4.4, 5.6); smeared(1 + .6 * k); vessa.head.rotation_euler[0] = .1
            shot((700.3, -4.0 + (t - 4.4) * .1, 2.0), (700.7, -1.6, 2.15), 60, 0)
        elif t < 7.6:                                                    # Kip
            smeared(1.6); kip.head.rotation_euler[0] = -.18
            shot((699.7, -5.2 + (t - 6.2) * .12, 1.7), (699.2, -2.6, 1.9), 55, 0)
        elif t < 10.2:                                                   # "the Warden took my real one"
            smeared(1.6); vessa.head.rotation_euler[0] = .22 * ease(t, 7.7, 8.6)
            shot((700.2, -4.2 + (t - 7.6) * .1, 1.6), (700.7, -1.6, 1.75), 55, 0)
        else:                                                            # "every zero has vanished"
            smeared(1.6); kip.head.rotation_euler[0] = -.3
            on = not (11.2 <= t < 11.32 or 11.75 <= t < 11.95 or 12.25 <= t < 12.9)
            kip.num.scale = ((1.0 if on else 0.0),) * 3
            shot((699.6, -5.6 + (t - 10.2) * .12, 1.9), (699.2, -2.6, 2.05), 50, 0)
    elif t < 28.6:                                                       # the record hall
        smeared(1.6)
        if t < 16.0:                                                     # sneaking in
            u = t - 13.3; kip.at(499.5, -6.5 + u * 1.5, math.pi).walk(u * 6, .35); vessa.at(500.6, -7.3 + u * 1.5, math.pi).walk(u * 6 + 1, .35)
            lantern.location = (499.05, -6.3 + u * 1.5, 1.05); LAN.data.energy = 160
            shot((502.2, -.6 - u * .2, 1.35), (500, -5.6 + u * 1.5, 1.55), 30, 2)
        elif t < 18.5:                                                   # one wall
            kip.at(499.4, 2.1, math.pi); vessa.at(500.7, 2.3, math.pi); kip.head.rotation_euler[0] = vessa.head.rotation_euler[0] = -.35
            kip.armR.rotation_euler[0] = -1.9; lantern.location = (498.95, 2.35, 2.15); LAN.data.energy = 140
            shot((500, -3.2 + (t - 16.0) * .3, 1.2), (500, 4.4, 2.4 + (t - 16.0) * .5), 26, 2)
        elif t < 22.1:                                                   # every one a zero
            u = (t - 18.5) / 3.6; x = 497.2 + u * 5
            lantern.location = (x - .2, 2.9, 2.3 + .4 * u); LAN.data.energy = 60
            shot((x, 2.6, 2.1 + .5 * u), (x + .5, 4.45, 2.15 + .5 * u), 32, 2)
        elif t < 25.8:                                                   # except one
            k = ease(t, 22.1, 25.4); lantern.location = (500.6, 2.2 + k, 2.9); LAN.data.energy = 30; TGL.data.energy = 4 + 22 * ease(t, 23.4, 24.2)
            shot((500, 1.4 + k * 1.6, 2.68), (500, 4.44, 2.68), 40, 2)
        else:                                                            # every light comes on
            k = ease(t, 26.45, 26.6); hall_lights(k); tn = ease(t, 27.4, 28.2)
            kip.at(499.4, 2.1, math.pi * (1 - tn)); vessa.at(500.7, 2.3, math.pi * (1 + tn)); kip.armR.rotation_euler[0] = -1.9 * (1 - tn)
            lantern.location = (498.95, 2.35 - tn * .3, 2.15 - tn * 1.0); LAN.data.energy = 90 * (1 - k)
            shot((500, -4.6, 3.2), (500, 3, 2.6), 24, 2)
            if 26.45 <= t < 26.8: shake(t, .04)
    else:                                                                # the Warden
        hall_lights(1); smeared(1.6); kip.at(499.2, 2.1, 0); vessa.at(500.8, 2.3, 0); REDL.data.energy = 500
        w = t - 28.6; warden.at(500, -8 + min(w, 5) * .75, math.pi).walk(w * 3.2, .3 if w < 5 else 0)
        if t < 30.5: shot((500, 4.0, 2.1), (500, -6, 2.3), 30, 2)
        elif t < 32.2: shot((500.9, -1.6 - (t - 30.5) * .2, .9), (500, -6.3, 2.75), 40, 2)
        elif t < 33.3:
            warden.head.rotation_euler[0] = .2 * ease(t, 32.3, 32.9)
            shot((500.5, -1.7 - (t - 32.2) * .15, 2.3), (500, warden.root.location.y, 2.5), 45, 2)
        else:
            warden.armR.rotation_euler[0] = -1.6 * ease(t, 33.4, 34.0); REDL.data.energy = 500 + 2500 * ease(t, 33.6, 35.5)
            kip.head.rotation_euler[0] = vessa.head.rotation_euler[0] = -.15
            shot((500, 4.3 - (t - 33.3) * .1, 2.0), (500, -5, 2.5), 30, 2)
            if t > 34.2: shake(t, .012)

run(pose, [(700, 0, 13.3)])
