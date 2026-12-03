"""Reusable drawn parts: eyes with a hooded lid, teeth, fingers, a jaw-drop warp.

Built once, then every story's cast is assembled from these with its own palette.
Caricature, not anatomy: small features crowded into a big lumpy mass.
"""
from __future__ import annotations

import numpy as np
from .ink import INK, INK_FINE, ink, ticks, dots, jitter_poly, rng_for


# --- eyes --------------------------------------------------------------------
def eye(cx, cy, w=46.0, h=30.0, pal=None, expr="neutral", flip=False,
        seed="eye") -> str:
    """Small eye, hooded lid, lilac white, thick lash line.
    expr: neutral | blink | anger | smug | shock | grief
    """
    pal = pal or {}
    white = pal.get("lilac", "#ded0ea")
    shade = pal.get("skin_shade", "#c74a46")
    s = -1.0 if flip else 1.0
    g = rng_for(seed)
    out = []

    if expr == "blink":
        out.append(ink([(cx - w / 2, cy), (cx, cy + 3), (cx + w / 2, cy - 1)],
                       width=5.0, seed=seed + ":lash", taper=(0.2, 0.3)))
        out.append(ticks(cx - w * 0.3, cy + 7, cx + w * 0.3, cy + 6, n=3,
                         length=5, width=1.4, seed=seed + ":lb"))
        return "".join(out)

    openness = {"neutral": 1.0, "anger": 0.62, "smug": 0.52,
                "shock": 1.75, "grief": 0.7}.get(expr, 1.0)
    hh = h * openness
    # the white
    ball = [(cx - w / 2, cy), (cx - w * 0.22, cy - hh / 2), (cx + w * 0.26, cy - hh * 0.46),
            (cx + w / 2, cy + 2), (cx + w * 0.2, cy + hh / 2), (cx - w * 0.25, cy + hh * 0.44)]
    out.append(jitter_poly(ball, white, amp=1.0, seed=seed + ":white"))

    # pupil: small, pinprick on shock, small on anger
    pr = {"neutral": 0.42, "anger": 0.26, "smug": 0.33,
          "shock": 0.17, "grief": 0.36}.get(expr, 0.42) * w
    px = cx + s * (w * (0.16 if expr == "smug" else 0.04))
    py = cy + (-hh * 0.22 if expr == "smug" else 0.0)
    out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{pr*0.82:.1f}" '
               f'ry="{pr*1.12:.1f}" fill="{INK}"/>')

    # thick lash line along the top, heavier at the outer corner
    lash = [(cx - w * 0.54, cy + 1), (cx - w * 0.2, cy - hh * 0.52),
            (cx + w * 0.22, cy - hh * 0.48), (cx + w * 0.55, cy + 1)]
    out.append(ink(lash, width=12.0, pressure=[0.5, 1.25, 1.0, 0.45],
                   seed=seed + ":lash", wobble=0.5, taper=(0.12, 0.18)))
    # hooded lid: a fold riding above the lash
    fold = [(cx - w * 0.5, cy - hh * 0.34), (cx - w * 0.1, cy - hh * 0.95),
            (cx + w * 0.3, cy - hh * 0.86), (cx + w * 0.56, cy - hh * 0.3)]
    out.append(ink(fold, width=5.0, seed=seed + ":fold", wobble=0.7))
    # lower lid, thinner
    out.append(ink([(cx - w * 0.42, cy + hh * 0.42), (cx, cy + hh * 0.58),
                    (cx + w * 0.44, cy + hh * 0.36)],
                   width=4.0, seed=seed + ":low", wobble=0.5))
    # stacked bags under the eye
    for i in range(2):
        yy = cy + hh * 0.58 + 7 + i * 7
        out.append(ink([(cx - w * 0.34, yy), (cx, yy + 4 + i), (cx + w * 0.36, yy - 1)],
                       width=1.8, seed=f"{seed}:bag{i}", wobble=0.6))

    if expr == "anger":
        out.append(ink([(cx - w * 0.6, cy - hh * 0.6), (cx + w * 0.1, cy - hh * 1.25),
                        (cx + w * 0.62, cy - hh * 1.05)],
                       width=13.0, pressure=[0.55, 1.2, 0.8], seed=seed + ":brow",
                       wobble=0.6, taper=(0.1, 0.22)))
        out.append(ticks(cx - w * 0.2, cy - hh * 1.5, cx + w * 0.2, cy - hh * 1.6,
                         n=3, length=9, width=2.0, seed=seed + ":furrow"))
    elif expr == "shock":
        out.append(ink([(cx - w * 0.62, cy - hh * 0.95), (cx, cy - hh * 1.35),
                        (cx + w * 0.64, cy - hh * 0.9)],
                       width=7.5, seed=seed + ":brow", wobble=0.6))
    elif expr == "grief":
        out.append(ink([(cx - w * 0.6, cy - hh * 1.3), (cx, cy - hh * 0.95),
                        (cx + w * 0.6, cy - hh * 1.25)],
                       width=8.0, seed=seed + ":brow", wobble=0.6))
    else:
        out.append(ink([(cx - w * 0.6, cy - hh * 1.15), (cx, cy - hh * 1.3),
                        (cx + w * 0.62, cy - hh * 1.05)],
                       width=7.5, pressure=[0.5, 1.1, 0.6], seed=seed + ":brow",
                       wobble=0.6, taper=(0.12, 0.2)))
    out.append(ink([(cx - w * 0.52, cy - hh * 1.55), (cx, cy - hh * 1.72),
                    (cx + w * 0.54, cy - hh * 1.48)], width=2.4,
                   seed=seed + ":crease", wobble=0.7))
    out.append(ticks(cx - w * 0.5, cy + hh * 0.9, cx + w * 0.5, cy + hh * 0.85,
                     n=7, length=6.0, width=1.6, seed=seed + ":pore", jitter=6))
    _ = shade, g
    return "".join(out)


# --- mouth / teeth -----------------------------------------------------------
def mouth(cx, cy, w=120.0, drop=0.0, pal=None, grin=False, tongue=True,
          seed="mouth") -> str:
    """Fully drawn open mouth: lip rim, dark interior, tongue, both rows of
    teeth one by one, gums on a grin. drop 0 = closed, 1 = jaw fully down."""
    pal = pal or {}
    dark = pal.get("mouth_dark", "#3a140f")
    gum = pal.get("gum", "#8f4038")
    tong = pal.get("tongue", "#ab4c38")
    tooth = pal.get("tooth", "#d8c07a")
    tooth_deep = pal.get("tooth_deep", "#a8873f")
    g = rng_for(seed)
    out = []

    if drop <= 0.02:
        out.append(ink([(cx - w / 2, cy), (cx - w * 0.15, cy + 4), (cx + w * 0.18, cy + 3),
                        (cx + w / 2, cy - 2)],
                       width=12.0, pressure=[0.6, 1.2, 1.05, 0.5], seed=seed + ":seam",
                       wobble=0.6, taper=(0.14, 0.2)))
        return "".join(out)

    h = w * 0.30 + w * 0.62 * drop
    # dark interior
    cav = [(cx - w / 2, cy), (cx - w * 0.3, cy - h * 0.34), (cx + w * 0.32, cy - h * 0.3),
           (cx + w / 2, cy + 2), (cx + w * 0.3, cy + h * 0.78), (cx - w * 0.28, cy + h * 0.8)]
    out.append(jitter_poly(cav, dark, amp=1.4, seed=seed + ":cav"))

    if grin:
        out.append(jitter_poly(
            [(cx - w * 0.42, cy - h * 0.1), (cx, cy - h * 0.3), (cx + w * 0.42, cy - h * 0.08),
             (cx + w * 0.36, cy + h * 0.06), (cx - w * 0.36, cy + h * 0.06)],
            gum, amp=1.0, seed=seed + ":gum"))

    # upper row, one tooth at a time
    n_up = 6
    tw = w * 0.74 / n_up
    for i in range(n_up):
        x = cx - w * 0.37 + tw * i
        sag = -h * 0.02 * abs(i - (n_up - 1) / 2)
        top = cy - h * 0.12 + sag
        bot = top + tw * g.uniform(1.0, 1.25)
        out.append(jitter_poly([(x + 1, top), (x + tw - 1, top),
                                (x + tw - 1.5, bot), (x + 1.5, bot)],
                               tooth, amp=0.7, seed=f"{seed}:ut{i}", samples=6))
        out.append(jitter_poly([(x + 2, bot - tw * 0.34), (x + tw - 2, bot - tw * 0.34),
                                (x + tw - 1.5, bot), (x + 1.5, bot)],
                               tooth_deep, amp=0.5, seed=f"{seed}:ud{i}", samples=5))
        out.append(ink([(x + tw, top + 1), (x + tw - 0.6, bot - 1)],
                       width=2.6, seed=f"{seed}:us{i}", wobble=0.2))
    # lower row, only once the jaw is really down
    if drop > 0.45:
        n_lo = 6
        lw = w * 0.66 / n_lo
        for i in range(n_lo):
            x = cx - w * 0.33 + lw * i
            bot = cy + h * 0.70 - h * 0.02 * abs(i - (n_lo - 1) / 2)
            top = bot - lw * g.uniform(0.85, 1.05)
            out.append(jitter_poly([(x + 1, top), (x + lw - 1, top),
                                    (x + lw - 1.5, bot), (x + 1.5, bot)],
                                   tooth, amp=0.7, seed=f"{seed}:lt{i}", samples=6))
    elif tongue:
        out.append(jitter_poly(
            [(cx - w * 0.26, cy + h * 0.74), (cx, cy + h * 0.30),
             (cx + w * 0.26, cy + h * 0.72)], tong, amp=1.2, seed=seed + ":tongue"))
        out.append(ink([(cx, cy + h * 0.40), (cx, cy + h * 0.70)],
                       width=1.7, seed=seed + ":tgroove"))

    # lip rim, drawn over everything
    out.append(ink(cav, width=11.0, pressure=[0.7, 1.15, 1.1, 0.7, 1.0, 0.9],
                   closed=True, seed=seed + ":rim", wobble=0.7))
    out.append(ink([(cx - w * 0.52, cy - 5), (cx - w * 0.58, cy + h * 0.1)],
                   width=2.0, seed=seed + ":cL", wobble=0.4))
    out.append(ink([(cx + w * 0.52, cy - 6), (cx + w * 0.58, cy + h * 0.08)],
                   width=2.0, seed=seed + ":cR", wobble=0.4))
    return "".join(out)


def jaw_warp(points, pivot_y: float, drop: float, spread: float = 0.22):
    """When a mouth opens the jaw really drops: push everything below the pivot
    down, and let the chin and jowls widen as it goes."""
    p = np.asarray(points, float).copy()
    below = p[:, 1] > pivot_y
    d = (p[below, 1] - pivot_y)
    p[below, 1] += d * drop * 0.55
    p[below, 0] += np.sign(p[below, 0] - p[:, 0].mean()) * d * drop * spread
    return p


# --- hands -------------------------------------------------------------------
def _digit(bx, by, ang, length, w_base, w_tip, skin, nail, seed,
           joints=(0.34, 0.66), ring=None):
    """One tapered finger with padded joints, crease ticks, and a short nail
    that stops at the fingertip."""
    ca, sa = np.cos(ang), np.sin(ang)
    nx, ny = -sa, ca                      # across the finger

    def at(u, off):
        w = w_base + (w_tip - w_base) * u
        return (bx + ca * length * u + nx * off * w,
                by + sa * length * u + ny * off * w)

    shape = [at(0.0, -0.5), at(0.3, -0.52), at(0.62, -0.5), at(0.88, -0.44),
             at(0.97, -0.26), at(1.0, 0.0), at(0.97, 0.26), at(0.88, 0.44),
             at(0.62, 0.5), at(0.3, 0.52), at(0.0, 0.5)]
    out = [jitter_poly(shape, skin, amp=0.9, seed=seed + ":fill", samples=8)]

    # the nail: short, dark, and it STOPS at the fingertip
    tipc = at(0.995, 0.0)
    out.append(jitter_poly([at(0.80, -0.30), at(0.93, -0.22), at(0.955, 0.0),
                            at(0.93, 0.22), at(0.80, 0.30)],
                           nail, amp=0.4, seed=seed + ":nail", samples=6))
    out.append(ink([at(0.80, -0.30), at(0.80, 0.30)], width=1.4,
                   seed=seed + ":nailbase", wobble=0.2))

    for k, u in enumerate(joints):
        out.append(ink([at(u, -0.44), at(u + 0.02, 0.0), at(u, 0.44)],
                       width=1.9, seed=f"{seed}:j{k}", wobble=0.35))
        a, b = at(u - 0.07, -0.26), at(u - 0.07, 0.26)
        out.append(ticks(a[0], a[1], b[0], b[1], n=2, length=3.2, width=1.1,
                         seed=f"{seed}:jt{k}", jitter=1.2))

    if ring is not None:
        u = 0.20
        band = [at(u - 0.055, -0.56), at(u + 0.055, -0.56),
                at(u + 0.055, 0.56), at(u - 0.055, 0.56)]
        out.append(jitter_poly(band, ring, amp=0.4, seed=seed + ":ring", smooth=False))
        out.append(ink(band, width=1.8, closed=True, seed=seed + ":ringo",
                       wobble=0.25, smooth=False))
        gx, gy = at(u, -0.22)
        out.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="2.2" fill="#fff3d0"/>')

    out.append(ink(shape, width=3.4, closed=True, seed=seed + ":out",
                   wobble=0.45, taper=(0.0, 0.0)))
    _ = tipc
    return "".join(out)


def hand(cx, cy, scale=1.0, pal=None, shade=False, ring=True, flip=False,
         seed="hand", spread=1.0) -> str:
    """Back of the hand, fingers up. Draw TWO of these per character: one lit,
    one in shade."""
    pal = pal or {}
    skin = pal.get("skin_shade", "#c2453f") if shade else pal.get("skin", "#f06a5a")
    nail = "#5a1b14"
    gold = pal.get("gold", "#e0a22c")
    s = scale
    f = -1.0 if flip else 1.0
    out = []

    knuck_y = cy - 34 * s
    wrist_y = cy + 62 * s
    palm = [(cx - 46 * s * f, knuck_y + 4 * s), (cx + 44 * s * f, knuck_y - 2 * s),
            (cx + 40 * s * f, cy + 26 * s), (cx + 30 * s * f, wrist_y),
            (cx - 26 * s * f, wrist_y), (cx - 42 * s * f, cy + 18 * s)]
    out.append(jitter_poly(palm, skin, amp=1.3, seed=seed + ":palm", smooth=False))

    # thumb, attached at the palm and swung out
    th_ang = np.pi + (0.55 * f if f > 0 else -0.55)
    out.append(_digit(cx - 38 * s * f, cy + 8 * s,
                      np.arctan2(0.62, -0.78 * f), 74 * s, 25 * s, 19 * s,
                      skin, nail, seed + ":thumb", joints=(0.42,)))
    _ = th_ang

    base = 104 * s
    for i, (dx, lf, wf) in enumerate(((-30, 0.95, 1.0), (-9, 1.07, 1.02),
                                      (12, 0.99, 0.96), (32, 0.80, 0.86))):
        a = -np.pi / 2 + (dx / 150.0) * spread * f
        out.append(_digit(cx + dx * s * f, knuck_y + 6 * s, a,
                          base * lf, 19 * s * wf, 15 * s * wf, skin, nail,
                          f"{seed}:d{i}",
                          ring=gold if (ring and i == 2) else None))

    # knuckle bumps across the back
    out.append(ink([(cx - 34 * s * f, knuck_y + 10 * s), (cx - 12 * s * f, knuck_y + 4 * s),
                    (cx + 12 * s * f, knuck_y + 5 * s), (cx + 34 * s * f, knuck_y + 11 * s)],
                   width=2.3, seed=seed + ":knuck", wobble=0.6))
    for i, dx in enumerate((-30, -9, 12, 32)):
        out.append(ink([(cx + (dx - 7) * s * f, knuck_y + 15 * s),
                        (cx + dx * s * f, knuck_y + 11 * s),
                        (cx + (dx + 7) * s * f, knuck_y + 15 * s)],
                       width=1.6, seed=f"{seed}:kb{i}", wobble=0.3))
    # tendon lines + pores on the back of the hand
    for i, dx in enumerate((-22, 0, 20)):
        out.append(ink([(cx + dx * s * f, knuck_y + 20 * s),
                        (cx + (dx * 0.6) * s * f, cy + 30 * s)],
                       width=1.5, seed=f"{seed}:td{i}", wobble=0.5))
    out.append(ticks(cx - 26 * s * f, cy + 6 * s, cx + 28 * s * f, cy + 12 * s,
                     n=5, length=4.0 * s, width=1.1, seed=seed + ":pores", jitter=6))
    out.append(ink(palm, width=3.8, closed=True, seed=seed + ":palmo",
                   wobble=0.5, smooth=False))
    _ = dots
    return "".join(out)
