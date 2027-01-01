"""Things to count on the bench: built from primitives, like the cast."""
import math

import characters as ch

LEAF = (0.22, 0.60, 0.20)
STEEL = (0.78, 0.80, 0.84)
TOKENS = [(0.90, 0.30, 0.25), (0.20, 0.55, 0.85), (0.98, 0.75, 0.15)]
SPACING = 0.27


def spots(count, layout):
    """x and height offsets for each item along the bench."""
    xs = [(i - (count - 1) / 2) * SPACING for i in range(count)]
    if layout == "pile":   # an uneven heap, harder to count
        return [(x * 0.62 + 0.05 * math.sin(i * 2.3), 0.05 * (i % 3)) for i, x in enumerate(xs)]
    return [(x, 0.0) for x in xs]


def build_item(kind, i):
    root = ch.empty((0, 0, 0), None, "item")
    if kind == "leaf":       # a banana leaf, propped so the camera sees its face
        leaf = ch.sphere((0, 0, 0.17), 0.11, LEAF, root, scale=(0.95, 0.12, 1.55))
        ch.cyl((0, -0.014, 0.17), 0.008, 0.33, (0.55, 0.78, 0.35), root)
        leaf.rotation_euler = (math.radians(-18), 0, 0)
    elif kind == "plate":    # a steel plate, standing so the camera sees its face
        ch.sphere((0, 0, 0.125), 0.12, STEEL, root, scale=(1, 0.10, 1))
        ch.sphere((0, -0.012, 0.125), 0.085, (0.66, 0.68, 0.73), root, scale=(1, 0.06, 1))
    else:                    # a plain counter
        ch.sphere((0, 0, 0.10), 0.10, TOKENS[i % 3], root)
    return root


def build_pointer():
    """A small arrow that hovers over the item being counted."""
    root = ch.empty((0, 0, 0), None, "pointer")
    ch.cyl((0, 0, 0.0), 0.06, 0.12, (0.95, 0.35, 0.15), root, rot=(math.pi, 0, 0), r2=0.0)
    ch.cyl((0, 0, 0.11), 0.022, 0.12, (0.95, 0.35, 0.15), root)
    return root
