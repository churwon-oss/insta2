"""ELEVATOR sets, built in depth layers so the camera gets parallax.

Daylight interior: one shaft from the lobby window falls as a warm patch on a
cool room. Two flat tones, split by hard diagonal edges. Nothing is a gradient.
"""
from __future__ import annotations

import numpy as np
from kit.ink import INK, ink, ticks, dots, dash_row, crack, course_lines, jitter_poly
from .palette import PAL

P = PAL
SET_W, SET_H = 1500, 2000     # drawn wider than frame so the camera can move


def _glint(x, y, r=14.0, seed="glint") -> str:
    """One sparkle on any lamp, coin, blade -- or a lift button."""
    o = [ink([(x - r, y), (x - r * 0.2, y - r * 0.2), (x + r, y),
              (x + r * 0.2, y + r * 0.2)], width=4.0, closed=True,
             seed=seed + ":h", color=P["cream"], wobble=0.2),
         ink([(x, y - r), (x + r * 0.2, y - r * 0.2), (x, y + r),
              (x - r * 0.2, y + r * 0.2)], width=4.0, closed=True,
             seed=seed + ":v", color=P["cream"], wobble=0.2)]
    return "".join(o)


def _panel(x, y, seed="panel") -> str:
    """Call panel: two buttons, the lit one gold with a glint."""
    o = [jitter_poly([(x - 34, y - 70), (x + 34, y - 70), (x + 34, y + 70),
                      (x - 34, y + 70)], P["violet"], amp=1.2,
                     seed=seed + ":plate", smooth=False)]
    for i, lit in enumerate((True, False)):
        by = y - 32 + i * 64
        o.append(jitter_poly([(x + np.cos(t) * 21, by + np.sin(t) * 21)
                              for t in np.linspace(0, 2 * np.pi, 13)[:-1]],
                             P["gold"] if lit else P["cream"], amp=0.8,
                             seed=f"{seed}:b{i}"))
        o.append(ink([(x + np.cos(t) * 21, by + np.sin(t) * 21)
                      for t in np.linspace(0, 2 * np.pi, 13)[:-1]],
                     width=3.0, closed=True, seed=f"{seed}:bo{i}", wobble=0.4))
        o.append(ink([(x - 9, by + (-1 if i == 0 else 1) * 7),
                      (x, by + (-1 if i == 0 else 1) * -7),
                      (x + 9, by + (-1 if i == 0 else 1) * 7)],
                     width=3.0, seed=f"{seed}:ar{i}", wobble=0.3))
    o.append(_glint(x + 20, y - 48, 13, seed + ":g"))
    o.append(ink([(x - 34, y - 70), (x + 34, y - 70), (x + 34, y + 70),
                  (x - 34, y + 70)], width=3.6, closed=True,
                 seed=seed + ":plateo", wobble=0.5, smooth=False))
    return "".join(o)


def _indicator(x, y, seed="ind") -> str:
    """Floor indicator above the doors. The number is drawn, not typed."""
    o = [jitter_poly([(x - 92, y - 40), (x + 92, y - 40), (x + 92, y + 40),
                      (x - 92, y + 40)], INK, amp=1.0, seed=seed + ":box",
                     smooth=False)]
    o.append(ink([(x - 18, y - 22), (x - 2, y - 28), (x - 2, y + 24)],
                 width=9.0, seed=seed + ":one", color=P["gold"], wobble=0.3))
    o.append(ink([(x - 18, y + 24), (x + 16, y + 24)], width=9.0,
                 seed=seed + ":base", color=P["gold"], wobble=0.3))
    o.append(ink([(x + 40, y - 26), (x + 66, y - 26), (x + 42, y + 24),
                  (x + 70, y + 24)], width=8.0, seed=seed + ":two",
                 color=P["gold"], wobble=0.3))
    o.append(_glint(x + 80, y - 30, 11, seed + ":g"))
    return "".join(o)


# =============================================================================
# LOBBY -- outside the lift. The shaft of daylight lands here.
# =============================================================================
def lobby_layers(door_open: float = 0.0) -> dict:
    cx = SET_W / 2
    back, mid, fg, leaves = [], [], [], []

    # --- back: cool wall, the window, the warm patch it throws, the plant ----
    back.append(jitter_poly([(0, 0), (SET_W, 0), (SET_W, SET_H), (0, SET_H)],
                            P["cream"], amp=0, seed="wall", smooth=False))
    back.append(jitter_poly([(0, 0), (SET_W, 0), (SET_W, 1180), (0, 1340)],
                            P["violet"], amp=2.0, seed="wallcool", smooth=False))
    # window, left, pale blue daylight
    back.append(jitter_poly([(78, 300), (430, 282), (430, 760), (78, 782)],
                            "#9fc4e8", amp=1.6, seed="win", smooth=False))
    for i in range(1, 3):
        back.append(ink([(78 + 352 * i / 3, 288), (78 + 352 * i / 3, 772)],
                        width=4.0, seed=f"winmul{i}", wobble=0.5))
    back.append(ink([(78, 300), (430, 282), (430, 760), (78, 782)], width=6.0,
                    closed=True, seed="wino", wobble=0.7, smooth=False))
    back.append(_glint(360, 350, 18, "winglint"))
    # the shaft: one warm patch, hard diagonal edges, on the cool room
    back.append(jitter_poly([(120, 790), (470, 760), (980, 1700), (470, 1760)],
                            P["skin_light"], amp=2.4, seed="shaft", smooth=False))
    back.append(jitter_poly([(120, 790), (300, 776), (700, 1720), (470, 1760)],
                            P["cream"], amp=2.0, seed="shaft2", smooth=False))
    # wainscot band along the lower wall
    back.append(jitter_poly([(0, 1180), (SET_W, 1140), (SET_W, 1640), (0, 1640)],
                            "#4a4470", amp=2.0, seed="wainscot", smooth=False))
    back.append(course_lines(0, 1150, SET_W, 490, rows=3, width=2.2, seed="wains"))
    back.append(ink([(0, 1180), (SET_W, 1140)], width=5.0, seed="wainline", wobble=0.8))
    back.append(_mailboxes(86, 880, 300, 280, 3, 3, "mail"))
    back.append(_board(1150, 400, 300, 300, "board"))
    back.append(_extinguisher(170, 1340, 1.0, "ext"))
    # the plant is its own layer so its leaves can move frame to frame

    # --- mid: the lift doors, frame, panel, indicator -----------------------
    dl, dr = cx - 300, cx + 300
    _mid_real = mid
    gap = door_open * 290
    mid.append(jitter_poly([(dl - 54, 380), (dr + 54, 380), (dr + 54, 1640),
                            (dl - 54, 1640)], P["violet"], amp=1.4,
                           seed="frame", smooth=False))
    # the dark shaft behind the doors
    mid.append(jitter_poly([(dl, 420), (dr, 420), (dr, 1620), (dl, 1620)],
                           "#120a14", amp=1.0, seed="void", smooth=False))
    for side, sign in ((dl, 1), (dr, -1)):
        # the leaf retracts toward its own jamb: the opening grows from the middle
        x0 = side
        inner = cx - sign * gap
        leaf = [(x0, 420), (inner, 420), (inner, 1620), (x0, 1620)]
        mid = leaves  # the leaves slide; everything behind them does not
        mid.append(jitter_poly(leaf, P["cobalt"], amp=1.6,
                               seed=f"leaf{sign}", smooth=False))
        # brushed metal: vertical tick rows, never long hatching
        for i in range(7):
            u = (i + 0.5) / 7
            lx = x0 + (inner - x0) * u
            mid.append(ticks(lx, 470, lx, 1570, n=13, length=9, width=1.5,
                             angle=np.pi / 2, seed=f"brush{sign}{i}", jitter=7))
        mid.append(jitter_poly([(inner, 420), (inner - sign * 110, 420),
                                (inner - sign * 110, 1620), (inner, 1620)],
                               P["violet"], amp=1.2, seed=f"leafsh{sign}",
                               smooth=False, alpha=0.55))
        mid.append(ink(leaf, width=5.0, closed=True, seed=f"leafo{sign}",
                       wobble=0.7, smooth=False))
    mid = _mid_real
    mid.append(ink([(dl - 54, 380), (dr + 54, 380), (dr + 54, 1640), (dl - 54, 1640)],
                   width=6.0, closed=True, seed="frameo", wobble=0.8, smooth=False))
    mid.append(_indicator(cx, 330, "ind"))
    mid.append(_panel(dr + 150, 1000, "panel"))
    mid.append(_ceiling_lights("clight"))
    mid.append(_notice(dl - 230, 760, 170, 210, "doornotice"))

    # --- fg: the tiled floor and a pillar edge ------------------------------
    fg.append(jitter_poly([(0, 1640), (SET_W, 1640), (SET_W, SET_H), (0, SET_H)],
                          P["violet"], amp=2.0, seed="floor", smooth=False))
    fg.append(jitter_poly([(300, 1640), (980, 1640), (1240, SET_H), (120, SET_H)],
                          P["skin_light"], amp=2.4, seed="floorlit", smooth=False))
    fg.append(course_lines(0, 1640, SET_W, 360, rows=3, width=2.4, seed="tiles"))
    for i in range(1, 6):
        x = SET_W * i / 6
        fg.append(ink([(x, 1640), (x + (x - SET_W / 2) * 0.42, SET_H)],
                      width=2.4, seed=f"tilev{i}", wobble=0.6))
    fg.append(_mat(520, 1700, 460, 130, "mat"))
    fg.append(ink([(0, 1640), (SET_W, 1640)], width=5.0, seed="floorline", wobble=0.8))
    return dict(back="".join(back), mid="".join(mid), fg="".join(fg),
                leaves="".join(leaves))


def plant(x, y, seed="plant", sway=0.0) -> str:
    """Background life. sway drifts the leaves frame to frame."""
    o = []
    pot = [(x - 72, y), (x + 72, y), (x + 54, y + 150), (x - 54, y + 150)]
    o.append(jitter_poly(pot, P["gold"], amp=1.4, seed=seed + ":pot", smooth=False))
    o.append(jitter_poly([(x - 72, y), (x - 20, y), (x - 36, y + 150), (x - 54, y + 150)],
                         "#a8761f", amp=1.0, seed=seed + ":potsh", smooth=False))
    o.append(dash_row(x - 60, y + 40, x + 62, y + 40, n=7, length=11, width=2.0,
                      seed=seed + ":band"))
    o.append(ink(pot, width=4.6, closed=True, seed=seed + ":poto",
                 wobble=0.7, smooth=False))
    g = np.random.default_rng(3)
    for i in range(9):
        a = -np.pi / 2 + (i - 4) * 0.28 + sway * (0.05 + 0.03 * (i % 3))
        ln = (170 + g.uniform(-40, 50))
        tipx, tipy = x + np.cos(a) * ln, y + np.sin(a) * ln
        midx, midy = x + np.cos(a) * ln * 0.55, y + np.sin(a) * ln * 0.55
        w = 34
        leaf = [(x, y - 6),
                (midx + np.cos(a + 1.57) * w, midy + np.sin(a + 1.57) * w),
                (tipx, tipy),
                (midx - np.cos(a + 1.57) * w, midy - np.sin(a + 1.57) * w)]
        o.append(jitter_poly(leaf, P["green"] if i % 2 else "#24573e", amp=1.4,
                             seed=f"{seed}:lf{i}"))
        o.append(ink([(x, y - 6), (midx, midy), (tipx, tipy)], width=2.2,
                     seed=f"{seed}:vein{i}", wobble=0.5))
        o.append(ink(leaf, width=3.2, closed=True, seed=f"{seed}:lfo{i}", wobble=0.6))
    return "".join(o)


# =============================================================================
# LIFT INTERIOR -- cool box, mirror back wall, button column.
# =============================================================================
def lift_layers() -> dict:
    cx = SET_W / 2
    back, mid, fg = [], [], []

    back.append(jitter_poly([(0, 0), (SET_W, 0), (SET_W, SET_H), (0, SET_H)],
                            P["violet"], amp=0, seed="liftwall", smooth=False))
    # mirror back wall: a paler panel with a hard diagonal split
    mirror = [(300, 300), (1200, 300), (1200, 1600), (300, 1600)]
    back.append(jitter_poly(mirror, P["cobalt"], amp=1.4, seed="mirror", smooth=False))
    back.append(jitter_poly([(300, 300), (820, 300), (1200, 1130), (1200, 1600),
                             (300, 1600)], "#1d2c7a", amp=2.0, seed="mirrorsh",
                            smooth=False))
    back.append(_glint(980, 470, 22, "mirrorglint"))
    back.append(ink(mirror, width=5.0, closed=True, seed="mirroro",
                    wobble=0.7, smooth=False))
    # handrail across the back
    back.append(jitter_poly([(300, 1180), (1200, 1180), (1200, 1222), (300, 1222)],
                            P["gold"], amp=1.0, seed="rail", smooth=False))
    back.append(ink([(300, 1180), (1200, 1180), (1200, 1222), (300, 1222)],
                    width=4.2, closed=True, seed="railo", wobble=0.5, smooth=False))
    back.append(_glint(560, 1196, 12, "railglint"))

    # ceiling lamp: the warm patch in a cool box
    mid.append(jitter_poly([(560, 120), (940, 120), (980, 250), (520, 250)],
                           P["cream"], amp=1.4, seed="lamp", smooth=False))
    mid.append(_glint(750, 190, 26, "lampglint"))
    mid.append(ink([(560, 120), (940, 120), (980, 250), (520, 250)], width=4.6,
                   closed=True, seed="lampo", wobble=0.6, smooth=False))
    mid.append(jitter_poly([(540, 250), (960, 250), (1090, 700), (410, 700)],
                           P["skin_light"], amp=2.4, seed="lampcone",
                           smooth=False, alpha=0.30))
    # the warm patch the lamp actually throws, on the floor, hard-edged

    # button column
    for i in range(6):
        by = 820 + i * 92
        lit = (i == 2)
        mid.append(jitter_poly([(1268 + np.cos(t) * 26, by + np.sin(t) * 26)
                                for t in np.linspace(0, 2 * np.pi, 13)[:-1]],
                               P["gold"] if lit else P["cream"], amp=0.8,
                               seed=f"btn{i}"))
        mid.append(ink([(1268 + np.cos(t) * 26, by + np.sin(t) * 26)
                        for t in np.linspace(0, 2 * np.pi, 13)[:-1]],
                       width=3.2, closed=True, seed=f"btno{i}", wobble=0.4))
    mid.append(_glint(1296, 990, 13, "btnglint"))
    for i in range(6):
        by = 820 + i * 92
        mid.append(ink([(1228, by - 10), (1236, by - 16), (1236, by + 14)],
                       width=5.0, seed=f"bnum{i}", color=P["cream"], wobble=0.3))
    mid.append(_interphone(1268, 640, "phone"))
    mid.append(_ad_frame(250, 420, 240, 320, "ad"))
    mid.append(_vent(600, 60, 300, 110, "vent"))

    fg.append(jitter_poly([(0, 1600), (SET_W, 1600), (SET_W, SET_H), (0, SET_H)],
                          P["cobalt"], amp=1.8, seed="liftfloor", smooth=False))
    fg.append(jitter_poly([(420, 1600), (1080, 1600), (1240, SET_H), (260, SET_H)],
                          P["skin_light"], amp=2.4, seed="liftpatch", smooth=False))
    fg.append(course_lines(0, 1600, SET_W, 400, rows=3, width=2.2, seed="lifttile"))
    fg.append(_mat(480, 1690, 540, 150, "liftmat"))
    fg.append(ink([(0, 1600), (SET_W, 1600)], width=5.0, seed="liftfloorline",
                  wobble=0.8))
    # door frame edges, nearest the camera
    for sx in (0, 1):
        x = 150 if sx == 0 else SET_W - 150
        fg.append(jitter_poly([(x - 60, 240), (x + 60, 240), (x + 60, 1700),
                               (x - 60, 1700)], P["violet"], amp=1.4,
                              seed=f"jamb{sx}", smooth=False))
        fg.append(ink([(x - 60, 240), (x + 60, 240), (x + 60, 1700), (x - 60, 1700)],
                      width=5.0, closed=True, seed=f"jambo{sx}", wobble=0.7,
                      smooth=False))
    return dict(back="".join(back), mid="".join(mid), fg="".join(fg))


# =============================================================================
# Set dressing. Density is what separates a stage from a place.
# =============================================================================
def _scribble(x, y, w, n, seed, width=2.0):
    """Writing read from across a room: marks, not letters."""
    g = np.random.default_rng(abs(hash(seed)) % 9999)
    o = []
    for i in range(n):
        ln = w * g.uniform(0.45, 1.0)
        yy = y + i * (width * 3.2)
        o.append(ink([(x, yy), (x + ln, yy + g.normal(0, 1.2))],
                     width=width, seed=f"{seed}:{i}", wobble=0.4,
                     taper=(0.04, 0.04)))
    return "".join(o)


def _notice(x, y, w, h, seed, tone=None):
    o = [jitter_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
                     tone or P["cream"], amp=1.2, seed=seed + ":p", smooth=False)]
    o.append(_scribble(x + w * 0.12, y + h * 0.22, w * 0.72,
                       max(2, int(h / 26)), seed + ":s", 2.2))
    o.append(ink([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], width=3.0,
                 closed=True, seed=seed + ":o", wobble=0.5, smooth=False))
    return "".join(o)


def _board(x, y, w, h, seed):
    """Notice board: every Korean lobby has one, always too full."""
    o = [jitter_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
                     "#6b5a3c", amp=1.4, seed=seed + ":bg", smooth=False)]
    g = np.random.default_rng(21)
    for i in range(6):
        px = x + 16 + (i % 3) * (w - 40) / 3
        py = y + 18 + (i // 3) * (h - 44) / 2
        o.append(_notice(px, py, (w - 56) / 3, (h - 60) / 2, f"{seed}:n{i}",
                         P["cream"] if i % 2 else "#d8c9a4"))
        o.append(f'<circle cx="{px + (w-56)/6:.0f}" cy="{py + 7:.0f}" r="5" '
                 f'fill="{P["gold"]}"/>')
    o.append(ink([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], width=6.0,
                 closed=True, seed=seed + ":o", wobble=0.6, smooth=False))
    _ = g
    return "".join(o)


def _mailboxes(x, y, w, h, cols, rows, seed):
    o = [jitter_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
                     P["violet"], amp=1.2, seed=seed + ":bg", smooth=False)]
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for cc in range(cols):
            bx, by = x + cc * cw, y + r * ch
            o.append(jitter_poly([(bx + 4, by + 4), (bx + cw - 4, by + 4),
                                  (bx + cw - 4, by + ch - 4), (bx + 4, by + ch - 4)],
                                 "#4a4470", amp=0.8, seed=f"{seed}:c{r}{cc}",
                                 smooth=False))
            o.append(ink([(bx + 10, by + ch - 14), (bx + cw - 10, by + ch - 14)],
                         width=2.6, seed=f"{seed}:slot{r}{cc}", wobble=0.3))
            o.append(f'<circle cx="{bx + cw - 16:.0f}" cy="{by + 16:.0f}" r="4" '
                     f'fill="{P["gold"]}"/>')
            o.append(ink([(bx + 4, by + 4), (bx + cw - 4, by + 4),
                          (bx + cw - 4, by + ch - 4), (bx + 4, by + ch - 4)],
                         width=2.6, closed=True, seed=f"{seed}:o{r}{cc}",
                         wobble=0.4, smooth=False))
    o.append(ink([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], width=5.0,
                 closed=True, seed=seed + ":out", wobble=0.6, smooth=False))
    return "".join(o)


def _extinguisher(x, y, s, seed):
    o = [jitter_poly([(x - 30 * s, y - 86 * s), (x + 30 * s, y - 86 * s),
                      (x + 34 * s, y + 70 * s), (x - 34 * s, y + 70 * s)],
                     "#9e3a2e", amp=1.2, seed=seed + ":body", smooth=False)]
    o.append(jitter_poly([(x - 12 * s, y - 118 * s), (x + 12 * s, y - 118 * s),
                          (x + 14 * s, y - 86 * s), (x - 14 * s, y - 86 * s)],
                         INK, amp=0.8, seed=seed + ":neck", smooth=False))
    o.append(ink([(x - 10 * s, y - 118 * s), (x + 34 * s, y - 128 * s)], width=5.0,
                 seed=seed + ":lever", wobble=0.4))
    o.append(jitter_poly([(x - 24 * s, y - 40 * s), (x + 24 * s, y - 40 * s),
                          (x + 24 * s, y + 6 * s), (x - 24 * s, y + 6 * s)],
                         P["cream"], amp=0.8, seed=seed + ":lab", smooth=False))
    o.append(_scribble(x - 18 * s, y - 30 * s, 34 * s, 3, seed + ":ls", 2.0))
    o.append(ink([(x - 30 * s, y - 86 * s), (x + 30 * s, y - 86 * s),
                  (x + 34 * s, y + 70 * s), (x - 34 * s, y + 70 * s)], width=5.0,
                 closed=True, seed=seed + ":o", wobble=0.6, smooth=False))
    return "".join(o)


def _mat(x, y, w, h, seed):
    o = [jitter_poly([(x, y), (x + w, y), (x + w + h * 0.3, y + h),
                      (x - h * 0.3, y + h)], "#3a3450", amp=2.0,
                     seed=seed + ":m", smooth=False)]
    for i in range(7):
        u = (i + 0.5) / 7
        o.append(ink([(x + w * u, y + 8), (x + w * u + (u - 0.5) * h * 0.6, y + h - 8)],
                     width=2.2, seed=f"{seed}:r{i}", wobble=0.5))
    o.append(ink([(x, y), (x + w, y), (x + w + h * 0.3, y + h), (x - h * 0.3, y + h)],
                 width=4.0, closed=True, seed=seed + ":o", wobble=0.7, smooth=False))
    return "".join(o)


def _ceiling_lights(seed):
    o = []
    for i in range(3):
        x = 230 + i * 520
        o.append(jitter_poly([(x, 60), (x + 300, 60), (x + 282, 136), (x + 18, 136)],
                             P["cream"], amp=1.2, seed=f"{seed}:l{i}", smooth=False))
        o.append(_glint(x + 150, 98, 18, f"{seed}:g{i}"))
        o.append(ink([(x, 60), (x + 300, 60), (x + 282, 136), (x + 18, 136)],
                     width=4.4, closed=True, seed=f"{seed}:o{i}", wobble=0.6,
                     smooth=False))
    return "".join(o)


def _vent(x, y, w, h, seed):
    o = [jitter_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
                     P["violet"], amp=1.0, seed=seed + ":v", smooth=False)]
    for i in range(6):
        yy = y + h * (i + 1) / 7
        o.append(ink([(x + 10, yy), (x + w - 10, yy)], width=3.0,
                     seed=f"{seed}:s{i}", wobble=0.3))
    o.append(ink([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], width=4.0,
                 closed=True, seed=seed + ":o", wobble=0.5, smooth=False))
    return "".join(o)


def _interphone(x, y, seed):
    o = [jitter_poly([(x - 46, y - 60), (x + 46, y - 60), (x + 46, y + 60),
                      (x - 46, y + 60)], "#9e3a2e", amp=1.0, seed=seed + ":b",
                     smooth=False)]
    o.append(dots(x, y - 20, 26, 12, n=18, r=2.4, seed=seed + ":grille", color=INK))
    o.append(jitter_poly([(x - 18, y + 14), (x + 18, y + 14), (x + 18, y + 44),
                          (x - 18, y + 44)], P["gold"], amp=0.6, seed=seed + ":btn",
                         smooth=False))
    o.append(ink([(x - 46, y - 60), (x + 46, y - 60), (x + 46, y + 60), (x - 46, y + 60)],
                 width=4.0, closed=True, seed=seed + ":o", wobble=0.5, smooth=False))
    return "".join(o)


def _ad_frame(x, y, w, h, seed):
    o = [jitter_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
                     P["cream"], amp=1.2, seed=seed + ":p", smooth=False)]
    o.append(jitter_poly([(x + 18, y + 18), (x + w - 18, y + 18),
                          (x + w - 18, y + h * 0.52), (x + 18, y + h * 0.52)],
                         P["gold"], amp=1.0, seed=seed + ":img", smooth=False))
    o.append(ink([(x + 40, y + h * 0.42), (x + w * 0.4, y + h * 0.2),
                  (x + w - 40, y + h * 0.46)], width=4.0, seed=seed + ":hill",
                 wobble=0.6))
    o.append(_scribble(x + 30, y + h * 0.62, w - 80, 4, seed + ":s", 3.0))
    o.append(ink([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], width=5.0,
                 closed=True, seed=seed + ":o", wobble=0.6, smooth=False))
    return "".join(o)
