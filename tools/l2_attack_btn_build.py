#!/usr/bin/env python3
"""
Build Level 2 HUD Backpack Attack Button:
  assets/sprites/ui/02_Level2_HUD/Control_Attack.png (167x167 RGBA)
matching the exact glossy purple bezel & pale-lavender-white icon style of
assets/sprites/ui/02_Level2_HUD/Control_Jump.png and Control_Left.png.
"""

import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
SCRATCH = "/home/subahehe/.gemini/antigravity/brain/8c797d48-3f18-408c-b10e-f2d4f10e0e84/scratch"

L2_JUMP = os.path.join(ROOT, "assets/sprites/ui/02_Level2_HUD/Control_Jump.png")
L2_LEFT = os.path.join(ROOT, "assets/sprites/ui/02_Level2_HUD/Control_Left.png")
L2_ATTACK_OUT = os.path.join(ROOT, "assets/sprites/ui/02_Level2_HUD/Control_Attack.png")


def build_l2_attack_button() -> Image.Image:
    base = Image.open(L2_JUMP).convert("RGBA")
    w, h = base.size  # 167x167
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0

    S = 4
    W, H = w * S, h * S
    CX, CY = W / 2.0, H / 2.0

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - CX) / (60.0 * S)
    dy = (yy - CY) / (60.0 * S)
    r = np.sqrt(dx * dx + dy * dy)

    # Offset bright center slightly upper-left matching 02_Level2_HUD/Control_Jump.png
    gx = (xx - (CX - 14 * S)) / (72.0 * S)
    gy = (yy - (CY - 18 * S)) / (72.0 * S)
    gr = np.clip(np.sqrt(gx * gx + gy * gy), 0.0, 1.35)

    # Rich haunted amethyst radial gradient sampled directly from Control_Jump.png
    # Upper-left lit violet (138, 46, 178) -> mid plum (96, 28, 128) -> deep shadow violet (62, 18, 92)
    t1 = np.clip(gr / 0.72, 0.0, 1.0)
    t2 = np.clip((gr - 0.52) / 0.65, 0.0, 1.0)
    R = (138 * (1 - t1) + 96 * t1) * (1 - t2) + 60 * t2
    G = (46 * (1 - t1) + 28 * t1) * (1 - t2) + 18 * t2
    B = (178 * (1 - t1) + 128 * t1) * (1 - t2) + 90 * t2

    # Inner dark shadow ring right inside the bezel
    rim_dark = np.clip((r - 0.85) / 0.16, 0.0, 1.0)
    R *= 1.0 - 0.38 * rim_dark
    G *= 1.0 - 0.35 * rim_dark
    B *= 1.0 - 0.32 * rim_dark

    gem = Image.fromarray(
        np.dstack([
            np.clip(R, 0, 255),
            np.clip(G, 0, 255),
            np.clip(B, 0, 255),
            np.where(r <= 1.02, 255.0, 0.0),
        ]).astype(np.uint8),
        "RGBA",
    )

    # Curved upper glossy lavender sheen matching 02_Level2_HUD buttons
    shine = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.arc((CX - 52 * S, CY - 52 * S, CX + 52 * S, CY + 52 * S), start=205, end=330, fill=(228, 155, 255, 115), width=int(7.5 * S))
    sd.ellipse((CX - 46 * S, CY - 46 * S, CX + 28 * S, CY + 8 * S), fill=(210, 130, 255, 42))
    shine = shine.filter(ImageFilter.GaussianBlur(radius=3.0 * S))
    sa = np.asarray(shine).copy()
    sa[..., 3] = np.where(r <= 0.96, sa[..., 3], 0)
    gem = Image.alpha_composite(gem, Image.fromarray(sa, "RGBA"))

    # --- Draw Backpack + Dynamic Swing Arc Icon ---
    outline_col = (34, 8, 54, 255)      # Deep dark-plum outline (exact match to L2 Control_Jump arrow border!)
    fill_top = (254, 246, 252, 255)     # Pale pinkish-lavender white top highlight
    fill_bot = (232, 206, 228, 255)     # Soft dusty-lavender lower shading
    pocket_fill = (218, 186, 214, 255)
    accent_glow = (255, 226, 255, 255)  # Bright orchid-white swing swoosh

    icon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(icon)

    # 1) Silky-smooth tapered crescent swing swoosh + comic impact starburst!
    def build_tapered_arc(cx0, cy0, rx, ry, a_start_deg, a_end_deg, w_max, steps=40):
        outer_pts = []
        inner_pts = []
        for i in range(steps + 1):
            u = i / float(steps)
            ang = math.radians(a_start_deg + (a_end_deg - a_start_deg) * u)
            # Taper smoothly from sharp tip (u=0) -> thickest near u=0.68 -> sharp tip (u=1)
            thick = w_max * (math.sin(math.pi * (u ** 0.78)) ** 1.15)
            ca, sa = math.cos(ang), math.sin(ang)
            outer_pts.append((cx0 + ca * (rx + thick * 0.55), cy0 + sa * (ry + thick * 0.55)))
            inner_pts.append((cx0 + ca * (rx - thick * 0.45), cy0 + sa * (ry - thick * 0.45)))
        return outer_pts + list(reversed(inner_pts))

    # Main smooth crescent swoosh wrapping cleanly around bottom-right to top-right
    arc1 = build_tapered_arc(CX - 2 * S, CY + 2 * S, 39.5 * S, 39.5 * S, 118.0, -52.0, 9.5 * S, 44)
    # Draw crisp smooth outline by drawing slightly thicker arc behind it
    arc1_out = build_tapered_arc(CX - 2 * S, CY + 2 * S, 39.5 * S, 39.5 * S, 122.0, -56.0, 17.5 * S, 44)
    idraw.polygon(arc1_out, fill=outline_col)
    idraw.polygon(arc1, fill=accent_glow)

    # Second subtle thin inner motion arc near bottom-left trailing the swing
    arc2 = build_tapered_arc(CX - 2 * S, CY + 2 * S, 46.5 * S, 46.5 * S, 96.0, 22.0, 5.0 * S, 28)
    arc2_out = build_tapered_arc(CX - 2 * S, CY + 2 * S, 46.5 * S, 46.5 * S, 100.0, 18.0, 11.5 * S, 28)
    idraw.polygon(arc2_out, fill=outline_col)
    idraw.polygon(arc2, fill=fill_top)

    # 2) Crisp School Backpack shifted slightly left-center & scaled neatly so swoosh has breathing room!
    bag = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bag)
    bx, by = CX - 8 * S, CY + 1 * S
    bdr = 5.2 * S

    # Top carrying handle loop
    bd.arc((bx - 11.5 * S, by - 38 * S, bx + 11.5 * S, by - 16 * S), start=180, end=360, fill=outline_col, width=int(9.5 * S))
    bd.arc((bx - 11.5 * S, by - 38 * S, bx + 11.5 * S, by - 16 * S), start=180, end=360, fill=fill_top, width=int(3.8 * S))

    # Main rounded backpack body
    bw_h, bh_top, bh_bot = 21.5 * S, 25 * S, 24 * S
    body_box = (bx - bw_h, by - bh_top, bx + bw_h, by + bh_bot)
    body_out = (bx - bw_h - bdr, by - bh_top - bdr, bx + bw_h + bdr, by + bh_bot + bdr)

    # Side strap loop peeking out left
    bd.rounded_rectangle((bx - bw_h - 7 * S, by - 5 * S, bx - bw_h + 5 * S, by + 18 * S), radius=5 * S, fill=outline_col)
    bd.rounded_rectangle((bx - bw_h - 3.5 * S, by - 1.5 * S, bx - bw_h + 2.5 * S, by + 14.5 * S), radius=3.5 * S, fill=pocket_fill)

    # Outer dark outline + pale lavender-white fill
    bd.rounded_rectangle(body_out, radius=16 * S, fill=outline_col)
    bd.rounded_rectangle(body_box, radius=12 * S, fill=fill_top)

    # Lower half subtle dusty-lavender shading (matching Control_Jump arrow two-tone shading!)
    bmask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(bmask).rounded_rectangle(body_box, radius=12 * S, fill=255)
    bshade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(bshade).rectangle((bx - bw_h, by + 1 * S, bx + bw_h, by + bh_bot), fill=(214, 182, 214, 145))
    bag.paste(Image.alpha_composite(bag, bshade), (0, 0), bmask)
    bd = ImageDraw.Draw(bag)

    # Upper flap / curved zipper seam
    bd.arc((bx - bw_h + 2.5 * S, by - 21 * S, bx + bw_h - 2.5 * S, by + 3 * S), start=15, end=165, fill=outline_col, width=int(3.2 * S))
    # Small top patch/emblem on backpack
    bd.rounded_rectangle((bx - 6 * S, by - 14 * S, bx + 6 * S, by - 7 * S), radius=2.2 * S, fill=outline_col)
    bd.rounded_rectangle((bx - 3.8 * S, by - 12 * S, bx + 3.8 * S, by - 9 * S), radius=1.2 * S, fill=fill_top)

    # Front zippered pocket
    pk_box = (bx - 14.5 * S, by + 2.5 * S, bx + 14.5 * S, by + 19.5 * S)
    pk_out = (bx - 14.5 * S - 3.4 * S, by + 2.5 * S - 3.4 * S, bx + 14.5 * S + 3.4 * S, by + 19.5 * S + 3.4 * S)
    bd.rounded_rectangle(pk_out, radius=8 * S, fill=outline_col)
    bd.rounded_rectangle(pk_box, radius=5.5 * S, fill=pocket_fill)
    # Pocket zipper line & little zipper pull tab
    bd.line([(bx - 11 * S, by + 7.5 * S), (bx + 11 * S, by + 7.5 * S)], fill=outline_col, width=int(2.6 * S))
    bd.ellipse((bx + 3 * S, by + 6.8 * S, bx + 9 * S, by + 12.8 * S), fill=outline_col)
    bd.ellipse((bx + 4.5 * S, by + 8.3 * S, bx + 7.5 * S, by + 11.3 * S), fill=fill_top)

    # Rotate backpack dynamically (-15 deg) to convey smashing motion!
    bag = bag.rotate(-15, resample=Image.Resampling.BICUBIC, center=(bx, by))
    icon = Image.alpha_composite(icon, bag)

    # Tiny crisp 4-point impact spark right at top-right tip of the swing arc!
    idraw = ImageDraw.Draw(icon)
    sx0, sy0 = CX + 25 * S, CY - 28 * S
    def star_poly(c0, c1, ro, ri):
        pts = []
        for i in range(8):
            a = math.radians(i * 45.0)
            rr = ro if i % 2 == 0 else ri
            pts.append((c0 + math.cos(a) * rr, c1 + math.sin(a) * rr))
        return pts
    idraw.polygon(star_poly(sx0, sy0, 14.5 * S, 6.0 * S), fill=outline_col)
    idraw.polygon(star_poly(sx0, sy0, 10.0 * S, 3.3 * S), fill=fill_top)

    gem_with_icon = Image.alpha_composite(gem, icon).resize((w, h), Image.Resampling.LANCZOS)

    # Blend seamlessly inside the EXACT outer glossy purple bezel of 02_Level2_HUD/Control_Jump.png
    by_g, bx_g = np.mgrid[0:h, 0:w].astype(np.float32)
    br = np.sqrt((bx_g - cx) ** 2 + (by_g - cy) ** 2)
    mask_inner = np.clip((59.8 - br) / 2.2, 0.0, 1.0)[..., None]

    base_arr = np.asarray(base, dtype=np.float32)
    inner_arr = np.asarray(gem_with_icon, dtype=np.float32)
    out_rgb = base_arr[..., :3] * (1.0 - mask_inner) + inner_arr[..., :3] * mask_inner
    out_a = base_arr[..., 3]
    final_btn = Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), out_a]).astype(np.uint8), "RGBA")
    final_btn.save(L2_ATTACK_OUT, "PNG", optimize=True)
    print(f"Saved Level 2 Attack button: {L2_ATTACK_OUT} ({final_btn.size})")

    # Build QA comparison strip
    b_left = Image.open(L2_LEFT).convert("RGBA")
    b_jump = Image.open(L2_JUMP).convert("RGBA")
    bw, bh = w, h
    strip = Image.new("RGBA", (bw * 3 + 64, bh + 54), (24, 14, 38, 255))
    sd = ImageDraw.Draw(strip)
    for i, (lbl, im) in enumerate([("L2 Control_Left", b_left), ("L2 Control_Jump", b_jump), ("L2 Control_Attack (NEW)", final_btn)]):
        ox = 16 + i * (bw + 16)
        sd.text((ox + 6, 10), lbl, fill=(233, 213, 255, 255))
        strip.alpha_composite(im, (ox, 34))
    prev = os.path.join(SCRATCH, "hud_l2_attack_btn_qa_preview.png")
    strip.convert("RGB").save(prev, "PNG")
    print(f"QA preview saved: {prev}")
    return final_btn


if __name__ == "__main__":
    build_l2_attack_button()
