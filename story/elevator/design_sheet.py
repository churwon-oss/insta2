"""Design sheet: locked palette, the three-silhouette cast, both sets."""
import subprocess, sys, pathlib
sys.path.insert(0, "/home/user/insta2")

from PIL import Image
from kit.ink import INK, svg, jitter_poly, ink
from kit.finish import finish
from story.elevator.palette import PAL as P
from story.elevator.cast import (eokkae_head, eokkae_body, sangja_head, sangja_body,
                                 ajumma_head, ajumma_body, cardboard_box)
from story.elevator.sets import lobby_layers, lift_layers, SET_W, SET_H

W, H, SS = 1080, 1920, 2
OUT = pathlib.Path("/home/user/insta2/out")
OUT.mkdir(exist_ok=True)
F = "Noto Sans CJK KR"


def tx(x, y, t, size=24, w=700, col="#3d2219", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" '
            f'font-weight="{w}" fill="{col}" text-anchor="{anchor}">{t}</text>')


def render(svg_text, w, h, out, ss=2, post=False, t=0.0):
    s = OUT / (out.stem + ".svg")
    s.write_text(svg_text, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", str(w * ss), "-h", str(h * ss),
                    "-o", str(out), str(s)], check=True)
    im = Image.open(out).convert("RGB").resize((w, h), Image.LANCZOS)
    if post:
        im = finish(im, t=t)
    im.save(out)
    return im


# ---- the two sets, each rendered through the finish pass -------------------
def set_png(layers, name):
    body = layers["back"] + layers["mid"] + layers["fg"]
    return render(svg(SET_W, SET_H, body, bg=P["cream"]), 750, 1000,
                  OUT / f"set_{name}.png", ss=2, post=True)


lobby = set_png(lobby_layers(0.35), "lobby")
lift = set_png(lift_layers(), "lift")

# ---- the sheet itself -------------------------------------------------------
b = [tx(54, 62, "ELEVATOR — 디자인 시트", 34),
     tx(54, 96, "“어떻게 한 사람이 엘리베이터를 멈춰 세웠나” · 10초 테스트씬 · 1080×1920", 20, 500, "#6b4a3a")]

# locked palette
b.append(tx(54, 150, "고정 팔레트 — 이 5색과 피부 음영 2톤 외에는 쓰지 않음", 20, 700, "#6b4a3a"))
chips = [("cobalt", "#2b3fa8", "블루"), ("skin", "#f0705c", "피부 (캐스트 전원)"),
         ("cream", "#f2e6c9", "페일"), ("gold", "#e0a22c", "악센트"),
         ("green", "#2f6f4f", "악센트")]
for i, (k, hexv, ko) in enumerate(chips):
    x = 54 + i * 196
    b.append(jitter_poly([(x, 168), (x + 176, 168), (x + 176, 236), (x, 236)],
                         P[k], amp=1.4, seed=f"chip{k}", smooth=False))
    b.append(ink([(x, 168), (x + 176, 168), (x + 176, 236), (x, 236)], width=3.4,
                 closed=True, seed=f"chipo{k}", wobble=0.5, smooth=False))
    b.append(tx(x, 258, hexv, 17, 700))
    b.append(tx(x, 280, ko, 16, 500, "#6b4a3a"))
for i, (k, hexv, ko) in enumerate((("skin_shade", "#bf4440", "그늘"),
                                   ("skin_light", "#ff9d86", "광"),
                                   ("lilac", "#ded0ea", "흰자 전용"))):
    x = 54 + i * 130
    b.append(jitter_poly([(x, 300), (x + 112, 300), (x + 112, 340), (x, 340)],
                         P[k], amp=1.0, seed=f"d{k}", smooth=False))
    b.append(ink([(x, 300), (x + 112, 300), (x + 112, 340), (x, 340)], width=2.8,
                 closed=True, seed=f"do{k}", wobble=0.4, smooth=False))
    b.append(tx(x, 358, f"{hexv} {ko}", 15, 500, "#6b4a3a"))

# the cast, full figure -- three silhouettes that cannot be confused
b.append(tx(54, 410, "캐스트 — 하나는 거대하게, 하나는 마르게, 하나는 작고 둥글게", 20, 700, "#6b4a3a"))
b.append(eokkae_body(206, 672, 0.52, seed="Ab"))
b.append(eokkae_head(206, 536, 0.50, "neutral", "Ah"))
b.append(sangja_body(540, 676, 0.54, seed="Bb"))
b.append(sangja_head(540, 540, 0.52, "neutral", "Bh"))
b.append(ajumma_body(876, 682, 0.52, seed="Cb"))
b.append(ajumma_head(876, 556, 0.50, "neutral", "Ch"))
for x, nm, note in ((210, "어깨", "거구 · 각진 턱 · 각진 스포츠머리 · 이어버드"),
                    (540, "상자", "마름 · 긴 코 · 동그란 안경 · 헝클어진 머리"),
                    (872, "아주머니", "작고 둥금 · 뽀글파마 · 이중 턱")):
    b.append(tx(x, 820, nm, 24, 800, "#3d2219", "middle"))
    for j, line in enumerate(note.split(" · ")):
        b.append(tx(x, 846 + j * 20, line, 15, 500, "#6b4a3a", "middle"))

# expressions, one strip each
b.append(tx(54, 950, "표정 — 리드는 최소 5개 (무표정 / 눈깜빡 / 분노 / 능글 / 경악)", 20, 700, "#6b4a3a"))
rows = ((eokkae_head, "어깨", "Ae"), (sangja_head, "상자", "Be"), (ajumma_head, "아주머니", "Ce"))
for r, (hd, nm, sd) in enumerate(rows):
    y = 1030 + r * 128
    b.append(tx(54, y + 6, nm, 18, 700, "#6b4a3a"))
    for c, ex in enumerate(("neutral", "blink", "anger", "smug", "shock")):
        b.append(hd(230 + c * 172, y, 0.33, expr=ex, seed=f"{sd}{c}"))

# set boxes, filled in with PIL after rasterising
b.append(tx(54, 1452, "세트 — 깊이 레이어 (전경 / 중경 / 배경), 평면 2톤, 단단한 대각 경계", 20, 700, "#6b4a3a"))
for i, lab in enumerate(("1. 엘리베이터 앞 로비 — 창에서 들어온 빛 한 줄기가 차가운 방에 따뜻한 조각으로 떨어짐",
                         "2. 엘리베이터 안 — 차가운 상자, 천장등 하나")):
    x = 54 + i * 500
    b.append(jitter_poly([(x, 1478), (x + 472, 1478), (x + 472, 1808), (x, 1808)],
                         "#e6d6b4", amp=1.0, seed=f"sbox{i}", smooth=False))
    b.append(ink([(x, 1478), (x + 472, 1478), (x + 472, 1808), (x, 1808)], width=3.6,
                 closed=True, seed=f"sboxo{i}", wobble=0.5, smooth=False))
    for j, line in enumerate([lab[:34], lab[34:68], lab[68:]]):
        if line:
            b.append(tx(x, 1836 + j * 20, line, 14, 500, "#6b4a3a"))

sheet = render(svg(W, H, "".join(b), bg="#f6ecd6"), W, H, OUT / "design_sheet.png", ss=SS)
for i, im in enumerate((lobby, lift)):
    th = im.resize((466, 324), Image.LANCZOS)
    sheet.paste(th, (54 + i * 500 + 3, 1481))
sheet.save(OUT / "design_sheet.png")
print("wrote", OUT / "design_sheet.png")
