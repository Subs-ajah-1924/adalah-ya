"""
Vertical Jumping River Fish animation generator — Journey To The Uninu
=======================================================================
Menghasilkan 3 animasi lengkap untuk enemy ikan lompat vertikal:
  - swim (8f loop @ 14fps) : menghadap lurus ke ATAS (melompat keluar air, ekor mengibas di bawah)
  - turn (4f @ 16fps)      : transisi melengkung di puncak lompatan (atas -> bawah)
  - fall (8f loop @ 14fps) : menghadap lurus ke BAWAH (menukik jatuh ke air, ekor mengibas di atas,
                             sirip punggung tetap di sisi yang konsisten + pencahayaan tetap dari atas)

Output:
  - assets/sprites/enemies/06_Jumping_Fish/Fish_Base.png
  - assets/sprites/enemies/06_Jumping_Fish/Fish_Fall_Base.png
  - assets/sprites/enemies/06_Jumping_Fish/Swim/fish_swim_01..08.png
  - assets/sprites/enemies/06_Jumping_Fish/Turn/fish_turn_01..04.png
  - assets/sprites/enemies/06_Jumping_Fish/Fall/fish_fall_01..08.png
  - resources/sprite_frames/enemy_jumping_fish_frames.tres
  - docs/asset_references/enemies/Jumping_Fish_Preview.png
"""

import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets/sprites/enemies/06_Jumping_Fish")
TRES_OUT = os.path.join(ROOT, "resources/sprite_frames/enemy_jumping_fish_frames.tres")
PREV_OUT = os.path.join(ROOT, "docs/asset_references/enemies/Jumping_Fish_Preview.png")

TAU = math.pi * 2.0


def key_white_border_only(img, thr=236):
    """Flood-fill dari 4 tepi luar saja sehingga mata & gigi putih di dalam ikan utuh 100%."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    cmin = a.min(axis=2)
    cmax = a.max(axis=2)
    near_white = (cmin >= thr) & ((cmax - cmin) <= 18)

    bg = np.zeros((h, w), bool)
    bg[0, :] = near_white[0, :]
    bg[-1, :] = near_white[-1, :]
    bg[:, 0] = near_white[:, 0]
    bg[:, -1] = near_white[:, -1]

    while True:
        grown = bg.copy()
        grown[1:, :] |= bg[:-1, :]
        grown[:-1, :] |= bg[1:, :]
        grown[:, 1:] |= bg[:, :-1]
        grown[:, :-1] |= bg[:, 1:]
        grown &= near_white
        if (grown == bg).all():
            break
        bg = grown

    edge = np.zeros_like(bg)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            edge |= np.roll(np.roll(bg, dy, 0), dx, 1)
    edge &= ~bg

    alpha = np.ones((h, w), np.float32)
    alpha[bg] = 0.0
    dist_white = np.sqrt(((255.0 - a) ** 2).mean(axis=2))
    alpha[edge] = np.clip(dist_white[edge] / 52.0, 0.0, 1.0)

    safe = np.maximum(alpha, 1e-3)[..., None]
    unblended = (a - (1.0 - alpha[..., None]) * 255.0) / safe
    rgb = np.where(edge[..., None], np.clip(unblended, 0, 255), a)

    out = np.dstack([rgb, alpha * 255.0]).astype(np.uint8)
    out[out[..., 3] < 12] = 0
    return Image.fromarray(out, "RGBA")


def sample_bilinear(a, mx, my):
    h, w, _ = a.shape
    x0 = np.floor(mx).astype(np.int32)
    y0 = np.floor(my).astype(np.int32)
    fx = (mx - x0)[..., None]
    fy = (my - y0)[..., None]

    def g(x, y):
        valid = (x >= 0) & (x < w) & (y >= 0) & (y < h)
        v = a[np.clip(y, 0, h - 1), np.clip(x, 0, w - 1)]
        return v * valid[..., None]

    return (
        g(x0, y0) * (1 - fx) * (1 - fy)
        + g(x0 + 1, y0) * fx * (1 - fy)
        + g(x0, y0 + 1) * (1 - fx) * fy
        + g(x0 + 1, y0 + 1) * fx * fy
    )


def to_image(a):
    alpha = a[..., 3:4]
    rgb = np.where(alpha > 1e-4, a[..., :3] / np.maximum(alpha, 1e-4), 0.0)
    out = np.concatenate([rgb, alpha], axis=-1)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def main():
    src_path = sys.argv[1]
    target_h = int(sys.argv[2]) if len(sys.argv) > 2 else 160

    clean = key_white_border_only(Image.open(src_path))
    clean = clean.crop(clean.getbbox())

    sc = target_h / clean.height
    tw = max(1, int(round(clean.width * sc)))
    up_im = clean.resize((tw, target_h), Image.LANCZOS)

    # Buat base menghadap BAWAH (rotasi 180° agar punggung/sirip melengkung alami
    # dari kiri -> atas -> kanan saat berbalik di puncak, lalu relighting hangat dari atas)
    down_im = up_im.transpose(Image.ROTATE_180)
    d_arr = np.asarray(down_im).astype(np.float32)
    grad_y = np.linspace(1.06, 0.94, target_h, dtype=np.float32)[:, None, None]
    d_arr[..., :3] = np.clip(d_arr[..., :3] * grad_y, 0, 255)
    down_im = Image.fromarray(d_arr.astype(np.uint8), "RGBA")

    os.makedirs(OUT_DIR, exist_ok=True)
    up_im.save(os.path.join(OUT_DIR, "Fish_Base.png"), optimize=True)
    down_im.save(os.path.join(OUT_DIR, "Fish_Fall_Base.png"), optimize=True)

    # Kanvas persegi simetris agar animasi turn/swim/fall punya ukuran & pusat identik
    side = max(tw, target_h) + 44
    if side % 2:
        side += 1
    cw = ch = side

    def on_canvas(im):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ox = (cw - im.width) // 2
        oy = (ch - im.height) // 2
        c.paste(im, (ox, oy), im)
        arr = np.asarray(c).astype(np.float32) / 255.0
        arr[..., :3] *= arr[..., 3:4]
        return arr, ox, oy

    a_up, ox, oy = on_canvas(up_im)
    a_down, _, _ = on_canvas(down_im)

    Y, X = np.mgrid[0:ch, 0:cw].astype(np.float32)
    cx, cy = cw / 2.0, ch / 2.0

    # 1. SWIM / RISE (8 frames @ 14 FPS) — kepala di ATAS, ekor mengibas di BAWAH
    tail_up = np.clip((Y - float(oy + target_h * 0.28)) / max(1.0, float(target_h * 0.72)), 0.0, 1.0)
    swim_frames = []
    for i in range(8):
        ph = i / 8.0 * TAU
        wiggle_x = 12.0 * (tail_up ** 1.7) * np.sin(ph - tail_up * 1.8) - 2.0 * (1.0 - tail_up) * math.sin(ph)
        sy = 1.0 + 0.032 * math.cos(ph * 2.0)
        sx = 1.0 - 0.028 * math.cos(ph * 2.0)
        src_x = (X - cx - wiggle_x) / sx + cx
        src_y = (Y - cy) / sy + cy
        swim_frames.append(to_image(sample_bilinear(a_up, src_x, src_y)))

    # 2. TURN (4 frames @ 16 FPS) — berbalik melengkung mulus di puncak (0° -> 180° kontinyu)
    turn_frames = []
    for deg, sx, sy in [
        (40.0,  1.02, 0.98),
        (85.0,  1.04, 0.96),
        (130.0, 1.04, 0.96),
        (162.0, 1.02, 0.98),
    ]:
        r = math.radians(-deg)
        cs, sn = math.cos(r), math.sin(r)
        u = X - cx
        v = Y - cy
        src_x = (cs * u - sn * v) / sx + cx
        src_y = (sn * u + cs * v) / sy + cy
        turn_frames.append(to_image(sample_bilinear(a_up, src_x, src_y)))

    # 3. FALL / DIVE (8 frames @ 14 FPS) — kepala di BAWAH, ekor mengibas di ATAS
    tail_down = np.clip((float(oy + target_h * 0.72) - Y) / max(1.0, float(target_h * 0.72)), 0.0, 1.0)
    fall_frames = []
    for i in range(8):
        ph = i / 8.0 * TAU
        wiggle_x = 12.0 * (tail_down ** 1.7) * np.sin(ph - tail_down * 1.8) - 2.0 * (1.0 - tail_down) * math.sin(ph)
        sy = 1.0 + 0.035 * math.cos(ph * 2.0)
        sx = 1.0 - 0.030 * math.cos(ph * 2.0)
        src_x = (X - cx - wiggle_x) / sx + cx
        src_y = (Y - cy) / sy + cy
        fall_frames.append(to_image(sample_bilinear(a_down, src_x, src_y)))

    anim_specs = [
        ("swim", "Swim", swim_frames, True, 14.0),
        ("turn", "Turn", turn_frames, False, 16.0),
        ("fall", "Fall", fall_frames, True, 14.0),
    ]

    ext_lines, anim_blocks, preview_rows = [], [], []
    eid_num = 1
    for anim_name, subdir, frames, loop, fps in anim_specs:
        d = os.path.join(OUT_DIR, subdir)
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
        frame_entries = []
        for idx, im in enumerate(frames):
            fn = f"fish_{anim_name}_{idx + 1:02d}.png"
            im.save(os.path.join(d, fn), optimize=True)
            rel = f"assets/sprites/enemies/06_Jumping_Fish/{subdir}/{fn}"
            eid = f"{eid_num}_tex"
            eid_num += 1
            ext_lines.append(f'[ext_resource type="Texture2D" path="res://{rel}" id="{eid}"]')
            frame_entries.append('{\n"duration": 1.0,\n"texture": ExtResource("' + eid + '")\n}')
        anim_blocks.append(
            "{\n\"frames\": [" + ", ".join(frame_entries) + "],\n"
            f"\"loop\": {'true' if loop else 'false'},\n"
            f"\"name\": &\"{anim_name}\",\n"
            f"\"speed\": {fps:.1f}\n}}"
        )
        preview_rows.append((f"{anim_name} ({len(frames)}f @ {fps:.0f}fps)", frames))

    tres = (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        + "\n".join(ext_lines)
        + "\n\n[resource]\nanimations = ["
        + ", ".join(anim_blocks)
        + "]\n"
    )
    with open(TRES_OUT, "w", encoding="utf-8") as fp:
        fp.write(tres)

    # Preview 3 baris (swim, turn, fall)
    cell = 130
    max_f = max(len(r[1]) for r in preview_rows)
    sheet = Image.new("RGBA", (180 + cell * max_f, cell * len(preview_rows)), (115, 190, 232, 255))
    draw = ImageDraw.Draw(sheet)
    for r, (label, frames) in enumerate(preview_rows):
        y = r * cell
        if r % 2:
            draw.rectangle([0, y, sheet.width, y + cell], fill=(95, 172, 218, 255))
        draw.text((10, y + cell // 2 - 6), label, fill=(20, 42, 68, 255))
        for i, im in enumerate(frames):
            s = (cell - 12) / max(im.width, im.height)
            sm = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            sheet.alpha_composite(sm, (180 + i * cell + (cell - sm.width) // 2, y + (cell - sm.height) // 2))
    sheet.save(PREV_OUT)
    print(f"Generated swim(8), turn(4), fall(8) ({cw}x{ch}) -> {TRES_OUT}")


if __name__ == "__main__":
    main()
