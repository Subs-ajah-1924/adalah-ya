"""
Stylized 2D River Water generator (Short + Long + Deep Fill + 8-frame wave loop)
=================================================================================
Warna diambil persis dari Water_Puddle.png agar 100% menyatu dengan Level 1.
Output:
  - assets/sprites/tiles/level_1/03_Ground_and_Gaps/Water_Short.png (256x160)
  - assets/sprites/tiles/level_1/03_Ground_and_Gaps/Water_Long.png (640x160, seamless X)
  - assets/sprites/tiles/level_1/03_Ground_and_Gaps/Water_Deep_Fill.png (256x128, seamless X+Y)
  - assets/sprites/tiles/level_1/03_Ground_and_Gaps/Water_Short_Anim/water_short_01..08.png
  - assets/sprites/tiles/level_1/03_Ground_and_Gaps/Water_Long_Anim/water_long_01..08.png
  - resources/sprite_frames/water_short_frames.tres
  - resources/sprite_frames/water_long_frames.tres
  - docs/asset_references/tiles_level_1/preview/Water_Assets_Preview.png
"""

import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets/sprites/tiles/level_1/03_Ground_and_Gaps")
TRES_DIR = os.path.join(ROOT, "resources/sprite_frames")
PREV_OUT = os.path.join(ROOT, "docs/asset_references/tiles_level_1/preview/Water_Assets_Preview.png")

TAU = math.pi * 2.0

# Palet persis dari Water_Puddle.png
COL_OUTLINE = np.array([34, 86, 122], dtype=np.float32)
COL_FOAM = np.array([226, 248, 255], dtype=np.float32)
COL_FOAM_SHADOW = np.array([166, 224, 246], dtype=np.float32)
COL_SURF = np.array([124, 192, 226], dtype=np.float32)
COL_MID = np.array([88, 158, 198], dtype=np.float32)
COL_DEEP = np.array([54, 118, 160], dtype=np.float32)
COL_ABYSS = np.array([36, 88, 126], dtype=np.float32)
COL_SPEC = np.array([196, 238, 255], dtype=np.float32)


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / np.maximum(1e-5, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def render_water_frame(W, H, phase, wave_cycles=2):
    """Render 1 frame air bergelombang seamless secara horizontal."""
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    u = X / float(W)  # 0..1 seamless periodic

    # Gelombang permukaan depan & belakang (semua harmonik bulat -> 100% seamless X)
    k1 = wave_cycles
    k2 = wave_cycles * 2
    k3 = wave_cycles * 3

    # Layer belakang (ombak latar tipis sedikit lebih tinggi & pucat)
    back_y = (
        16.0
        + 4.5 * np.sin(u * k1 * TAU - phase + 1.1)
        + 2.2 * np.sin(u * k2 * TAU + phase * 1.0 + 0.4)
    )
    # Layer depan (ombak utama bergelombang lembut)
    front_y = (
        22.0
        + 6.0 * np.sin(u * k1 * TAU + phase)
        + 2.4 * np.sin(u * k2 * TAU - phase + 0.7)
        + 1.0 * np.cos(u * k3 * TAU + phase)
    )

    # Gradasi vertikal air dari permukaan ke dalam
    depth = np.clip((Y - front_y) / max(1.0, float(H - 22)), 0.0, 1.0)
    water_rgb = np.zeros((H, W, 3), dtype=np.float32)
    # 3-stop smooth gradient (surf -> mid -> deep -> abyss)
    t1 = smoothstep(0.0, 0.35, depth)[..., None]
    t2 = smoothstep(0.30, 0.75, depth)[..., None]
    t3 = smoothstep(0.70, 1.0, depth)[..., None]
    c = COL_SURF * (1 - t1) + COL_MID * t1
    c = c * (1 - t2) + COL_DEEP * t2
    c = c * (1 - t3) + COL_ABYSS * t3
    water_rgb = c

    # Pita gelombang cel-shaded melengkung di dalam air (gaya kartun Water_Puddle)
    band1_y = front_y + 28.0 + 4.5 * np.sin(u * k1 * TAU + phase - 0.8) + 2.0 * np.sin(u * k2 * TAU + phase)
    band2_y = front_y + 62.0 + 5.0 * np.sin(u * k1 * TAU - phase + 2.0)
    band3_y = front_y + 98.0 + 4.0 * np.sin(u * k1 * TAU + phase + 1.2)

    # Highlight riak melengkung halus (terputus-putus alami seperti pantulan cahaya air)
    dash1 = smoothstep(0.15, 0.45, np.sin(u * k2 * TAU + phase + 0.3))
    dash2 = smoothstep(0.25, 0.55, np.sin(u * k2 * TAU - phase + 2.1))
    dash3 = smoothstep(0.30, 0.60, np.sin(u * k1 * TAU + phase + 4.0))

    r1 = np.exp(-((Y - band1_y) / 4.2) ** 2) * dash1
    r2 = np.exp(-((Y - band2_y) / 3.8) ** 2) * dash2 * 0.65
    r3 = np.exp(-((Y - band3_y) / 3.5) ** 2) * dash3 * 0.40

    ripple_k = np.clip(r1 * 0.55 + r2 * 0.40 + r3 * 0.28, 0.0, 0.7)[..., None]
    water_rgb = water_rgb * (1 - ripple_k) + COL_SPEC * ripple_k

    # Buih putih-aqua di puncak ombak depan (tebal 8-12px, sedikit bergelombang bawahnya)
    foam_thick = 9.0 + 2.8 * np.sin(u * k2 * TAU + phase + 1.5)
    foam_mask = smoothstep(front_y - 1.0, front_y + 1.2, Y) * (1.0 - smoothstep(front_y + foam_thick - 2.0, front_y + foam_thick + 1.0, Y))
    foam_sub = smoothstep(front_y + foam_thick - 3.5, front_y + foam_thick - 0.5, Y) * (1.0 - smoothstep(front_y + foam_thick + 2.0, front_y + foam_thick + 5.5, Y))

    water_rgb = water_rgb * (1 - foam_sub[..., None] * 0.6) + COL_FOAM_SHADOW * (foam_sub[..., None] * 0.6)
    water_rgb = water_rgb * (1 - foam_mask[..., None] * 0.92) + COL_FOAM * (foam_mask[..., None] * 0.92)

    # Garis outline lembut biru tua di tepi paling atas ombak depan (matching Water_Puddle style!)
    outline_front = np.exp(-((Y - front_y) / 1.4) ** 2) * 0.72
    water_rgb = water_rgb * (1 - outline_front[..., None]) + COL_OUTLINE * outline_front[..., None]

    # Alpha depan (transparan di atas ombak, semi-transparan 88% di permukaan -> 96% di dalam)
    front_alpha = smoothstep(front_y - 1.5, front_y + 1.2, Y) * (0.88 + 0.08 * depth)

    # Layer belakang (ombak latar lebih gelap sedikit di belakang crest depan)
    back_alpha = smoothstep(back_y - 1.5, back_y + 1.2, Y) * 0.72
    back_rgb = np.broadcast_to(COL_MID * 0.88, (H, W, 3)).copy()
    back_crest = np.exp(-((Y - (back_y + 2.5)) / 2.5) ** 2) * 0.55
    back_rgb = back_rgb * (1 - back_crest[..., None]) + COL_FOAM_SHADOW * back_crest[..., None]

    # Composite front over back (premultiplied alpha)
    fa = front_alpha[..., None]
    ba = back_alpha[..., None]
    out_a = fa + ba * (1.0 - fa)
    out_rgb = (water_rgb * fa + back_rgb * ba * (1.0 - fa)) / np.maximum(out_a, 1e-4)

    rgba = np.concatenate([np.clip(out_rgb, 0, 255), np.clip(out_a * 255.0, 0, 255)], axis=-1).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def render_deep_fill(W=256, H=128):
    """Render air dalam seamless X & Y untuk memperdalam sungai ke bawah."""
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    u = X / float(W)
    v = Y / float(H)
    base = np.broadcast_to(COL_ABYSS, (H, W, 3)).copy()
    # Riak halus dalam air (periodik X dan Y -> 100% seamless 2D!)
    caustic = (
        0.5
        + 0.25 * np.sin(u * 2 * TAU + np.sin(v * TAU) * 1.4)
        + 0.25 * np.cos(v * 2 * TAU + np.sin(u * 2 * TAU) * 1.1)
    )
    k = smoothstep(0.55, 0.95, caustic)[..., None] * 0.16
    rgb = base * (1 - k) + COL_MID * k
    alpha = np.full((H, W, 1), 245.0, dtype=np.float32)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), alpha], axis=-1).astype(np.uint8), "RGBA")


def build_variant(name, W, H, cycles, static_file, anim_subdir, tres_file):
    anim_dir = os.path.join(OUT_DIR, anim_subdir)
    if os.path.isdir(anim_dir):
        shutil.rmtree(anim_dir)
    os.makedirs(anim_dir, exist_ok=True)

    n_frames = 8
    fps = 8.0
    ext_lines, frame_entries = [], []
    first_im = None
    for i in range(n_frames):
        ph = i / n_frames * TAU
        im = render_water_frame(W, H, ph, wave_cycles=cycles)
        if i == 0:
            first_im = im
            im.save(os.path.join(OUT_DIR, static_file), optimize=True)
        fn = f"{name}_{i + 1:02d}.png"
        im.save(os.path.join(anim_dir, fn), optimize=True)
        rel = f"assets/sprites/tiles/level_1/03_Ground_and_Gaps/{anim_subdir}/{fn}"
        eid = f"{i + 1}_tex"
        ext_lines.append(f'[ext_resource type="Texture2D" path="res://{rel}" id="{eid}"]')
        frame_entries.append('{\n"duration": 1.0,\n"texture": ExtResource("' + eid + '")\n}')

    tres = (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        + "\n".join(ext_lines)
        + '\n\n[resource]\nanimations = [{\n"frames": ['
        + ", ".join(frame_entries)
        + f'],\n"loop": true,\n"name": &"flow",\n"speed": {fps:.1f}\n}}]\n'
    )
    with open(os.path.join(TRES_DIR, tres_file), "w", encoding="utf-8") as fp:
        fp.write(tres)
    print(f"Created {static_file} ({W}x{H}) + {n_frames} anim frames -> {tres_file}")
    return first_im


def main():
    im_short = build_variant("water_short", 256, 160, 2, "Water_Short.png", "Water_Short_Anim", "water_short_frames.tres")
    im_long = build_variant("water_long", 640, 160, 5, "Water_Long.png", "Water_Long_Anim", "water_long_frames.tres")
    im_deep = render_deep_fill(256, 128)
    im_deep.save(os.path.join(OUT_DIR, "Water_Deep_Fill.png"), optimize=True)
    print("Created Water_Deep_Fill.png (256x128)")

    # Preview gabungan
    prev = Image.new("RGBA", (720, 440), (65, 65, 72, 255))
    draw = ImageDraw.Draw(prev)
    draw.text((20, 12), "Water_Short.png (256x160)", fill=(230, 240, 255, 255))
    prev.alpha_composite(im_short, (20, 32))
    draw.text((310, 12), "Water_Deep_Fill.png (256x128)", fill=(230, 240, 255, 255))
    prev.alpha_composite(im_deep, (310, 50))
    draw.text((20, 215), "Water_Long.png (640x160, seamless X)", fill=(230, 240, 255, 255))
    prev.alpha_composite(im_long, (20, 238))
    prev.save(PREV_OUT)


if __name__ == "__main__":
    main()
