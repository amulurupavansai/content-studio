"""The cast as simple 3D figures built from primitives, with named poses.

Each build_* returns a dict: {"root": object, "joints": {name: object}, "rest": {...}}.
Characters face the camera (-Y). Units are metres; feet are at z = 0.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motion import mouth_open  # noqa: E402

SKIN = (0.82, 0.58, 0.40)
HAIR = (0.03, 0.025, 0.025)
TEAL = (0.12, 0.65, 0.63)
ORANGE = (0.95, 0.55, 0.16)
YELLOW = (1.0, 0.82, 0.25)
RED = (0.84, 0.27, 0.25)
WHITE = (0.95, 0.95, 0.95)
BLUE = (0.31, 0.70, 0.91)
NAVY = (0.03, 0.05, 0.10)
DARK = (0.08, 0.08, 0.10)

_mats = {}


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def mat(color, emit=0.0, rough=0.65):
    key = (tuple(round(c, 3) for c in color), emit, rough)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new("m%d" % len(_mats))
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    color = tuple(_lin(c) for c in color)   # colours above are written as sRGB
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


def _finish(ob, color, parent, emit=0.0):
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat(color, emit))
    if parent is not None:
        ob.parent = parent
    return ob


def sphere(loc, r, color, parent=None, scale=(1, 1, 1), emit=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    ob = bpy.context.object
    ob.scale = scale
    return _finish(ob, color, parent, emit)


def cyl(loc, r, depth, color, parent=None, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=32)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=32)
    return _finish(bpy.context.object, color, parent)


def torus(loc, major, minor, color, parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=48, minor_segments=16)
    ob = bpy.context.object
    ob.scale = scale
    return _finish(ob, color, parent)


def empty(loc, parent=None, name="joint"):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.empty_display_size = 0.05
    if parent is not None:
        ob.parent = parent
    return ob


def _arm(root, side, sleeve, skin):
    """Shoulder and elbow joints. side is -1 or +1 along x."""
    shoulder = empty((side * 0.19, 0, 0.76), root, "shoulder")
    sphere((0, 0, 0), 0.075, sleeve, shoulder)
    cyl((0, 0, -0.09), 0.045, 0.18, skin, shoulder)
    elbow = empty((0, 0, -0.18), shoulder, "elbow")
    sphere((0, 0, 0), 0.046, skin, elbow)
    cyl((0, 0, -0.08), 0.042, 0.16, skin, elbow)
    sphere((0, 0, -0.18), 0.06, skin, elbow)
    return shoulder, elbow


def build_anu():
    root = empty((0, 0, 0), None, "anu")
    for s in (-1, 1):
        cyl((s * 0.08, 0, 0.24), 0.06, 0.40, ORANGE, root)
        sphere((s * 0.08, -0.04, 0.04), 0.075, RED, root, scale=(1, 1.5, 0.5))
    cyl((0, 0, 0.60), 0.27, 0.44, TEAL, root, r2=0.14)          # kurta
    sphere((0, 0, 0.80), 0.145, TEAL, root, scale=(1, 0.9, 0.6))  # shoulders
    cyl((0, 0, 0.86), 0.05, 0.08, SKIN, root)                     # neck
    head = empty((0, 0, 1.10), root, "head")
    sphere((0, 0, 0), 0.27, SKIN, head, scale=(1, 0.95, 0.95))
    sphere((0, 0.045, 0.035), 0.285, HAIR, head, scale=(1.02, 0.95, 0.97))   # hair cap
    sphere((0, -0.14, 0.20), 0.14, HAIR, head, scale=(1.5, 0.8, 0.45))       # fringe
    for s in (-1, 1):
        sphere((s * 0.265, 0.0, -0.02), 0.045, SKIN, head)                   # ears
        sphere((s * 0.30, 0.03, -0.10), 0.03, YELLOW, head, scale=(1.6, 1, 1))  # ribbon
        for i in range(3):
            sphere((s * (0.31 + 0.01 * i), 0.03, -0.17 - 0.075 * i), 0.055 - 0.006 * i, HAIR, head)
        sphere((s * 0.10, -0.225, 0.02), 0.062, WHITE, head, scale=(1, 0.45, 1.1))
        sphere((s * 0.10, -0.25, 0.02), 0.04, (0.16, 0.08, 0.04), head, scale=(1, 0.4, 1.1))
        sphere((s * 0.10, -0.262, 0.02), 0.022, DARK, head, scale=(1, 0.4, 1))
        sphere((s * 0.088, -0.27, 0.036), 0.009, WHITE, head, emit=1.0)
        sphere((s * 0.10, -0.228, 0.135), 0.032, HAIR, head, scale=(1.5, 0.4, 0.2)).rotation_euler = (0, s * 0.25, 0)  # brow
        sphere((s * 0.165, -0.195, -0.07), 0.04, (0.88, 0.55, 0.42), head, scale=(1, 0.3, 0.7))  # cheek
    sphere((0, -0.265, -0.04), 0.022, (0.74, 0.50, 0.33), head)                # nose
    mouth = sphere((0, -0.245, -0.115), 0.042, (0.45, 0.10, 0.10), head, scale=(1.3, 0.35, 0.32))
    ls, le = _arm(root, -1, TEAL, SKIN)
    rs, re = _arm(root, 1, TEAL, SKIN)
    return {"root": root, "joints": {"head": head, "mouth": mouth, "ls": ls, "le": le, "rs": rs, "re": re},
            "mouth_rest": tuple(mouth.scale)}


def build_shunya():
    root = empty((0, 0, 0), None, "shunya")
    body = empty((0, 0, 0.72), root, "body")
    torus((0, 0, 0), 0.30, 0.085, BLUE, body, rot=(math.pi / 2, 0, 0), scale=(1, 1.28, 1))
    torus((0, -0.03, 0), 0.225, 0.022, WHITE, body, rot=(math.pi / 2, 0, 0), scale=(1, 1.32, 1))
    face = empty((0, 0, 0), body, "head")
    sphere((0, 0, 0), 0.20, NAVY, face, scale=(1, 0.55, 1.15))
    for s in (-1, 1):
        sphere((s * 0.06, -0.105, 0.035), 0.022, YELLOW, face, scale=(1, 0.5, 1.5), emit=3.0)
    mouth = sphere((0, -0.108, -0.055), 0.03, YELLOW, face, scale=(1.5, 0.4, 0.3), emit=3.0)
    cyl((0, 0, 0.47), 0.012, 0.16, NAVY, body)
    sphere((0, 0, 0.57), 0.04, YELLOW, body, emit=4.0)
    cyl((0, 0, -0.52), 0.035, 0.10, NAVY, body)
    sphere((0, 0, -0.62), 0.10, DARK, body, scale=(0.55, 1, 1))
    joints = {"head": face, "mouth": mouth, "body": body}
    for s, name in ((-1, "l"), (1, "r")):
        sh = empty((s * 0.36, 0, 0.0), body, "shoulder")
        sphere((0, 0, 0), 0.05, BLUE, sh)
        cyl((0, 0, -0.10), 0.035, 0.20, BLUE, sh)
        cyl((0, 0, -0.19), 0.04, 0.035, WHITE, sh)
        sphere((0, 0, -0.26), 0.07, BLUE, sh)
        joints[name + "s"] = sh
    return {"root": root, "joints": joints, "mouth_rest": tuple(mouth.scale)}


PURPLE = (0.48, 0.31, 0.65)
DENIM = (0.24, 0.44, 0.64)
KRED = (0.84, 0.27, 0.25)
KNAVY = (0.14, 0.22, 0.36)


def _face(head, brow=0.032, glasses=False):
    """Eyes, brows, cheeks, nose and mouth on a head of radius about 0.27. Returns the mouth."""
    for s in (-1, 1):
        sphere((s * 0.265, 0.0, -0.02), 0.045, SKIN, head)
        sphere((s * 0.10, -0.225, 0.02), 0.062, WHITE, head, scale=(1, 0.45, 1.1))
        sphere((s * 0.10, -0.25, 0.02), 0.04, (0.16, 0.08, 0.04), head, scale=(1, 0.4, 1.1))
        sphere((s * 0.10, -0.262, 0.02), 0.022, DARK, head, scale=(1, 0.4, 1))
        sphere((s * 0.088, -0.27, 0.036), 0.009, WHITE, head, emit=1.0)
        sphere((s * 0.10, -0.228, 0.135), brow, HAIR, head, scale=(1.5, 0.4, 0.22)).rotation_euler = (0, s * 0.25, 0)
        sphere((s * 0.165, -0.195, -0.07), 0.04, (0.88, 0.55, 0.42), head, scale=(1, 0.3, 0.7))
        if glasses:
            torus((s * 0.10, -0.275, 0.02), 0.075, 0.009, DARK, head, rot=(math.pi / 2, 0, 0))
    if glasses:
        cyl((0, -0.275, 0.03), 0.008, 0.05, DARK, head, rot=(0, math.pi / 2, 0))
    sphere((0, -0.265, -0.04), 0.022, (0.74, 0.50, 0.33), head)
    return sphere((0, -0.245, -0.115), 0.042, (0.45, 0.10, 0.10), head, scale=(1.3, 0.35, 0.32))


def build_kabir():
    root = empty((0, 0, 0), None, "kabir")
    for s in (-1, 1):
        cyl((s * 0.085, 0, 0.17), 0.055, 0.26, SKIN, root)                     # legs
        cyl((s * 0.085, 0, 0.37), 0.085, 0.20, KNAVY, root)                    # shorts
        sphere((s * 0.085, -0.04, 0.04), 0.08, WHITE, root, scale=(1, 1.5, 0.55))  # sneakers
    cyl((0, 0, 0.62), 0.19, 0.36, KRED, root, r2=0.16)                         # T-shirt
    cyl((0, 0, 0.66), 0.186, 0.05, WHITE, root, r2=0.178)                      # chest stripe
    sphere((0, 0, 0.80), 0.15, KRED, root, scale=(1, 0.9, 0.6))
    cyl((0, 0, 0.86), 0.05, 0.08, SKIN, root)
    head = empty((0, 0, 1.10), root, "head")
    sphere((0, 0, 0), 0.27, SKIN, head, scale=(1, 0.95, 0.95))
    sphere((0, 0.05, 0.05), 0.275, HAIR, head, scale=(1.0, 0.93, 0.93))        # hair cap
    for i in range(7):                                                         # spikes
        a = (i - 3) * 0.33
        spike = cyl((0.20 * math.sin(a), -0.05, 0.27 + 0.05 * math.cos(a)), 0.07, 0.17, HAIR, head, r2=0.0)
        spike.rotation_euler = (-0.35, a * 0.9, 0)
    mouth = _face(head, brow=0.045)
    ls, le = _arm(root, -1, KRED, SKIN)
    rs, re = _arm(root, 1, KRED, SKIN)
    return {"root": root, "joints": {"head": head, "mouth": mouth, "ls": ls, "le": le, "rs": rs, "re": re},
            "mouth_rest": tuple(mouth.scale)}


def build_meera():
    root = empty((0, 0, 0), None, "meera")
    for s in (-1, 1):
        cyl((s * 0.075, 0, 0.26), 0.055, 0.46, DENIM, root)                    # jeans
        sphere((s * 0.075, -0.04, 0.04), 0.07, (0.85, 0.82, 0.78), root, scale=(1, 1.5, 0.5))
    cyl((0, 0, 0.62), 0.20, 0.44, PURPLE, root, r2=0.13)                       # kurta
    sphere((0, 0, 0.82), 0.135, PURPLE, root, scale=(1, 0.9, 0.6))
    cyl((0, 0, 0.88), 0.045, 0.08, SKIN, root)
    head = empty((0, 0, 1.12), root, "head")
    head.scale = (0.9, 0.9, 0.9)
    sphere((0, 0, 0), 0.27, SKIN, head, scale=(1, 0.95, 0.98))
    sphere((0, 0.05, 0.04), 0.285, HAIR, head, scale=(1.02, 0.95, 0.97))       # hair
    for s in (-1, 1):                                                          # hair falling beside the face
        sphere((s * 0.245, 0.03, -0.10), 0.075, HAIR, head, scale=(0.6, 1, 2.0))
        sphere((s * 0.13, -0.17, 0.215), 0.11, HAIR, head, scale=(1.2, 0.6, 0.45)).rotation_euler = (0, s * 0.5, 0)
    sphere((0, 0.24, 0.12), 0.06, YELLOW, head)                                # hair tie
    for i in range(6):                                                         # ponytail, swung to one side so it shows
        sphere((0.20 + 0.035 * i, 0.20, 0.05 - 0.085 * i), 0.08 - 0.008 * i, HAIR, head)
    mouth = _face(head, glasses=True)
    ls, le = _arm(root, -1, PURPLE, SKIN)
    rs, re = _arm(root, 1, PURPLE, SKIN)
    return {"root": root, "joints": {"head": head, "mouth": mouth, "ls": ls, "le": le, "rs": rs, "re": re},
            "mouth_rest": tuple(mouth.scale)}


BUILDERS = {"anu": build_anu, "shunya": build_shunya, "kabir": build_kabir, "meera": build_meera}

D = math.radians
# pose -> joint -> Euler XYZ in degrees. Missing joints stay at rest.
# Arms hang along -Z. Negative X swings an arm toward the camera; Y lifts it sideways.
POSES = {
    "anu": {
        "rest": {"ls": (0, 8, 0), "rs": (0, -8, 0)},
        "wonder": {"head": (-12, 0, 10), "rs": (-55, -20, 0), "re": (-120, 0, 0), "ls": (-25, -35, 0), "le": (-80, 0, 0)},
        "count": {"head": (6, 0, -8), "rs": (-50, -15, 0), "re": (-100, 0, 0), "ls": (-45, 20, 0), "le": (-70, 0, 0)},
        "cheer": {"head": (-8, 0, 0), "ls": (0, 150, 0), "rs": (0, -150, 0), "mouth": "open"},
    },
    "kabir": {
        "rest": {"ls": (0, 8, 0), "rs": (0, -8, 0)},
        "boast": {"head": (-14, 0, 0), "ls": (0, 45, 0), "le": (0, -110, 0), "rs": (0, -45, 0), "re": (0, 110, 0)},
        "oops": {"head": (10, 0, 12), "rs": (0, -165, 0), "re": (0, -120, 0), "ls": (0, 12, 0), "mouth": "open"},
        "think": {"head": (4, 0, -10), "ls": (-50, -30, 0), "le": (-95, 0, 0), "rs": (-50, 30, 0), "re": (-95, 0, 0)},
        "count": {"head": (10, 0, -6), "rs": (-70, -10, 0), "re": (-40, 0, 0), "ls": (0, 10, 0)},
        "cheer": {"head": (-8, 0, 0), "ls": (0, 150, 0), "rs": (0, -150, 0), "mouth": "open"},
    },
    "meera": {
        "rest": {"ls": (0, 8, 0), "rs": (0, -8, 0)},
        "explain": {"head": (0, 0, -6), "rs": (-60, -25, 0), "re": (-50, 0, 0), "ls": (0, 10, 0)},
        "hint": {"head": (-4, 0, 8), "rs": (-30, -20, 0), "re": (-140, 0, 0), "ls": (0, 10, 0)},
        "proud": {"head": (-6, 0, 0), "rs": (-80, -15, 0), "re": (-60, 0, 0), "ls": (0, 10, 0), "mouth": "open"},
    },
    "shunya": {
        "rest": {"ls": (0, 25, 0), "rs": (0, -25, 0)},
        "roll": {"body": (0, -14, 0), "ls": (40, 30, 0), "rs": (40, -30, 0)},
        "point": {"body": (0, 6, 0), "ls": (0, 150, 0), "rs": (0, -30, 0)},
        "cheer": {"ls": (0, 150, 0), "rs": (0, -150, 0), "mouth": "open"},
    },
}


def apply_pose(char, who, pose, blend=1.0, talk=None):
    """Set joint rotations to rest blended toward the named pose (blend 0..1).
    talk (0..1) is the mouth while speaking; None when silent."""
    rest = POSES[who]["rest"]
    target = POSES[who][pose]
    for name, ob in char["joints"].items():
        if name == "mouth":
            sx, sy, sz = char["mouth_rest"]
            k = mouth_open(target.get("mouth") == "open", blend, talk)
            ob.scale = (sx, sy, sz * (1 + 1.3 * k))
            continue
        a = rest.get(name, (0, 0, 0))
        b = target.get(name, a)
        ob.rotation_euler = tuple(D(a[i] + (b[i] - a[i]) * blend) for i in range(3))
