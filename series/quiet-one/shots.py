# Shared start of Parts 2 to 5: loads the beats, the city and the set pieces, and holds the small helpers for shots.
HERE_ = os.path.dirname(os.path.abspath(__file__)); _R = lambda n: open(os.path.join(HERE_, n), encoding='utf-8').read(); sys.path.insert(0, HERE_)
Q = {'__file__': os.path.join(HERE_, f'beats{PART}.py')}; exec(_R(f'beats{PART}.py'), Q); q, qe = Q['at'], Q['end']
exec(_R('city.py')); exec(_R('set2.py')); CUTS = list(Q['CUTS'])
SHOTS = {}
def S(p):
    def d(f): SHOTS[Q['SH'].index(p)] = f; return f
    return d
def crowd(t, pts, faces):
    for i, (c, (x, y, r_)) in enumerate(zip(folk, pts)): c.at(x, y, r_).f(faces[i % len(faces)]).idle(t)
def litter(n, c, sx=3, sy=3, seed=6):                                      # broken glass on the snow
    r = random.Random(seed)
    for o in GL[:n]: x, y = c[0] + r.uniform(-sx, sx), c[1] + r.uniform(-sy, sy); o.location = (x, y, ground(x, y) + .03); o.rotation_euler = (pi / 2 + r.uniform(-.25, .25), 0, r.uniform(0, 6)); o.scale = (r.uniform(.22, .6),) * 3
def dark(k=.15): WIN.inputs['Emission Strength'].default_value = k; lamps(.3)
def hold(f, x=.30, e=1.05): f.arm('L', x, 0, e, .46).arm('R', x, 0, e, .46)   # both hands on the slate
BY = 2.0                                                                    # the bell stands here
def little(f, k=.62): f.root.scale = (k,) * 3
# Thin rings, few at a time: wide ones cover the picture, hide the face and flash (up to 21 swings in a second).
bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.042, major_segments=96, minor_segments=10, location=(0, 0, -900)); _thin = bpy.context.object; _thin.data.materials.append(WS); HIDE.append(_thin)
for o in SR_: o.data = _thin.data
def shout(t, t0, p, ang, n=6, i0=0, v=1.6, g=2.0, r0=.5, al=.14, life=.8, gap=.24): WSX.inputs[0].default_value = al * .75; wave(t, t0, p, ang, 's', i0, min(n, 4), v, g, life, r0, max(gap, .36))
def holler(c, t, i=0): c.lean(-.06 + .10 * math.sin(t * 9 + i)); c.nod(-.12 + .08 * math.sin(t * 13 + i)); c.root.location.z += .03 * abs(math.sin(t * 9 + i)); return c
def cup(c): return c.arm('L', 1.95, -.22, 1.5).arm('R', 1.95, -.22, 1.5)           # hands around the mouth
def throat(c): return c.arm('L', 1.15, 0, 1.75, .62).arm('R', 1.15, 0, 1.75, .62)

def pose(t):
    i = max(k for k in range(len(Q['SH'])) if CUTS[k] <= t + 1e-6); SHOTS[i](t, t - CUTS[i], CUTS[i + 1] - CUTS[i])
