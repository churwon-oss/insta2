"""ELEVATOR -- 10 second test scene. 1080x1920, 30 fps, captions only.

Everything on screen is drawn in code: SVG from the ink kit, rasterised by
rsvg-convert, composited with Pillow, encoded by ffmpeg. No generated images.
"""
from __future__ import annotations

import math, os, subprocess, sys, pathlib, wave
sys.path.insert(0, "/home/user/insta2")

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from kit.ink import svg
from kit.finish import finish
from story.elevator.palette import PAL as P
from story.elevator import cast as C
from story.elevator import sets as S

W, H, FPS = 1080, 1920, 30
ROOT = pathlib.Path("/home/user/insta2/out")
ASSETS = ROOT / "assets"
FRAMES = ROOT / "frames"
for d in (ASSETS, FRAMES):
    d.mkdir(parents=True, exist_ok=True)

# Instagram Reels covers the bottom ~420 px and the right column, so the caption
# band sits well above it and the acting stays inside the middle.
CAPTION_Y = H - 500   # clear of the face, still above the Reels UI
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def _korean_font(size):
    for idx in (2, 3, 1, 0, 4):
        try:
            f = ImageFont.truetype(FONT_PATH, size, index=idx)
            if f.getbbox("가")[2] > 0:
                return f
        except Exception:
            continue
    return ImageFont.truetype(FONT_PATH, size)


# --- rasterising -------------------------------------------------------------
def raster(body, w, h, name, ss=2, bg=None, force=False):
    out = ASSETS / f"{name}.png"
    if out.exists() and not force:
        return Image.open(out).convert("RGBA")
    src = ASSETS / f"{name}.svg"
    src.write_text(svg(w, h, body, bg=bg), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(int(w * ss)), "-h", str(int(h * ss)),
                    "-o", str(out), str(src)], check=True)
    im = Image.open(out).convert("RGBA").resize((int(w), int(h)), Image.LANCZOS)
    im.save(out)
    return im


# --- sprites -----------------------------------------------------------------
SP_W, SP_H = 900, 1100          # full figure canvas
SP_AX, SP_AY = 450, 760         # the body's own origin inside it
HD_W, HD_H = 620, 620
HD_AX, HD_AY = 310, 310


def sprite_full(name, body_fn, head_fn, expr, head_dy=-262, s=1.0, **kw):
    b = body_fn(SP_AX, SP_AY, s, seed=name + "B", **kw)
    h = head_fn(SP_AX, SP_AY + head_dy * s, s * 0.96, expr, name + "H")
    return raster(b + h, SP_W, SP_H, f"sp_{name}_{expr}")


def sprite_head(name, head_fn, expr, s=2.0):
    return raster(head_fn(HD_AX, HD_AY, s, expr, name + "h"),
                  HD_W, HD_H, f"hd_{name}_{expr}")


# --- camera ------------------------------------------------------------------
def ease(u):
    return u * u * (3 - 2 * u)


class Cam:
    """Never still: a push-in, a drift, a punch-in. The set is clamped so the
    frame never runs off its edge."""

    def __init__(self, k0, k1, kind="push"):
        self.k0, self.k1, self.kind = k0, k1, kind

    def at(self, u):
        e = ease(u)
        if self.kind == "punch":
            e = ease(min(1.0, u * 2.4))
        sc = self.k0[0] + (self.k1[0] - self.k0[0]) * e
        cx = self.k0[1] + (self.k1[1] - self.k0[1]) * e
        cy = self.k0[2] + (self.k1[2] - self.k0[2]) * e
        return sc, cx, cy


def affine(dst, src, s, cx, cy, par=1.0, ox=0.0, oy=0.0):
    """One affine transform straight to the output size, per layer. Parallax is
    taken on the camera's DISTANCE from the set centre, so every layer still
    registers when the camera sits in the middle."""
    rx, ry = S.SET_W / 2, S.SET_H / 2
    px = rx + (cx - rx) * par
    py = ry + (cy - ry) * par
    tx = W / 2 - (px - ox) * s
    ty = H / 2 - (py - oy) * s
    inv = (1 / s, 0, -tx / s, 0, 1 / s, -ty / s)
    dst.alpha_composite(src.transform((W, H), Image.AFFINE, inv,
                                      resample=Image.BILINEAR))


# --- captions ----------------------------------------------------------------
CAPS = [
    ("문이 열린다",        0.15, 1.15),
    ("아무도 못 내렸는데",  1.20, 2.15),
    ("남자가",             2.35, 3.05),
    ("밀고 들어온다",      3.10, 4.30),
    ("상자 든 사람이",     4.50, 5.30),
    ("문틈에 끼인다",      5.35, 6.15),
    ("둘 다 못 간다",      6.30, 7.10),
    ("삼 초면 됐다",       7.15, 7.55),
    ("내리는 사람이 없으면", 7.75, 8.55),
    ("탈 자리도 없다",     8.60, 9.10),
    ("우리 이러지 맙시다",  9.15, 9.85),
]
FONT = _korean_font(96)


def burn_caption(img, t):
    for text, t0, t1 in CAPS:
        if not (t0 <= t < t1):
            continue
        # arrives dim for 3 frames, then goes full
        age = (t - t0) * FPS
        alpha = 0.45 if age < 3 else 1.0
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        bb = d.textbbox((0, 0), text, font=FONT)
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]
        y = CAPTION_Y - (bb[3] - bb[1]) // 2 - bb[1]
        for dx in range(-7, 8, 2):
            for dy in range(-7, 8, 2):
                if dx * dx + dy * dy <= 49:
                    d.text((x + dx, y + dy), text, font=FONT, fill=(26, 12, 10, 255))
        d.text((x, y), text, font=FONT, fill=(255, 226, 26, 255))
        if alpha < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
        img.alpha_composite(layer)
    return img


# --- assets ------------------------------------------------------------------
SP_W, SP_H, SP_AX, SP_AY = 1000, 1200, 500, 700
HD_W, HD_H, HD_AX, HD_AY = 980, 980, 490, 490
FIG = 1.6          # figure scale inside its sprite


def build_assets(force=False):
    A = {}
    L = S.lobby_layers(0.0)
    for k in ("back", "mid", "fg"):
        A[f"lobby_{k}"] = raster(L[k], S.SET_W, S.SET_H, f"lobby_{k}", force=force)
    A["leaves"] = [raster(S.lobby_layers(i / 9 * 0.92)["leaves"], S.SET_W, S.SET_H,
                          f"leaves_{i}", force=force) for i in range(10)]
    F = S.lift_layers()
    for k in ("back", "mid", "fg"):
        A[f"lift_{k}"] = raster(F[k], S.SET_W, S.SET_H, f"lift_{k}", force=force)
    A["plant"] = [raster(S.plant(260, 300, sway=(i - 2) * 0.9), 520, 560,
                         f"plant_{i}", force=force) for i in range(5)]

    def full(tag, bodyfn, headfn, expr, **kw):
        b = bodyfn(SP_AX, SP_AY, FIG, seed=tag + "B", **kw)
        h = headfn(SP_AX, SP_AY - 262 * FIG, FIG * 0.96, expr, tag + "H")
        A[f"sp_{tag}_{expr}"] = raster(b + h, SP_W, SP_H, f"sp_{tag}_{expr}",
                                       force=force)

    full("eok", C.eokkae_body, C.eokkae_head, "neutral")
    full("eok", C.eokkae_body, C.eokkae_head, "smug", arm_l=(2.15, 1.25), arm_r=(0.78, 1.5))
    full("eok", C.eokkae_body, C.eokkae_head, "anger", arm_l=(2.15, 1.25), arm_r=(0.78, 1.5))
    full("san", C.sangja_body, C.sangja_head, "neutral")
    full("san", C.sangja_body, C.sangja_head, "shock")
    full("san", C.sangja_body, C.sangja_head, "grief")

    for tag, fn, exprs in (("eok", C.eokkae_head, ("neutral", "smug", "anger", "blink")),
                           ("san", C.sangja_head, ("shock", "grief", "neutral")),
                           ("aj", C.ajumma_head, ("anger", "shock", "neutral", "blink"))):
        for e in exprs:
            A[f"hd_{tag}_{e}"] = raster(fn(HD_AX, HD_AY, 2.6, e, f"{tag}hd"),
                                        HD_W, HD_H, f"hd_{tag}_{e}", force=force)
    return A


# --- shots -------------------------------------------------------------------
SHOTS = [
    dict(name="s1_wide_open",  t0=0.00, t1=2.20, set="lobby",
         cam=Cam((1.02, 750, 1030), (1.16, 750, 1090), "push")),
    dict(name="s2_close_eok",  t0=2.20, t1=4.40, set="blur_lobby",
         cam=Cam((1.9, 620, 900), (2.1, 880, 960), "drift")),
    dict(name="s3_mid_wedge",  t0=4.40, t1=6.20, set="lobby",
         cam=Cam((1.25, 720, 1180), (1.62, 760, 1230), "punch")),
    dict(name="s4_react_aj",   t0=6.20, t1=7.60, set="blur_lift",
         cam=Cam((1.95, 820, 980), (1.78, 700, 930), "drift")),
    dict(name="s5_wide_stuck", t0=7.60, t1=9.90, set="lobby",
         cam=Cam((1.45, 760, 1180), (1.05, 750, 1060), "push")),
]


def clamp(sc, cx, cy):
    sc = max(sc, W / S.SET_W, H / S.SET_H)
    hw, hh = W / 2 / sc, H / 2 / sc
    return sc, float(np.clip(cx, hw, S.SET_W - hw)), float(np.clip(cy, hh, S.SET_H - hh))


def blink(t, seed=0.0):
    return "blink" if (t * 1.7 + seed) % 2.6 < 0.11 else None


def bob(t, amp=5.0, hz=0.55, ph=0.0):
    return amp * math.sin(2 * math.pi * hz * t + ph)


def compose(A, si, t, u):
    """One frame: pose, camera, then each layer with a single affine."""
    sh = SHOTS[si]
    sc, cx, cy = sh["cam"].at(u)
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    if sh["set"] in ("blur_lobby", "blur_lift"):
        bg = A["lobby_back_blur" if sh["set"] == "blur_lobby" else "lift_back_blur"]
        bs, bx, by = clamp(sc * 0.62, cx, cy)
        affine(frame, bg, bs, bx, by, par=0.9)
    else:
        sc, cx, cy = clamp(sc, cx, cy)
        affine(frame, A["lobby_back"], sc, cx, cy, par=0.90)
        affine(frame, A["plant"][int((t * 2.1) % 5)], sc, cx, cy, par=0.93,
               ox=1300 - 260, oy=1240 - 300)
        affine(frame, A["lobby_mid"], sc, cx, cy, par=1.00)

    # --- per shot acting ----------------------------------------------------
    if si == 0:
        door = 0.10 + 0.78 * ease(u)
        affine(frame, A["sp_san_neutral"], sc * 0.86, cx, cy, par=1.0,
               ox=750 - SP_AX, oy=1360 - SP_AY + bob(t, 6))
        affine(frame, A["leaves"][min(9, int(door / 0.92 * 9))], sc, cx, cy, par=1.0)
        affine(frame, A["lobby_fg"], sc, cx, cy, par=1.12)

    elif si == 1:
        e = ("smug" if t > 3.25 else
             "blink" if (t % 0.9) < 0.1 else
             "anger" if (t % 1.7) < 0.14 else "neutral")
        head = A["hd_eok_" + e]
        push = 1.0 + 0.05 * ease(u)
        affine(frame, head, sc * 0.88 * push, cx, cy, par=1.0,
               ox=760 - HD_AX, oy=790 - HD_AY + bob(t, 9, 0.8))

    elif si == 2:
        door = 0.74 - 0.40 * ease(u)
        e = "shock" if u > 0.18 else "neutral"
        kick = -18 * math.sin(min(1.0, max(0.0, (u - 0.18) * 7)) * math.pi)
        affine(frame, A["sp_san_" + e], sc * 0.84, cx, cy, par=1.0,
               ox=690 - SP_AX, oy=1360 - SP_AY + kick)
        affine(frame, A["leaves"][min(9, max(0, int(door / 0.92 * 9)))], sc, cx, cy, par=1.0)
        lean = 26 * ease(min(1.0, u * 1.6))
        affine(frame, A["sp_eok_smug"], sc * 0.98, cx, cy, par=1.0,
               ox=1120 - lean - SP_AX, oy=1400 - SP_AY + bob(t, 5, 0.7))
        affine(frame, A["lobby_fg"], sc, cx, cy, par=1.12)

    elif si == 3:
        e = "shock" if t > 7.05 else ("blink" if (t % 1.1) < 0.09 else "anger")
        affine(frame, A["hd_aj_" + e], sc * 0.84, cx, cy, par=1.0,
               ox=760 - HD_AX, oy=800 - HD_AY + bob(t, 11, 1.1))

    else:
        affine(frame, A["sp_san_grief"], sc * 0.84, cx, cy, par=1.0,
               ox=690 - SP_AX, oy=1360 - SP_AY + bob(t, 5, 2.0))
        affine(frame, A["leaves"][3], sc, cx, cy, par=1.0)
        affine(frame, A["sp_eok_anger"], sc * 0.98, cx, cy, par=1.0,
               ox=1094 - SP_AX, oy=1400 - SP_AY + bob(t, 6, 0.3))
        affine(frame, A["lobby_fg"], sc, cx, cy, par=1.12)

    # background life: dust turning over in the shaft of light
    d = ImageDraw.Draw(frame)
    g = np.random.default_rng(4)
    for i in range(26):
        bx = g.uniform(0.12, 0.78) * W
        by = (g.uniform(0, 1) * H + t * (14 + 9 * g.uniform(0, 1))) % H
        r = g.uniform(1.2, 3.0)
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 238, 206, 70))
    return frame


# --- whips: no hard cuts, 4 to 6 frames of blur between shots ----------------
def whip(img, amt):
    if amt <= 0.01:
        return img
    a = np.asarray(img.convert("RGB"), np.float32)
    acc = np.zeros_like(a)
    k = 7
    for i in range(k):
        acc += np.roll(a, int((i - k // 2) * 34 * amt), axis=1)
    a = acc / k
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    z = 1.0 + 0.11 * amt
    out = out.resize((int(W * z), int(H * z)), Image.BILINEAR)
    x, y = (out.width - W) // 2, (out.height - H) // 2
    return out.crop((x, y, x + W, y + H)).convert("RGBA")


# --- sound: synthesised here, so it is genuinely free and licence-free -------
def sfx(path, dur=9.9, sr=44100):
    n = int(dur * sr)
    buf = np.zeros(n, np.float32)
    g = np.random.default_rng(9)

    def put(t0, wav, gain=1.0):
        i = int(t0 * sr)
        j = min(n, i + len(wav))
        if j > i:
            buf[i:j] += wav[:j - i] * gain

    def env(ln, a=0.004, d=0.5, p=2.0):
        k = int(ln * sr)
        e = np.linspace(0, 1, k)
        at = np.clip(e / max(a / ln, 1e-6), 0, 1)
        return (at * np.exp(-e * p / d)).astype(np.float32)

    def noise(ln, lo=0.0, hi=1.0):
        k = int(ln * sr)
        x = g.normal(0, 1, k).astype(np.float32)
        f = np.fft.rfft(x)
        fr = np.fft.rfftfreq(k, 1 / sr)
        f *= ((fr > lo * sr / 2) & (fr < hi * sr / 2))
        return np.fft.irfft(f, k).astype(np.float32)

    def tone(ln, f0, f1=None):
        k = int(ln * sr)
        tt = np.linspace(0, ln, k)
        ff = f0 if f1 is None else np.linspace(f0, f1, k)
        return np.sin(2 * np.pi * np.cumsum(ff) / sr).astype(np.float32)

    # door rumble, under everything
    put(0.05, noise(1.6, 0.0, 0.03) * env(1.6, 0.25, 1.4, 1.2), 0.9)
    # whooshes on the whips
    for tw in (2.12, 4.32, 6.12, 7.52):
        put(tw, noise(0.42, 0.02, 0.5) * env(0.42, 0.02, 0.28, 3.0), 0.5)
    # his footfall as he commits
    put(2.62, (noise(0.22, 0.0, 0.08) + tone(0.22, 90, 48)) * env(0.22, 0.003, 0.14, 4), 0.55)
    # the box hits the door
    put(4.74, (noise(0.3, 0.0, 0.2) + tone(0.3, 140, 60)) * env(0.3, 0.002, 0.18, 4), 0.8)
    # the shock sting
    put(4.88, tone(0.5, 880, 1480) * env(0.5, 0.004, 0.3, 3), 0.22)
    # her glare
    put(6.34, tone(0.36, 320, 190) * env(0.36, 0.004, 0.22, 3.4), 0.26)
    # the line lands
    put(9.08, (tone(1.0, 660) + 0.5 * tone(1.0, 990)) * env(1.0, 0.01, 0.75, 2.2), 0.20)

    buf = np.tanh(buf * 1.25) * 0.82
    st = np.stack([buf, buf], 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype("<i2").tobytes())


# --- main --------------------------------------------------------------------
def main(force=False):
    A = build_assets(force=force)
    A["lobby_back_blur"] = A["lobby_back"].filter(ImageFilter.GaussianBlur(16))
    A["lift_back_blur"] = A["lift_back"].filter(ImageFilter.GaussianBlur(16))

    parts = []
    for si, sh in enumerate(SHOTS):
        n = int(round((sh["t1"] - sh["t0"]) * FPS))
        outdir = FRAMES / sh["name"]
        outdir.mkdir(parents=True, exist_ok=True)
        for i in range(n):
            t = sh["t0"] + i / FPS
            u = i / max(n - 1, 1)
            f = compose(A, si, t, u)
            amt = 0.0
            if si < len(SHOTS) - 1 and i >= n - 5:
                amt = (i - (n - 5)) / 4.0
            if si > 0 and i < 4:
                amt = max(amt, 1.0 - i / 4.0)
            f = whip(f, amt)
            f = finish(f.convert("RGB"), t=t).convert("RGBA")
            burn_caption(f, t)
            f.convert("RGB").save(outdir / f"{i:04d}.png")
            if i % 20 == 0:
                print(f"  {sh['name']} {i}/{n}", flush=True)
        mp4 = ROOT / f"{sh['name']}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                        "-i", str(outdir / "%04d.png"), "-c:v", "libx264", "-crf", "17",
                        "-pix_fmt", "yuv420p", str(mp4)], check=True)
        parts.append(mp4)
        print("encoded", mp4.name, flush=True)

    lst = ROOT / "concat.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
    silent = ROOT / "elevator_silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(silent)], check=True)
    wav = ROOT / "elevator_sfx.wav"
    sfx(wav)
    final = ROOT / "elevator_10s.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(final)], check=True)
    print("DONE", final)


if __name__ == "__main__":
    main(force="--force" in sys.argv)
