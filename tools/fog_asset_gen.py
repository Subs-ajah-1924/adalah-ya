#!/usr/bin/env python3
"""Generate lush, soft-feathered mystical purple kidnapping fog textures for Level 2 Intro."""

import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
OUT_DIR = os.path.join(ROOT, "assets/sprites/effects/level_2_fog")


def fbm_noise(h: int, w: int, seed: int = 42, octaves=((4, 0.5), (9, 0.3), (18, 0.15), (36, 0.05))) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    total_w = 0.0
    for freq, weight in octaves:
        gh = max(2, int(round(freq * h / w)))
        gw = max(2, freq)
        grid = rng.random((gh, gw), dtype=np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += (np.array(im, dtype=np.float32) / 255.0) * weight
        total_w += weight
    acc /= max(total_w, 1e-5)
    acc = (acc - acc.min()) / max(acc.max() - acc.min(), 1e-5)
    return acc


def make_swirl_cloud(w: int = 512, h: int = 320) -> Image.Image:
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (x / (w - 1)) * 2.0 - 1.0
    ny = (y / (h - 1)) * 2.0 - 1.0

    # Multi-lobe billowy cloud mask
    n1 = fbm_noise(h, w, seed=101, octaves=((4, 0.55), (8, 0.25), (16, 0.14), (32, 0.06)))
    n2 = fbm_noise(h, w, seed=202, octaves=((5, 0.5), (11, 0.3), (22, 0.2)))

    # Domain warp for ghostly tendrils
    wx = nx + (n1 - 0.5) * 0.42
    wy = ny + (n2 - 0.5) * 0.42
    dist = np.sqrt((wx * 1.05) ** 2 + (wy * 1.15) ** 2)

    base_mask = np.clip(1.0 - dist, 0.0, 1.0)
    wispy = base_mask * (0.55 + 0.75 * n1) * (0.65 + 0.55 * n2)
    alpha = np.clip((wispy - 0.10) * 1.85, 0.0, 1.0)
    alpha = gaussian_filter(alpha, sigma=2.2)

    # Edge fade so texture boundaries are 100% zero alpha
    edge_x = np.clip((1.0 - np.abs(nx)) * 6.0, 0.0, 1.0)
    edge_y = np.clip((1.0 - np.abs(ny)) * 6.0, 0.0, 1.0)
    alpha *= edge_x * edge_y

    # Color palette: deep midnight indigo edges -> rich haunted purple -> subtle mystical violet core
    glow = np.clip(alpha * (0.35 + 0.75 * n2), 0.0, 1.0)
    core = np.clip((glow - 0.55) * 1.6, 0.0, 1.0)

    r = 18.0 + 68.0 * glow + 42.0 * core
    g = 8.0 + 20.0 * glow + 24.0 * core
    b = 38.0 + 112.0 * glow + 54.0 * core

    rgba = np.dstack([
        np.clip(r, 0, 255),
        np.clip(g, 0, 255),
        np.clip(b, 0, 255),
        np.clip(alpha * 238.0, 0, 255),
    ]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def make_vortex_ring(size: int = 512) -> Image.Image:
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    nx = (x / (size - 1)) * 2.0 - 1.0
    ny = (y / (size - 1)) * 2.0 - 1.0
    r = np.sqrt(nx ** 2 + ny ** 2)
    theta = np.arctan2(ny, nx)

    n = fbm_noise(size, size, seed=303, octaves=((5, 0.5), (12, 0.3), (24, 0.2)))

    # 3 ghostly spiral arms swirling inward
    spiral_phase = 3.0 * theta + r * 10.0 + (n - 0.5) * 2.6
    arms = 0.5 + 0.5 * np.sin(spiral_phase)
    arms = arms ** 1.65

    # Radial envelope: luminous swirling halo ring + misty dark vortex center (no center pinch)
    ring_env = np.exp(-((r - 0.48) ** 2) / 0.085)
    outer_mist = np.clip(1.0 - r * 1.06, 0.0, 1.0) ** 1.6
    center_soft = np.clip(r * 4.0, 0.0, 1.0)
    alpha = np.clip((ring_env * center_soft * (0.35 + 0.85 * arms) + outer_mist * 0.42 * n), 0.0, 1.0)
    alpha *= np.clip((1.0 - r) * 5.0, 0.0, 1.0)
    alpha = gaussian_filter(alpha, sigma=1.8)

    bright = np.clip(arms * ring_env * center_soft * 1.2 + 0.25 * n * outer_mist, 0.0, 1.0)
    cr = 20.0 + 96.0 * bright + 52.0 * (bright ** 2)
    cg = 8.0 + 28.0 * bright + 44.0 * (bright ** 2)
    cb = 46.0 + 138.0 * bright + 56.0 * (bright ** 2)

    rgba = np.dstack([
        np.clip(cr, 0, 255),
        np.clip(cg, 0, 255),
        np.clip(cb, 0, 255),
        np.clip(alpha * 235.0, 0, 255),
    ]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    cloud = make_swirl_cloud()
    cloud_path = os.path.join(OUT_DIR, "Kabut_Swirl_Cloud.png")
    cloud.save(cloud_path)
    print(f"Saved {cloud_path} {cloud.size}")

    vortex = make_vortex_ring()
    vortex_path = os.path.join(OUT_DIR, "Kabut_Vortex_Ring.png")
    vortex.save(vortex_path)
    print(f"Saved {vortex_path} {vortex.size}")


if __name__ == "__main__":
    main()
