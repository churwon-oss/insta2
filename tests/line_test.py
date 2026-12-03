"""Line-quality test sheet. Story-independent: it only exercises the kit."""
import subprocess, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from PIL import Image
from kit.ink import INK, INK_FINE, ink, ticks, dots, dash_row, crack, course_lines, jitter_poly, svg
from kit.parts import eye, mouth, hand

W, H, SS = 1080, 1920, 2          # render at 2x, then down
OUT = pathlib.Path("/home/user/insta2/out")
PAL = dict(skin="#f06a5a", skin_shade="#c2453f", skin_light="#ff9d86",
           lilac="#ded0ea", cobalt="#2b3fa8", cream="#f0e4c8", gold="#e0a22c")

def label(x, y, t):
    return (f'<text x="{x}" y="{y}" font-family="Noto Sans CJK KR" font-size="22" '
            f'font-weight="700" fill="#5a3a2e" fill-opacity="0.75">{t}</text>')

b = []

# 1 -- stroke widths, pressure swell, tapered ends
b.append(label(60, 70, "1. 잉크 선 — 압력에 따라 부풀고 끝은 뾰족하게 (stroke 미사용, 전부 채운 폴리곤)"))
for i, w in enumerate((1.6, 2.2, 3.0, 4.0, 5.0)):
    y = 120 + i * 46
    b.append(ink([(70, y), (300, y - 16), (560, y + 14), (820, y - 10), (1010, y)],
                 width=w, seed=f"demo{i}", wobble=0.8))
    b.append(label(14, y + 6, f"{w}"))

# 2 -- texture: ticks, dots, dash rows
b.append(label(60, 400, "2. 텍스처 — 짧은 틱과 점, 대시 열 (긴 해칭 없음)"))
b.append(ticks(70, 450, 420, 450, n=26, length=9, width=1.7, seed="tk", jitter=14))
b.append(dots(560, 450, 90, 22, n=40, r=1.8, seed="dt"))
b.append(dash_row(760, 430, 1010, 430, n=16, length=13, width=2.2, seed="fur1"))
b.append(dash_row(760, 460, 1010, 460, n=16, length=13, width=2.2, seed="fur2"))

# 3 -- stone: broken courses + branching cracks
b.append(label(60, 540, "3. 석재 — 끊긴 줄눈과 갈라지는 균열"))
b.append(jitter_poly([(70, 570), (1010, 570), (1010, 760), (70, 760)],
                     "#8e93b8", amp=2.0, seed="stone", smooth=False))
b.append(course_lines(70, 570, 940, 190, rows=4, width=2.2, seed="mas"))
b.append(crack(300, 600, length=130, angle=1.5, width=2.6, depth=2, seed="cr1"))
b.append(crack(760, 740, length=110, angle=-1.4, width=2.4, depth=2, seed="cr2"))
b.append(ink([(70, 570), (1010, 570), (1010, 760), (70, 760)],
             width=4.5, closed=True, seed="stoneo", wobble=0.9, smooth=False))

# 4 -- eyes, one per expression
b.append(label(60, 830, "4. 눈 — 후드진 눈꺼풀, 라일락 흰자, 두꺼운 라인, 밑에 겹친 주머니"))
for i, ex in enumerate(("neutral", "blink", "anger", "smug", "shock")):
    x = 140 + i * 196
    b.append(eye(x, 920, 60, 38, PAL, expr=ex, seed=f"eye{i}"))
    b.append(label(x - 34, 1012, ex))

# 5 -- mouths: closed -> jaw really down
b.append(label(60, 1070, "5. 입 — 입술 테두리, 어두운 안쪽, 혀, 이를 하나씩, 웃을 때 잇몸"))
for i, (d, grin) in enumerate(((0.0, False), (0.35, False), (0.75, False), (0.95, True))):
    x = 190 + i * 240
    b.append(mouth(x, 1180, 150, drop=d, pal=PAL, grin=grin, seed=f"m{i}"))
    b.append(label(x - 50, 1316, f"drop {d}" + (" grin" if grin else "")))

# 6 -- hands, one lit and one in shade
b.append(label(60, 1380, "6. 손 — 두 손(빛/그늘), 두툼한 관절, 손끝에서 멈추는 짧은 손톱, 반지"))
b.append(hand(300, 1545, 1.25, PAL, shade=False, seed="handL"))
b.append(hand(760, 1545, 1.25, PAL, shade=True, flip=True, seed="handR"))
b.append(label(230, 1700, "lit"))
b.append(label(700, 1700, "shade"))

# 7 -- the two-tone light rule: hard diagonal split
b.append(label(60, 1770, "7. 빛 — 평면 2톤, 단단한 대각 경계"))
b.append(jitter_poly([(70, 1800), (1010, 1800), (1010, 1890), (70, 1890)],
                     PAL["skin"], amp=1.5, seed="lt", smooth=False))
b.append(jitter_poly([(70, 1800), (430, 1800), (700, 1890), (70, 1890)],
                     PAL["cobalt"], amp=1.5, seed="sh", smooth=False))
b.append(ink([(430, 1800), (700, 1890)], width=3.0, seed="split", wobble=0.6))
b.append(ink([(70, 1800), (1010, 1800), (1010, 1890), (70, 1890)],
             width=4.0, closed=True, seed="lto", wobble=0.8, smooth=False))

OUT.mkdir(parents=True, exist_ok=True)
src = OUT / "line_test.svg"
src.write_text(svg(W, H, "".join(b), bg=PAL["cream"]), encoding="utf-8")

raw = OUT / "line_test_raw.png"
subprocess.run(["rsvg-convert", "-w", str(W * SS), "-h", str(H * SS),
                "-o", str(raw), str(src)], check=True)
im = Image.open(raw).convert("RGB").resize((W, H), Image.LANCZOS)
im.save(raw)

from kit.finish import finish
finish(im, t=0.0).save(OUT / "line_test_finished.png")
print("wrote", raw, "and", OUT / "line_test_finished.png")
