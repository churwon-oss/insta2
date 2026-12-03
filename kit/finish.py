"""The old-cartoon finish pass, applied to the whole composed frame.

Order is fixed: soften the ink, unsharp so each stroke gets a faint pale rim,
mottle the flat fills, split the colour channels off-register, bloom, warm tone,
lift the blacks to deep brown, vignette, then fine grain in brightness only.
Captions are burned on AFTER this so the text stays crisp.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter

_MOTTLE_CACHE: dict[tuple, np.ndarray] = {}


def _mottle_field(h: int, w: int, t: float, seed: int = 7) -> np.ndarray:
    """Slow, slight mottling. Low-frequency field, drifting with time."""
    key = (h, w, seed)
    if key not in _MOTTLE_CACHE:
        g = np.random.default_rng(seed)
        small = g.normal(0.0, 1.0, (10, 7)).astype(np.float32)
        _MOTTLE_CACHE[key] = np.asarray(
            Image.fromarray(small).resize((w + 64, h + 64), Image.BICUBIC), np.float32)
    f = _MOTTLE_CACHE[key]
    # drift a couple of px per second so flats breathe without crawling
    ox = int(16 + 14 * np.sin(t * 0.35))
    oy = int(16 + 14 * np.cos(t * 0.27))
    return f[oy:oy + h, ox:ox + w]


def _blur(a: np.ndarray, r: float) -> np.ndarray:
    im = Image.fromarray(np.clip(a * 255.0, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0


def finish(img: Image.Image, t: float = 0.0, grain: float = 2.3,
           shift: int = 2, seed: int = 7) -> Image.Image:
    img = img.convert("RGB")
    # 1. soften the ink by about a pixel
    img = img.filter(ImageFilter.GaussianBlur(1.0))
    # 2. unsharp (radius 5, 60%) -> faint pale rim beside every stroke
    img = img.filter(ImageFilter.UnsharpMask(radius=5, percent=42, threshold=3))

    a = np.asarray(img, np.float32) / 255.0
    h, w, _ = a.shape

    # 3. slow mottling on the flats
    a *= (1.0 + 0.016 * _mottle_field(h, w, t, seed))[..., None]
    a = np.clip(a, 0.0, 1.0)

    # 4. colour blurred more than brightness, and 2px off-register
    y = a @ np.float32([0.299, 0.587, 0.114])
    cb = (a[..., 2] - y) * 0.564
    cr = (a[..., 0] - y) * 0.713
    cb, cr = _blur(cb + 0.5, 3.2) - 0.5, _blur(cr + 0.5, 3.2) - 0.5
    cb = np.roll(cb, shift, axis=1)
    cr = np.roll(cr, -shift, axis=1)
    a = np.stack([y + 1.402 * cr, y - 0.344 * cb - 0.714 * cr, y + 1.772 * cb], -1)
    a = np.clip(a, 0.0, 1.0)

    # 5. gentle bloom off the brightest areas
    lum = a @ np.float32([0.299, 0.587, 0.114])
    bright = np.clip((lum - 0.82) / 0.18, 0, 1)[..., None] * a
    a = np.clip(a + _blur(bright, 20.0) * 0.07, 0.0, 1.0)

    # 6. warm tone + 7. blacks lifted to deep brown
    a *= np.float32([1.035, 0.998, 0.945])
    lift = np.float32([0.058, 0.034, 0.027])
    a = lift + (1.0 - lift) * a

    # 8. light vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx / w - 0.5) / 0.5, (yy / h - 0.5) / 0.5)
    a *= (1.0 - 0.17 * np.clip(r - 0.45, 0, None) ** 1.7)[..., None]

    # 9. fine grain, brightness only
    if grain > 0:
        g = np.random.default_rng((seed * 7919 + int(t * 30)) & 0xFFFFFFFF)
        a += g.normal(0.0, grain / 255.0, (h, w, 1)).astype(np.float32)

    return Image.fromarray(np.clip(a * 255.0, 0, 255).astype(np.uint8))
