#!/usr/bin/env python3
"""
Slice, defringe, scale-match, and package Guard Dog (sleep/chase) and Crow (fly/stun)
sprite sheets from raw white-background sheets into transparent Godot-ready PNG frames,
spritesheets, and SpriteFrames (.tres) resources.
"""

import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage  # fallback handled below if missing

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
ART = "/home/subahehe/.gemini/antigravity/brain/8c797d48-3f18-408c-b10e-f2d4f10e0e84"
SCRATCH = os.path.join(ART, "scratch")

RAW_DOG_SLEEP = os.path.join(ART, "dog_sleep_raw_1797505205478.jpg")
RAW_DOG_CHASE = os.path.join(ART, "dog_chase_raw_1797505226207.jpg")
RAW_CROW_FLY = os.path.join(ART, "crow_fly_raw_1797505198468.jpg")
RAW_CROW_STUN = os.path.join(ART, "crow_stun_raw_1797505220508.jpg")


def key_white_clean(img: Image.Image, thr: int = 236, sat_thr: int = 18,
                    kill_lower_white_holes_y_frac: float | None = None) -> Image.Image:
    """Remove border-connected near-white background via flood fill + edge color unblending."""
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = a.shape
    cmin = a.min(axis=2)
    cmax = a.max(axis=2)
    near_white = (cmin >= thr) & ((cmax - cmin) <= sat_thr)

    # Connected-component labeling of near-white pixels
    labeled, num = ndimage.label(near_white)
    border_labels = set(np.unique(np.concatenate([
        labeled[0, :], labeled[-1, :], labeled[:, 0], labeled[:, -1]
    ])))
    border_labels.discard(0)
    bg = np.isin(labeled, list(border_labels))

    # Optional: remove enclosed neutral pure-white gaps strictly in lower region (e.g., between legs)
    if kill_lower_white_holes_y_frac is not None:
        strict_white = (cmin >= 242) & ((cmax - cmin) <= 10)
        sl, snum = ndimage.label(strict_white)
        ys_cut = int(h * kill_lower_white_holes_y_frac)
        slices = ndimage.find_objects(sl)
        for lbl_id, slc in enumerate(slices, start=1):
            if slc is None:
                continue
            y0, y1 = slc[0].start, slc[0].stop
            if y0 >= ys_cut:
                comp = (sl == lbl_id)
                area = int(comp.sum())
                # Only clear clear enclosed leg gaps (not 1-2px sparkles)
                if 15 <= area <= 8000:
                    bg |= comp

    # Soft anti-aliased edge band (2px dilation around bg) + unblend from white
    edge = ndimage.binary_dilation(bg, iterations=2) & (~bg)
    edge1 = ndimage.binary_dilation(bg, iterations=1) & (~bg)

    alpha = np.ones((h, w), dtype=np.float32)
    alpha[bg] = 0.0

    # Smooth alpha only for light fringe pixels touching bg
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])
    fringe_alpha = np.clip((242.0 - lum) / (242.0 - 115.0), 0.0, 1.0)
    # Apply to neutral-ish light pixels right on edge
    is_light_edge = edge & (lum > 125.0) & ((cmax - cmin) <= 44)
    alpha = np.where(is_light_edge, np.minimum(alpha, fringe_alpha), alpha)

    # Also knock out subtle 1px JPEG halo on outer boundary
    outer_halo = edge1 & (lum > 195.0) & ((cmax - cmin) <= 30)
    alpha[outer_halo] = 0.0

    rgb = a.copy()
    safe = np.maximum(alpha, 0.08)[..., None]
    unblended = (a - (1.0 - alpha[..., None]) * 255.0) / safe
    rgb = np.where(is_light_edge[..., None], np.clip(unblended, 0.0, 255.0), rgb)

    out = np.dstack([rgb, np.clip(alpha * 255.0, 0, 255)]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def split_horizontal_frames(rgba: Image.Image, expected_count: int, merge_gap: int = 12) -> list[Image.Image]:
    """Split a horizontal sprite sheet into `expected_count` tightly cropped RGBA frames."""
    arr = np.asarray(rgba)
    col_has = (arr[..., 3] > 28).sum(axis=0) > 0
    runs = []
    start = None
    for x, v in enumerate(col_has):
        if v and start is None:
            start = x
        elif not v and start is not None:
            runs.append([start, x])
            start = None
    if start is not None:
        runs.append([start, len(col_has)])

    # Merge tiny gaps (e.g. a floating sparkle star directly near the edge of the same crow)
    merged = []
    for r in runs:
        if r[1] - r[0] < 3:
            continue
        if merged and (r[0] - merged[-1][1]) <= merge_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)

    # Keep merging smallest gap if still > expected_count (e.g. dizzy star separated horizontally)
    while len(merged) > expected_count:
        gaps = [merged[i + 1][0] - merged[i][1] for i in range(len(merged) - 1)]
        idx = int(np.argmin(gaps))
        merged[idx][1] = merged[idx + 1][1]
        merged.pop(idx + 1)

    if len(merged) != expected_count:
        raise RuntimeError(f"Expected {expected_count} frames, got {len(merged)}: {merged}")

    frames = []
    for x0, x1 in merged:
        crop = rgba.crop((max(0, x0 - 1), 0, min(rgba.width, x1 + 1), rgba.height))
        ca = np.asarray(crop).copy()
        # Clean stray faint JPEG specks
        ca[ca[..., 3] < 18] = 0
        # Remove tiny isolated dust components (< 6 px)
        mask = ca[..., 3] > 0
        lbl, n = ndimage.label(mask)
        if n > 1:
            sizes = ndimage.sum(mask, lbl, range(1, n + 1))
            for cid, sz in enumerate(sizes, start=1):
                if sz < 6:
                    ca[lbl == cid] = 0
        clean = Image.fromarray(ca, "RGBA")
        bb = clean.getbbox()
        frames.append(clean.crop(bb))
    return frames


def scale_img(im: Image.Image, factor: float) -> Image.Image:
    if abs(factor - 1.0) < 1e-4:
        return im
    nw = max(1, int(round(im.width * factor)))
    nh = max(1, int(round(im.height * factor)))
    return im.resize((nw, nh), Image.Resampling.LANCZOS)


def place_on_canvas(im: Image.Image, cw: int, ch: int, anchor: str = "bottom",
                    pad_bottom: int = 8, y_offset: int = 0) -> Image.Image:
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    x = (cw - im.width) // 2
    if anchor == "bottom":
        y = ch - pad_bottom - im.height + y_offset
    else:  # center
        y = (ch - im.height) // 2 + y_offset
    canvas.alpha_composite(im, (x, y))
    return canvas


def save_anim_set(frames: list[Image.Image], out_dir: str, prefix: str, sheet_name: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i, fr in enumerate(frames, start=1):
        p = os.path.join(out_dir, f"{prefix}_{i:02d}.png")
        fr.save(p, "PNG", optimize=True)
        paths.append(p)
    # Build horizontal spritesheet
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.alpha_composite(fr, (i * fw, 0))
    sheet.save(os.path.join(out_dir, sheet_name), "PNG", optimize=True)
    return paths


def write_sprite_frames_tres(out_tres: str, anims: list[tuple[str, float, bool, list[str]]]) -> None:
    ext_lines = []
    ext_id = 1
    anim_blocks = []
    for name, fps, loop, abs_paths in anims:
        frame_entries = []
        for ap in abs_paths:
            rel = os.path.relpath(ap, ROOT).replace("\\", "/")
            eid = f"{ext_id}_tex"
            ext_lines.append(f'[ext_resource type="Texture2D" path="res://{rel}" id="{eid}"]')
            frame_entries.append(f'{{\n"duration": 1.0,\n"texture": ExtResource("{eid}")\n}}')
            ext_id += 1
        loop_str = "true" if loop else "false"
        anim_blocks.append(
            f'{{\n"frames": [{", ".join(frame_entries)}],\n"loop": {loop_str},\n"name": &"{name}",\n"speed": {fps:.1f}\n}}'
        )

    content = (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        + "\n".join(ext_lines)
        + "\n\n[resource]\nanimations = ["
        + ", ".join(anim_blocks)
        + "]\n"
    )
    os.makedirs(os.path.dirname(out_tres), exist_ok=True)
    with open(out_tres, "w", encoding="utf-8") as f:
        f.write(content)


def make_checker_preview(rows: list[tuple[str, list[Image.Image]]], out_path: str) -> None:
    """Render frames over a teal/slate checkerboard with baseline/frame guides for visual QA."""
    max_cols = max(len(frs) for _, frs in rows)
    cell_w = max(frs[0].width for _, frs in rows) + 16
    cell_h = max(frs[0].height for _, frs in rows) + 36
    W = max_cols * cell_w + 20
    H = len(rows) * cell_h + 20
    bg = Image.new("RGBA", (W, H), (30, 41, 59, 255))
    draw = ImageDraw.Draw(bg)
    # Checkerboard
    sq = 16
    for y in range(0, H, sq):
        for x in range(0, W, sq):
            if ((x // sq) + (y // sq)) % 2 == 0:
                draw.rectangle((x, y, x + sq - 1, y + sq - 1), fill=(42, 58, 82, 255))

    for r_idx, (label, frs) in enumerate(rows):
        ry = 10 + r_idx * cell_h
        draw.text((14, ry + 4), label, fill=(253, 224, 71, 255))
        for c_idx, fr in enumerate(frs):
            cx = 10 + c_idx * cell_w + (cell_w - fr.width) // 2
            cy = ry + 24
            draw.rectangle((cx, cy, cx + fr.width - 1, cy + fr.height - 1), outline=(148, 163, 184, 180))
            bg.alpha_composite(fr, (cx, cy))
            # Green baseline at y = fr.height - 8
            draw.line((cx, cy + fr.height - 8, cx + fr.width - 1, cy + fr.height - 8), fill=(34, 197, 94, 180), width=1)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bg.convert("RGB").save(out_path, "PNG")


def main() -> None:
    print("Loading & keying raw sheets...")
    dog_sleep_rgba = key_white_clean(Image.open(RAW_DOG_SLEEP), thr=236, sat_thr=18, kill_lower_white_holes_y_frac=0.60)
    dog_chase_rgba = key_white_clean(Image.open(RAW_DOG_CHASE), thr=236, sat_thr=18, kill_lower_white_holes_y_frac=0.55)
    crow_fly_rgba = key_white_clean(Image.open(RAW_CROW_FLY), thr=236, sat_thr=18)
    crow_stun_rgba = key_white_clean(Image.open(RAW_CROW_STUN), thr=236, sat_thr=18)

    dog_sleep_raw = split_horizontal_frames(dog_sleep_rgba, 4, merge_gap=0)
    dog_chase_raw = split_horizontal_frames(dog_chase_rgba, 6, merge_gap=0)
    crow_fly_raw = split_horizontal_frames(crow_fly_rgba, 6, merge_gap=0)
    crow_stun_raw = split_horizontal_frames(crow_stun_rgba, 4, merge_gap=0)

    print("Raw sizes:")
    print("  dog_sleep:", [f.size for f in dog_sleep_raw])
    print("  dog_chase:", [f.size for f in dog_chase_raw])
    print("  crow_fly :", [f.size for f in crow_fly_raw])
    print("  crow_stun:", [f.size for f in crow_stun_raw])

    # ---- Scale-match Guard Dog ----
    # Target width around ~210px for chase (comparable to Yanto 272x234 HD canvas),
    # and match sleeping dog's head/body mass so sleep -> chase has 1:1 visual scale.
    avg_chase_w = np.mean([f.width for f in dog_chase_raw])
    avg_sleep_w = np.mean([f.width for f in dog_sleep_raw])
    chase_target_w = 220.0
    chase_scale = chase_target_w / avg_chase_w
    # A stretched/lying sleeping dog matches chasing dog head/collar mass at ~0.82x
    sleep_scale = (chase_target_w * 0.82) / avg_sleep_w

    dog_sleep_sc = [scale_img(f, sleep_scale) for f in dog_sleep_raw]
    dog_chase_sc = [scale_img(f, chase_scale) for f in dog_chase_raw]
    dog_cw = max(max(f.width for f in dog_sleep_sc), max(f.width for f in dog_chase_sc)) + 16
    dog_ch = max(max(f.height for f in dog_sleep_sc), max(f.height for f in dog_chase_sc)) + 18
    # Round to even numbers
    dog_cw += dog_cw % 2
    dog_ch += dog_ch % 2

    # Slight vertical hop offsets for airborne gallop frames (1, 6 slightly lifted, 3 slightly compressed)
    chase_y_offsets = [-4, 0, -2, 0, 0, -5]
    dog_sleep_final = [place_on_canvas(f, dog_cw, dog_ch, anchor="bottom", pad_bottom=8) for f in dog_sleep_sc]
    dog_chase_final = [
        place_on_canvas(f, dog_cw, dog_ch, anchor="bottom", pad_bottom=8, y_offset=chase_y_offsets[i])
        for i, f in enumerate(dog_chase_sc)
    ]

    # ---- Scale-match Crow ----
    # Match crow torso height: in crow_fly, body is horizontal; target ~210px wide for outstretched wings.
    avg_fly_w = np.mean([f.width for f in crow_fly_raw])
    avg_stun_w = np.mean([f.width for f in crow_stun_raw])
    fly_target_w = 200.0
    fly_scale = fly_target_w / avg_fly_w
    # In stun sheet, wings are splayed similarly wide (~1.00x avg fly width)
    stun_scale = (fly_target_w * 1.00) / avg_stun_w

    crow_fly_sc = [scale_img(f, fly_scale) for f in crow_fly_raw]
    crow_stun_sc = [scale_img(f, stun_scale) for f in crow_stun_raw]
    crow_cw = max(max(f.width for f in crow_fly_sc), max(f.width for f in crow_stun_sc)) + 16
    crow_ch = max(max(f.height for f in crow_fly_sc), max(f.height for f in crow_stun_sc)) + 16
    crow_cw += crow_cw % 2
    crow_ch += crow_ch % 2

    # Align crow fly & stun cleanly around body center (downstroke frames 3-4 sit slightly higher visually)
    fly_y_offsets = [0, 2, 12, 12, 2, 0]
    crow_fly_final = [
        place_on_canvas(f, crow_cw, crow_ch, anchor="center", y_offset=fly_y_offsets[i])
        for i, f in enumerate(crow_fly_sc)
    ]
    crow_stun_final = [
        place_on_canvas(f, crow_cw, crow_ch, anchor="center", y_offset=-4)
        for f in crow_stun_sc
    ]

    # Save PNG frames & spritesheets
    dog_sleep_paths = save_anim_set(
        dog_sleep_final,
        os.path.join(ROOT, "assets/sprites/enemies/07_Guard_Dog/Sleep"),
        "dog_sleep",
        "Sleep_Spritesheet.png",
    )
    dog_chase_paths = save_anim_set(
        dog_chase_final,
        os.path.join(ROOT, "assets/sprites/enemies/07_Guard_Dog/Chase"),
        "dog_chase",
        "Chase_Spritesheet.png",
    )
    crow_fly_paths = save_anim_set(
        crow_fly_final,
        os.path.join(ROOT, "assets/sprites/enemies/08_Crow/Fly"),
        "crow_fly",
        "Fly_Spritesheet.png",
    )
    crow_stun_paths = save_anim_set(
        crow_stun_final,
        os.path.join(ROOT, "assets/sprites/enemies/08_Crow/Stun"),
        "crow_stun",
        "Stun_Spritesheet.png",
    )

    # Save SpriteFrames .tres resources
    write_sprite_frames_tres(
        os.path.join(ROOT, "resources/sprite_frames/enemy_guard_dog_frames.tres"),
        [
            ("sleep", 4.0, True, dog_sleep_paths),
            ("chase", 12.0, True, dog_chase_paths),
        ],
    )
    write_sprite_frames_tres(
        os.path.join(ROOT, "resources/sprite_frames/enemy_crow_frames.tres"),
        [
            ("fly", 12.0, True, crow_fly_paths),
            ("stun", 8.0, True, crow_stun_paths),
        ],
    )

    # Save QA contact sheet preview over dark checkerboard
    preview_path = os.path.join(SCRATCH, "animal_sprites_qa_preview.png")
    make_checker_preview([
        (f"Guard Dog - sleep (4f, {dog_cw}x{dog_ch})", dog_sleep_final),
        (f"Guard Dog - chase (6f, {dog_cw}x{dog_ch})", dog_chase_final),
        (f"Crow - fly (6f, {crow_cw}x{crow_ch})", crow_fly_final),
        (f"Crow - stun (4f, {crow_cw}x{crow_ch})", crow_stun_final),
    ], preview_path)

    print(f"DONE! Dog canvas={dog_cw}x{dog_ch}, Crow canvas={crow_cw}x{crow_ch}")
    print(f"Preview saved: {preview_path}")


if __name__ == "__main__":
    main()
