"""
Swaying Village Tree animation generator — Journey To The Uninu
================================================================
Mengubah gambar pohon dasar (berlatar putih atau RGBA transparan) menjadi:
  - assets/sprites/tiles/level_1/04_Environment_Props/Tree_Village_Base.png (bersih RGBA)
  - assets/sprites/tiles/level_1/04_Environment_Props/Tree_Sway/tree_sway_01..12.png
  - resources/sprite_frames/prop_swaying_tree_frames.tres
  - docs/asset_references/tiles_level_1/preview/Tree_Sway_Preview.png

Pemakaian:
  python3 tools/tree_anim_gen.py <source_tree.png> [target_height=280]
"""

import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_OUT = os.path.join(ROOT, "assets/sprites/tiles/level_1/04_Environment_Props/Tree_Village_Base.png")
SWAY_DIR = os.path.join(ROOT, "assets/sprites/tiles/level_1/04_Environment_Props/Tree_Sway")
TRES_OUT = os.path.join(ROOT, "resources/sprite_frames/prop_swaying_tree_frames.tres")
PREVIEW_OUT = os.path.join(ROOT, "docs/asset_references/tiles_level_1/preview/Tree_Sway_Preview.png")

TAU = math.pi * 2.0


def key_white_clean(img, thr=236):
    """Buang latar putih dari tepi dengan flood fill + edge unblending bebas halo."""
    rgba = img.convert("RGBA")
    arr = np.asarray(rgba)
    if (arr[..., 3] == 0).mean() > 0.25:
        # Sudah transparan; cukup bersihkan noise alpha samar
        cleaned = arr.copy()
        cleaned[cleaned[..., 3] < 14] = 0
        return Image.fromarray(cleaned, "RGBA")

    a = arr[..., :3].astype(np.float32)
    h, w, _ = a.shape
    # Cek area dekat putih (kecerahan tinggi & saturasi rendah)
    cmin = a.min(axis=2)
    cmax = a.max(axis=2)
    near_white = (cmin >= thr) & ((cmax - cmin) <= 18)

    bg = np.zeros((h, w), bool)
    bg[0, :] = near_white[0, :]
    bg[-1, :] = near_white[-1, :]
    bg[:, 0] = near_white[:, 0]
    bg[:, -1] = near_white[:, -1]

    # Flood fill 4-arah dari tepi + celah langit putih di bawah kanopi (antara sulur & cabang)
    # Bunga daisy putih ada di 43% bagian atas kanopi sehingga tetap utuh 100%.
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

    lower_sky = np.zeros_like(bg)
    lower_sky[int(h * 0.43):, :] = True
    bg |= (near_white & lower_sky)

    # Pita tepi 2px untuk anti-aliasing halus + unblend dari putih
    edge = np.zeros_like(bg)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            edge |= np.roll(np.roll(bg, dy, 0), dx, 1)
    edge &= ~bg

    alpha = np.ones((h, w), np.float32)
    alpha[bg] = 0.0
    # Jarak warna dari putih menentukan ketebalan alpha di tepi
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
    target_h = int(sys.argv[2]) if len(sys.argv) > 2 else 280

    raw = Image.open(src_path)
    clean = key_white_clean(raw)
    bb = clean.getbbox()
    clean = clean.crop(bb)

    # Skala proporsional ke target_h
    sc = target_h / clean.height
    tw = max(1, int(round(clean.width * sc)))
    base_im = clean.resize((tw, target_h), Image.LANCZOS)
    base_im.save(BASE_OUT, optimize=True)

    # Buat kanvas kerja dengan padding agar ayunan daun tidak terpotong
    pad_x = 24
    pad_top = 18
    pad_bot = 4
    cw = tw + pad_x * 2
    ch = target_h + pad_top + pad_bot
    if cw % 2:
        cw += 1
    if ch % 2:
        ch += 1

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox = (cw - tw) // 2
    oy = pad_top
    canvas.paste(base_im, (ox, oy), base_im)

    a = np.asarray(canvas).astype(np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]

    Y, X = np.mgrid[0:ch, 0:cw].astype(np.float32)
    root_y = float(oy + target_h)
    top_y = float(oy)
    # Normalisasi ketinggian h_norm: 0 di akar bawah, 1 di puncak kanopi
    h_norm = np.clip((root_y - Y) / max(1.0, float(target_h)), 0.0, 1.0)
    # Mask khusus area kanopi daun (60% bagian atas pohon)
    canopy_mask = np.clip((h_norm - 0.36) / 0.24, 0.0, 1.0) ** 1.4

    n_frames = 12
    fps = 10.0

    if os.path.isdir(SWAY_DIR):
        shutil.rmtree(SWAY_DIR)
    os.makedirs(SWAY_DIR, exist_ok=True)

    ext_lines, frame_entries, preview_ims = [], [], []
    for i in range(n_frames):
        ph = i / n_frames * TAU
        # 1. Ayunan utama batang+kanopi (akar 0px, puncak +-7px)
        trunk_sway = 7.0 * (h_norm ** 1.85) * math.sin(ph)
        # 2. Riak daun lembut di kanopi (gerak organik angin)
        leaf_dx = 3.2 * canopy_mask * np.sin(Y * TAU / 72.0 - ph + X * 0.018)
        leaf_dy = 1.6 * canopy_mask * np.cos(X * TAU / 95.0 - ph)
        # Sedikit turun saat miring (arc panjang batang alami)
        arc_dy = 1.8 * (h_norm ** 2.0) * (math.sin(ph) ** 2)

        src_x = X - (trunk_sway + leaf_dx)
        src_y = Y - (leaf_dy + arc_dy)

        warped = sample_bilinear(a, src_x, src_y)
        im_out = to_image(warped)
        fn = f"tree_sway_{i + 1:02d}.png"
        im_out.save(os.path.join(SWAY_DIR, fn), optimize=True)
        preview_ims.append(im_out)

        rel = f"assets/sprites/tiles/level_1/04_Environment_Props/Tree_Sway/{fn}"
        ext_id = f"{i + 1}_tex"
        ext_lines.append(f'[ext_resource type="Texture2D" path="res://{rel}" id="{ext_id}"]')
        frame_entries.append('{\n"duration": 1.0,\n"texture": ExtResource("' + ext_id + '")\n}')

    tres = (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        + "\n".join(ext_lines)
        + '\n\n[resource]\nanimations = [{\n"frames": ['
        + ", ".join(frame_entries)
        + f'],\n"loop": true,\n"name": &"sway",\n"speed": {fps:.1f}\n}}]\n'
    )
    with open(TRES_OUT, "w", encoding="utf-8") as fp:
        fp.write(tres)

    # Contact sheet preview (2 baris x 6 kolom di atas langit pagi)
    cols, rows = 6, 2
    cell_w, cell_h = 180, 210
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (135, 206, 245, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, im in enumerate(preview_ims):
        r, c = divmod(idx, cols)
        s = min((cell_w - 16) / im.width, (cell_h - 28) / im.height)
        sm = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        sheet.alpha_composite(sm, (c * cell_w + (cell_w - sm.width) // 2, r * cell_h + cell_h - sm.height - 6))
        draw.text((c * cell_w + 8, r * cell_h + 6), f"f{idx + 1:02d}", fill=(30, 50, 75, 255))
    sheet.save(PREVIEW_OUT)

    # Analisa profil lebar per ketinggian untuk membantu penempatan One-Way Collision kanopi & dahan
    al = np.asarray(base_im)[..., 3] > 80
    print(f"Base tree: {base_im.size}, Sway frame: {cw}x{ch}, root_y_from_center={root_y - ch / 2:.1f}")
    for frac in [0.08, 0.15, 0.25, 0.40, 0.55, 0.65, 0.75, 0.90]:
        y_px = int(target_h * frac)
        xs = np.where(al[y_px])[0]
        if len(xs):
            print(f"  y_from_root={-(target_h - y_px):4d}px (top+{y_px:3d}): x=[{xs.min()-tw//2:+4d}, {xs.max()-tw//2:+4d}] w={xs.max()-xs.min():3d}")


if __name__ == "__main__":
    main()
