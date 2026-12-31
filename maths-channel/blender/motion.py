"""Small pieces of movement arithmetic, kept free of Blender so they can be tested."""


def mouth_open(pose_open: bool, blend: float, talk: float | None) -> float:
    """How far the mouth is open, 0..1.

    While a character speaks (`talk` is a number) the mouth follows the speech, whatever
    the pose. When silent (`talk` is None) an open-mouthed pose holds it open.
    """
    if talk is not None:
        return talk
    return blend if pose_open else 0.0
