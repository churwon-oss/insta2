"""ELEVATOR cast. Three silhouettes you could tell apart from across a room:
one huge and square, one thin and vertical, one short and round.
Drawn new for this story -- nothing reused.
"""
from __future__ import annotations

import numpy as np
from kit.ink import INK, ink, ticks, dots, dash_row, jitter_poly, width_scale
from kit.parts import eye, mouth, hand
from .palette import PAL

P = PAL


def _shade(points, seed):
    # smooth=False: Catmull-Rom overshoots a long edge and spikes past the chin
    return jitter_poly(points, P["skin_shade"], amp=1.2, seed=seed, smooth=False)


def _light(points, seed):
    return jitter_poly(points, P["skin_light"], amp=1.0, seed=seed, smooth=False)


def _blush(cx, cy, rx, ry, seed):
    """The references put the warm tone on the cheeks as a soft rounded patch,
    not as a hard split down the middle of the face."""
    pts = [(cx + np.cos(a) * rx * (1 + 0.07 * np.sin(a * 3)),
            cy + np.sin(a) * ry * (1 + 0.07 * np.cos(a * 2)))
           for a in np.linspace(0, 2 * np.pi, 15)[:-1]]
    return jitter_poly(pts, P["skin_shade"], amp=2.6, seed=seed, alpha=0.5)


def _nose_wedge(cx, cy, w, h, seed):
    """A big flat wedge in the warm tone with two black nostril commas."""
    o = [jitter_poly([(cx, cy - h * 0.62), (cx + w * 0.42, cy + h * 0.22),
                      (cx + w * 0.5, cy + h * 0.46), (cx, cy + h * 0.5),
                      (cx - w * 0.5, cy + h * 0.46), (cx - w * 0.42, cy + h * 0.22)],
                     P["skin_shade"], amp=1.8, seed=seed + ":wedge")]
    for sx in (-1, 1):
        o.append(jitter_poly([(cx + sx * w * 0.13, cy + h * 0.30),
                              (cx + sx * w * 0.40, cy + h * 0.24),
                              (cx + sx * w * 0.44, cy + h * 0.44),
                              (cx + sx * w * 0.18, cy + h * 0.46)],
                             INK, amp=1.0, seed=f"{seed}:nos{sx}"))
    return "".join(o)


def _hair_mass(cx, cy, s, pts, seed, scallop=0.0, n_sc=0):
    """A solid ink hair mass. scallop>0 adds tight curl bumps round the edge."""
    o = [jitter_poly(pts, INK, amp=1.6, seed=seed + ":mass")]
    if n_sc:
        g = np.random.default_rng(abs(hash(seed)) % 9999)
        for i in range(n_sc):
            a = np.pi * (0.02 + 0.96 * i / max(n_sc - 1, 1))
            r = scallop * (1.0 + g.uniform(-0.18, 0.22))
            px = cx - np.cos(a) * s * 1.0 * scallop * 0.0 + 0
            o.append("")
    return "".join(o)


# =============================================================================
# 1. EOKKAE ("shoulder") -- the man who pushes in. HUGE, square, no neck.
#    Read from across a room: the slab jaw and the flat-top crew cut.
# =============================================================================
def _eokkae_head(cx, cy, s=1.0, expr="neutral", seed="eok") -> str:
    o = []
    S = lambda *p: [(cx + x * s, cy + y * s) for x, y in p]

    skull = S((-84, -94), (0, -108), (86, -96), (104, -10), (100, 54),
              (62, 112), (-60, 114), (-98, 56), (-106, -8))
    o.append(jitter_poly(skull, P["skin"], amp=1.6, seed=seed + ":skull"))
    # hard diagonal shade down the left, the cool side of the room
    o.append(_blush(cx - 60 * s, cy + 26 * s, 38 * s, 30 * s, seed + ":bL"))
    o.append(_blush(cx + 62 * s, cy + 22 * s, 38 * s, 30 * s, seed + ":bR"))
    # fat and bone catching the light: brow ridge and the top of the jaw slab
    o.append(_light(S((10, -58), (84, -52), (98, -14), (14, -22)), seed + ":li"))
    o.append(_light(S((40, 56), (96, 42), (84, 94), (44, 96)), seed + ":li2"))

    # flat-top crew cut, solid ink with a barbed edge
    hair = S((-88, -86), (-70, -120), (0, -132), (72, -122), (92, -88),
             (74, -76), (30, -86), (-28, -88), (-72, -74))
    o.append(jitter_poly(hair, INK, amp=1.8, seed=seed + ":hair"))
    o.append(ticks(cx - 80 * s, cy - 78 * s, cx + 84 * s, cy - 80 * s,
                   n=16, length=9 * s, width=2.0, angle=-np.pi / 2,
                   seed=seed + ":bristle", jitter=4))

    # ears, and the earbud that explains why he never looked up
    for sx in (-1, 1):
        ear = S((sx * 100, -28), (sx * 124, -20), (sx * 126, 14), (sx * 102, 22))
        o.append(jitter_poly(ear, P["skin"], amp=1.0, seed=f"{seed}:ear{sx}"))
        o.append(ink(ear, width=6.5, closed=True, seed=f"{seed}:earo{sx}", wobble=0.5))
        o.append(ink(S((sx * 108, -16), (sx * 114, 2), (sx * 106, 12)), width=2.0,
                     seed=f"{seed}:earin{sx}", wobble=0.4))
    o.append(jitter_poly(S((104, -8), (122, -4), (124, 18), (106, 20)),
                         P["cream"], amp=0.6, seed=seed + ":bud"))
    o.append(ink(S((104, -8), (122, -4), (124, 18), (106, 20)), width=2.6,
                 closed=True, seed=seed + ":budo", wobble=0.3))

    # small features, crowded into the middle
    o.append(eye(cx - 32 * s, cy - 6 * s, 38 * s, 22 * s, P, expr=expr,
                 seed=seed + ":eL"))
    o.append(eye(cx + 31 * s, cy - 8 * s, 38 * s, 22 * s, P, expr=expr, flip=True,
                 seed=seed + ":eR"))
    # flat wide nose
    o.append(_nose_wedge(cx + 2 * s, cy + 22 * s, 56 * s, 62 * s, seed + ":nose"))

    drop = {"shock": 0.85, "anger": 0.5, "neutral": 0.0, "smug": 0.0, "blink": 0.0}.get(expr, 0.0)
    o.append(mouth(cx + 2 * s, cy + 62 * s, 96 * s, drop=drop, pal=P,
                   grin=(expr == "smug"), seed=seed + ":mouth"))

    # age and weight as structure: nose-to-jowl folds, jowls, second chin
    o.append(ink(S((-26, 30), (-40, 66), (-30, 92)), width=5.5,
                 seed=seed + ":foldL", wobble=0.7))
    o.append(ink(S((34, 30), (50, 66), (40, 92)), width=5.5,
                 seed=seed + ":foldR", wobble=0.7))
    o.append(ink(S((-52, 100), (0, 122), (54, 98)), width=4.8,
                 seed=seed + ":chin2", wobble=0.6))
    o.append(ink(S((-66, 58), (-78, 92)), width=4.8, seed=seed + ":jowlL", wobble=0.6))
    o.append(ink(S((70, 56), (84, 90)), width=4.8, seed=seed + ":jowlR", wobble=0.6))
    # stubble: bristles, never hatching
    o.append(ticks(cx - 68 * s, cy + 80 * s, cx + 70 * s, cy + 82 * s,
                   n=42, length=8 * s, width=2.0, seed=seed + ":stub", jitter=18))
    o.append(ticks(cx - 72 * s, cy - 40 * s, cx - 44 * s, cy + 30 * s,
                   n=16, length=8 * s, width=1.9, seed=seed + ":tkL", jitter=14))
    o.append(ticks(cx + 50 * s, cy - 42 * s, cx + 78 * s, cy + 28 * s,
                   n=16, length=8 * s, width=1.9, seed=seed + ":tkR", jitter=14))
    o.append(ticks(cx - 26 * s, cy - 62 * s, cx + 30 * s, cy - 58 * s,
                   n=12, length=7 * s, width=1.8, seed=seed + ":tkF", jitter=10))
    o.append(ink(skull, width=11.5, closed=True, seed=seed + ":out", wobble=0.8))
    return "".join(o)


def _seg(p0, p1, w0, w1, fill, seed, outline=4.0):
    """One tapered limb segment: a quad, not a line."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
    d = p1 - p0
    L = float(np.hypot(*d)) or 1e-6
    nx, ny = -d[1] / L, d[0] / L
    quad = [(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
            (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)]
    o = [jitter_poly(quad, fill, amp=1.1, seed=seed + ":f")]
    o.append(ink(quad, width=outline, closed=True, seed=seed + ":o", wobble=0.6))
    return "".join(o), p1


def _arm(sx, sy, a1, L1, a2, L2, w, fill, seed, pal=None, hand_s=0.0,
         shade=False, flip=False):
    """Shoulder -> elbow -> wrist, then a hand if the shot can see one."""
    o = []
    seg, elbow = _seg((sx, sy), (sx + np.cos(a1) * L1, sy + np.sin(a1) * L1),
                      w, w * 0.84, fill, seed + ":up")
    o.append(seg)
    seg, wrist = _seg(elbow, (elbow[0] + np.cos(a2) * L2, elbow[1] + np.sin(a2) * L2),
                      w * 0.84, w * 0.70, fill, seed + ":fore")
    o.append(seg)
    o.append(ink([(elbow[0] - w * 0.7, elbow[1]), (elbow[0], elbow[1] + w * 0.3),
                  (elbow[0] + w * 0.7, elbow[1])], width=2.2,
                 seed=seed + ":elbow", wobble=0.4))
    if hand_s > 0:
        deg = np.degrees(a2) + 90
        o.append(f'<g transform="translate({wrist[0]:.1f},{wrist[1]:.1f}) '
                 f'rotate({deg:.1f}) scale({hand_s:.3f})">'
                 + hand(0, 0, 1.0, pal or P, shade=shade, ring=False,
                        flip=flip, seed=seed + ":hand") + '</g>')
    return "".join(o), wrist


def _eokkae_body(cx, cy, s=1.0, seed="eokb", arm_l=None, arm_r=None):
    """A wide trapezoid with almost no neck. Shoulders arrive before he does."""
    o = []
    S = lambda *p: [(cx + x * s, cy + y * s) for x, y in p]
    neck = S((-48, -176), (48, -176), (54, -66), (-54, -66))
    o.append(jitter_poly(neck, P["skin_shade"], amp=1.2, seed=seed + ":neck"))
    o.append(ink(neck, width=3.6, closed=True, seed=seed + ":necko", wobble=0.5))

    a1l, a2l = arm_l or (2.45, 1.85)
    a1r, a2r = arm_r or (0.72, 1.35)
    seg, _ = _arm(cx - 148 * s, cy - 54 * s, a1l, 108 * s, a2l, 96 * s, 32 * s,
                  P["violet"], seed + ":aL", P, hand_s=0.52 * s, shade=True)
    o.append(seg)

    coat = S((-158, -78), (-86, -116), (86, -118), (160, -76), (150, 172),
             (-148, 174))
    o.append(jitter_poly(coat, P["cobalt"], amp=2.0, seed=seed + ":coat"))
    o.append(jitter_poly(S((-158, -78), (-86, -116), (-44, -112), (-54, 174),
                           (-148, 174)), P["violet"], amp=1.6,
                         seed=seed + ":coatsh"))
    for i in range(5):
        y = -46 + i * 46
        o.append(ink(S((-154 + i * 2, y), (0, y - 8), (156 - i * 2, y)), width=3.4,
                     seed=f"{seed}:seam{i}", wobble=0.8))
    o.append(dash_row(cx - 136 * s, cy + 170 * s, cx + 140 * s, cy + 170 * s,
                      n=14, length=11 * s, width=2.2, seed=seed + ":hem"))
    o.append(ink(S((-50, -104), (0, -70), (50, -106)), width=4.4,
                 seed=seed + ":collar", wobble=0.6))
    o.append(ink(coat, width=12.0, closed=True, seed=seed + ":out", wobble=0.9))

    seg, wrist = _arm(cx + 150 * s, cy - 52 * s, a1r, 104 * s, a2r, 92 * s, 30 * s,
                      P["cobalt"], seed + ":aR", P, hand_s=0.0)
    o.append(seg)
    o.append(f'<g transform="translate({wrist[0]:.1f},{wrist[1]:.1f}) '
             f'rotate(8) scale({0.5 * s:.3f})">'
             + hand(0, 30, 1.0, P, shade=False, ring=False, seed=seed + ":handR")
             + '</g>')
    # the phone, on top of the hand -- it is why he never looked up
    o.append(jitter_poly([(wrist[0] - 30 * s, wrist[1] - 54 * s),
                          (wrist[0] + 30 * s, wrist[1] - 54 * s),
                          (wrist[0] + 30 * s, wrist[1] + 24 * s),
                          (wrist[0] - 30 * s, wrist[1] + 24 * s)],
                         INK, amp=0.8, seed=seed + ":phone", smooth=False))
    o.append(jitter_poly([(wrist[0] - 23 * s, wrist[1] - 47 * s),
                          (wrist[0] + 23 * s, wrist[1] - 47 * s),
                          (wrist[0] + 23 * s, wrist[1] + 16 * s),
                          (wrist[0] - 23 * s, wrist[1] + 16 * s)],
                         P["lilac"], amp=0.6, seed=seed + ":screen", smooth=False))
    o.append(ink([(wrist[0] - 30 * s, wrist[1] - 54 * s),
                  (wrist[0] + 30 * s, wrist[1] - 54 * s),
                  (wrist[0] + 30 * s, wrist[1] + 24 * s),
                  (wrist[0] - 30 * s, wrist[1] + 24 * s)], width=3.4, closed=True,
                 seed=seed + ":phoneo", wobble=0.4, smooth=False))
    return "".join(o)


def _sangja_body(cx, cy, s=1.0, seed="sangb", box=True):
    """Thin and vertical, and both arms are already full."""
    o = []
    S = lambda *p: [(cx + x * s, cy + y * s) for x, y in p]
    neck = S((-26, -178), (26, -178), (30, -78), (-30, -78))
    o.append(jitter_poly(neck, P["skin_shade"], amp=1.0, seed=seed + ":neck"))
    o.append(ink(neck, width=3.2, closed=True, seed=seed + ":necko", wobble=0.5))

    torso = S((-74, -84), (-34, -110), (38, -110), (78, -82), (66, 170), (-62, 172))
    o.append(jitter_poly(torso, P["cream"], amp=1.6, seed=seed + ":shirt"))
    o.append(jitter_poly(S((-74, -84), (-34, -110), (-8, -108), (-16, 172),
                           (-62, 172)), P["violet"], amp=1.4, seed=seed + ":shirtsh"))
    o.append(ink(S((-32, -106), (0, -74), (34, -106)), width=3.8,
                 seed=seed + ":collar", wobble=0.6))
    for i in range(4):
        o.append(f'<circle cx="{cx:.1f}" cy="{cy + (-40 + i * 50) * s:.1f}" '
                 f'r="{5 * s:.1f}" fill="{INK}"/>')
    o.append(ink(torso, width=11.5, closed=True, seed=seed + ":out", wobble=0.8))

    # both arms clamped round the box
    seg, _ = _arm(cx - 72 * s, cy - 70 * s, 1.22, 92 * s, 0.16, 86 * s, 22 * s,
                  P["violet"], seed + ":aL", P, hand_s=0.42 * s, shade=True)
    o.append(seg)
    if box:
        o.append(cardboard_box(cx, cy + 34 * s, 168 * s, 118 * s, seed=seed + ":box"))
    seg, _ = _arm(cx + 76 * s, cy - 68 * s, 1.92, 92 * s, 2.98, 86 * s, 22 * s,
                  P["cream"], seed + ":aR", P, hand_s=0.42 * s, flip=True)
    o.append(seg)
    return "".join(o)


def _ajumma_body(cx, cy, s=1.0, seed="ajb"):
    """Short, round, and already carrying her own things."""
    o = []
    S = lambda *p: [(cx + x * s, cy + y * s) for x, y in p]
    neck = S((-34, -162), (34, -162), (38, -72), (-38, -72))
    o.append(jitter_poly(neck, P["skin_shade"], amp=1.0, seed=seed + ":neck"))
    o.append(ink(neck, width=3.2, closed=True, seed=seed + ":necko", wobble=0.5))

    seg, _ = _arm(cx - 108 * s, cy - 54 * s, 1.72, 84 * s, 1.52, 76 * s, 26 * s,
                  "#1f4d37", seed + ":aL", P, hand_s=0.46 * s, shade=True)
    o.append(seg)
    o.append(jitter_poly(S((-146, 30), (-96, 28), (-92, 96), (-142, 98)),
                         P["cream"], amp=1.2, seed=seed + ":sleeveL", smooth=False))
    o.append(dash_row(cx - 142 * s, cy + 62 * s, cx - 96 * s, cy + 60 * s,
                      n=4, length=10 * s, width=2.0, seed=seed + ":slvband"))
    o.append(ink(S((-146, 30), (-96, 28), (-92, 96), (-142, 98)), width=5.0,
                 closed=True, seed=seed + ":sleeveLo", wobble=0.6, smooth=False))

    coat = S((-116, -70), (-60, -102), (62, -102), (118, -68), (104, 140), (-100, 142))
    o.append(jitter_poly(coat, P["green"], amp=1.8, seed=seed + ":coat"))
    o.append(jitter_poly(S((-116, -70), (-60, -102), (-30, -100), (-38, 142),
                           (-100, 142)), "#1f4d37", amp=1.4, seed=seed + ":coatsh"))
    g = np.random.default_rng(5)
    for i in range(14):
        px = cx + g.uniform(-92, 94) * s
        py = cy + g.uniform(-54, 126) * s
        r = 10 * s
        o.append(ink([(px + np.cos(t) * r, py + np.sin(t) * r)
                      for t in np.linspace(0, 2 * np.pi, 9)[:-1]],
                     width=2.2, closed=True, seed=f"{seed}:med{i}", wobble=0.4))
        o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{2.8*s:.1f}" fill="{P["gold"]}"/>')
    o.append(ink(S((-38, -96), (0, -64), (40, -96)), width=4.0,
                 seed=seed + ":collar", wobble=0.6))
    o.append(ink(coat, width=11.5, closed=True, seed=seed + ":out", wobble=0.9))

    seg, wrist = _arm(cx + 108 * s, cy - 52 * s, 1.30, 84 * s, 1.46, 72 * s, 26 * s,
                      P["green"], seed + ":aR", P, hand_s=0.0)
    o.append(seg)
    # her shopping bag, so the lift has a reason to be full
    bag = [(wrist[0] - 74 * s, wrist[1] + 18 * s), (wrist[0] + 74 * s, wrist[1] + 18 * s),
           (wrist[0] + 58 * s, wrist[1] + 172 * s), (wrist[0] - 58 * s, wrist[1] + 172 * s)]
    o.append(jitter_poly(bag, P["cream"], amp=1.2, seed=seed + ":bag", smooth=False))
    o.append(ink([(wrist[0] - 46 * s, wrist[1] + 18 * s),
                  (wrist[0], wrist[1] - 42 * s),
                  (wrist[0] + 46 * s, wrist[1] + 18 * s)], width=5.0,
                 seed=seed + ":handle", wobble=0.5))
    o.append(dash_row(wrist[0] - 64 * s, wrist[1] + 92 * s,
                      wrist[0] + 64 * s, wrist[1] + 92 * s, n=8, length=14 * s,
                      width=2.2, seed=seed + ":bagband"))
    o.append(ink([(wrist[0] - 30 * s, wrist[1] + 130 * s),
                  (wrist[0] + 6 * s, wrist[1] + 118 * s),
                  (wrist[0] + 34 * s, wrist[1] + 136 * s)], width=3.0,
                 seed=seed + ":bagitem", wobble=0.5, color=P["green"]))
    o.append(ink(bag, width=4.4, closed=True, seed=seed + ":bago",
                 wobble=0.7, smooth=False))
    o.append(f'<g transform="translate({wrist[0]:.1f},{wrist[1]:.1f}) '
             f'rotate(6) scale({0.46 * s:.3f})">'
             + hand(0, 0, 1.0, P, shade=False, ring=True, seed=seed + ":handR")
             + '</g>')
    return "".join(o)


def eokkae_body(cx, cy, s=1.0, seed="eokb", arm_l=None, arm_r=None):
    with width_scale(max(s, 0.35)):
        return _eokkae_body(cx, cy, s, seed, arm_l, arm_r)


def sangja_body(cx, cy, s=1.0, seed="sangb", box=True):
    with width_scale(max(s, 0.35)):
        return _sangja_body(cx, cy, s, seed, box)


def ajumma_body(cx, cy, s=1.0, seed="ajb"):
    with width_scale(max(s, 0.35)):
        return _ajumma_body(cx, cy, s, seed)
# =============================================================================
# 2. SANGJA ("box") -- thin, vertical, arms full. Long drooping nose, round
#    glasses, hair in tufts. Cannot defend himself: he is holding the box.
# =============================================================================
def _sangja_head(cx, cy, s=1.0, expr="neutral", seed="sang") -> str:
    o = []
    S = lambda *p: [(cx + x * s, cy + y * s) for x, y in p]

    skull = S((-58, -96), (0, -112), (60, -94), (68, -12), (54, 56),
              (24, 96), (-20, 98), (-52, 52), (-64, -10))
    o.append(jitter_poly(skull, P["skin"], amp=1.5, seed=seed + ":skull"))
    o.append(_blush(cx - 44 * s, cy + 34 * s, 26 * s, 22 * s, seed + ":bL"))
    o.append(_blush(cx + 44 * s, cy + 30 * s, 26 * s, 22 * s, seed + ":bR"))
    o.append(_light(S((14, -70), (56, -58), (62, -20), (18, -34)), seed + ":li"))

    # a messy mop, not horns: one ink mass with a barbed upper edge
    mop = S((-64, -56), (-74, -80), (-58, -100), (-30, -118), (6, -124),
            (46, -114), (70, -92), (74, -64), (66, -52),
            (52, -72), (32, -56), (12, -76), (-10, -58), (-30, -78), (-46, -56))
    o.append(jitter_poly(mop, INK, amp=2.0, seed=seed + ":mop"))
    for i, (bx, by, a, ln) in enumerate(((-46, -102, -2.3, 26), (-8, -116, -1.75, 32),
                                         (28, -118, -1.25, 28), (58, -98, -0.75, 22))):
        tip = (bx + np.cos(a) * ln, by + np.sin(a) * ln)
        o.append(ink(S((bx, by), ((bx + tip[0]) / 2, (by + tip[1]) / 2 - 3), tip),
                     width=7.0, seed=f"{seed}:flick{i}", wobble=0.5,
                     taper=(0.06, 0.55), color=INK))
    o.append(ticks(cx - 52 * s, cy - 60 * s, cx + 54 * s, cy - 56 * s,
                   n=9, length=7 * s, width=1.8, angle=-np.pi / 2,
                   seed=seed + ":fringe", jitter=5))

    o.append(eye(cx - 26 * s, cy - 18 * s, 38 * s, 24 * s, P, expr=expr,
                 seed=seed + ":eL"))
    o.append(eye(cx + 26 * s, cy - 20 * s, 38 * s, 24 * s, P, expr=expr, flip=True,
                 seed=seed + ":eR"))
    # round glasses, the second half of his read
    for sx in (-1, 1):
        r = 34 * s
        o.append(f'<circle cx="{cx + sx*26*s:.1f}" cy="{cy - 19*s:.1f}" r="{r:.1f}" '
                 f'fill="{P["lilac"]}" fill-opacity="0.34"/>')
        o.append(ink([(cx + sx * 26 * s + np.cos(t) * r, cy - 19 * s + np.sin(t) * r)
                      for t in np.linspace(0, 2 * np.pi, 15)[:-1]],
                     width=10.5, closed=True, seed=f"{seed}:gl{sx}", wobble=0.45))
        o.append(ink(S((sx * 60, -22), (sx * 68, -26)), width=4.0,
                     seed=f"{seed}:temple{sx}", wobble=0.3))
        # one sparkle glint on the lens
        o.append(ink(S((sx * 26 - 16, -34), (sx * 26 - 4, -28)), width=3.0,
                     seed=f"{seed}:glint{sx}", color=P["cream"], wobble=0.2))
    o.append(ink(S((-8, -20), (8, -20)), width=8.0, seed=seed + ":bridge"))

    # the long drooping nose
    o.append(jitter_poly(S((-4, -8), (10, 26), (14, 56), (0, 62), (-12, 40), (-14, 8)),
                         P["skin"], amp=1.0, seed=seed + ":nosef"))
    o.append(ink(S((-4, -8), (10, 26), (14, 56), (0, 62), (-12, 40)),
                 width=7.5, seed=seed + ":nose", wobble=0.6))
    o.append(dots(cx - 2 * s, cy + 60 * s, 12 * s, 4 * s, n=5, r=1.5 * s,
                  seed=seed + ":nostril"))

    drop = {"shock": 0.95, "anger": 0.4, "grief": 0.3}.get(expr, 0.0)
    o.append(mouth(cx, cy + 76 * s, 64 * s, drop=drop, pal=P, seed=seed + ":mouth"))
    o.append(ink(S((-34, 44), (-42, 72)), width=4.6, seed=seed + ":foldL", wobble=0.6))
    o.append(ink(S((30, 42), (40, 70)), width=4.6, seed=seed + ":foldR", wobble=0.6))
    o.append(ticks(cx - 46 * s, cy + 84 * s, cx + 46 * s, cy + 86 * s,
                   n=24, length=7 * s, width=1.8, seed=seed + ":pore", jitter=13))
    o.append(ticks(cx - 50 * s, cy + 6 * s, cx - 34 * s, cy + 50 * s,
                   n=12, length=7 * s, width=1.7, seed=seed + ":tkL", jitter=11))
    o.append(ticks(cx + 36 * s, cy + 4 * s, cx + 52 * s, cy + 48 * s,
                   n=12, length=7 * s, width=1.7, seed=seed + ":tkR", jitter=11))
    o.append(ink(skull, width=10.5, closed=True, seed=seed + ":out", wobble=0.8))
    return "".join(o)


# =============================================================================
# 3. AJUMMA -- short, round, a tight perm. The reaction in the lift.
# =============================================================================
def _ajumma_head(cx, cy, s=1.0, expr="neutral", seed="aj") -> str:
    o = []
    S = lambda *p: [(cx + x * s, cy + y * s) for x, y in p]
    skull = S((-88, -40), (-52, -82), (18, -88), (80, -58), (92, 6),
              (66, 72), (10, 94), (-48, 80), (-86, 24))
    o.append(jitter_poly(skull, P["skin"], amp=1.6, seed=seed + ":skull"))
    o.append(_blush(cx - 58 * s, cy + 26 * s, 36 * s, 28 * s, seed + ":bL"))
    o.append(_blush(cx + 58 * s, cy + 22 * s, 36 * s, 28 * s, seed + ":bR"))
    o.append(_light(S((22, -52), (74, -40), (82, 0), (28, -14)), seed + ":li"))
    o.append(_light(S((-34, 44), (18, 56), (6, 82), (-34, 70)), seed + ":li2"))

    # the perm: a real mass of hair with tight curl bumps all round the edge
    g = np.random.default_rng(11)
    mass = []
    for i in range(19):
        a = np.pi * (-0.06 + 1.12 * i / 18)
        rx, ry = 112 * s, 96 * s
        mass.append((cx - np.cos(a) * rx, cy - 34 * s - np.sin(a) * ry))
    mass += [(cx + 74 * s, cy - 54 * s), (cx + 10 * s, cy - 86 * s),
             (cx - 72 * s, cy - 52 * s)]
    o.append(jitter_poly(mass, INK, amp=2.4, seed=seed + ":perm"))
    for i in range(22):
        a = np.pi * (-0.04 + 1.08 * i / 21)
        rx, ry = 112 * s, 96 * s
        px = cx - np.cos(a) * rx
        py = cy - 34 * s - np.sin(a) * ry
        r = (13 + g.uniform(-3, 4)) * s
        o.append(jitter_poly([(px + np.cos(t) * r, py + np.sin(t) * r)
                              for t in np.linspace(0, 2 * np.pi, 9)[:-1]],
                             INK, amp=1.0, seed=f"{seed}:curl{i}"))
    # a hiking visor, worn indoors, straight off any Korean apartment lobby
    vis = S((-108, -72), (-44, -100), (36, -100), (100, -70), (110, -50), (-114, -52))
    o.append(jitter_poly(vis, P["gold"], amp=1.6, seed=seed + ":visor"))
    o.append(jitter_poly(S((-114, -52), (110, -50), (100, -38), (-106, -40)),
                         "#a8761f", amp=1.2, seed=seed + ":visorsh", smooth=False))
    o.append(dash_row(cx - 88 * s, cy - 80 * s, cx + 86 * s, cy - 80 * s,
                      n=10, length=9 * s, width=2.0, seed=seed + ":visorband"))
    o.append(ink(vis, width=6.5, closed=True, seed=seed + ":visoro", wobble=0.7))
    o.append(eye(cx - 34 * s, cy - 4 * s, 40 * s, 22 * s, P, expr=expr,
                 seed=seed + ":eL"))
    o.append(eye(cx + 32 * s, cy - 6 * s, 40 * s, 22 * s, P, expr=expr, flip=True,
                 seed=seed + ":eR"))
    o.append(ink(S((-2, 10), (-10, 32), (4, 40), (20, 34)), width=3.6,
                 seed=seed + ":nose", wobble=0.6))
    drop = {"shock": 0.9, "anger": 0.45}.get(expr, 0.0)
    o.append(mouth(cx + 2 * s, cy + 58 * s, 72 * s, drop=drop, pal=P,
                   grin=(expr == "smug"), seed=seed + ":mouth"))
    o.append(ink(S((-28, 32), (-44, 62), (-32, 82)), width=5.2,
                 seed=seed + ":foldL", wobble=0.7))
    o.append(ink(S((30, 30), (48, 60), (36, 80)), width=5.2,
                 seed=seed + ":foldR", wobble=0.7))
    o.append(ink(S((-40, 86), (6, 102), (48, 84)), width=4.6,
                 seed=seed + ":chin2", wobble=0.6))
    o.append(ticks(cx - 62 * s, cy - 24 * s, cx - 38 * s, cy + 40 * s,
                   n=14, length=7 * s, width=1.8, seed=seed + ":tkL", jitter=12))
    o.append(ticks(cx + 42 * s, cy - 26 * s, cx + 66 * s, cy + 38 * s,
                   n=14, length=7 * s, width=1.8, seed=seed + ":tkR", jitter=12))
    o.append(ticks(cx - 40 * s, cy + 76 * s, cx + 44 * s, cy + 78 * s,
                   n=20, length=6 * s, width=1.6, seed=seed + ":tkC", jitter=12))
    o.append(ink(skull, width=11.5, closed=True, seed=seed + ":out", wobble=0.8))
    return "".join(o)


# --- props: every noun in the script gets a visual ---------------------------
def cardboard_box(cx, cy, w, h, seed="box") -> str:
    o = []
    half_w, half_h = w / 2, h / 2
    face = [(cx - half_w, cy - half_h), (cx + half_w, cy - half_h),
            (cx + half_w, cy + half_h), (cx - half_w, cy + half_h)]
    o.append(jitter_poly(face, "#c8913f", amp=1.4, seed=seed + ":f", smooth=False))
    o.append(jitter_poly([(cx - half_w, cy - half_h), (cx + half_w, cy - half_h),
                          (cx + half_w, cy - half_h + h * 0.22),
                          (cx - half_w, cy - half_h + h * 0.22)],
                         P["gold"], amp=1.0, seed=seed + ":lid", smooth=False))
    o.append(ink([(cx, cy - half_h), (cx, cy + half_h)], width=3.2,
                 seed=seed + ":tape", wobble=0.5))
    o.append(ink([(cx - half_w, cy - half_h + h * 0.22),
                  (cx + half_w, cy - half_h + h * 0.22)], width=3.0,
                 seed=seed + ":lidline", wobble=0.6))
    # a delivery label, drawn not typed
    lw, lh = w * 0.3, h * 0.26
    lx, ly = cx + w * 0.22, cy + h * 0.16
    o.append(jitter_poly([(lx - lw / 2, ly - lh / 2), (lx + lw / 2, ly - lh / 2),
                          (lx + lw / 2, ly + lh / 2), (lx - lw / 2, ly + lh / 2)],
                         P["cream"], amp=0.8, seed=seed + ":lab", smooth=False))
    for i in range(3):
        o.append(ink([(lx - lw * 0.36, ly - lh * 0.22 + i * lh * 0.26),
                      (lx + lw * 0.3, ly - lh * 0.24 + i * lh * 0.26)],
                     width=2.0, seed=f"{seed}:labln{i}", wobble=0.5))
    o.append(ink([(lx - lw / 2, ly - lh / 2), (lx + lw / 2, ly - lh / 2),
                  (lx + lw / 2, ly + lh / 2), (lx - lw / 2, ly + lh / 2)],
                 width=2.6, closed=True, seed=seed + ":labo", wobble=0.4, smooth=False))
    o.append(ticks(cx - half_w * 0.7, cy + half_h * 0.5, cx + half_w * 0.1,
                   cy + half_h * 0.55, n=8, length=5, width=1.3,
                   seed=seed + ":grain", jitter=6))
    o.append(ink(face, width=4.4, closed=True, seed=seed + ":o",
                 wobble=0.7, smooth=False))
    return "".join(o)


# --- every part scales its own ink with it -----------------------------------
def eokkae_head(cx, cy, s=1.0, expr="neutral", seed="eok"):
    with width_scale(max(s, 0.35)):
        return _eokkae_head(cx, cy, s, expr, seed)


def sangja_head(cx, cy, s=1.0, expr="neutral", seed="sang"):
    with width_scale(max(s, 0.35)):
        return _sangja_head(cx, cy, s, expr, seed)


def ajumma_head(cx, cy, s=1.0, expr="neutral", seed="aj"):
    with width_scale(max(s, 0.35)):
        return _ajumma_head(cx, cy, s, expr, seed)
