#!/usr/bin/env python3
"""
Build:
  1) Level 1 HUD Smartphone Flash Button:
     assets/sprites/ui/01_Level1_HUD/Control_Flash.png (168x168 RGBA)
     matching the exact gold-bezel & glossy emerald style of Control_Jump.png.
  2) Yanto Smartphone Flash animation (8 frames on exact 272x234 HD canvas):
     assets/sprites/player/HD/flash/flash_01.png .. flash_08.png + Flash_Spritesheet.png
     + updates resources/sprite_frames/player_yanto_frames.tres with 'flash' (8f @ 16 FPS, loop=false).
"""

import glob
import math
import os
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
ART = "/home/subahehe/.gemini/antigravity/brain/8c797d48-3f18-408c-b10e-f2d4f10e0e84"
SCRATCH = os.path.join(ART, "scratch")

JUMP_BTN_PATH = os.path.join(ROOT, "assets/sprites/ui/01_Level1_HUD/Control_Jump.png")
LEFT_BTN_PATH = os.path.join(ROOT, "assets/sprites/ui/01_Level1_HUD/Control_Left.png")
FLASH_BTN_OUT = os.path.join(ROOT, "assets/sprites/ui/01_Level1_HUD/Control_Flash.png")

IDLE_REF = os.path.join(ROOT, "assets/sprites/player/HD/idle/idle_01.png")
FLASH_OUT_DIR = os.path.join(ROOT, "assets/sprites/player/HD/flash")
TRES_PATH = os.path.join(ROOT, "resources/sprite_frames/player_yanto_frames.tres")

CANVAS_W = 272
CANVAS_H = 234
FLASH_FPS = 16.0


# ---------------------------------------------------------------------------
# PART 1: Build Level 1 HUD Flash Button (168x168 RGBA)
# ---------------------------------------------------------------------------
def build_flash_hud_button() -> Image.Image:
    base = Image.open(JUMP_BTN_PATH).convert("RGBA")
    w, h = base.size  # 168x168
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0

    # Render clean glossy emerald interior + icon at 4x supersampling (672x672)
    S = 4
    W, H = w * S, h * S
    CX, CY = W / 2.0, H / 2.0

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - CX) / (60.0 * S)
    dy = (yy - CY) / (60.0 * S)
    r = np.sqrt(dx * dx + dy * dy)

    # Offset bright center slightly upper-left to match Control_Jump.png lighting
    gx = (xx - (CX - 14 * S)) / (68.0 * S)
    gy = (yy - (CY - 16 * S)) / (68.0 * S)
    gr = np.clip(np.sqrt(gx * gx + gy * gy), 0.0, 1.35)

    # Rich vibrant emerald radial gradient matching Control_Jump.png
    # Center bright lime-green (138, 224, 92) -> mid emerald (54, 168, 56) -> deep outer green (23, 106, 35)
    t1 = np.clip(gr / 0.72, 0.0, 1.0)
    t2 = np.clip((gr - 0.55) / 0.65, 0.0, 1.0)
    R = (134 * (1 - t1) + 52 * t1) * (1 - t2) + 22 * t2
    G = (224 * (1 - t1) + 168 * t1) * (1 - t2) + 104 * t2
    B = (88 * (1 - t1) + 54 * t1) * (1 - t2) + 34 * t2

    # Soft inner rim darkening near gold bezel
    rim_dark = np.clip((r - 0.84) / 0.17, 0.0, 1.0)
    R = R * (1.0 - 0.42 * rim_dark)
    G = G * (1.0 - 0.34 * rim_dark)
    B = B * (1.0 - 0.38 * rim_dark)

    gem_arr = np.dstack([
        np.clip(R, 0, 255),
        np.clip(G, 0, 255),
        np.clip(B, 0, 255),
        np.where(r <= 1.02, 255.0, 0.0),
    ]).astype(np.uint8)
    gem = Image.fromarray(gem_arr, "RGBA")

    # Iconic curved upper-left glossy glass highlight (matching Control_Jump.png)
    shine = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.ellipse((CX - 49 * S, CY - 51 * S, CX + 38 * S, CY + 20 * S), fill=(210, 255, 185, 66))
    # Bright curved crescent specular upper-left
    sd.ellipse((CX - 46 * S, CY - 46 * S, CX - 14 * S, CY - 20 * S), fill=(242, 255, 228, 125))
    sd.ellipse((CX - 43 * S, CY - 14 * S, CX - 30 * S, CY - 3 * S), fill=(242, 255, 228, 105))
    # Subtle soft lower-right bounce glow
    sd.ellipse((CX - 18 * S, CY + 24 * S, CX + 40 * S, CY + 54 * S), fill=(160, 240, 115, 42))
    shine = shine.filter(ImageFilter.GaussianBlur(radius=3.5 * S))
    # Clip shine inside gem circle
    sa = np.asarray(shine).copy()
    sa[..., 3] = np.where(r <= 0.96, sa[..., 3], 0)
    gem = Image.alpha_composite(gem, Image.fromarray(sa, "RGBA"))

    # Draw crisp Smartphone + Flash Burst icon (thick dark forest-green outline + warm cream-white fill)
    icon_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(icon_layer)

    outline_col = (18, 76, 34, 255)      # Deep forest green outline (exact match to Control_Jump arrow border!)
    cream_top = (255, 250, 238, 255)     # Warm cream-white top
    cream_bot = (242, 225, 198, 255)     # Warm cream-beige lower shading
    screen_col = (26, 98, 46, 255)       # Deep green-tinted phone screen so it pops in button theme
    screen_hi = (52, 136, 72, 255)
    flash_gold = (255, 232, 110, 255)    # Bright warm gold flash star
    flash_core = (255, 254, 242, 255)

    # Phone body centered slightly bottom-left so flash burst pops gloriously at top-right!
    ph = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ph)
    px0, py0 = CX - 24 * S, CY - 28 * S
    px1, py1 = CX + 14 * S, CY + 36 * S
    rad_out = 10 * S
    bdr = 6 * S

    # Outer thick dark-green outline silhouette
    pd.rounded_rectangle((px0 - bdr, py0 - bdr, px1 + bdr, py1 + bdr), radius=rad_out + bdr // 2, fill=outline_col)
    # Warm cream phone body
    pd.rounded_rectangle((px0, py0, px1, py1), radius=rad_out, fill=cream_top)
    # Lower half subtle warm cream-beige shading (like lower half of Control_Jump arrow!)
    shade_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade_mask).rounded_rectangle((px0, py0, px1, py1), radius=rad_out, fill=255)
    shade_grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shade_grad).rectangle((px0, CY + 4 * S, px1, py1), fill=(232, 206, 174, 155))
    ph.paste(Image.alpha_composite(ph, shade_grad), (0, 0), shade_mask)

    # Inner phone screen
    sx0, sy0, sx1, sy1 = px0 + 5 * S, py0 + 8 * S, px1 - 5 * S, py1 - 11 * S
    pd.rounded_rectangle((sx0, sy0, sx1, sy1), radius=4 * S, fill=screen_col)
    # Diagonal glossy reflection stripe across phone screen
    pd.polygon([
        (sx0 + 3 * S, sy0 + 2 * S),
        (sx0 + 14 * S, sy0 + 2 * S),
        (sx0 + 3 * S, sy0 + 22 * S),
    ], fill=screen_hi)
    # Tiny top speaker bar & bottom home pill
    pd.rounded_rectangle((CX - 10 * S, py0 + 3 * S, CX + 0 * S, py0 + 5.2 * S), radius=2 * S, fill=outline_col)
    pd.ellipse((CX - 8.5 * S, py1 - 8.5 * S, CX - 1.5 * S, py1 - 1.5 * S), fill=outline_col)

    # Slight playful tilt (-11 deg) around phone center
    ph = ph.rotate(11, resample=Image.Resampling.BICUBIC, center=(CX - 5 * S, CY + 4 * S))
    icon_layer = Image.alpha_composite(icon_layer, ph)
    idraw = ImageDraw.Draw(icon_layer)

    # Bright 4-point Camera Flash Starburst + diagonal mini-rays at upper-right of phone!
    fx, fy = CX + 20 * S, CY - 18 * S

    def star_poly(cx0, cy0, r_outer, r_inner, n_pts=4, rot_deg=0.0):
        pts = []
        for i in range(n_pts * 2):
            ang = math.radians(rot_deg + i * (180.0 / n_pts))
            rr = r_outer if i % 2 == 0 else r_inner
            pts.append((cx0 + math.cos(ang) * rr, cy0 + math.sin(ang) * rr))
        return pts

    # Thick dark-green outline behind starburst & rays
    idraw.polygon(star_poly(fx, fy, 25 * S, 9.5 * S, 4, 0), fill=outline_col)
    idraw.polygon(star_poly(fx, fy, 15.5 * S, 7.5 * S, 4, 45), fill=outline_col)

    # Outer golden-cream starburst
    idraw.polygon(star_poly(fx, fy, 19.5 * S, 6.2 * S, 4, 0), fill=flash_gold)
    idraw.polygon(star_poly(fx, fy, 10.5 * S, 4.5 * S, 4, 45), fill=flash_gold)
    # Crisp pure-cream core
    idraw.polygon(star_poly(fx, fy, 13.5 * S, 4.2 * S, 4, 0), fill=flash_core)

    # Two cute flash sparkle dots radiating out
    for (dx0, dy0, rr0) in [(20, 12, 4.2), (10, -23, 3.4)]:
        mx, my = fx + dx0 * S, fy + dy0 * S
        idraw.ellipse((mx - (rr0 + 3.2) * S, my - (rr0 + 3.2) * S, mx + (rr0 + 3.2) * S, my + (rr0 + 3.2) * S), fill=outline_col)
        idraw.ellipse((mx - rr0 * S, my - rr0 * S, mx + rr0 * S, my + rr0 * S), fill=flash_core)

    # Composite icon onto emerald gem, downsample 4x -> 168x168
    gem_with_icon = Image.alpha_composite(gem, icon_layer).resize((w, h), Image.Resampling.LANCZOS)

    # Blend gem_with_icon seamlessly inside the EXACT outer gold bezel ring of Control_Jump.png!
    by, bx = np.mgrid[0:h, 0:w].astype(np.float32)
    br = np.sqrt((bx - cx) ** 2 + (by - cy) ** 2)
    # Smooth 2px transition right at the inner emerald edge (radius 58..60.5px; gold bezel starts at ~61px)
    mask_inner = np.clip((60.2 - br) / 2.2, 0.0, 1.0)[..., None]

    base_arr = np.asarray(base, dtype=np.float32)
    inner_arr = np.asarray(gem_with_icon, dtype=np.float32)
    out_rgb = base_arr[..., :3] * (1.0 - mask_inner) + inner_arr[..., :3] * mask_inner
    out_a = base_arr[..., 3]  # preserve exact outer alpha silhouette of Control_Jump.png!
    final_btn = Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), out_a]).astype(np.uint8), "RGBA")

    final_btn.save(FLASH_BTN_OUT, "PNG", optimize=True)
    print(f"Saved HUD Flash button: {FLASH_BTN_OUT} ({final_btn.size})")
    return final_btn


# ---------------------------------------------------------------------------
# PART 2: Build Yanto Smartphone Flash Animation (8 frames, 272x234 RGBA)
# ---------------------------------------------------------------------------
def build_armless_yanto_base() -> Image.Image:
    """
    Start from Yanto's EXACT idle_01.png (272x234) and cleanly remove his hanging near
    (right) arm so we can attach an articulated raised arm holding a smartphone with
    zero double-arm artifacts!
    """
    im = Image.open(IDLE_REF).convert("RGBA")
    arr = np.asarray(im).copy()

    # Work at 4x supersampling to repaint the tiny covered strip cleanly with exact Yanto palette
    S = 4
    hi = im.resize((CANVAS_W * S, CANVAS_H * S), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(hi)

    # 1) Clear hanging arm & hand pixels cleanly (y=102..163, x=112..135)
    hi_arr = np.asarray(hi).copy()
    # Erase hanging hand & lower sleeve completely first (only left of torso x=135)
    # Note: keep backpack outer edge left of x=112 intact!
    # Inside x=112..136, y=104..163, reconstruct exact background layers:
    # Layer A: Lower-right backpack body (x=112..126, y=104..145)
    # Layer B: Left edge of dark trousers (x=119..136, y=144..165)
    # Layer C: Maroon hoodie torso left side (x=124..137, y=100..146)

    # Sample exact colors from idle_01
    c_outline = (24, 15, 16, 255)
    c_pack_dark = (40, 41, 44, 255)
    c_pack_mid = (56, 58, 62, 255)
    c_hood_mid = (122, 48, 55, 255)
    c_hood_dark = (88, 28, 34, 255)
    c_hood_rim = (72, 21, 27, 255)
    c_pants = (44, 44, 48, 255)
    c_pants_hi = (58, 58, 63, 255)

    # Clear protruding fingers/hand outside pants (x=110..121, y=144..164)
    hi_arr[144 * S:165 * S, 108 * S:123 * S] = 0
    hi = Image.fromarray(hi_arr, "RGBA")
    d = ImageDraw.Draw(hi)

    # Repaint pants leg behind where the hanging hand used to be (x=120..136, y=144..164)
    d.polygon([
        (120 * S, 144 * S), (138 * S, 144 * S),
        (137 * S, 165 * S), (118 * S, 165 * S),
    ], fill=c_pants)
    d.polygon([
        (125 * S, 146 * S), (134 * S, 146 * S),
        (134 * S, 164 * S), (124 * S, 164 * S),
    ], fill=c_pants_hi)
    # Left outline of pants leg
    d.line([(120 * S, 144 * S), (118.5 * S, 165 * S)], fill=c_outline, width=int(2.6 * S))

    # Repaint backpack lower-right curve behind sleeve (x=108..126, y=104..145)
    d.chord((98 * S, 96 * S, 134 * S, 145 * S), start=0, end=140, fill=c_pack_dark)
    d.polygon([
        (110 * S, 104 * S), (125 * S, 104 * S),
        (125 * S, 144 * S), (110 * S, 144 * S),
    ], fill=c_pack_dark)
    d.polygon([
        (108 * S, 106 * S), (119 * S, 106 * S),
        (118 * S, 141 * S), (108 * S, 140 * S),
    ], fill=c_pack_mid)
    # Bottom outline of backpack curve joining torso
    d.arc((98 * S, 104 * S, 134 * S, 146 * S), start=48, end=130, fill=c_outline, width=int(2.6 * S))

    # Repaint maroon hoodie left side of torso (x=122..138, y=102..146)
    d.polygon([
        (123 * S, 102 * S), (138 * S, 102 * S),
        (138 * S, 145 * S), (121 * S, 145 * S),
    ], fill=c_hood_mid)
    # Shading along left edge of hoodie & hem band
    d.polygon([
        (122 * S, 104 * S), (129 * S, 104 * S),
        (128 * S, 144 * S), (121 * S, 144 * S),
    ], fill=c_hood_dark)
    # Hoodie bottom hem band (y=139..145)
    d.rectangle((121 * S, 139 * S, 138 * S, 145 * S), fill=c_hood_rim)
    d.line([(121 * S, 139.5 * S), (138 * S, 139.5 * S)], fill=c_outline, width=int(1.6 * S))
    d.line([(121 * S, 145.5 * S), (139 * S, 145.5 * S)], fill=c_outline, width=int(2.4 * S))
    # Left outline of hoodie torso
    d.line([(123 * S, 102 * S), (121 * S, 145.5 * S)], fill=c_outline, width=int(2.5 * S))

    # Backpack shoulder strap curving smoothly from (124,93) -> (134,104) -> (126,126)
    strap_pts = [(126 * S, 93 * S), (133 * S, 101 * S), (134 * S, 112 * S), (126 * S, 125 * S)]
    d.line(strap_pts, fill=c_outline, width=int(8.5 * S), joint="curve")
    d.line(strap_pts, fill=c_pack_mid, width=int(4.2 * S), joint="curve")

    return hi


def draw_arm_and_phone(canvas_hi: Image.Image, S: int, shoulder: tuple[float, float],
                       elbow: tuple[float, float], wrist: tuple[float, float],
                       phone_tilt_deg: float, flash_intensity: float, charge_gleam: float) -> tuple[float, float]:
    """
    Draw Yanto's maroon hoodie arm, hand, and smartphone at 4x supersampling.
    Returns the lens world position (x, y) in 4x canvas coordinates.
    """
    c_outline = (24, 15, 16, 255)
    c_hood_hi = (138, 56, 64, 255)
    c_hood_mid = (120, 46, 53, 255)
    c_hood_dark = (84, 26, 32, 255)
    c_cuff = (74, 22, 28, 255)
    c_skin = (250, 203, 163, 255)
    c_skin_sh = (218, 162, 120, 255)
    c_phone_body = (34, 40, 54, 255)
    c_phone_hi = (78, 92, 118, 255)
    c_screen_glow = (110, 205, 255, 255)

    sx, sy = shoulder[0] * S, shoulder[1] * S
    ex, ey = elbow[0] * S, elbow[1] * S
    wx, wy = wrist[0] * S, wrist[1] * S

    arm_layer = Image.new("RGBA", canvas_hi.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(arm_layer)

    def draw_capsule(p0, p1, r0, r1, col):
        x0, y0 = p0
        x1, y1 = p1
        ang = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(ang), math.cos(ang)
        pts = [
            (x0 + nx * r0, y0 + ny * r0),
            (x1 + nx * r1, y1 + ny * r1),
            (x1 - nx * r1, y1 - ny * r1),
            (x0 - nx * r0, y0 - ny * r0),
        ]
        d.polygon(pts, fill=col)
        d.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=col)
        d.ellipse((x1 - r1, y1 - r1, x1 + r1, y1 + r1), fill=col)

    bdr = 2.6 * S
    # 1) Full dark ink outline of upper + lower sleeve
    draw_capsule((sx, sy), (ex, ey), 9.6 * S + bdr, 8.2 * S + bdr, c_outline)
    draw_capsule((ex, ey), (wx, wy), 8.2 * S + bdr, 7.2 * S + bdr, c_outline)

    # 2) Base shadow maroon fill
    draw_capsule((sx, sy), (ex, ey), 9.6 * S, 8.2 * S, c_hood_dark)
    draw_capsule((ex, ey), (wx, wy), 8.2 * S, 7.2 * S, c_hood_dark)

    # 3) Mid & top-lit maroon fill (shifted slightly up-left for cel shading)
    draw_capsule((sx, sy - 1.2 * S), (ex, ey - 1.2 * S), 8.4 * S, 7.0 * S, c_hood_mid)
    draw_capsule((ex, ey - 1.2 * S), (wx, wy - 1.2 * S), 7.0 * S, 6.0 * S, c_hood_mid)
    draw_capsule((sx + 0.5 * S, sy - 3.2 * S), (ex, ey - 3.0 * S), 5.0 * S, 4.0 * S, c_hood_hi)
    draw_capsule((ex, ey - 3.0 * S), (wx, wy - 2.6 * S), 4.0 * S, 3.2 * S, c_hood_hi)

    # 4) Ribbed hoodie cuff right near wrist
    ang_f = math.atan2(wy - ey, wx - ex)
    ux, uy = math.cos(ang_f), math.sin(ang_f)
    nx, ny = -uy, ux
    c0x, c0y = wx - ux * 5.0 * S, wy - uy * 5.0 * S
    c1x, c1y = wx + ux * 1.2 * S, wy + uy * 1.2 * S
    draw_capsule((c0x, c0y), (c1x, c1y), 7.4 * S + bdr * 0.85, 7.0 * S + bdr * 0.85, c_outline)
    draw_capsule((c0x, c0y), (c1x, c1y), 7.4 * S, 7.0 * S, c_cuff)

    # 5) Smartphone held upright-tilted in hand (drawn BEFORE front fingers so fingers wrap over!)
    hx, hy = wx + ux * 7.0 * S, wy + uy * 7.0 * S
    # Phone axis points "up" relative to tilt_deg (0 = vertical upright, + = tilted slightly forward)
    pang = math.radians(-90.0 + phone_tilt_deg)
    pux, puy = math.cos(pang), math.sin(pang)
    # Screen faces backward-left toward Yanto; camera lens faces forward-right (+X)
    fwd_x, fwd_y = -puy, pux

    ph_len_up = 19.5 * S
    ph_len_dn = 9.0 * S
    ph_half_th = 4.6 * S

    def phone_rect(lu, ld, th_f, th_b):
        return [
            (hx + pux * lu + fwd_x * th_f, hy + puy * lu + fwd_y * th_f),
            (hx + pux * lu - fwd_x * th_b, hy + puy * lu - fwd_y * th_b),
            (hx - pux * ld - fwd_x * th_b, hy - puy * ld - fwd_y * th_b),
            (hx - pux * ld + fwd_x * th_f, hy - puy * ld + fwd_y * th_f),
        ]

    # Smartphone outline & body
    d.polygon(phone_rect(ph_len_up + 2.5 * S, ph_len_dn + 2.5 * S, ph_half_th + 2.5 * S, ph_half_th + 2.5 * S), fill=c_outline)
    d.polygon(phone_rect(ph_len_up, ph_len_dn, ph_half_th, ph_half_th), fill=c_phone_body)
    # Metallic edge highlight on front side
    d.polygon(phone_rect(ph_len_up - 1.0 * S, ph_len_dn - 1.0 * S, ph_half_th, -0.5 * S), fill=c_phone_hi)
    # Glowing cyan screen strip on back side facing Yanto
    d.polygon(phone_rect(ph_len_up - 2.8 * S, ph_len_dn - 2.5 * S, -1.2 * S, ph_half_th - 0.8 * S), fill=c_screen_glow)

    # Camera flash lens at top-front of smartphone!
    lens_x = hx + pux * (ph_len_up - 4.8 * S) + fwd_x * (ph_half_th + 0.8 * S)
    lens_y = hy + puy * (ph_len_up - 4.8 * S) + fwd_y * (ph_half_th + 0.8 * S)
    lr = 3.2 * S
    d.ellipse((lens_x - lr - 1.5 * S, lens_y - lr - 1.5 * S, lens_x + lr + 1.5 * S, lens_y + lr + 1.5 * S), fill=c_outline)
    d.ellipse((lens_x - lr, lens_y - lr, lens_x + lr, lens_y + lr), fill=(255, 246, 175, 255))

    # 6) Peach hand & curled fingers gripping smartphone
    # Palm
    d.ellipse((hx - 8.2 * S, hy - 7.5 * S, hx + 8.0 * S, hy + 7.5 * S), fill=c_outline)
    d.ellipse((hx - 6.0 * S, hy - 5.4 * S, hx + 5.8 * S, hy + 5.4 * S), fill=c_skin_sh)
    d.ellipse((hx - 5.4 * S, hy - 5.6 * S, hx + 4.8 * S, hy + 3.4 * S), fill=c_skin)
    # Thumb wrapping on near side of phone
    tx, ty = hx - fwd_x * 2.5 * S + pux * 3.8 * S, hy - fwd_y * 2.5 * S + puy * 3.8 * S
    d.ellipse((tx - 4.4 * S, ty - 3.8 * S, tx + 4.4 * S, ty + 3.8 * S), fill=c_outline)
    d.ellipse((tx - 2.6 * S, ty - 2.2 * S, tx + 2.6 * S, ty + 2.2 * S), fill=c_skin)

    canvas_hi.alpha_composite(arm_layer)

    # 7) Flash charge gleam OR explosive camera flash cone & starburst!
    if charge_gleam > 0.0 or flash_intensity > 0.0:
        fx_layer = Image.new("RGBA", canvas_hi.size, (0, 0, 0, 0))
        fd = ImageDraw.Draw(fx_layer)

        def star_pts(cx0, cy0, ro, ri, n=4, rot=0.0):
            pts = []
            for i in range(n * 2):
                a = math.radians(rot + i * (180.0 / n))
                r = ro if i % 2 == 0 else ri
                pts.append((cx0 + math.cos(a) * r, cy0 + math.sin(a) * r))
            return pts

        if charge_gleam > 0.0:
            ro = (11.0 * charge_gleam) * S
            ri = (3.0 * charge_gleam) * S
            fd.ellipse((lens_x - 10 * S, lens_y - 10 * S, lens_x + 10 * S, lens_y + 10 * S), fill=(255, 240, 140, int(130 * charge_gleam)))
            fd.polygon(star_pts(lens_x, lens_y, ro, ri, 4, 0), fill=(255, 255, 235, int(245 * charge_gleam)))

        if flash_intensity > 0.0:
            # Soft wide translucent light cone projecting forward-right cleanly within x < 268!
            cone_len = (78.0 + 18.0 * flash_intensity) * S
            max_x = (CANVAS_W - 6) * S
            cone_len = min(cone_len, max(20.0 * S, max_x - lens_x))
            half_spread = (34.0 + 20.0 * flash_intensity) * S

            # Build smooth radial/angular beam via numpy for buttery glow fade (zero hard clipped edge!)
            yy, xx = np.mgrid[0:canvas_hi.height, 0:canvas_hi.width].astype(np.float32)
            dx = xx - lens_x
            dy = yy - lens_y
            dist = np.sqrt(dx * dx + dy * dy)
            # Forward-right beam axis slightly upward (-5 deg)
            b_ang = math.radians(-4.0)
            proj = dx * math.cos(b_ang) + dy * math.sin(b_ang)
            perp = -dx * math.sin(b_ang) + dy * math.cos(b_ang)

            # Cone angular envelope (spreads from lens width to half_spread)
            local_w = 6.5 * S + np.maximum(proj, 0.0) * (half_spread / max(cone_len, 1.0))
            in_cone = np.clip(1.0 - np.abs(perp) / np.maximum(local_w, 1.0), 0.0, 1.0) ** 1.15
            fwd_mask = np.clip((proj + 2.0 * S) / (6.0 * S), 0.0, 1.0)
            dist_fade = np.clip(1.0 - dist / cone_len, 0.0, 1.0) ** 1.15

            cone_alpha = in_cone * fwd_mask * dist_fade * (240.0 * flash_intensity)

            # Core radial halo right around lens
            halo_r = (32.0 * (0.65 + 0.45 * flash_intensity)) * S
            halo_alpha = (np.clip(1.0 - dist / halo_r, 0.0, 1.0) ** 1.8) * (245.0 * flash_intensity)

            total_a = np.clip(np.maximum(cone_alpha, halo_alpha), 0.0, 255.0)
            # Golden-cream outer -> pure white hot core
            hot = np.clip(1.0 - dist / (26.0 * S), 0.0, 1.0)
            cr = np.full_like(total_a, 255.0)
            cg = 232.0 + 23.0 * hot
            cb = 135.0 + 120.0 * hot

            cone_im = Image.fromarray(np.dstack([cr, cg, cb, total_a]).astype(np.uint8), "RGBA")
            fx_layer = Image.alpha_composite(fx_layer, cone_im)

            # Crisp comic 8-point starburst right on the camera lens!
            fd = ImageDraw.Draw(fx_layer)
            ro_big = (24.0 + 14.0 * flash_intensity) * S
            ri_big = (4.5 + 2.5 * flash_intensity) * S
            fd.polygon(star_pts(lens_x, lens_y, ro_big, ri_big, 4, 0), fill=(255, 252, 220, int(245 * min(1.0, flash_intensity * 1.2))))
            fd.polygon(star_pts(lens_x, lens_y, ro_big * 0.62, ri_big * 0.7, 4, 45), fill=(255, 240, 150, int(220 * min(1.0, flash_intensity * 1.2))))
            fd.ellipse((lens_x - 8 * S, lens_y - 8 * S, lens_x + 8 * S, lens_y + 8 * S), fill=(255, 255, 255, int(250 * min(1.0, flash_intensity * 1.3))))

            # Subtle golden sparkle motes inside cone on peak/fade frames
            for (mdx, mdy, mr) in [(36, -14, 3.0), (54, 8, 2.5), (42, 18, 2.2), (66, -6, 2.0)]:
                mx = lens_x + mdx * S
                my = lens_y + mdy * S
                if mx + 6 * S < max_x:
                    fd.polygon(star_pts(mx, my, mr * 2.2 * S, mr * 0.6 * S, 4, 0),
                               fill=(255, 250, 210, int(220 * flash_intensity)))

        canvas_hi.alpha_composite(fx_layer)

    return lens_x / S, lens_y / S


def add_warm_rim_light(frame_hi: Image.Image, S: int, lens_xy: tuple[float, float], strength: float) -> Image.Image:
    """Add subtle warm golden flash bounce light onto Yanto's front face & hoodie during flash peak."""
    if strength <= 0.0:
        return frame_hi
    arr = np.asarray(frame_hi, dtype=np.float32).copy()
    h, w, _ = arr.shape
    lx, ly = lens_xy[0] * S, lens_xy[1] * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Only illuminate pixels on Yanto's front-facing side (x > 132, alpha > 120) near the lens
    dist = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
    falloff = np.clip(1.0 - dist / (75.0 * S), 0.0, 1.0) ** 1.6
    front_bias = np.clip((xx - 128.0 * S) / (30.0 * S), 0.0, 1.0)
    char_mask = (arr[..., 3] > 140.0).astype(np.float32)
    glow = falloff * front_bias * char_mask * (0.28 * strength)
    arr[..., 0] = np.clip(arr[..., 0] + (255.0 - arr[..., 0]) * glow, 0, 255)
    arr[..., 1] = np.clip(arr[..., 1] + (242.0 - arr[..., 1]) * glow, 0, 255)
    arr[..., 2] = np.clip(arr[..., 2] + (180.0 - arr[..., 2]) * glow, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def update_tres_flash(num_frames: int, fps: float) -> None:
    with open(TRES_PATH, "r", encoding="utf-8") as f:
        tres = f.read()

    # Idempotent clean removal of any prior flash animation
    tres = re.sub(
        r'\[ext_resource type="Texture2D"(?: uid="[^"]*")? path="res://assets/sprites/player/HD/flash/flash_\d+\.png" id="[^"]+"\]\n?',
        "",
        tres,
    )
    tres = re.sub(
        r',\s*\{\n"frames": \[[^\]]*\],\n"loop": (?:true|false),\n"name": &"flash",\n"speed": [0-9.]+\n\}',
        "",
        tres,
        flags=re.DOTALL,
    )

    ids = [int(m) for m in re.findall(r'id="(\d+)_tex"', tres)]
    next_id = max(ids) + 1
    new_ext = []
    new_frames = []
    for i in range(1, num_frames + 1):
        eid = f"{next_id}_tex"
        next_id += 1
        new_ext.append(
            f'[ext_resource type="Texture2D" path="res://assets/sprites/player/HD/flash/flash_{i:02d}.png" id="{eid}"]'
        )
        new_frames.append(f'{{\n"duration": 1.0,\n"texture": ExtResource("{eid}")\n}}')

    tres = re.sub(r'\n+\[resource\]', "\n" + "\n".join(new_ext) + "\n\n[resource]", tres, count=1)
    tres = tres.rstrip()
    assert tres.endswith("}]"), "Unexpected end of player_yanto_frames.tres"
    flash_block = (
        ', {\n"frames": ['
        + ", ".join(new_frames)
        + f'],\n"loop": false,\n"name": &"flash",\n"speed": {fps:.1f}\n}}]'
    )
    tres = tres[:-2] + "}" + flash_block + "\n"
    with open(TRES_PATH, "w", encoding="utf-8") as f:
        f.write(tres)


def build_yanto_flash_anim() -> list[Image.Image]:
    S = 4
    base_hi = build_armless_yanto_base()

    # 8 smooth keyframes: (body_dx, body_dy, shoulder, elbow, wrist, phone_tilt_deg, flash_intensity, charge_gleam)
    poses = [
        # 01: Pulling smartphone up from pocket/waist
        (0.0,  0.0, (126, 104), (134, 127), (158, 132),  18.0, 0.00, 0.0),
        # 02: Raising phone to chest height, aiming forward
        (0.8, -0.6, (127, 103), (149, 117), (176, 113),   8.0, 0.00, 0.35),
        # 03: Arm extended straight ahead, tiny golden charge gleam on lens
        (1.5, -1.0, (128, 103), (156, 108), (184, 106),   2.0, 0.00, 1.0),
        # 04: FLASH IGNITION! Explosive bright starburst & light cone + micro-recoil
        (-1.0, 0.7, (126, 104), (154, 107), (182, 105),   0.0, 1.00, 0.0),
        # 05: Peak dazzle hold — wide luminous flash cone
        (-1.4, 0.9, (126, 104), (153, 107), (181, 105),  -2.0, 0.88, 0.0),
        # 06: Flash fading & dissipating with golden sparkles
        (-0.4, 0.3, (127, 104), (154, 109), (181, 108),   4.0, 0.45, 0.0),
        # 07: Lowering arm back partway
        (0.0,  0.0, (126, 104), (144, 120), (168, 122),  12.0, 0.00, 0.0),
        # 08: Returning arm smoothly toward waist/idle
        (0.0,  0.0, (126, 104), (131, 130), (150, 139),  22.0, 0.00, 0.0),
    ]

    frames: list[Image.Image] = []
    for idx, (bdx, bdy, sh, el, wr, ptilt, fint, cgleam) in enumerate(poses, start=1):
        frame_hi = Image.new("RGBA", (CANVAS_W * S, CANVAS_H * S), (0, 0, 0, 0))
        frame_hi.alpha_composite(base_hi, (int(round(bdx * S)), int(round(bdy * S))))
        sh_s = (sh[0] + bdx, sh[1] + bdy)
        el_s = (el[0] + bdx, el[1] + bdy)
        wr_s = (wr[0] + bdx, wr[1] + bdy)
        lens_xy = draw_arm_and_phone(frame_hi, S, sh_s, el_s, wr_s, ptilt, fint, cgleam)
        if fint > 0.0:
            frame_hi = add_warm_rim_light(frame_hi, S, lens_xy, fint)
        fr = frame_hi.resize((CANVAS_W, CANVAS_H), Image.Resampling.LANCZOS)
        frames.append(fr)

    os.makedirs(FLASH_OUT_DIR, exist_ok=True)
    for old in glob.glob(os.path.join(FLASH_OUT_DIR, "flash_*.png")):
        os.remove(old)
    for idx, fr in enumerate(frames, start=1):
        fr.save(os.path.join(FLASH_OUT_DIR, f"flash_{idx:02d}.png"), "PNG", optimize=True)

    sheet = Image.new("RGBA", (CANVAS_W * len(frames), CANVAS_H), (0, 0, 0, 0))
    for idx, fr in enumerate(frames):
        sheet.alpha_composite(fr, (idx * CANVAS_W, 0))
    sheet.save(os.path.join(FLASH_OUT_DIR, "Flash_Spritesheet.png"), "PNG", optimize=True)

    update_tres_flash(len(frames), FLASH_FPS)
    print(f"Saved {len(frames)} Yanto flash frames + updated player_yanto_frames.tres ('flash' @ {FLASH_FPS} FPS).")
    return frames


def build_qa_previews(flash_btn: Image.Image, flash_frames: list[Image.Image]) -> None:
    # 1) Button comparison strip: Left, Jump, Flash side by side
    b_left = Image.open(LEFT_BTN_PATH).convert("RGBA")
    b_jump = Image.open(JUMP_BTN_PATH).convert("RGBA")
    bw, bh = 168, 168
    bstrip = Image.new("RGBA", (bw * 3 + 64, bh + 54), (30, 50, 40, 255))
    bd = ImageDraw.Draw(bstrip)
    for i, (lbl, im) in enumerate([("Control_Left", b_left), ("Control_Jump", b_jump), ("Control_Flash (NEW)", flash_btn)]):
        ox = 16 + i * (bw + 16)
        bd.text((ox + 10, 10), lbl, fill=(253, 224, 71, 255))
        bstrip.alpha_composite(im, (ox, 34))
    btn_prev = os.path.join(SCRATCH, "hud_flash_btn_qa_preview.png")
    bstrip.convert("RGB").save(btn_prev, "PNG")

    # 2) Yanto flash contact sheet: [idle_01] + [flash_01..08] on dark village-slate checkerboard
    idle_im = Image.open(IDLE_REF).convert("RGBA")
    items = [("idle_01 (ref)", idle_im)] + [(f"flash_{i:02d}", fr) for i, fr in enumerate(flash_frames, 1)]
    cols, rows = 5, 2
    cw, ch = CANVAS_W + 10, CANVAS_H + 28
    W, H = cols * cw + 16, rows * ch + 16
    bg = Image.new("RGBA", (W, H), (24, 34, 48, 255))
    draw = ImageDraw.Draw(bg)
    sq = 16
    for y in range(0, H, sq):
        for x in range(0, W, sq):
            if ((x // sq) + (y // sq)) % 2 == 0:
                draw.rectangle((x, y, x + sq - 1, y + sq - 1), fill=(34, 48, 66, 255))
    for i, (lbl, im) in enumerate(items):
        r, c = divmod(i, cols)
        ox = 8 + c * cw + 5
        oy = 8 + r * ch + 20
        draw.text((ox + 4, oy - 15), lbl, fill=(253, 224, 71, 255))
        draw.rectangle((ox, oy, ox + CANVAS_W - 1, oy + CANVAS_H - 1), outline=(148, 163, 184, 150))
        bg.alpha_composite(im, (ox, oy))
        draw.line((ox, oy + 224, ox + CANVAS_W - 1, oy + 224), fill=(34, 197, 94, 180), width=1)
    anim_prev = os.path.join(SCRATCH, "yanto_flash_qa_preview.png")
    bg.convert("RGB").save(anim_prev, "PNG")

    # 3) Animated GIF preview
    gif_frames = []
    for im in [idle_im] * 6 + flash_frames + [idle_im] * 6:
        plate = Image.new("RGBA", (CANVAS_W, CANVAS_H), (30, 44, 62, 255))
        plate.alpha_composite(im)
        gif_frames.append(plate.convert("P", palette=Image.Palette.ADAPTIVE, colors=255))
    gif_path = os.path.join(SCRATCH, "yanto_flash_preview.gif")
    gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:], duration=int(round(1000.0 / FLASH_FPS)), loop=0)
    print(f"QA previews saved: {btn_prev}, {anim_prev}, {gif_path}")


def main() -> None:
    btn = build_flash_hud_button()
    frames = build_yanto_flash_anim()
    build_qa_previews(btn, frames)


if __name__ == "__main__":
    main()
