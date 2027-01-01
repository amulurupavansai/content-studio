"""Small pieces of movement arithmetic, kept free of Blender so they can be tested."""


def mouth_open(pose_open: bool, blend: float, talk: float | None) -> float:
    """How far the mouth is open, 0..1.

    While a character speaks (`talk` is a number) the mouth follows the speech, whatever
    the pose. When silent (`talk` is None) an open-mouthed pose holds it open.
    """
    if talk is not None:
        return talk
    return blend if pose_open else 0.0


def item_start(start: float, index: int, arrive) -> float:
    """When the item at `index` (0-based) comes onto the bench.

    Items pop in one after another from `start`; one listed in `arrive` ([[item, seconds]],
    items counted from 1) waits for its own time instead.
    """
    for item, t in arrive or []:
        if item == index + 1:
            return float(t)
    return float(start) + 0.08 * index
