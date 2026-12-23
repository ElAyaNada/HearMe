"""Prétraitement des points de la main, identique à model/app.py."""

NB_FEATURES = 42  # 21 points x (x, y)


def normalize(coords):
    """coords : [x0, y0, x1, y1, ...] en coordonnées MediaPipe brutes.

    Renvoie 42 nombres : x et y diminués du minimum de la main.
    """
    if len(coords) != NB_FEATURES:
        raise ValueError(f"{NB_FEATURES} valeurs attendues, {len(coords)} reçues.")
    xs = coords[0::2]
    ys = coords[1::2]
    min_x, min_y = min(xs), min(ys)
    out = []
    for x, y in zip(xs, ys):
        out.extend([x - min_x, y - min_y])
    return out

x = {  "a":1,"b":2 }
