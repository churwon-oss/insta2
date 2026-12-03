"""Hand-inked line engine.

Every line in this project is a filled, variable-width polygon built from a point
list -- never an SVG stroke. Catmull-Rom smoothing, pressure swell, tapered points
at both ends, slight wobble, all from a seed so a part redraws identically on
every frame.
"""
from __future__ import annotations

import hashlib
import numpy as np

# --- locked ink colours ------------------------------------------------------
INK = "#170b08"       # warm sepia-black. never navy, never pure black
INK_FINE = "#4d140a"  # dark red, for the finest strokes
FINE_MAX = 2.3        # a stroke thinner than this goes INK_FINE + translucent
FINE_ALPHA = 0.78


_WSCALE = [1.0]


class width_scale:
    """Ink widths are absolute px, so a part drawn at 0.33 scale came out with
    strokes three times too heavy and went muddy. Scale them with the part."""

    def __init__(self, v: float):
        self.v = float(v)

    def __enter__(self):
        self.prev = _WSCALE[0]
        _WSCALE[0] = self.v
        return self

    def __exit__(self, *a):
        _WSCALE[0] = self.prev
        return False


def rng_for(part: str, salt: int = 0) -> np.random.Generator:
    """Deterministic generator per body part. Reseed at the start of EVERY part,
    or the drawing shimmers between frames."""
    h = hashlib.blake2b(f"{part}|{salt}".encode(), digest_size=8).digest()
    return np.random.default_rng(int.from_bytes(h, "big"))


# --- centreline --------------------------------------------------------------
def catmull_rom(pts, samples: int = 14, closed: bool = False) -> np.ndarray:
    p = np.asarray(pts, float)
    if len(p) < 3:
        if len(p) < 2:
            return p
        t = np.linspace(0, 1, 24)[:, None]
        return p[0] + (p[1] - p[0]) * t
    if closed:
        p = np.vstack([p[-1], p, p[0], p[1]])
    else:
        p = np.vstack([p[0] + (p[0] - p[1]), p, p[-1] + (p[-1] - p[-2])])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        t = np.linspace(0, 1, samples, endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t
                          + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-2][None, :])
    return np.vstack(out)


def _smooth(a: np.ndarray, k: int) -> np.ndarray:
    if k < 2:
        return a
    ker = np.ones(k) / k
    return np.convolve(np.pad(a, (k, k), mode="edge"), ker, mode="same")[k:-k]


def _pressure(t: np.ndarray, pressure) -> np.ndarray:
    """Strokes swell under pressure."""
    if pressure is None:                      # default: swell through the middle
        return 0.72 + 0.46 * np.sin(np.pi * t) ** 0.7
    if callable(pressure):
        return np.asarray(pressure(t), float)
    p = np.atleast_1d(np.asarray(pressure, float))
    if p.size == 1:
        return np.full_like(t, float(p[0]))
    return np.interp(t, np.linspace(0, 1, p.size), p)


def _taper(t: np.ndarray, head: float, tail: float) -> np.ndarray:
    """Ends come to a point, like a lifted dip pen."""
    a = np.clip(t / max(head, 1e-6), 0, 1) ** 0.62 if head > 0 else np.ones_like(t)
    b = np.clip((1 - t) / max(tail, 1e-6), 0, 1) ** 0.62 if tail > 0 else np.ones_like(t)
    return a * b


def _wobble(n: int, amp: float, gen: np.random.Generator) -> np.ndarray:
    """Low-frequency drift so outlines are never mechanically straight."""
    if amp <= 0 or n < 4:
        return np.zeros(n)
    k = max(3, n // 16)
    ctrl = gen.normal(0.0, 1.0, k)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, k), ctrl)
    return _smooth(w, max(3, n // 24)) * amp


def hand_cut(points, amp: float, gen: np.random.Generator, closed: bool = True,
             step: float = 13.0) -> np.ndarray:
    """Walk the edges and nudge them sideways, but leave the CORNERS where they
    are. Smoothing a rectangle turns it into a capsule."""
    p = np.asarray(points, float)
    n = len(p)
    out = []
    last = n if closed else n - 1
    for i in range(last):
        a, b = p[i], p[(i + 1) % n]
        d = b - a
        L = float(np.hypot(*d))
        if L < 1e-9:
            continue
        nx, ny = -d[1] / L, d[0] / L
        k = max(2, int(L / step))
        for j in range(k):
            u = j / k
            edge = min(u, 1 - u) * 2.0          # pin the ends of each edge
            off = gen.normal(0.0, amp) * min(1.0, edge * 1.6)
            out.append(a + d * u + np.array([nx, ny]) * off)
    out.append(p[0] if closed else p[-1])
    return np.asarray(out)


def _d(poly: np.ndarray) -> str:
    out = [f"M{poly[0,0]:.2f},{poly[0,1]:.2f}"]
    out += [f"L{x:.2f},{y:.2f}" for x, y in poly[1:]]
    out.append("Z")
    return "".join(out)


def ink(points, width: float = 4.0, pressure=None, taper=(0.18, 0.18),
        wobble: float = 0.7, seed: str = "ink", closed: bool = False,
        color: str | None = None, samples: int = 14, alpha: float | None = None,
        smooth: bool = True) -> str:
    """A point list -> one filled, variable-width, tapered, wobbling ink polygon."""
    width = width * _WSCALE[0]
    gen = rng_for(seed)
    c = (catmull_rom(points, samples, closed) if smooth
         else hand_cut(points, 0.0, gen, closed, step=9.0))
    if len(c) < 3:
        return ""
    d = np.gradient(c, axis=0)
    L = np.hypot(d[:, 0], d[:, 1])
    L[L < 1e-9] = 1e-9
    nrm = np.stack([-d[:, 1] / L, d[:, 0] / L], axis=1)

    seg = np.hypot(*np.diff(c, axis=0).T)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    t = s / max(s[-1], 1e-9)

    half = width / 2.0 * _pressure(t, pressure)
    if not closed:
        half = half * _taper(t, *taper)
    half = np.maximum(half, 0.12)

    c = c + nrm * _wobble(len(c), wobble, gen)[:, None]
    left = c + nrm * half[:, None]
    right = c - nrm * half[:, None]

    if color is None:
        color = INK_FINE if width <= FINE_MAX else INK
    if alpha is None:
        alpha = FINE_ALPHA if width <= FINE_MAX else 1.0
    op = "" if alpha >= 0.999 else f' fill-opacity="{alpha:.2f}"'
    return f'<path d="{_d(np.vstack([left, right[::-1]]))}" fill="{color}"{op}/>'


# --- texture: short ticks and dots only, never long hatching -----------------
def ticks(x0, y0, x1, y1, n=9, length=7.0, width=1.6, angle=None, spread=0.35,
          seed="ticks", jitter=3.0) -> str:
    """A scatter of short ticks along a line. Skin pores, stubble, grain."""
    gen = rng_for(seed)
    out = []
    base = np.arctan2(y1 - y0, x1 - x0) + (np.pi / 2 if angle is None else 0.0)
    for i in range(n):
        u = (i + 0.5) / n
        px = x0 + (x1 - x0) * u + gen.normal(0, jitter)
        py = y0 + (y1 - y0) * u + gen.normal(0, jitter)
        a = (base if angle is None else angle) + gen.normal(0, spread)
        ln = length * gen.uniform(0.6, 1.25)
        out.append(ink([(px, py), (px + np.cos(a) * ln, py + np.sin(a) * ln)],
                       width=width * gen.uniform(0.8, 1.2), wobble=0.25,
                       seed=f"{seed}:{i}", taper=(0.3, 0.45)))
    return "".join(out)


def dots(cx, cy, rx, ry, n=14, r=1.5, seed="dots", color=None) -> str:
    gen = rng_for(seed)
    col = color or INK_FINE
    out = []
    for i in range(n):
        a, u = gen.uniform(0, 2 * np.pi), np.sqrt(gen.uniform(0, 1))
        rr = r * gen.uniform(0.6, 1.4)
        out.append(f'<circle cx="{cx+np.cos(a)*rx*u:.2f}" cy="{cy+np.sin(a)*ry*u:.2f}" '
                   f'r="{rr:.2f}" fill="{col}" fill-opacity="0.8"/>')
    return "".join(out)


def dash_row(x0, y0, x1, y1, n=12, length=9.0, width=2.0, curl=0.3, seed="dash") -> str:
    """Rows of small dashes: fur, wool, knit."""
    gen = rng_for(seed)
    ang = np.arctan2(y1 - y0, x1 - x0)
    out = []
    for i in range(n):
        u = (i + 0.5) / n
        px, py = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        a = ang + np.pi / 2 + gen.normal(0, 0.2)
        ln = length * gen.uniform(0.75, 1.2)
        mx = px + np.cos(a) * ln * 0.5 + np.cos(a + np.pi / 2) * ln * curl
        my = py + np.sin(a) * ln * 0.5 + np.sin(a + np.pi / 2) * ln * curl
        out.append(ink([(px, py), (mx, my), (px + np.cos(a) * ln, py + np.sin(a) * ln)],
                       width=width, wobble=0.2, seed=f"{seed}:{i}", taper=(0.15, 0.6)))
    return "".join(out)


def crack(x, y, length=90.0, angle=1.2, width=2.2, depth=2, seed="crack") -> str:
    """Branching cracks for stone."""
    gen = rng_for(seed)
    out = []

    def limb(px, py, ln, ang, w, lvl, tag):
        pts = [(px, py)]
        steps = max(3, int(ln / 18))
        for k in range(steps):
            ang += gen.normal(0, 0.33)
            px += np.cos(ang) * (ln / steps)
            py += np.sin(ang) * (ln / steps)
            pts.append((px, py))
        out.append(ink(pts, width=w, wobble=0.5, seed=tag, taper=(0.05, 0.55)))
        if lvl > 0:
            i = gen.integers(1, max(2, len(pts) - 1))
            bx, by = pts[int(i)]
            limb(bx, by, ln * gen.uniform(0.35, 0.6), ang + gen.choice([-1, 1]) * gen.uniform(0.5, 1.1),
                 w * 0.62, lvl - 1, tag + "b")

    limb(x, y, length, angle, width, depth, seed)
    return "".join(out)


def course_lines(x0, y0, w, h, rows=5, width=2.0, seed="masonry") -> str:
    """Broken course lines + staggered joints: masonry."""
    gen = rng_for(seed)
    out = []
    for r in range(1, rows):
        y = y0 + h * r / rows
        pts = [(x0 + w * u, y + gen.normal(0, 1.6)) for u in np.linspace(0, 1, 6)]
        out.append(ink(pts, width=width, wobble=0.6, seed=f"{seed}:r{r}", taper=(0.02, 0.02)))
        n = int(gen.integers(2, 4))
        for j in range(n):
            jx = x0 + w * (j + gen.uniform(0.25, 0.75)) / n
            out.append(ink([(jx, y), (jx + gen.normal(0, 2), y + h / rows)],
                           width=width * 0.85, wobble=0.4, seed=f"{seed}:j{r}{j}",
                           taper=(0.05, 0.05)))
    return "".join(out)


# --- flat fills, hand-cut ----------------------------------------------------
def jitter_poly(points, fill, amp=1.8, seed="shape", closed=True, samples=12,
                alpha=1.0, smooth=True) -> str:
    """A flat fill whose edge looks cut by hand, not computed."""
    gen = rng_for(seed)
    if not smooth:
        c = hand_cut(points, amp, gen, closed)
    else:
        c = catmull_rom(points, samples, closed)
        d = np.gradient(c, axis=0)
        L = np.hypot(d[:, 0], d[:, 1])
        L[L < 1e-9] = 1e-9
        nrm = np.stack([-d[:, 1] / L, d[:, 0] / L], axis=1)
        c = c + nrm * _wobble(len(c), amp, gen)[:, None]
    op = "" if alpha >= 0.999 else f' fill-opacity="{alpha:.2f}"'
    return f'<path d="{_d(c)}" fill="{fill}"{op}/>'


def svg(w: int, h: int, body: str, bg: str | None = None) -> str:
    back = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{back}{body}</svg>')
