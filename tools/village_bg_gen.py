#!/usr/bin/env python3
"""Prepare seamless Level 1 Daytime Village & Level 2 Intro Sunset Village backgrounds
from assets/sprites/background_tes.jpeg."""

import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
SRC_PATH = os.path.join(ROOT, "assets/sprites/background_tes.jpeg")
OUT_DIR = os.path.join(ROOT, "assets/sprites/backgrounds")


def make_seamless_horizontal(im: Image.Image, blend_w: int = 96) -> Image.Image:
    """Make left & right edges wrap seamlessly with a gentle feathered cross-blend."""
    arr = np.array(im, dtype=np.float32)
    h, w, c = arr.shape
    half = w // 2
    # Shift seam to center, cross-blend `blend_w` pixels around center, shift back
    # Wait: cross-blending [w-blend_w : w] with [0 : blend_w] directly makes col 0 match col w-1!
    left_strip = arr[:, :blend_w, :].copy()
    right_strip = arr[:, w - blend_w :, :].copy()

    t = np.linspace(0.0, 1.0, blend_w, dtype=np.float32)[None, :, None]
    # Smooth cosine S-curve
    s = 0.5 - 0.5 * np.cos(t * np.pi)

    out = arr[:, : w - blend_w, :].copy()
    # Replace the first blend_w columns with smooth transition from right_strip -> left_strip
    out[:, :blend_w, :] = right_strip * (1.0 - s) + left_strip * s
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def convert_day_to_sunset(day_im: Image.Image) -> Image.Image:
    """Transform bright blue daytime village into warm Indonesian golden-purple dusk/sunset."""
    arr = np.array(day_im, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Normalized vertical coordinate (0=top sky, 1=bottom road)
    y_norm = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

    # 1) Detect sky & clouds (upper portion + blueish/bright-cyan/white pixels)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    sat = (maxc - minc) / np.maximum(maxc, 1e-4)

    # Blue sky mask: blue dominates red significantly, mostly in upper 58% of image
    sky_blue = np.clip((b - r - 0.06) * 4.2, 0.0, 1.0) * np.clip((0.62 - y_norm) * 5.0, 0.0, 1.0)
    # Bright white clouds in upper 52% of image
    cloud_mask = np.clip((lum - 0.72) * 5.5, 0.0, 1.0) * np.clip((0.28 - sat) * 5.0, 0.0, 1.0) * np.clip((0.56 - y_norm) * 5.0, 0.0, 1.0)
    sky_blue = gaussian_filter(sky_blue, sigma=2.0)
    cloud_mask = gaussian_filter(cloud_mask, sigma=2.0)

    # Target Sunset Sky Gradient (top deep twilight purple -> mid dusty rose -> horizon warm sunset orange-gold)
    # Stop 0 (y=0.0): (0.16, 0.12, 0.34)
    # Stop 1 (y=0.28): (0.48, 0.22, 0.42)
    # Stop 2 (y=0.52): (0.92, 0.48, 0.30)
    # Stop 3 (y=0.62): (0.98, 0.67, 0.38)
    sky_r = np.interp(y_norm, [0.0, 0.26, 0.48, 0.62], [0.16, 0.52, 0.90, 0.96])
    sky_g = np.interp(y_norm, [0.0, 0.26, 0.48, 0.62], [0.11, 0.22, 0.46, 0.62])
    sky_b = np.interp(y_norm, [0.0, 0.26, 0.48, 0.62], [0.34, 0.41, 0.32, 0.36])

    # Warm sunset cloud tint (peachy-gold sunlit clouds against twilight sky)
    cld_r = np.interp(y_norm, [0.0, 0.30, 0.52], [0.68, 0.88, 0.98])
    cld_g = np.interp(y_norm, [0.0, 0.30, 0.52], [0.42, 0.54, 0.68])
    cld_b = np.interp(y_norm, [0.0, 0.30, 0.52], [0.56, 0.52, 0.46])

    # 2) Color-grade landscape (mountains, rice fields, wooden houses, road) into golden dusk / twilight!
    # Warm golden-hour highlights + cool dusk-purple shadows
    shadow_w = np.clip((0.55 - lum) * 2.2, 0.0, 1.0)
    hi_w = np.clip((lum - 0.35) * 1.8, 0.0, 1.0)

    # Desaturate bright daytime green slightly & warm toward amber-olive/dusk
    land_r = r * 0.96 + g * 0.14 - b * 0.04 + hi_w * 0.12 - shadow_w * 0.04
    land_g = g * 0.64 + r * 0.10 - b * 0.03 + hi_w * 0.04 - shadow_w * 0.10
    land_b = b * 0.56 + 0.10 * shadow_w + 0.08 * np.clip(1.0 - y_norm, 0.0, 1.0)

    # Slight twilight darkening overall so Level 2 Intro feels late afternoon -> early evening
    land_r = np.clip(land_r * 0.78, 0.0, 1.0)
    land_g = np.clip(land_g * 0.70, 0.0, 1.0)
    land_b = np.clip(land_b * 0.84 + 0.06, 0.0, 1.0)

    # Add warm atmospheric sunset haze over distant mountains (y = 0.32..0.55)
    mountain_haze = np.exp(-((y_norm - 0.42) ** 2) / 0.018) * 0.24
    land_r = land_r * (1.0 - mountain_haze) + 0.86 * mountain_haze
    land_g = land_g * (1.0 - mountain_haze) + 0.42 * mountain_haze
    land_b = land_b * (1.0 - mountain_haze) + 0.42 * mountain_haze

    # Blend sky, clouds, and graded landscape cleanly
    # Preserve original subtle cloud shading brightness
    cloud_shade = np.clip(lum / 0.92, 0.65, 1.08)
    out_r = land_r * (1.0 - sky_blue) + sky_r * sky_blue
    out_g = land_g * (1.0 - sky_blue) + sky_g * sky_blue
    out_b = land_b * (1.0 - sky_blue) + sky_b * sky_blue

    out_r = out_r * (1.0 - cloud_mask) + (cld_r * cloud_shade) * cloud_mask
    out_g = out_g * (1.0 - cloud_mask) + (cld_g * cloud_shade) * cloud_mask
    out_b = out_b * (1.0 - cloud_mask) + (cld_b * cloud_shade) * cloud_mask

    # Also warm the river water reflection in lower-mid area (blue pixels where y > 0.55)
    river_blue = np.clip((b - r - 0.05) * 4.5, 0.0, 1.0) * np.clip((y_norm - 0.52) * 8.0, 0.0, 1.0)
    river_blue = gaussian_filter(river_blue, sigma=1.2)
    out_r = out_r * (1.0 - river_blue * 0.55) + 0.68 * (river_blue * 0.55)
    out_g = out_g * (1.0 - river_blue * 0.55) + 0.36 * (river_blue * 0.55)
    out_b = out_b * (1.0 - river_blue * 0.55) + 0.46 * (river_blue * 0.55)

    out = np.dstack([
        np.clip(out_r * 255.0, 0, 255),
        np.clip(out_g * 255.0, 0, 255),
        np.clip(out_b * 255.0, 0, 255),
    ]).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    src = Image.open(SRC_PATH).convert("RGB")  # 2720 x 1530

    # Crop off the painted foreground dirt strip at very bottom (keep y = 0..1365)
    cropped = src.crop((0, 0, src.width, 1365))
    # Resize to crisp game-ready panorama height ~800px (1600 x 800, aspect ~2:1)
    resized = cropped.resize((1696, 800), Image.LANCZOS)
    # Seamless wrap across horizontal edge -> 1600 x 800
    day_bg = make_seamless_horizontal(resized, blend_w=96)
    day_path = os.path.join(OUT_DIR, "Background_Desa_Pagi.png")
    day_bg.save(day_path)
    print(f"Saved {day_path} {day_bg.size}")

    sunset_bg = convert_day_to_sunset(day_bg)
    sunset_path = os.path.join(OUT_DIR, "Background_Desa_Sore.png")
    sunset_bg.save(sunset_path)
    print(f"Saved {sunset_path} {sunset_bg.size}")


if __name__ == "__main__":
    main()
