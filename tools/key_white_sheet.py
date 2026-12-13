"""
Memotong sprite sheet horizontal berlatar putih menjadi frame PNG transparan.

Pemakaian:
    python3 tools/key_white_sheet.py <sheet.png> <output_dir> <jumlah_frame>

- Latar putih yang tersambung ke tepi gambar dibuang (flood fill), lalu tepi
  karakter di-"unblend" dari putih supaya tidak ada halo putih.
- Frame dipisah berdasarkan kolom kosong (alpha) di antara karakter.
"""

import os
import sys

import numpy as np
from PIL import Image


def key_white(img, thr=232):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    near_white = a.min(axis=2) >= thr

    # flood fill dari tepi (dilasi berulang terbatas pada area putih)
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

    # pita tepi (1-2 px di sekitar latar) -> alpha lembut + unblend dari putih
    edge = np.zeros_like(bg)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            edge |= np.roll(np.roll(bg, dy, 0), dx, 1)
    edge &= ~bg

    alpha = np.ones((h, w), np.float32)
    alpha[bg] = 0.0
    darkness = (255.0 - a.min(axis=2)) / (255.0 - 150.0)
    alpha[edge] = np.clip(darkness[edge], 0, 1)

    rgb = a.copy()
    safe = np.maximum(alpha, 1e-3)[..., None]
    unblended = (a - (1.0 - alpha[..., None]) * 255.0) / safe
    rgb = np.where(edge[..., None], np.clip(unblended, 0, 255), rgb)

    out = np.dstack([rgb, alpha * 255.0]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def split_frames(rgba, count):
    alpha = np.asarray(rgba)[..., 3]
    cols = (alpha > 20).sum(axis=0) > 0
    runs, start = [], None
    for x, v in enumerate(cols):
        if v and start is None:
            start = x
        elif not v and start is not None:
            runs.append((start, x))
            start = None
    if start is not None:
        runs.append((start, len(cols)))
    runs = [r for r in runs if r[1] - r[0] > 8]  # buang bintik kecil
    if len(runs) != count:
        raise SystemExit(f"Ditemukan {len(runs)} kolom karakter, diharapkan {count}: {runs}")
    frames = []
    for x0, x1 in runs:
        crop = rgba.crop((x0, 0, x1, rgba.height))
        arr = np.asarray(crop).copy()
        arr[arr[..., 3] < 10] = 0  # buang noise alpha samar
        crop = Image.fromarray(arr, "RGBA")
        mask = Image.fromarray(((arr[..., 3] > 20) * 255).astype(np.uint8), "L")
        frames.append(crop.crop(mask.getbbox()))
    return frames


def main():
    sheet, out_dir, count = sys.argv[1], sys.argv[2], int(sys.argv[3])
    os.makedirs(out_dir, exist_ok=True)
    src = Image.open(sheet).convert("RGBA")
    alpha = np.asarray(src)[..., 3]
    # kalau sheet sudah punya alpha transparan, tidak perlu key putih
    rgba = src if (alpha == 0).mean() > 0.3 else key_white(src)
    for i, f in enumerate(split_frames(rgba, count)):
        path = os.path.join(out_dir, f"run_{i + 1:02d}.png")
        f.save(path)
        print(path, f.size)


if __name__ == "__main__":
    main()
