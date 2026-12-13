"""
Player (Yanto) HD animation generator — Journey To The Uninu
=============================================================
Meningkatkan animasi karakter utama Yanto dari aset asli di
assets/sprites/player/<Anim>/*.png:
  - Membersihkan noise alpha samar (alpha < 18) agar tajam di background gelap Level 2
  - Menyamakan garis pijak kaki (foot baseline) & pusat horizontal di seluruh animasi
  - Crop simetris terhadap pusat kanvas (offset = 0, 0) supaya flip_h tidak bergeser
  - Memecah lompatan menjadi 3 state platformer modern: jump, fall, land
  - Menambah frame halus (breathing, blink alami, walk bob, squash & stretch, recoil, collapse)

Output:
  - assets/sprites/player/HD/<anim>/<anim>_NN.png
  - resources/sprite_frames/player_yanto_frames.tres
  - docs/asset_references/player/HD_Yanto_Animations_Preview.png
"""

import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets/sprites/player")
OUT_HD = os.path.join(SRC, "HD")
TRES_OUT = os.path.join(ROOT, "resources/sprite_frames/player_yanto_frames.tres")
PREVIEW_OUT = os.path.join(ROOT, "docs/asset_references/player/HD_Yanto_Animations_Preview.png")

SRC_SIZE = 229
PAD = 64
C = SRC_SIZE + PAD * 2  # 357 -> genap 358
C = 360
PAD_X = (C - SRC_SIZE) // 2
PAD_Y = (C - SRC_SIZE) // 2
TAU = math.pi * 2.0

FOOT_Y = PAD_Y + 218  # baseline lantai seragam
CENTER_X = C // 2

_Y, _X = np.mgrid[0:C, 0:C].astype(np.float32)


def clean_load(rel, align_foot=True, align_x=True, target_x=None):
    """Load PNG, bersihkan noise alpha samar, sejajarkan baseline kaki & pusat X."""
    im = Image.open(os.path.join(SRC, rel)).convert("RGBA")
    arr = np.asarray(im).copy()
    arr[arr[..., 3] < 18] = 0
    al = arr[..., 3] > 30
    ys, xs = np.where(al)
    bot = int(ys.max())
    # Pusat X diambil dari rentang badan/kepala bagian atas agar tidak tergeser kaki terentang
    y_top = int(ys.min())
    torso_mask = al & (np.arange(arr.shape[0])[:, None] < y_top + int((bot - y_top) * 0.65))
    txs = np.where(torso_mask)[1]
    cx = float((txs.min() + txs.max()) / 2.0) if len(txs) else float((xs.min() + xs.max()) / 2.0)

    canvas = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    clean_im = Image.fromarray(arr, "RGBA")
    dx = int(round((target_x if target_x is not None else CENTER_X) - cx)) if align_x else PAD_X
    dy = int(round(FOOT_Y - bot)) if align_foot else PAD_Y
    canvas.paste(clean_im, (dx, dy), clean_im)

    a = np.asarray(canvas).astype(np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return a


def to_image(a):
    alpha = a[..., 3:4]
    rgb = np.where(alpha > 1e-4, a[..., :3] / np.maximum(alpha, 1e-4), 0.0)
    out = np.concatenate([rgb, alpha], axis=-1)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def bbox(a, thr=0.05):
    ys, xs = np.where(a[..., 3] > thr)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def sample(a, mx, my):
    x0 = np.floor(mx).astype(np.int32)
    y0 = np.floor(my).astype(np.int32)
    fx = (mx - x0)[..., None]
    fy = (my - y0)[..., None]

    def g(x, y):
        valid = (x >= 0) & (x < C) & (y >= 0) & (y < C)
        v = a[np.clip(y, 0, C - 1), np.clip(x, 0, C - 1)]
        return v * valid[..., None]

    return (
        g(x0, y0) * (1 - fx) * (1 - fy)
        + g(x0 + 1, y0) * fx * (1 - fy)
        + g(x0, y0 + 1) * (1 - fx) * fy
        + g(x0 + 1, y0 + 1) * fx * fy
    )


def render(a, sx=1.0, sy=1.0, rot=0.0, dx=0.0, dy=0.0, pivot=(CENTER_X, float(FOOT_Y)),
           wave_x=None, wave_y=None):
    px, py = pivot
    u = _X - dx - px
    v = _Y - dy - py
    r = math.radians(-rot)
    c, s = math.cos(r), math.sin(r)
    srcx = (c * u - s * v) / sx + px
    srcy = (s * u + c * v) / sy + py
    if wave_x is not None:
        srcx = srcx - wave_x(srcx, srcy)
    if wave_y is not None:
        srcy = srcy - wave_y(srcx, srcy)
    return sample(a, srcx, srcy)


def blend(a, b, t):
    return a * (1.0 - t) + b * t


def tint(a, color, k):
    if k <= 0:
        return a
    out = a.copy()
    col = np.array(color, dtype=np.float32)[None, None, :] * a[..., 3:4]
    out[..., :3] = a[..., :3] * (1.0 - k) + col * k
    return out


def ramp(v, lo, hi, power=1.0):
    return np.clip((v - lo) / max(1e-5, (hi - lo)), 0, 1) ** power


def build_yanto():
    idle = [clean_load(f"Idle/Idle_0{i}.png") for i in range(1, 5)]
    walk = [clean_load(f"Walk/Walk_0{i}.png") for i in range(1, 7)]
    jump_crouch = clean_load("Jump/Jump_01.png")
    jump_rise = clean_load("Jump/Jump_02.png")
    jump_air = clean_load("Jump/Jump_03.png", align_foot=False)
    jump_land = clean_load("Jump/Jump_04.png")
    hurt = [clean_load(f"Hurt/Hurt_0{i}.png") for i in range(1, 4)]
    death = [clean_load(f"Death/Death_0{i}.png", align_x=False) for i in range(1, 6)]

    # Sejajarkan posisi horizontal death mulai dari posisi badan idle agar tidak lompat
    idle_cx = (bbox(idle[0])[0] + bbox(idle[0])[2]) / 2.0
    d0_cx = (bbox(death[0])[0] + bbox(death[0])[2]) / 2.0
    death_dx = idle_cx - d0_cx
    death = [render(d, dx=death_dx) for d in death]

    # Sejajarkan jump_air vertikal tepat di atas posisi berdiri
    _, jtop, _, jbot = bbox(jump_rise)
    _, atop, _, abot = bbox(jump_air)
    jump_air = render(jump_air, dy=(jtop - atop) - 10)

    piv = (float(CENTER_X), float(FOOT_Y))
    mid_piv = (float(CENTER_X), float(FOOT_Y - 100))

    anims = {}

    # 1. IDLE (16 frames @ 10 FPS) — napas lembut + kedip mata natural 1x per 1.6 detik
    frames = []
    n = 16
    for i in range(n):
        ph = i / n * TAU
        breath = math.sin(ph) * 0.022  # inhale-exhale halus
        sx = 1.0 - breath * 0.65
        sy = 1.0 + breath
        rot = math.sin(ph + 0.5) * 0.7
        # Pakai frame kedip (idle[2]) hanya pada frame 11-12
        if i in (11, 12):
            base = idle[2]
        elif i in (4, 5, 6, 7):
            base = idle[1]
        elif i in (13, 14):
            base = idle[3]
        else:
            base = idle[0]
        frames.append(render(base, sx=sx, sy=sy, rot=rot, pivot=piv))
    anims["idle"] = (frames, True, 10.0)

    # 2. WALK (12 frames @ 13 FPS) — langkah mantap & natural (bob ringan, tanpa wobble karet)
    # Urutan frame asli: 0 (contact A), 1 (push A), 2 (pass A), 3 (contact B), 4 (stride B), 5 (pass B)
    walk_seq = [
        # (src_idx, sx, sy, dy_bob, rot_lean)
        (0, 1.01, 0.99,  0.5, 1.2),   # 01 contact A
        (1, 1.00, 1.00,  0.0, 1.4),   # 02 push A
        (1, 1.00, 1.00, -1.5, 1.5),   # 03 lift A
        (2, 0.995, 1.005, -3.0, 1.4), # 04 passing A
        (2, 1.00, 1.00, -1.5, 1.3),   # 05 turun dari passing A
        (3, 1.00, 1.00,  0.0, 1.4),   # 06 persiapan contact B
        (3, 1.01, 0.99,  0.5, 1.4),   # 07 contact B
        (4, 1.00, 1.00,  0.0, 1.5),   # 08 stride B
        (4, 1.00, 1.00, -1.5, 1.5),   # 09 lift B
        (5, 0.995, 1.005, -3.0, 1.4), # 10 passing B
        (5, 1.00, 1.00, -1.5, 1.3),   # 11 turun dari passing B
        (0, 1.00, 1.00,  0.0, 1.2),   # 12 masuk kembali ke contact A
    ]
    frames = []
    for idx, sx, sy, dy, rot in walk_seq:
        frames.append(render(walk[idx], sx=sx, sy=sy, dy=dy, rot=rot, pivot=piv))
    anims["walk"] = (frames, True, 13.0)

    # 3. JUMP (6 frames @ 16 FPS, non-loop) — takeoff stretch -> puncak udara
    jump_keys = [
        (jump_crouch, 1.08, 0.91,  2.0,  2.0, piv),      # 01 singkat takeoff crouch
        (jump_rise,   0.91, 1.11, -4.0,  3.5, piv),      # 02 melesat ke atas (stretch)
        (jump_rise,   0.94, 1.07, -10.0, 2.5, mid_piv),  # 03 naik
        (jump_rise,   0.98, 1.03, -14.0, 1.5, mid_piv),  # 04 hampir puncak
        (jump_air,    1.01, 0.99, -4.0,  0.0, mid_piv),  # 05 puncak tuck
        (jump_air,    1.00, 1.00, -2.0,  1.0, mid_piv),  # 06 tahan puncak
    ]
    frames = [render(b, sx=sx, sy=sy, dy=dy, rot=rot, pivot=p) for b, sx, sy, dy, rot, p in jump_keys]
    anims["jump"] = (frames, False, 16.0)

    # 4. FALL (6 frames @ 12 FPS, loop) — melayang turun + kibaran halus rambut/hoodie
    frames = []
    n = 6
    for i in range(n):
        ph = i / n * TAU
        wind = lambda x, y, ph=ph: 3.5 * ramp(FOOT_Y - y, 60, 200, 1.2) * np.sin(y * TAU / 70.0 - ph)
        frames.append(render(jump_air, sx=0.97 + math.sin(ph) * 0.015,
                             sy=1.04 - math.sin(ph) * 0.015,
                             dy=4.0 + math.sin(ph) * 2.0,
                             rot=3.0 + math.sin(ph) * 1.5,
                             pivot=mid_piv, wave_x=wind))
    anims["fall"] = (frames, True, 12.0)

    # 5. LAND (5 frames @ 18 FPS, non-loop) — mendarat empuk squash & stretch -> berdiri
    land_keys = [
        (jump_land, 1.13, 0.85, 3.0,  2.0),  # 01 impact squash
        (jump_land, 1.09, 0.90, 2.0,  1.5),  # 02 tahan ringan
        (jump_land, 1.03, 0.97, 0.0,  0.8),  # 03 bangkit
        (idle[0],   0.98, 1.03, 0.0, -0.5),  # 04 sedikit overshoot berdiri
        (idle[0],   1.00, 1.00, 0.0,  0.0),  # 05 normal
    ]
    frames = [render(b, sx=sx, sy=sy, dy=dy, rot=rot, pivot=piv) for b, sx, sy, dy, rot in land_keys]
    anims["land"] = (frames, False, 18.0)

    # 6. HURT (8 frames @ 14 FPS, non-loop) — terpental + flash merah-putih + pulih
    hurt_keys = [
        (hurt[0], -10, 1.07, 0.93, -6.0, 0.60),
        (hurt[0],   7, 0.96, 1.04, -4.0, 0.45),
        (hurt[1], -12, 1.03, 0.97, -8.0, 0.35),
        (hurt[1],  -8, 1.00, 1.00, -6.0, 0.20),
        (hurt[1],  -4, 1.00, 1.00, -3.5, 0.00),
        (hurt[2],  -2, 1.03, 0.97, -1.5, 0.00),
        (hurt[2],   0, 1.01, 0.99,  0.0, 0.00),
        (hurt[2],   0, 1.00, 1.00,  0.0, 0.00),
    ]
    frames = []
    for b, dx, sx, sy, rot, fl in hurt_keys:
        f = render(b, dx=dx, sx=sx, sy=sy, rot=rot, pivot=piv)
        f = tint(f, (1.0, 0.35, 0.35), fl)
        frames.append(f)
    anims["hurt"] = (frames, False, 14.0)

    # 7. DEATH (15 frames @ 12 FPS, non-loop) — terkejut -> jatuh berlutut -> ambruk halus
    death_keys = [
        (death[0], -6,  0, 1.04, 0.96, -5.0, 0.45),  # 01 kaget + flash
        (death[0], -10, -2, 0.98, 1.02, -8.0, 0.20), # 02 mundur
        (death[1], -12, -4, 0.98, 1.02, -6.0, 0.00), # 03 oleng
        (death[1], -10,  0, 1.00, 1.00, -2.0, 0.00), # 04 mulai jatuh
        (death[2],  -4, -4, 0.98, 1.02,  2.0, 0.00), # 05 turun ke lutut
        (death[2],   0,  2, 1.07, 0.92,  4.0, 0.00), # 06 lutut menyentuh lantai (squash)
        (death[2],   2,  0, 1.02, 0.98,  2.0, 0.00), # 07 pantulan kecil
        (death[3],   4, -2, 1.00, 1.00,  3.0, 0.00), # 08 ambruk ke depan
        (death[3],   6,  2, 1.05, 0.94,  4.0, 0.00), # 09 tangan menyentuh tanah
        (death[3],   8,  1, 1.02, 0.98,  2.0, 0.00), # 10 merosot
        (death[4],  10, -2, 0.98, 1.02,  1.0, 0.00), # 11 jatuh rata
        (death[4],  12,  3, 1.07, 0.90,  0.0, 0.00), # 12 impact lantai (squash)
        (death[4],  12,  1, 1.02, 0.97,  0.0, 0.00), # 13 settle
        (death[4],  12,  0, 1.00, 1.00,  0.0, 0.00), # 14 diam
        (death[4],  12,  0, 1.00, 1.00,  0.0, 0.00), # 15 tahan akhir
    ]
    frames = []
    for b, dx, dy, sx, sy, rot, fl in death_keys:
        f = render(b, dx=dx, dy=dy, sx=sx, sy=sy, rot=rot, pivot=piv)
        f = tint(f, (1.0, 0.3, 0.3), fl)
        frames.append(f)
    anims["death"] = (frames, False, 12.0)

    return anims


def main():
    anims = build_yanto()

    # Cari union bounding box lalu crop simetris terhadap CENTER_X
    # Vertikal: sisakan margin rapi di atas dan tepat menyentuh kaki di bawah,
    # dengan pusat vertikal sejajar (y0..y1) dan kita hitung exact position.y di yanto.tscn
    union = None
    for frames, _, _ in anims.values():
        for f in frames:
            b = bbox(f)
            union = b if union is None else (
                min(union[0], b[0]), min(union[1], b[1]),
                max(union[2], b[2]), max(union[3], b[3])
            )

    m = 4
    half_w = min(CENTER_X, max(CENTER_X - (union[0] - m), (union[2] + m) - CENTER_X))
    x0, x1 = CENTER_X - half_w, CENTER_X + half_w
    y0 = max(0, union[1] - m)
    y1 = min(C, union[3] + m)
    if (y1 - y0) % 2:
        y0 = max(0, y0 - 1)

    crop_w, crop_h = x1 - x0, y1 - y0
    # Jarak dari pusat sprite (crop_h / 2) ke baseline kaki (FOOT_Y - y0)
    foot_from_center = (FOOT_Y - y0) - (crop_h / 2.0)

    if os.path.isdir(OUT_HD):
        shutil.rmtree(OUT_HD)

    ext_lines, ext_ids, anim_blocks = [], {}, []
    preview_rows = []

    for name, (frames, loop, fps) in anims.items():
        d = os.path.join(OUT_HD, name)
        os.makedirs(d, exist_ok=True)
        frame_entries = []
        rel_paths = []
        for i, f in enumerate(frames):
            img = to_image(f).crop((x0, y0, x1, y1))
            fn = f"{name}_{i + 1:02d}.png"
            img.save(os.path.join(d, fn), optimize=True)
            rel = f"assets/sprites/player/HD/{name}/{fn}"
            rel_paths.append(rel)
            ext_id = f"{len(ext_ids) + 1}_tex"
            ext_ids[rel] = ext_id
            ext_lines.append(f'[ext_resource type="Texture2D" path="res://{rel}" id="{ext_id}"]')
            frame_entries.append('{\n"duration": 1.0,\n"texture": ExtResource("' + ext_id + '")\n}')
        anim_blocks.append(
            "{\n\"frames\": [" + ", ".join(frame_entries) + "],\n"
            f"\"loop\": {'true' if loop else 'false'},\n"
            f"\"name\": &\"{name}\",\n"
            f"\"speed\": {fps:.1f}\n}}"
        )
        preview_rows.append((f"{name} ({len(frames)}f @ {fps:.0f}fps)", rel_paths))

    tres = (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        + "\n".join(ext_lines)
        + "\n\n[resource]\nanimations = ["
        + ", ".join(anim_blocks)
        + "]\n"
    )
    with open(TRES_OUT, "w", encoding="utf-8") as fp:
        fp.write(tres)

    # Render contact sheet preview
    cell = 110
    max_f = max(len(r[1]) for r in preview_rows)
    pw = 200 + cell * max_f
    ph = cell * len(preview_rows)
    sheet = Image.new("RGBA", (pw, ph), (28, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    for r, (label, paths) in enumerate(preview_rows):
        y = r * cell
        if r % 2:
            draw.rectangle([0, y, pw, y + cell], fill=(38, 44, 62, 255))
        draw.text((10, y + cell // 2 - 6), label, fill=(235, 240, 250, 255))
        for i, p in enumerate(paths):
            im = Image.open(os.path.join(ROOT, p)).convert("RGBA")
            s = (cell - 8) / max(im.width, im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            sheet.alpha_composite(im, (200 + i * cell + (cell - im.width) // 2, y + (cell - im.height) // 2))
    sheet.save(PREVIEW_OUT)

    print(f"Yanto HD generated: frame={crop_w}x{crop_h}, total_frames={len(ext_ids)}, "
          f"foot_from_center={foot_from_center:.1f}px (at scale 0.55 => pos_y={-foot_from_center * 0.55:.1f})")
    for name, (frames, loop, fps) in anims.items():
        print(f"  - {name:6s}: {len(frames):2d} frames @ {fps:.0f} fps (loop={loop})")


if __name__ == "__main__":
    main()
