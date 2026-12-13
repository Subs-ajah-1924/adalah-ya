"""Buat lembar preview (contact sheet) semua animasi HD musuh -> docs/asset_references/enemies/HD_Animations_Preview.png"""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta = json.load(open(os.path.join(ROOT, "tools/enemy_anim_meta.json")))

CELL = 120
rows = []
for enemy, info in meta.items():
    for anim, a in info["anims"].items():
        rows.append((f"{enemy} / {anim} ({len(a['frames'])}f @ {a['fps']:.0f}fps)", a["frames"]))

max_frames = max(len(r[1]) for r in rows)
W = 230 + CELL * max_frames
H = CELL * len(rows)
sheet = Image.new("RGBA", (W, H), (28, 24, 40, 255))
draw = ImageDraw.Draw(sheet)
for r, (label, frames) in enumerate(rows):
    y = r * CELL
    if r % 2:
        draw.rectangle([0, y, W, y + CELL], fill=(36, 31, 52, 255))
    draw.text((8, y + CELL // 2 - 6), label, fill=(230, 230, 240, 255))
    for i, p in enumerate(frames):
        im = Image.open(os.path.join(ROOT, p)).convert("RGBA")
        s = (CELL - 8) / max(im.width, im.height)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        sheet.alpha_composite(im, (230 + i * CELL + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
out = os.path.join(ROOT, "docs/asset_references/enemies/HD_Animations_Preview.png")
sheet.save(out)
print(out, sheet.size)
