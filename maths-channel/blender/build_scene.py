"""Build and render a lesson's scenes. Runs inside Blender:

  blender -b -P build_scene.py -- --lesson <lesson.json> --lang <en|hi|te> --texts <dir> --out <frames dir>
          [--scene <id>] [--still <frame>] [--engine eevee|cycles] [--samples N] [--scale PERCENT]

Writes <out>/<scene id>/<frame:05d>.png. A frame file that already exists is skipped,
so a stopped render carries on where it left off.
"""
import argparse
import json
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import characters as ch  # noqa: E402
import props as pr  # noqa: E402
from motion import item_start  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from lesson import check_lesson, scene_for, scene_stamp  # noqa: E402

SLOT_X = {"left": -2.0, "right": 2.0, "centre": 0.0, "farleft": -3.0, "farright": 3.0}
SIZE = {"anu": 1.25, "shunya": 1.3, "kabir": 1.22, "meera": 1.5}
NUMBER = {"max_w": 0.24, "max_h": 0.30}
# name -> (x, y, z, lens, tilt in degrees; 90 looks level, less looks down)
CAMERAS = {
    "wide": (0.0, -6.4, 1.65, 35, 90),
    "left": (-1.4, -4.6, 1.35, 40, 90),
    "right": (1.4, -4.6, 1.35, 40, 90),
    "board": (0.0, -4.8, 2.05, 42, 90),
    "bench": (0.0, -5.4, 1.95, 36, 80),
}
# the same views for a 1080x1920 frame, which is much narrower
PORTRAIT = {
    "wide": (0.0, -5.2, 2.1, 32, 90),
    "left": (-0.76, -3.4, 1.6, 34, 90),
    "right": (0.76, -3.4, 1.6, 34, 90),
    "board": (0.0, -4.4, 2.7, 34, 90),
    "bench": (0.0, -4.9, 1.75, 34, 88),
}
PORTRAIT_SQUEEZE, PORTRAIT_BACK = 0.38, 1.0   # the cast stands closer in, behind the bench, in the narrow frame
DRIFT = 0.12            # the camera's slow sideways move, in metres
PORTRAIT_DRIFT = 0.03   # the vertical frame is narrow: nine items leave no room to drift
BOARD = {"loc": (0.0, 2.33, 2.05), "max_w": 3.3, "max_h": 1.15}
CAPTION = {"loc": (0.0, 2.40, 3.2), "max_w": 3.6, "max_h": 0.55}
# the narrow frame: the board hangs higher so the cast can stand under it, behind the bench
BOARD_UP = 0.95
P_BOARD = {"loc": (0.0, 2.33, 2.05 + BOARD_UP), "max_w": 2.7, "max_h": 1.15}
P_CAPTION = {"loc": (0.0, 2.40, 4.2), "max_w": 2.7, "max_h": 0.5}
BENCH_Z = 0.62
MANGO = (1.0, 0.62, 0.08)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def box(loc, size, color, rough=0.8):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.scale = size
    ob.data.materials.append(ch.mat(color, rough=rough))
    return ob


def build_courtyard(board_up=0.0):
    box((0, 0, -0.05), (30, 30, 0.1), (0.80, 0.52, 0.36))            # ground
    box((0, 2.6, 6.0), (30, 0.3, 12), (0.98, 0.90, 0.72))            # wall
    box((0, 2.44, 0.35), (30, 0.06, 0.7), (0.86, 0.45, 0.30))        # wall skirting
    box((0, 2.44, 2.05 + board_up), (3.9, 0.08, 1.75), (0.45, 0.28, 0.14))      # board frame
    box((0, 2.41, 2.05 + board_up), (3.6, 0.08, 1.45), (0.07, 0.25, 0.19))      # board
    box((0, 0.1, BENCH_Z - 0.06), (2.6, 0.55, 0.10), (0.55, 0.35, 0.18))   # bench top
    for x in (-1.15, 1.15):
        box((x, 0.1, (BENCH_Z - 0.1) / 2), (0.12, 0.45, BENCH_Z - 0.1), (0.45, 0.28, 0.14))
    for x in (-4.7, 4.7):                                             # potted plants
        ch.cyl((x, 1.6, 0.3), 0.35, 0.6, (0.75, 0.36, 0.22), r2=0.45)
        for i, (dx, dz, r) in enumerate(((0, 1.0, 0.55), (-0.3, 1.5, 0.4), (0.3, 1.6, 0.42))):
            ch.sphere((x + dx, 1.6, dz), r, (0.20, 0.55, 0.22))
    bpy.ops.object.light_add(type="SUN", location=(4, -6, 8), rotation=(math.radians(50), 0, math.radians(25)))
    bpy.context.object.data.energy = 2.4
    bpy.context.object.data.angle = math.radians(8)
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.62, 0.80, 1.0, 1)
    bg.inputs[1].default_value = 0.55
    bpy.context.scene.world = world


SETS = {"courtyard": build_courtyard}


def text_plane(png, slot):
    img = bpy.data.images.load(png)
    w, h = img.size
    k = min(slot["max_w"] / w, slot["max_h"] / h)
    bpy.ops.mesh.primitive_plane_add(size=1, location=slot["loc"], rotation=(math.pi / 2, 0, 0))
    ob = bpy.context.object
    full = (w * k, h * k, 1)
    m = bpy.data.materials.new("text")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    emit = nt.nodes.new("ShaderNodeEmission")
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(emit.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob, full


def mango_spots(left, right):
    """Bench positions: the left group, a gap, then the right group; and one joined row."""
    n = left + right
    apart = [(-1.0 + 0.27 * i) for i in range(left)] + [(1.0 - 0.27 * (right - 1 - i)) for i in range(right)]
    joined = [(-0.27 * (n - 1) / 2 + 0.27 * i) for i in range(n)]
    return apart, joined


def build(scene_spec, lang, text_dir, portrait=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ch._mats.clear()
    SETS[scene_spec["set"]](BOARD_UP if portrait else 0.0)
    state = {"cast": [], "texts": [], "mangoes": []}
    for member in scene_spec.get("cast", []):
        c = ch.BUILDERS[member["who"]]()
        state["cast"].append((member, c))
    for t in scene_spec.get("texts", []):
        png = os.path.join(text_dir, scene_spec["id"], t["id"] + ".png")
        ob, full = text_plane(png, (P_CAPTION if portrait else CAPTION) if t["at"] == "caption" else (P_BOARD if portrait else BOARD))
        state["texts"].append((t, ob, full))
    items = (scene_spec.get("props") or {}).get("items")
    state["items"], state["numbers"], state["pointer"] = [], [], None
    if items:
        state["items"] = [pr.build_item(items["kind"], i) for i in range(items["count"])]
        for entry in items.get("touch") or []:
            if len(entry) > 2:
                png = os.path.join(text_dir, "_digits", "%s.png" % entry[2])
                ob, full = text_plane(png, {"loc": (0, 0, 0), **NUMBER})
                badge = ch.cyl((0, 0, -0.02), 0.5, 0.01, (1.0, 0.97, 0.88), ob, rot=(0, 0, 0))   # a light disc behind the number
                badge.scale = (0.3 / full[0], 0.3 / full[1], 1)
                badge.data.materials[0] = ch.mat((1.0, 0.97, 0.88), emit=1.0)
                state["numbers"].append((entry, ob, full, badge))
        if items.get("touch"):
            state["pointer"] = pr.build_pointer()
    props = (scene_spec.get("props") or {}).get("mangoes")
    if props:
        for i in range(props["left"] + props["right"]):
            ob = ch.sphere((0, 0.1, BENCH_Z + 0.11), 0.115, MANGO, scale=(1, 0.85, 1.15))
            leaf = ch.sphere((0.03, 0, 0.13), 0.035, (0.15, 0.5, 0.15), ob, scale=(1.6, 0.5, 0.5))
            state["mangoes"].append(ob)
    bpy.ops.object.camera_add(location=(0, -7.2, 1.8))
    cam = bpy.context.object
    cam.data.lens = 35
    bpy.context.scene.camera = cam
    state["cam"] = cam
    return state


def pose(state, scene_spec, t):
    """Put everything where it belongs at time t (seconds from the scene's start)."""
    dur = float(scene_spec["seconds"])
    props = (scene_spec.get("props") or {}).get("mangoes")
    arrive_t = float(props.get("at", 0)) if props else 0.0
    for member, c in state["cast"]:
        who, x = member["who"], SLOT_X[member["at"]]
        y = 0.0
        if state.get("portrait"):
            x, y = x * PORTRAIT_SQUEEZE, PORTRAIT_BACK
        root = c["root"]
        enter = 1.0
        if member.get("enters"):
            enter = ease(t / float(member["enters"]))
            x = x + (1 - enter) * (7.0 if x > 0 else -7.0)
        bob = 0.03 * math.sin(t * 2.6 + (1.3 if who == "shunya" else 0))
        if who == "shunya":
            root.location = (x, y, 0.05 + bob)
        else:
            root.location = (x, y, 0.0)
        k = SIZE[who]
        root.scale = (k, k, k * (1 + (0.012 * math.sin(t * 2.2) if who != "shunya" else 0)))
        root.rotation_euler = (0, 0, math.radians(0 if member["at"] == "centre" else 18 if x < 0 else -18))
        blend = ease(t / 0.6) if not member.get("enters") else 1.0 - 0.0 * enter
        p = member["pose"]
        if member.get("enters") and enter >= 1.0 and member.get("then"):
            p = member["then"]
        talk = None
        speak = scene_spec.get("speak")
        if scene_spec.get("voice") == who and speak and float(speak[0]) <= t <= float(speak[1]):
            talk = 0.25 + 0.75 * abs(math.sin(t * 19.0)) * (0.6 + 0.4 * math.sin(t * 5.3) ** 2)
        ch.apply_pose(c, who, p, blend, talk)
        if p == "cheer":
            root.location.z += 0.10 * abs(math.sin(t * 5.0)) * ease(t / 0.5)
    for spec, ob, full in state["texts"]:
        a, b = float(spec["from"]), float(spec["to"])
        on = a <= t <= b
        ob.hide_render = not on
        k = ease((t - a) / 0.3) if on else 0.0
        ob.scale = (full[0] * (0.6 + 0.4 * k), full[1] * (0.6 + 0.4 * k), 1)
    if props:
        left, right = props["left"], props["right"]
        apart, joined = mango_spots(left, right)
        for i, ob in enumerate(state["mangoes"]):
            x, z, s = apart[i], BENCH_Z + 0.11, 1.0
            action = props.get("action")
            if action == "arrive" and i >= left:
                k = ease((t - arrive_t) / 1.0)
                x = apart[i] + (1 - k) * 2.0
                if t < arrive_t:
                    z = -5.0   # out of sight until it arrives (the leaf is a child and follows)
                z = z + (1 - k) * 0.9 + 0.25 * math.sin(math.pi * k)
            elif action == "count":
                beats = props.get("beats")   # the moment each number is spoken
                beat = beats[i] if beats else arrive_t + 0.62 * i
                if beat <= t:
                    s = 1.0 + 0.45 * math.exp(-6 * (t - beat)) * abs(math.cos(9 * (t - beat)))
                    z += 0.18 * math.exp(-5 * (t - beat))
            elif action == "join":
                k = ease((t - arrive_t) / 1.2)
                x = apart[i] + (joined[i] - apart[i]) * k
            ob.location = (x, 0.1, z)
            ob.scale = (s, 0.85 * s, 1.15 * s)
    items = (scene_spec.get("props") or {}).get("items")
    if items:
        spots = pr.spots(items["count"], items.get("layout", "row"))
        touches = sorted(items.get("touch") or [], key=lambda e: e[1])
        start = float(items.get("from", 0))
        clear = float(items["clear"]) if items.get("clear") is not None else None
        for i, ob in enumerate(state["items"]):
            x, dz = spots[i]
            born = item_start(start, i, items.get("arrive"))
            z, s = BENCH_Z + dz, ease((t - born) / 0.35)
            for e in touches:
                if e[0] == i + 1 and float(e[1]) <= t and len(e) < 4:   # a "stay" touch does not tap again
                    dt = t - float(e[1])
                    z += 0.14 * math.exp(-5 * dt)
                    s *= 1.0 + 0.35 * math.exp(-6 * dt) * abs(math.cos(9 * dt))
            ob.location = (x, 0.1 - 0.02 * i, z if t >= start and s > 0 else -5.0)   # not yet on the bench: out of sight
            ob.scale = (s, s, s)
        for e, ob, full, badge in state["numbers"]:
            later = [o for o in touches if o[0] == e[0] and float(o[1]) > float(e[1])]
            on = float(e[1]) <= t and not (later and float(later[0][1]) <= t)
            if clear is not None and float(e[1]) < clear <= t:
                on = False
            ob.hide_render = badge.hide_render = not on
            x, dz = spots[e[0] - 1]
            k = ease((t - float(e[1])) / 0.2)
            # in the narrow frame the cast stands behind the bench, so the numbers go below the bench top
            ob.location = (x, -0.3, BENCH_Z - 0.27) if state.get("portrait") else (x, -0.25, BENCH_Z + dz + 0.82)
            ob.scale = (full[0] * (0.5 + 0.5 * k), full[1] * (0.5 + 0.5 * k), 1)
        ptr = state["pointer"]
        if ptr:
            done = [e for e in touches if float(e[1]) - 0.25 <= t]
            ptr.hide_render = not done
            for child in ptr.children:
                child.hide_render = not done
            if done:
                cur = done[-1]
                prev = done[-2] if len(done) > 1 else cur
                k = ease((t - (float(cur[1]) - 0.25)) / 0.25)
                x0, x1 = spots[prev[0] - 1][0], spots[cur[0] - 1][0]
                hop = 0.12 * math.sin(math.pi * k) if prev[0] != cur[0] else 0.0
                ptr.location = (x0 + (x1 - x0) * k, -0.2, BENCH_Z + spots[cur[0] - 1][1] + 0.42 + hop)
    cam = state["cam"]
    k = t / dur
    table = PORTRAIT if state.get("portrait") else CAMERAS
    cx, cy, cz, lens, tilt = table[scene_spec.get("camera", "wide")]
    cam.data.lens = lens
    drift = PORTRAIT_DRIFT if state.get("portrait") else DRIFT
    cam.location = (cx + drift * math.sin(k * math.pi), cy + 0.3 * k, cz)
    cam.rotation_euler = (math.radians(tilt), 0, 0)


def configure(args):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = (1080, 1920) if args.portrait else (1920, 1080)
    sc.render.resolution_percentage = args.scale
    sc.render.fps = 24
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    if args.engine == "eevee":
        sc.render.engine = next(e for e in engines if "EEVEE" in e)
        if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"):
            sc.eevee.taa_render_samples = args.samples
    else:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = args.samples
        sc.cycles.use_denoising = True
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == kind]
                if gpus:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    sc.cycles.device = "GPU"
                    print("render device:", kind, gpus[0].name)
                    break
            except Exception:
                continue
        else:
            print("render device: CPU")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--lang", required=True, choices=["en", "hi", "te"])
    ap.add_argument("--texts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scene")
    ap.add_argument("--still", type=int)
    ap.add_argument("--engine", default="eevee", choices=["eevee", "cycles"])
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--portrait", action="store_true", help="1080x1920, for the Short; renders only the lesson's short scenes")
    args = ap.parse_args(argv)
    # Blender resolves relative image paths against the .blend file, not the folder you ran from
    args.lesson, args.texts, args.out = (os.path.abspath(x) for x in (args.lesson, args.texts, args.out))
    with open(args.lesson, encoding="utf-8") as f:
        lesson = json.load(f)
    fps = int(lesson.get("fps", 24))
    problems = check_lesson(lesson)
    if problems:
        sys.exit("lesson has problems, nothing rendered:\n" + "\n".join(problems))
    for raw in lesson["scenes"]:
        if args.scene and raw["id"] != args.scene:
            continue
        if args.portrait and raw["id"] not in (lesson.get("short") or []):
            continue
        if not args.portrait and raw.get("only") == "short":
            continue
        spec = scene_for(raw, args.lang)   # each language is timed to its own narration
        total = round(float(spec["seconds"]) * fps)
        folder = os.path.join(args.out, spec["id"])
        if args.still:
            if not 1 <= args.still <= total:
                sys.exit("scene %s has frames 1 to %d, not %d" % (spec["id"], total, args.still))
            # a still is a preview: its own name, always drawn again, never part of the video
            frames, todo = [args.still], [(args.still, os.path.join(folder, "still-%05d.png" % args.still))]
        else:
            frames = range(1, total + 1)
            stamp = {"stamp": scene_stamp(raw, args.texts, args.lang, args.scale, args.engine + ("-portrait" if args.portrait else ""), args.samples), "lang": args.lang}
            stamp_path = os.path.join(folder, "render.json")
            if os.path.exists(stamp_path):
                with open(stamp_path, encoding="utf-8") as f:
                    if json.load(f) != stamp:
                        sys.exit("%s holds frames made from a different lesson, text, language or setting.\n"
                                 "Delete that folder to render again, or give another --out." % folder)
            elif os.path.isdir(folder) and any(n[:5].isdigit() for n in os.listdir(folder)):
                sys.exit("%s holds frames with no record of how they were made.\n"
                         "Delete that folder to render again, or give another --out." % folder)
            os.makedirs(folder, exist_ok=True)
            with open(stamp_path, "w", encoding="utf-8") as f:
                json.dump(stamp, f)
            todo = [(f, os.path.join(folder, "%05d.png" % f)) for f in frames
                    if not os.path.exists(os.path.join(folder, "%05d.png" % f))]
        print("scene %s: %d of %d frames to render" % (spec["id"], len(todo), len(list(frames))))
        if not todo:
            continue
        state = build(spec, args.lang, args.texts, args.portrait)
        state["portrait"] = args.portrait
        configure(args)
        for f, path in todo:
            pose(state, spec, (f - 1) / fps)
            bpy.context.view_layer.update()
            bpy.context.scene.render.filepath = path + ".part.png"
            bpy.ops.render.render(write_still=True)
            os.replace(path + ".part.png", path)   # a frame only gets its name once it is complete


if __name__ == "__main__":
    main()
