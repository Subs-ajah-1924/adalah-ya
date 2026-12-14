#!/usr/bin/env python3
"""Rebuild seamless Level 2 Terrain_Datar_Pendek (256x146), Terrain_Datar_Panjang (768x146),
and Left/Right Caps (56x146) with zero mirror-symmetry artifacts and zero white fringe."""

import os
import numpy as np
from PIL import Image

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
TERRAIN_DIR = os.path.join(ROOT, "assets/sprites/tiles/level_2/01_Terrain_Tiles")
PREVIEW_PATH = "/home/subahehe/.gemini/antigravity/brain/8c797d48-3f18-408c-b10e-f2d4f10e0e84/scratch/level2_terrain_preview_v2.png"


def dp_vertical_seam(left_strip: np.ndarray, right_strip: np.ndarray) -> np.ndarray:
    """Find minimum-error vertical seam x(y) across an overlap strip (H, W, 4)."""
    h, w, _ = left_strip.shape
    diff = left_strip.astype(np.float32) - right_strip.astype(np.float32)
    cost = (
        diff[:, :, 0] ** 2
        + diff[:, :, 1] ** 2
        + diff[:, :, 2] ** 2
        + 4.0 * (diff[:, :, 3] ** 2)
    )
    xs = np.linspace(-1.0, 1.0, w)[None, :]
    cost = cost + (xs ** 2) * 400.0

    dp = np.zeros((h, w), dtype=np.float32)
    back = np.zeros((h, w), dtype=np.int32)
    dp[0] = cost[0]
    for y in range(1, h):
        for x in range(w):
            x0 = max(0, x - 1)
            x1 = min(w - 1, x + 1)
            best_prev = x0 + int(np.argmin(dp[y - 1, x0 : x1 + 1]))
            dp[y, x] = cost[y, x] + dp[y - 1, best_prev]
            back[y, x] = best_prev

    seam = np.zeros(h, dtype=np.int32)
    seam[h - 1] = int(np.argmin(dp[h - 1]))
    for y in range(h - 2, -1, -1):
        seam[y] = back[y + 1, seam[y + 1]]
    return seam


def quilt_horizontal(a: np.ndarray, b: np.ndarray, overlap: int, feather: int = 3) -> np.ndarray:
    """Seamlessly join image a (left) and image b (right) with `overlap` pixels using DP min-cut."""
    h, wa, _ = a.shape
    _, wb, _ = b.shape
    strip_a = a[:, wa - overlap :, :]
    strip_b = b[:, :overlap, :]
    seam = dp_vertical_seam(strip_a, strip_b)

    out_w = wa + wb - overlap
    out = np.zeros((h, out_w, 4), dtype=np.float32)
    out[:, : wa - overlap, :] = a[:, : wa - overlap, :]
    out[:, wa:, :] = b[:, overlap:, :]

    xs = np.arange(overlap, dtype=np.float32)
    for y in range(h):
        sx = float(seam[y])
        w_b = np.clip((xs - (sx - feather)) / max(1.0, 2.0 * feather), 0.0, 1.0)
        w_a = 1.0 - w_b

        pa = strip_a[y].astype(np.float32)
        pb = strip_b[y].astype(np.float32)
        aa = pa[:, 3] / 255.0
        ab = pb[:, 3] / 255.0
        out_a = aa * w_a + ab * w_b
        safe_a = np.maximum(out_a, 1e-5)
        out_rgb = (pa[:, :3] * (aa * w_a)[:, None] + pb[:, :3] * (ab * w_b)[:, None]) / safe_a[:, None]
        out_rgb = np.where((out_a < 0.02)[:, None], 0.0, out_rgb)

        out[y, wa - overlap : wa, :3] = out_rgb
        out[y, wa - overlap : wa, 3] = out_a * 255.0

    return np.clip(out, 0, 255).astype(np.uint8)


def make_seamless_tile_from_strip(strip: np.ndarray, target_width: int, overlap: int = 44) -> np.ndarray:
    """Convert an interior strip into an exact `target_width` horizontally-wrapping seamless tile."""
    h, w, _ = strip.shape
    assert w >= target_width + overlap, f"Strip width {w} < {target_width + overlap}"
    start = (w - (target_width + overlap)) // 2
    sub = strip[:, start : start + target_width + overlap, :]
    half = target_width // 2
    a_seg = sub[:, half:, :]
    b_seg = sub[:, :half, :]
    seamless = quilt_horizontal(a_seg, b_seg, overlap=overlap, feather=3)
    assert seamless.shape[1] == target_width
    return seamless


def main() -> None:
    datar_im = Image.open(os.path.join(TERRAIN_DIR, "Terrain_Datar.png")).convert("RGBA")
    datar_arr = np.array(datar_im)  # already defringed, 146 x 305

    # Core interior without left/right rounded caps: x = 30..274 (244px)
    core = datar_arr[:, 30:274, :]
    core_flip = core[:, ::-1, :]

    # Pendek (256x146): join core (244px) with a non-adjacent slice of core (cols 0..108) -> 304px -> wrap to 256px
    # Using non-flipped distant slice eliminates mirror butterfly artifacts!
    pendek_src = quilt_horizontal(core, core[:, 0:112, :], overlap=48, feather=3)  # 244 + 112 - 48 = 308px
    pendek_arr = make_seamless_tile_from_strip(pendek_src, target_width=256, overlap=44)

    # Panjang (768x146): starts with p_left (128px) and ends with p_right (128px) so it seamlessly joins Pendek & itself!
    # Middle patches use far-offset slices & shifted flipped slices so NO boulder touches its own reflection!
    p_left = pendek_arr[:, :128, :]
    p_right = pendek_arr[:, 128:, :]

    # p_left ends around middle of core; follow with distant slice of core_flip (shifted far away from reflection),
    # then a shifted non-flipped core slice, then another shifted core slice!
    seg1 = core_flip[:, 60:240, :]                 # 180px (far-shifted flip, no mirror with p_left end)
    seg2 = core[:, 0:210, :]                       # 210px (normal orientation, different boulders)
    seg3 = core[:, 62:244, :]                      # 182px (shifted right section)
    seg4 = core_flip[:, 0:160, :]                  # 160px (different region of flip before p_right)

    chain = quilt_horizontal(p_left, seg1, overlap=42, feather=3)  # 128 + 180 - 42 = 266
    chain = quilt_horizontal(chain, seg2, overlap=44, feather=3)   # 266 + 210 - 44 = 432
    chain = quilt_horizontal(chain, seg3, overlap=44, feather=3)   # 432 + 182 - 44 = 570
    chain = quilt_horizontal(chain, seg4, overlap=46, feather=3)   # 570 + 160 - 46 = 684
    panjang_arr = quilt_horizontal(chain, p_right, overlap=44, feather=3)  # 684 + 128 - 44 = 768!
    assert panjang_arr.shape[1] == 768, f"Got {panjang_arr.shape[1]}"

    # Caps (56x146) matching exact Pendek/Panjang edge E
    cap_left_arr = quilt_horizontal(datar_arr[:, 3:55, :], pendek_arr[:, 224:256, :], overlap=28, feather=3)
    cap_right_arr = quilt_horizontal(pendek_arr[:, 0:32, :], datar_arr[:, 250:302, :], overlap=28, feather=3)
    assert cap_left_arr.shape[1] == 56 and cap_right_arr.shape[1] == 56

    outputs = {
        "Terrain_Datar_Pendek.png": Image.fromarray(pendek_arr, "RGBA"),
        "Terrain_Datar_Panjang.png": Image.fromarray(panjang_arr, "RGBA"),
        "Terrain_Datar_Cap_Left.png": Image.fromarray(cap_left_arr, "RGBA"),
        "Terrain_Datar_Cap_Right.png": Image.fromarray(cap_right_arr, "RGBA"),
    }
    for name, img in outputs.items():
        img.save(os.path.join(TERRAIN_DIR, name))
        print(f"Saved {name:28s}: {img.size}")

    # Visual check on dark haunted BG
    canvas = Image.new("RGBA", (1280, 680), (16, 11, 30, 255))
    # Row 1: Cap_Left + Pendek + Pendek + Pendek + Cap_Right
    x = 30
    for piece in [outputs["Terrain_Datar_Cap_Left.png"], outputs["Terrain_Datar_Pendek.png"], outputs["Terrain_Datar_Pendek.png"], outputs["Terrain_Datar_Pendek.png"], outputs["Terrain_Datar_Cap_Right.png"]]:
        canvas.alpha_composite(piece, (x, 30))
        x += piece.width

    # Row 2: Cap_Left + Panjang + Pendek + Cap_Right
    x = 30
    for piece in [outputs["Terrain_Datar_Cap_Left.png"], outputs["Terrain_Datar_Panjang.png"], outputs["Terrain_Datar_Pendek.png"], outputs["Terrain_Datar_Cap_Right.png"]]:
        canvas.alpha_composite(piece, (x, 230))
        x += piece.width

    # Row 3: Panjang + Panjang (seam at center!)
    row3 = Image.new("RGBA", (1536, 146), (0, 0, 0, 0))
    row3.alpha_composite(outputs["Terrain_Datar_Panjang.png"], (0, 0))
    row3.alpha_composite(outputs["Terrain_Datar_Panjang.png"], (768, 0))
    canvas.alpha_composite(row3.crop((160, 0, 1380, 146)), (30, 440))

    canvas.save(PREVIEW_PATH)
    print(f"Saved preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
