#!/usr/bin/env python3
"""
Build illustrated cartoon dog bone collectible assets matching Level 1 collectible style:
  - assets/sprites/collectibles/level_1_campus_items/Collectible_Bone.png (256x256 RGBA)
  - assets/sprites/collectibles/level_1_campus_items/Collectible_Bone_HUD.png (128x128 RGBA)
"""

import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
SCRATCH = "/home/subahehe/.gemini/antigravity/brain/8c797d48-3f18-408c-b10e-f2d4f10e0e84/scratch"
OUT_MAIN = os.path.join(ROOT, "assets/sprites/collectibles/level_1_campus_items/Collectible_Bone.png")
OUT_HUD = os.path.join(ROOT, "assets/sprites/collectibles/level_1_campus_items/Collectible_Bone_HUD.png")
NOTEBOOK_REF = os.path.join(ROOT, "assets/sprites/collectibles/level_1_campus_items/Collectible_Notebook.png")


def sdf_bone(xx: np.ndarray, yy: np.ndarray, cx: float, cy: float,
             half_len: float, shaft_r: float, knob_r: float, knob_dx: float, knob_dy: float) -> np.ndarray:
    """Smooth signed distance field for an organic chunky cartoon dog bone."""
    px = xx - cx
    py = yy - cy

    # Slightly pinched waist along shaft (wider toward knuckles, slim gently in middle)
    t = np.clip(np.abs(px) / max(half_len, 1.0), 0.0, 1.0)
    local_r = shaft_r * (0.86 + 0.24 * (t ** 1.8))

    # Distance to horizontal shaft segment [-half_len, +half_len]
    qx = np.clip(px, -half_len, half_len)
    d_shaft = np.sqrt((px - qx) ** 2 + py ** 2) - local_r

    # 4 knuckle spheres at the two ends (asymmetric subtle organic sizing)
    knobs = [
        (-knob_dx, -knob_dy, knob_r * 1.03),
        (-knob_dx,  knob_dy, knob_r * 0.98),
        ( knob_dx, -knob_dy, knob_r * 1.00),
        ( knob_dx,  knob_dy, knob_r * 1.05),
    ]
    d_knobs = np.full_like(d_shaft, 1e9)
    for kx, ky, kr in knobs:
        dk = np.sqrt((px - kx) ** 2 + (py - ky) ** 2) - kr
        d_knobs = np.minimum(d_knobs, dk)

    # Smooth union (smin) between shaft and knuckles for organic bone neck transitions
    k = 26.0
    h = np.clip(0.5 + 0.5 * (d_knobs - d_shaft) / k, 0.0, 1.0)
    d = d_knobs * (1.0 - h) + d_shaft * h - k * h * (1.0 - h)
    return d


def build_bone() -> Image.Image:
    # Render horizontal bone at 4x supersampling (1024x1024), then rotate -28 deg!
    W = 1024
    cx, cy = W / 2.0, W / 2.0
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)

    half_len = 225.0
    shaft_r = 78.0
    knob_r = 96.0
    knob_dx = 258.0
    knob_dy = 68.0
    outline_w = 24.0  # ~6px crisp dark brown outline at 256x256 (matching Collectible_Notebook.png)

    d = sdf_bone(xx, yy, cx, cy, half_len, shaft_r, knob_r, knob_dx, knob_dy)

    # Smooth anti-aliased masks for outer silhouette (outline) and inner bone fill
    aa = 2.5
    alpha_out = np.clip((outline_w - d) / aa, 0.0, 1.0)
    alpha_in = np.clip((-d) / aa, 0.0, 1.0)

    # Approximate surface normal from SDF gradient for lush 2D cel-shading!
    gy, gx = np.gradient(d)
    gnorm = np.sqrt(gx * gx + gy * gy) + 1e-6
    nx, ny = gx / gnorm, gy / gnorm

    # Compute 3D-ish dome height inside bone for cel-shaded warm ivory lighting
    depth = np.clip(-d / 95.0, 0.0, 1.0)
    # Light from top-left (-0.45, -0.89)
    ndotl = np.clip(-0.35 * nx - 0.85 * ny + 0.32 * depth, -1.0, 1.0)
    # Vertical shading bias (top brighter, underside warm beige shadow)
    v_shade = np.clip((yy - (cy - 120.0)) / 270.0, 0.0, 1.0)

    # Palette matching warm Level 1 collectibles:
    # Outline: dark warm brown (45, 24, 16)
    # Highlight ivory: (255, 253, 246)
    # Base cream: (249, 241, 224)
    # Warm cel shadow: (218, 198, 166)
    # Deep underside crease shadow: (188, 162, 128)
    shadow_t = np.clip((v_shade - 0.48) / 0.32 + (0.25 - ndotl) * 0.45, 0.0, 1.0)
    # Crisp 2D cel-shading band transition (softened slightly for painterly feel)
    cel_shadow = np.clip((shadow_t - 0.42) / 0.22, 0.0, 1.0)
    deep_shadow = np.clip((shadow_t - 0.72) / 0.22, 0.0, 1.0)

    R = 250.0 * (1 - cel_shadow) + 220.0 * cel_shadow
    G = 242.0 * (1 - cel_shadow) + 200.0 * cel_shadow
    B = 225.0 * (1 - cel_shadow) + 168.0 * cel_shadow

    R = R * (1 - deep_shadow) + 190.0 * deep_shadow
    G = G * (1 - deep_shadow) + 164.0 * deep_shadow
    B = B * (1 - deep_shadow) + 130.0 * deep_shadow

    # Crisp top glossy cel highlight band
    hi_band = np.clip((0.36 - v_shade) / 0.16, 0.0, 1.0) * np.clip((-d - 16.0) / 14.0, 0.0, 1.0) * np.clip((ndotl - 0.22) / 0.25, 0.0, 1.0)
    R = R + (255.0 - R) * hi_band * 0.85
    G = G + (254.0 - G) * hi_band * 0.85
    B = B + (248.0 - B) * hi_band * 0.85

    # Combine outline + inner fill
    out_r, out_g, out_b = 45.0, 24.0, 16.0
    fin_r = out_r * (1.0 - alpha_in) + R * alpha_in
    fin_g = out_g * (1.0 - alpha_in) + G * alpha_in
    fin_b = out_b * (1.0 - alpha_in) + B * alpha_in

    bone_hi = Image.fromarray(
        np.dstack([
            np.clip(fin_r, 0, 255),
            np.clip(fin_g, 0, 255),
            np.clip(fin_b, 0, 255),
            np.clip(alpha_out * 255.0, 0, 255),
        ]).astype(np.uint8),
        "RGBA",
    )

    # Add subtle hand-drawn cartoon detail lines (knuckle cleft shadows + shaft specular + tiny notch)
    detail = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    dd = ImageDraw.Draw(detail)
    # Soft warm-brown cleft crease curves between the paired knuckles at left & right ends
    dd.arc((cx - knob_dx - 95, cy - 34, cx - knob_dx + 60, cy + 34), start=-45, end=45, fill=(140, 112, 82, 165), width=11)
    dd.arc((cx + knob_dx - 60, cy - 34, cx + knob_dx + 95, cy + 34), start=135, end=225, fill=(140, 112, 82, 165), width=11)
    # Cute bright white specular pills along upper shaft & upper knuckles
    dd.rounded_rectangle((cx - 125, cy - 52, cx + 85, cy - 32), radius=10, fill=(255, 255, 252, 200))
    dd.ellipse((cx - knob_dx - 44, cy - knob_dy - 46, cx - knob_dx + 14, cy - knob_dy - 18), fill=(255, 255, 252, 190))
    dd.ellipse((cx + knob_dx - 22, cy - knob_dy - 44, cx + knob_dx + 34, cy - knob_dy - 18), fill=(255, 255, 252, 190))
    # Subtle warm comic surface hatch on underside shaft
    dd.arc((cx - 70, cy + 16, cx + 65, cy + 62), start=10, end=155, fill=(158, 130, 96, 120), width=8)

    # Mask detail strictly inside inner bone
    d_arr = np.asarray(detail).copy()
    d_arr[..., 3] = (d_arr[..., 3].astype(np.float32) * alpha_in).astype(np.uint8)
    bone_hi = Image.alpha_composite(bone_hi, Image.fromarray(d_arr, "RGBA"))

    # Rotate playfully (+30 deg diagonal like a cozy RPG/platformer pickup!)
    bone_rot = bone_hi.rotate(30, resample=Image.Resampling.BICUBIC, expand=False)

    # Crop tightly and center cleanly inside 256x256 with matching ~18px margin (same bbox scale as Notebook!)
    bb = bone_rot.getbbox()
    tight = bone_rot.crop(bb)
    max_side = 216
    scale = min(max_side / tight.width, max_side / tight.height)
    nw, nh = int(round(tight.width * scale)), int(round(tight.height * scale))
    resized = tight.resize((nw, nh), Image.Resampling.LANCZOS)

    final_256 = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    final_256.alpha_composite(resized, ((256 - nw) // 2, (256 - nh) // 2))
    final_128 = final_256.resize((128, 128), Image.Resampling.LANCZOS)

    final_256.save(OUT_MAIN, "PNG", optimize=True)
    final_128.save(OUT_HUD, "PNG", optimize=True)
    print(f"Saved: {OUT_MAIN} ({final_256.size}) & {OUT_HUD} ({final_128.size})")

    # Build QA preview comparing Notebook vs Bone on dark slate & village grass green
    nb = Image.open(NOTEBOOK_REF).convert("RGBA")
    prev = Image.new("RGBA", (580, 310), (34, 62, 42, 255))
    pd = ImageDraw.Draw(prev)
    pd.text((24, 12), "Collectible_Notebook (ref)", fill=(253, 224, 71, 255))
    pd.text((304, 12), "Collectible_Bone (NEW)", fill=(253, 224, 71, 255))
    prev.alpha_composite(nb, (20, 38))
    prev.alpha_composite(final_256, (300, 38))
    prev_path = os.path.join(SCRATCH, "collectible_bone_qa_preview.png")
    prev.convert("RGB").save(prev_path, "PNG")
    print(f"QA preview saved: {prev_path}")
    return final_256


if __name__ == "__main__":
    build_bone()
