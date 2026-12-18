#!/usr/bin/env python3
"""
Build Yanto's smooth 14-frame backpack-swing 'attack' animation by extracting,
defringing, clearing enclosed strap-loop holes, scale-matching, and aligning
14 progressive hand-drawn frames onto Yanto's exact 272x234 HD canvas
(feet_cx=136, foot_y=224).

Outputs:
  - assets/sprites/player/HD/attack/attack_01.png .. attack_14.png
  - assets/sprites/player/HD/attack/Attack_Spritesheet.png
  - Updates resources/sprite_frames/player_yanto_frames.tres ('attack', 14f @ 20 FPS, loop=false)
  - Scratch QA contact sheet PNG + animated GIF
"""

import glob
import os
import re
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
ART = "/home/subahehe/.gemini/antigravity/brain/8c797d48-3f18-408c-b10e-f2d4f10e0e84"
SCRATCH = os.path.join(ART, "scratch")
IDLE_REF = os.path.join(ROOT, "assets/sprites/player/HD/idle/idle_01.png")
OUT_DIR = os.path.join(ROOT, "assets/sprites/player/HD/attack")
TRES_PATH = os.path.join(ROOT, "resources/sprite_frames/player_yanto_frames.tres")

SHEETS = {
    "12f": (os.path.join(ART, "yanto_backpack_swing_12f_sheet_1797511848709.jpg"), 12, 202.0 / 299.0),
    "b2":  (os.path.join(ART, "yanto_backpack_swing_3f_bridges_v2_1797512000432.jpg"), 3, 199.0 / 532.0),
    "v1":  (os.path.join(ART, "yanto_backpack_swing_sheet_1797508946311.jpg"), 6, 202.0 / 326.0),
}

# Curated 14-frame progressive arc (zero duplicate wind-up frames, smooth grab -> whip -> peak -> recovery)
SEQUENCE = [
    ("12f", 1),   # 01: Upright grabbing both straps
    ("b2",  1),   # 02: Wide stance, tugging straps off shoulders
    ("12f", 2),   # 03: Pulling backpack off behind left shoulder (chest height)
    ("12f", 3),   # 04: Swinging backpack back-left to mid-hip (gritting)
    ("12f", 5),   # 05: Deep crouched wind-up, backpack low-left
    ("12f", 6),   # 06: Driving forward, torso leaning in, backpack coiled low-left
    ("b2",  2),   # 07: Low forward whip past front knee (~45 deg down-right)
    ("12f", 8),   # 08: Rising mid-swing forward-right
    ("12f", 9),   # 09: Full lunging peak strike (~30 deg down-right)
    ("v1",  4),   # 10: Peak horizontal whip-through (backpack flat/high-right)
    ("12f", 10),  # 11: Early follow-through arcing downward-right
    ("12f", 11),  # 12: Low deceleration in front of knees
    ("b2",  3),   # 13: Lifting backpack up to chest height, standing upright
    ("12f", 12),  # 14: Slinging backpack back onto right shoulder, upright
]

CANVAS_W = 272
CANVAS_H = 234
ANCHOR_X = 136
FOOT_Y = 224
ATTACK_FPS = 20.0


def unblend_against_mask(rgb_f: np.ndarray, bg_mask: np.ndarray) -> np.ndarray:
    cmin = rgb_f.min(axis=2)
    cmax = rgb_f.max(axis=2)
    lum = 0.299 * rgb_f[..., 0] + 0.587 * rgb_f[..., 1] + 0.114 * rgb_f[..., 2]

    edge = ndimage.binary_dilation(bg_mask, iterations=2) & (~bg_mask)
    edge1 = ndimage.binary_dilation(bg_mask, iterations=1) & (~bg_mask)

    alpha = np.ones(bg_mask.shape, dtype=np.float32)
    alpha[bg_mask] = 0.0

    fringe_alpha = np.clip((242.0 - lum) / (242.0 - 115.0), 0.0, 1.0)
    is_light_edge = edge & (lum > 125.0) & ((cmax - cmin) <= 44)
    alpha = np.where(is_light_edge, np.minimum(alpha, fringe_alpha), alpha)

    outer_halo = edge1 & (lum > 195.0) & ((cmax - cmin) <= 30)
    alpha[outer_halo] = 0.0

    rgb = rgb_f.copy()
    safe = np.maximum(alpha, 0.08)[..., None]
    unblended = (rgb_f - (1.0 - alpha[..., None]) * 255.0) / safe
    rgb = np.where(is_light_edge[..., None], np.clip(unblended, 0.0, 255.0), rgb)
    return np.dstack([rgb, np.clip(alpha * 255.0, 0, 255)]).astype(np.uint8)


def extract_sheet_components(path: str, expected: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[tuple[int, tuple]]]:
    src_rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    cmin, cmax = src_rgb.min(axis=2), src_rgb.max(axis=2)
    near_white = (cmin >= 236) & ((cmax - cmin) <= 18)
    wl, _ = ndimage.label(near_white)
    border_labels = set(np.unique(np.concatenate([wl[0, :], wl[-1, :], wl[:, 0], wl[:, -1]]))) - {0}
    ext_bg = np.isin(wl, list(border_labels))

    fg = ~ext_bg
    lbl, _ = ndimage.label(fg)
    objs = ndimage.find_objects(lbl)
    comps = [(cid, sl) for cid, sl in enumerate(objs, start=1) if int((lbl == cid).sum()) > 1000]
    comps.sort(key=lambda t: ((t[1][0].start + t[1][0].stop) // 400, t[1][1].start))
    if len(comps) != expected:
        raise RuntimeError(f"{path}: expected {expected} comps, got {len(comps)}")
    return src_rgb, ext_bg, lbl, comps


def update_tres(num_frames: int, fps: float) -> None:
    with open(TRES_PATH, "r", encoding="utf-8") as f:
        tres = f.read()

    # Remove any previous attack ext_resource lines and attack animation block cleanly
    tres = re.sub(
        r'\[ext_resource type="Texture2D"(?: uid="[^"]*")? path="res://assets/sprites/player/HD/attack/attack_\d+\.png" id="[^"]+"\]\n?',
        "",
        tres,
    )
    tres = re.sub(
        r',\s*\{\n"frames": \[[^\]]*\],\n"loop": (?:true|false),\n"name": &"attack",\n"speed": [0-9.]+\n\}',
        "",
        tres,
        flags=re.DOTALL,
    )
    # Also handle if attack was somehow the first element
    tres = re.sub(
        r'\{\n"frames": \[[^\]]*\],\n"loop": (?:true|false),\n"name": &"attack",\n"speed": [0-9.]+\n\},\s*',
        "",
        tres,
        flags=re.DOTALL,
    )

    ids = [int(m) for m in re.findall(r'id="(\d+)_tex"', tres)]
    next_id = max(ids) + 1
    new_ext = []
    new_frames = []
    for i in range(1, num_frames + 1):
        eid = f"{next_id}_tex"
        next_id += 1
        new_ext.append(
            f'[ext_resource type="Texture2D" path="res://assets/sprites/player/HD/attack/attack_{i:02d}.png" id="{eid}"]'
        )
        new_frames.append(f'{{\n"duration": 1.0,\n"texture": ExtResource("{eid}")\n}}')

    tres = re.sub(r'\n+\[resource\]', "\n" + "\n".join(new_ext) + "\n\n[resource]", tres, count=1)
    tres = tres.rstrip()
    assert tres.endswith("}]"), "Unexpected end of player_yanto_frames.tres"
    attack_block = (
        ', {\n"frames": ['
        + ", ".join(new_frames)
        + f'],\n"loop": false,\n"name": &"attack",\n"speed": {fps:.1f}\n}}]'
    )
    tres = tres[:-2] + "}" + attack_block + "\n"
    with open(TRES_PATH, "w", encoding="utf-8") as f:
        f.write(tres)


def main() -> None:
    parsed = {}
    for key, (path, expected, scale) in SHEETS.items():
        parsed[key] = (*extract_sheet_components(path, expected), scale)

    final_frames: list[Image.Image] = []
    labels: list[str] = []
    for idx, (skey, fnum) in enumerate(SEQUENCE, start=1):
        src_rgb, ext_bg, lbl, comps, scale = parsed[skey]
        h, w, _ = src_rgb.shape
        cid, sl = comps[fnum - 1]
        y0 = max(0, sl[0].start - 2)
        y1 = min(h, sl[0].stop + 2)
        x0 = max(0, sl[1].start - 2)
        x1 = min(w, sl[1].stop + 2)

        sub_rgb = src_rgb[y0:y1, x0:x1]
        comp_mask = ndimage.binary_dilation(lbl[y0:y1, x0:x1] == cid, iterations=2)
        sub_bg = (~comp_mask) | ext_bg[y0:y1, x0:x1]

        # Surgically clear enclosed neutral-white strap-loop holes (never touching eyes, teeth, drawstrings, sneakers)
        sh, sw, _ = sub_rgb.shape
        scmin, scmax = sub_rgb.min(axis=2), sub_rgb.max(axis=2)
        iw = (~sub_bg) & (scmin >= 235) & ((scmax - scmin) <= 14)
        il, _ = ndimage.label(iw)
        area_min = max(20, int(25 * (sh / 330.0) ** 2))
        removed = 0
        for k, isl in enumerate(ndimage.find_objects(il), start=1):
            if isl is None:
                continue
            area = int((il == k).sum())
            yc = (isl[0].start + isl[0].stop) / 2.0 / sh
            if area >= area_min and 0.44 <= yc <= 0.78:
                sub_bg |= (il == k)
                removed += 1

        sub_rgba = unblend_against_mask(sub_rgb, sub_bg)
        sa = sub_rgba[..., 3] > 28
        ys, xs = np.where(sa)
        tight = sub_rgba[int(ys.min()):int(ys.max()) + 1, int(xs.min()):int(xs.max()) + 1]
        th, tw, _ = tight.shape

        # Anchor horizontally by feet center-X (bottom 10%) so stance stays grounded without sliding
        ta = tight[..., 3] > 28
        _, fx = np.where(ta[int(th * 0.90):, :])
        feet_cx = (fx.min() + fx.max()) / 2.0

        nw = max(1, int(round(tw * scale)))
        nh = max(1, int(round(th * scale)))
        pil_sc = Image.fromarray(tight, "RGBA").resize((nw, nh), Image.Resampling.LANCZOS)

        px = int(round(ANCHOR_X - feet_cx * scale))
        py = int(round(FOOT_Y - nh))
        if px < 0 or py < 0 or px + nw > CANVAS_W or py + nh > CANVAS_H:
            raise RuntimeError(f"Frame {idx} ({skey}#{fnum}) overflows: pos=({px},{py}) size=({nw},{nh})")

        canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        canvas.alpha_composite(pil_sc, (px, py))
        final_frames.append(canvas)
        tag = f"attack_{idx:02d} ({skey}#{fnum})"
        labels.append(tag)
        print(f"{tag:20s}: raw={tw}x{th} -> sc={nw}x{nh} pos=({px},{py}) holes={removed}")

    # Clean old frames & save new 14 frames
    os.makedirs(OUT_DIR, exist_ok=True)
    for old in glob.glob(os.path.join(OUT_DIR, "attack_*.png")):
        os.remove(old)
    for idx, fr in enumerate(final_frames, start=1):
        fr.save(os.path.join(OUT_DIR, f"attack_{idx:02d}.png"), "PNG", optimize=True)

    sheet = Image.new("RGBA", (CANVAS_W * len(final_frames), CANVAS_H), (0, 0, 0, 0))
    for idx, fr in enumerate(final_frames):
        sheet.alpha_composite(fr, (idx * CANVAS_W, 0))
    sheet.save(os.path.join(OUT_DIR, "Attack_Spritesheet.png"), "PNG", optimize=True)

    update_tres(len(final_frames), ATTACK_FPS)
    print(f"Updated player_yanto_frames.tres with {len(final_frames)} frames @ {ATTACK_FPS} FPS.")

    # Build 2-row QA contact sheet: [idle_01] + [attack_01..14]
    idle_im = Image.open(IDLE_REF).convert("RGBA")
    items = [("idle_01 (ref)", idle_im)] + list(zip(labels, final_frames))
    cols = 8
    rows = 2
    cw, ch = CANVAS_W + 10, CANVAS_H + 28
    W, H = cols * cw + 16, rows * ch + 16
    bg = Image.new("RGBA", (W, H), (24, 24, 42, 255))
    draw = ImageDraw.Draw(bg)
    sq = 16
    for y in range(0, H, sq):
        for x in range(0, W, sq):
            if ((x // sq) + (y // sq)) % 2 == 0:
                draw.rectangle((x, y, x + sq - 1, y + sq - 1), fill=(38, 34, 64, 255))
    for i, (lbl_txt, im) in enumerate(items):
        r, c = divmod(i, cols)
        ox = 8 + c * cw + 5
        oy = 8 + r * ch + 20
        draw.text((ox + 4, oy - 15), lbl_txt, fill=(253, 224, 71, 255))
        draw.rectangle((ox, oy, ox + CANVAS_W - 1, oy + CANVAS_H - 1), outline=(148, 163, 184, 150))
        draw.line((ox + ANCHOR_X, oy, ox + ANCHOR_X, oy + CANVAS_H - 1), fill=(239, 68, 68, 140), width=1)
        bg.alpha_composite(im, (ox, oy))
        draw.line((ox, oy + FOOT_Y, ox + CANVAS_W - 1, oy + FOOT_Y), fill=(34, 197, 94, 180), width=1)
        draw.line((ox, oy + 22, ox + CANVAS_W - 1, oy + 22), fill=(56, 189, 248, 130), width=1)

    preview = os.path.join(SCRATCH, "yanto_attack_14f_qa_preview.png")
    bg.convert("RGB").save(preview, "PNG")

    # Save animated preview GIF (on subtle dark purple background)
    gif_frames = []
    for im in [idle_im] * 6 + final_frames + [idle_im] * 6:
        plate = Image.new("RGBA", (CANVAS_W, CANVAS_H), (36, 30, 58, 255))
        plate.alpha_composite(im)
        gif_frames.append(plate.convert("P", palette=Image.Palette.ADAPTIVE, colors=255))
    gif_path = os.path.join(SCRATCH, "yanto_attack_14f_preview.gif")
    gif_frames[0].save(
        gif_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000.0 / ATTACK_FPS)),
        loop=0,
    )
    print(f"QA preview saved: {preview}")
    print(f"Animated GIF saved: {gif_path}")


if __name__ == "__main__":
    main()
