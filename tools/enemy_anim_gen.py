"""
Enemy animation generator — Journey To The Uninu
=================================================
Membuat animasi musuh dengan frame lebih banyak & lebih halus dari aset asli
(assets/sprites/enemies/<musuh>/<Anim>/*.png) memakai deformasi prosedural:
squash & stretch, bob/hover, rotasi, wave warp (rambut/kain/api), flash damage,
dan efek dissolve saat mati.

Output : assets/sprites/enemies/<musuh>/HD/<anim>/<anim>_NN.png
         (semua frame satu musuh memakai ukuran kanvas yang sama + crop rapat)
Meta   : tools/enemy_anim_meta.json (offset AnimatedSprite2D agar posisi visual
         identik dengan sprite 256x256 asli yang di-center)

Jalankan ulang kapan saja:  python3 tools/enemy_anim_gen.py
"""

import json
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets/sprites/enemies")
META_PATH = os.path.join(ROOT, "tools/enemy_anim_meta.json")

SRC_SIZE = 256
PAD = 96
C = SRC_SIZE + PAD * 2  # kanvas kerja 448x448, pusat tetap di (224, 224)
TAU = math.pi * 2.0

_Y, _X = np.mgrid[0:C, 0:C].astype(np.float32)


# ---------------------------------------------------------------- utilities
def load(rel):
    """Load PNG -> premultiplied float array pada kanvas kerja C x C."""
    im = Image.open(os.path.join(SRC, rel)).convert("RGBA")
    canvas = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    canvas.paste(im, (PAD, PAD))
    a = np.asarray(canvas).astype(np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return a


def to_image(a):
    alpha = a[..., 3:4]
    rgb = np.where(alpha > 1e-4, a[..., :3] / np.maximum(alpha, 1e-4), 0.0)
    out = np.concatenate([rgb, alpha], axis=-1)
    return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def bbox(a, thr=0.02):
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


def render(a, sx=1.0, sy=1.0, rot=0.0, dx=0.0, dy=0.0, pivot=(C / 2, C / 2),
           wave_x=None, wave_y=None):
    """Transformasi + warp. rot dalam derajat (positif = searah jarum jam)."""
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


def over(fg, bg):
    return fg + bg * (1.0 - fg[..., 3:4])


def tint(a, color, k):
    """Campur warna (flash) — tetap menghormati alpha."""
    if k <= 0:
        return a
    out = a.copy()
    col = np.array(color, dtype=np.float32)[None, None, :] * a[..., 3:4]
    out[..., :3] = a[..., :3] * (1 - k) + col * k
    return out


def fade(a, k):
    return a * k


def glow(a, color, radius=10, strength=0.8):
    alpha = Image.fromarray((np.clip(a[..., 3], 0, 1) * 255).astype(np.uint8), "L")
    blurred = np.asarray(alpha.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255.0
    g = np.zeros_like(a)
    g[..., 3] = np.clip(blurred * strength, 0, 1)
    g[..., :3] = np.array(color, dtype=np.float32)[None, None, :] * g[..., 3:4]
    return over(a, g)


def smooth_noise(seed, cells=14):
    rng = np.random.default_rng(seed)
    small = (rng.random((cells, cells)) * 255).astype(np.uint8)
    big = Image.fromarray(small, "L").resize((C, C), Image.BICUBIC)
    n = np.asarray(big).astype(np.float32) / 255.0
    return (n - n.min()) / (n.max() - n.min() + 1e-6)


def dissolve(a, t, noise, direction="up", soft=0.07):
    """t: 0 (utuh) .. 1 (hilang). direction: 'up' = mulai dari bawah ke atas."""
    if t <= 0:
        return a
    x0, y0, x1, y1 = bbox(a)
    if direction == "up":
        grad = np.clip((_Y - y0) / max(1, (y1 - y0)), 0, 1)  # 0 atas, 1 bawah
        field = noise * 0.55 + (1.0 - grad) * 0.45
    else:
        field = noise
    thr = t * (1.0 + soft * 2) - soft
    m = np.clip((field - thr) / soft, 0, 1)
    return a * m[..., None]


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in(t):
    return t ** 3


def ramp(v, lo, hi, power=1.0):
    return np.clip((v - lo) / (hi - lo), 0, 1) ** power


def bottom_pivot(a):
    x0, y0, x1, y1 = bbox(a, 0.3)
    return ((x0 + x1) / 2.0, float(y1))


# --------------------------------------------------------- per-enemy builders
def build_kuntilanak():
    idle = [load(f"01_Kuntilanak/Idle/Idle_0{i}.png") for i in range(1, 5)]
    atk = [load(f"01_Kuntilanak/Attack/Attack_0{i}.png") for i in range(1, 5)]
    hurt = [load(f"01_Kuntilanak/Hurt/Hurt_0{i}.png") for i in range(1, 5)]
    death = [load(f"01_Kuntilanak/Death/Death_0{i}.png") for i in range(1, 3)]
    noise = smooth_noise(11)

    _, top, _, bot = bbox(idle[0])
    hair_top = top + 55

    def cloth_wave(phase, amp=6.0):
        return lambda x, y: amp * ramp(y, hair_top, bot, 1.6) * np.sin(y * TAU / 105.0 - phase)

    anims = {}

    n = 12
    frames = []
    for i in range(n):
        t = i / n
        ph = t * TAU
        base = idle[(i // 3) % 4]
        frames.append(render(base, dy=math.sin(ph) * 7.0, rot=math.sin(ph + 0.6) * 1.8,
                             wave_x=cloth_wave(ph)))
    anims["idle"] = (frames, True, 12.0)

    # Attack: ancang-ancang mundur -> menerjang -> tahan -> kembali
    keys = [  # (base, dx, sx, sy, rot)
        (0, 0, 1.00, 1.00, 0), (0, -8, 0.97, 1.03, -4), (1, -12, 0.95, 1.05, -6),
        (2, 10, 1.05, 0.97, 5), (2, 24, 1.08, 0.96, 8), (3, 26, 1.07, 0.97, 7),
        (3, 18, 1.04, 0.98, 4), (1, 8, 1.02, 1.0, 2), (0, 2, 1.0, 1.0, 0), (0, 0, 1.0, 1.0, 0),
    ]
    frames = []
    for i, (b, dx, sx, sy, rot) in enumerate(keys):
        ph = i / len(keys) * TAU
        piv = bottom_pivot(atk[b])
        frames.append(render(atk[b], dx=dx, sx=sx, sy=sy, rot=rot, pivot=piv,
                             wave_x=cloth_wave(ph * 2, 7.0 + abs(dx) * 0.2)))
    anims["attack"] = (frames, False, 14.0)

    frames = []
    for i in range(6):
        k = 1 - i / 6
        shake = (10 if i % 2 == 0 else -10) * k
        f = render(hurt[min(i, 3)], dx=shake, rot=-shake * 0.4, wave_x=cloth_wave(i * 1.3, 8))
        f = tint(f, (1.0, 0.35, 0.45), 0.55 * k if i < 4 else 0)
        frames.append(f)
    anims["hurt"] = (frames, False, 14.0)

    frames = []
    n = 12
    for i in range(n):
        t = i / (n - 1)
        base = death[0] if t < 0.4 else death[1]
        f = render(base, dy=-ease_in(t) * 40, sx=1 - t * 0.25, sy=1 + t * 0.15,
                   wave_x=cloth_wave(t * TAU * 2, 6 + t * 18))
        f = dissolve(f, ease_in(max(0.0, (t - 0.15) / 0.85)), noise)
        f = tint(f, (0.55, 0.35, 0.85), t * 0.5)
        frames.append(f)
    anims["death"] = (frames, False, 12.0)
    return anims


def build_pocong():
    idle = [load(f"02_Pocong/Idle/Idle_0{i}.png") for i in range(1, 5)]
    hurt = [load(f"02_Pocong/Hurt/Hurt_0{i}.png") for i in range(1, 4)]
    death = [load(f"02_Pocong/Death/Death_0{i}.png") for i in range(1, 4)]
    noise = smooth_noise(22)
    piv = bottom_pivot(idle[0])

    anims = {}
    frames = []
    n = 12
    for i in range(n):
        ph = i / n * TAU
        b = 1.0 + math.sin(ph) * 0.03
        frames.append(render(idle[(i // 3) % 4], sx=2 - b, sy=b, rot=math.sin(ph + 1.0) * 2.5,
                             pivot=piv))
    anims["idle"] = (frames, True, 10.0)

    # Hop (loncat khas pocong) dengan squash & stretch, tanpa motion blur abu-abu
    hop = [  # (sx, sy, height, rot)
        (1.00, 1.00, 0, 0), (1.10, 0.88, 0, -2), (1.16, 0.82, 0, -3),
        (0.90, 1.14, 10, 4), (0.94, 1.08, 38, 6), (0.98, 1.03, 56, 5),
        (1.00, 1.00, 62, 3), (0.99, 1.02, 54, 0), (0.95, 1.07, 34, -2),
        (0.94, 1.08, 10, -3), (1.18, 0.80, 0, 0), (1.06, 0.93, 0, 0),
    ]
    frames = []
    for i, (sx, sy, h, rot) in enumerate(hop):
        frames.append(render(idle[0], sx=sx, sy=sy, dy=-h, rot=rot, pivot=piv))
    anims["move"] = (frames, True, 14.0)

    frames = []
    for i in range(6):
        k = 1 - i / 6
        shake = (9 if i % 2 == 0 else -9) * k
        f = render(hurt[min(i, 2)], dx=shake, rot=shake * 0.6, pivot=piv,
                   sx=1 + 0.06 * k, sy=1 - 0.06 * k)
        f = tint(f, (1.0, 0.35, 0.45), 0.55 * k if i < 4 else 0)
        frames.append(f)
    anims["hurt"] = (frames, False, 14.0)

    frames = []
    n = 12
    for i in range(n):
        t = i / (n - 1)
        base = death[min(2, int(t * 3))]
        f = render(base, rot=-ease_in(min(1, t * 1.4)) * 70, pivot=piv, dy=t * 6,
                   sx=1 + t * 0.05, sy=1 - t * 0.08)
        f = dissolve(f, ease_in(max(0.0, (t - 0.35) / 0.65)), noise, direction="noise")
        f = tint(f, (0.55, 0.45, 0.8), t * 0.45)
        frames.append(f)
    anims["death"] = (frames, False, 12.0)
    return anims


def build_tuyul(run_frames=None):
    idle = [load(f"03_Tuyul/Idle/Idle_0{i}.png") for i in range(1, 5)]
    move = [load(f"03_Tuyul/Move/Move_0{i}.png") for i in range(1, 5)]
    atk = [load(f"03_Tuyul/Attack/Attack_0{i}.png") for i in range(1, 4)]
    hurt = [load(f"03_Tuyul/Hurt/Hurt_0{i}.png") for i in range(1, 4)]
    death = [load(f"03_Tuyul/Death/Death_0{i}.png") for i in range(1, 3)]
    noise = smooth_noise(33)
    piv = bottom_pivot(idle[0])
    _, top, _, bot = bbox(move[0])
    hip = top + (bot - top) * 0.68

    anims = {}
    frames = []
    n = 12
    for i in range(n):
        ph = i / n * TAU
        b = 1.0 + math.sin(ph) * 0.025
        frames.append(render(idle[(i // 3) % 4], sx=2 - b, sy=b, rot=math.sin(ph) * 1.5,
                             pivot=piv))
    anims["idle"] = (frames, True, 10.0)

    frames = []
    if run_frames:
        n = len(run_frames)
        for i, f in enumerate(run_frames):
            frames.append(f)
    else:
        # Fallback prosedural: lari mengendap — bounce, waddle, ayunan kaki
        n = 10
        for i in range(n):
            ph = i / n * TAU
            bounce = abs(math.sin(ph)) * 10
            squash = 1 - (1 - abs(math.sin(ph))) * 0.06
            legs = lambda x, y, ph=ph: 9 * ramp(y, hip, bot) * math.sin(ph)
            frames.append(render(move[i % 4], sx=2 - squash, sy=squash, dy=-bounce,
                                 rot=math.sin(ph) * 5 + 3, pivot=piv, wave_x=legs))
    anims["move"] = (frames, True, 12.0 if run_frames else 14.0)

    keys = [(0, 0, 1, 1, 0), (0, -8, 0.95, 1.05, -6), (1, -10, 0.93, 1.07, -8),
            (2, 14, 1.08, 0.94, 8), (2, 22, 1.1, 0.92, 10), (2, 18, 1.05, 0.96, 6),
            (1, 6, 1.0, 1.0, 2), (0, 0, 1, 1, 0)]
    frames = [render(atk[b], dx=dx, sx=sx, sy=sy, rot=rot, pivot=piv) for b, dx, sx, sy, rot in keys]
    anims["attack"] = (frames, False, 14.0)

    frames = []
    for i in range(6):
        k = 1 - i / 6
        shake = (9 if i % 2 == 0 else -9) * k
        f = render(hurt[min(i, 2)], dx=shake, rot=-shake * 0.5, pivot=piv,
                   sx=1 + 0.07 * k, sy=1 - 0.07 * k)
        f = tint(f, (1.0, 0.35, 0.45), 0.55 * k if i < 4 else 0)
        frames.append(f)
    anims["hurt"] = (frames, False, 14.0)

    frames = []
    n = 12
    for i in range(n):
        t = i / (n - 1)
        base = death[0] if t < 0.35 else death[1]
        hop = math.sin(min(1, t * 2.2) * math.pi) * 26
        f = render(base, dy=-hop, rot=ease_out(min(1, t * 1.6)) * -20, pivot=piv,
                   sx=1 + t * 0.06, sy=1 - t * 0.1)
        f = dissolve(f, ease_in(max(0.0, (t - 0.4) / 0.6)), noise)
        f = tint(f, (0.5, 0.4, 0.75), t * 0.45)
        frames.append(f)
    anims["death"] = (frames, False, 12.0)
    return anims


def build_hantu_api():
    idle = [load(f"04_Hantu_Api/Idle/Idle_0{i}.png") for i in range(1, 5)]
    move = [load(f"04_Hantu_Api/Move/Move_0{i}.png") for i in range(1, 4)]
    hurt = [load(f"04_Hantu_Api/Hurt/Hurt_0{i}.png") for i in range(1, 4)]
    death = [load(f"04_Hantu_Api/Death/Death_0{i}.png") for i in range(1, 3)]
    noise = smooth_noise(44, cells=18)
    glow_col = (0.55, 0.45, 1.0)

    _, top, _, bot = bbox(idle[0])
    skull_top = top + (bot - top) * 0.55
    piv = bottom_pivot(idle[0])

    def flame_x(phase, amp=5.0):
        return lambda x, y: amp * ramp(skull_top - y, 0, skull_top - top, 1.3) * np.sin(y * TAU / 60.0 + phase)

    anims = {}
    frames = []
    n = 12
    for i in range(n):
        ph = i / n * TAU
        b = 1 + math.sin(ph * 2) * 0.035
        f = render(idle[i % 4], dy=math.sin(ph) * 6, sx=2 - b, sy=b, pivot=piv,
                   wave_x=flame_x(ph * 2))
        frames.append(glow(f, glow_col, 12, 0.55 + 0.2 * math.sin(ph * 2)))
    anims["idle"] = (frames, True, 12.0)

    mx0, mtop, mx1, mbot = bbox(move[0])
    skull_left = mx0 + (mx1 - mx0) * 0.55

    def trail_y(phase, amp=7.0):
        return lambda x, y: amp * ramp(skull_left - x, 0, skull_left - mx0, 1.2) * np.sin(x * TAU / 75.0 + phase)

    frames = []
    n = 10
    for i in range(n):
        ph = i / n * TAU
        f = render(move[i % 3], dy=math.sin(ph) * 5, rot=math.sin(ph) * 2,
                   wave_y=trail_y(ph * 2))
        frames.append(glow(f, glow_col, 12, 0.6))
    anims["move"] = (frames, True, 14.0)

    frames = []
    for i in range(6):
        k = 1 - i / 6
        shake = (10 if i % 2 == 0 else -10) * k
        b = 1 + 0.12 * k * (1 if i % 2 == 0 else -1)
        f = render(hurt[min(i, 2)], dx=shake, sx=b, sy=2 - b, pivot=piv, wave_x=flame_x(i * 2.0, 9))
        f = tint(f, (1.0, 1.0, 1.0), 0.6 * k if i < 3 else 0)
        frames.append(glow(f, glow_col, 12, 0.5))
    anims["hurt"] = (frames, False, 14.0)

    frames = []
    n = 12
    for i in range(n):
        t = i / (n - 1)
        base = death[0] if t < 0.45 else death[1]
        s = 1 + ease_out(t) * 0.45
        f = render(base, sx=s, sy=s * (1 + t * 0.15), dy=-t * 20, wave_x=flame_x(t * 12, 6 + t * 14))
        f = dissolve(f, ease_in(max(0.0, (t - 0.1) / 0.9)), noise, direction="noise")
        frames.append(glow(f, glow_col, 14, 0.6 * (1 - t)))
    anims["death"] = (frames, False, 14.0)
    return anims


def load_run_frames(folder):
    """Muat frame lari hasil gambar baru (opsional), dinormalisasi ke kanvas C."""
    if not folder or not os.path.isdir(folder):
        return None
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(".png"))
    if not files:
        return None
    ref = load("03_Tuyul/Move/Move_01.png")
    rx0, ry0, rx1, ry1 = bbox(ref, 0.3)
    ref_h = ry1 - ry0
    ref_head_cx = _head_center_x(ref[..., 3], ry0, ry1)

    ims = [Image.open(os.path.join(folder, f)).convert("RGBA") for f in files]
    ims = [im.crop(im.getbbox()) for im in ims]
    # satu skala untuk semua frame, dicocokkan dari LEBAR KEPALA supaya proporsi
    # kepala sama dengan sprite Idle/Attack/Hurt asli (tidak "berdenyut")
    ref_head_w = _head_width(ref[..., 3], ry0, ry1)
    head_ws = [_head_width(np.asarray(im)[..., 3].astype(np.float32) / 255.0, 0, im.height) for im in ims]
    sc = ref_head_w / float(np.median(head_ws))
    out = []
    for im in ims:
        im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS)
        al = np.asarray(im)[..., 3].astype(np.float32) / 255.0
        head_cx = _head_center_x(al, 0, im.height)
        canvas = Image.new("RGBA", (C, C), (0, 0, 0, 0))
        # sejajarkan kepala (horizontal) & telapak kaki (baseline) dengan sprite asli
        canvas.paste(im, (int(round(ref_head_cx - head_cx)), int(ry1 - im.height)), im)
        a = np.asarray(canvas).astype(np.float32) / 255.0
        a[..., :3] *= a[..., 3:4]
        out.append(a)
    return out


def _head_center_x(alpha, y0, y1):
    top = alpha[y0:y0 + max(1, int((y1 - y0) * 0.3))]
    xs = np.where(top.max(axis=0) > 0.3)[0]
    return (xs.min() + xs.max()) / 2.0


def _head_width(alpha, y0, y1):
    """Lebar kepala = lebar alpha pada baris 18% dari atas (di atas telinga & karung)."""
    row = alpha[y0 + int((y1 - y0) * 0.18)]
    xs = np.where(row > 0.3)[0]
    return float(xs.max() - xs.min() + 1)


# ------------------------------------------------------------------ export
def export(enemy_dir, anims, meta):
    union = None
    for frames, _, _ in anims.values():
        for f in frames:
            if f[..., 3].max() <= 0.02:
                continue
            b = bbox(f)
            union = b if union is None else (min(union[0], b[0]), min(union[1], b[1]),
                                             max(union[2], b[2]), max(union[3], b[3]))
    m = 2
    cx = C // 2
    cy = C // 2
    # Crop simetris terhadap pusat kanvas (cx, cy) supaya offset = (0, 0)
    # dan flip_h di Godot tidak membuat sprite melompat/bergeser posisi.
    half_w = min(cx, max(cx - (union[0] - m), (union[2] + m) - cx))
    half_h = min(cy, max(cy - (union[1] - m), (union[3] + m) - cy))
    x0, x1 = cx - half_w, cx + half_w
    y0, y1 = cy - half_h, cy + half_h

    out_root = os.path.join(SRC, enemy_dir, "HD")
    if os.path.isdir(out_root):
        shutil.rmtree(out_root)

    anim_meta = {}
    for name, (frames, loop, fps) in anims.items():
        d = os.path.join(out_root, name)
        os.makedirs(d, exist_ok=True)
        paths = []
        for i, f in enumerate(frames):
            img = to_image(f).crop((x0, y0, x1, y1))
            fn = f"{name}_{i + 1:02d}.png"
            img.save(os.path.join(d, fn), optimize=True)
            paths.append(f"assets/sprites/enemies/{enemy_dir}/HD/{name}/{fn}")
        anim_meta[name] = {"frames": paths, "loop": loop, "fps": fps}

    offset = (0.0, 0.0)
    meta[enemy_dir] = {"size": [x1 - x0, y1 - y0], "offset": list(offset), "anims": anim_meta}
    print(f"{enemy_dir}: frame {x1 - x0}x{y1 - y0}, offset={offset}, "
          + ", ".join(f"{k}={len(v[0])}" for k, v in anims.items()))


def main():
    meta = {}
    run_dir = os.environ.get("TUYUL_RUN_DIR", os.path.join(SRC, "03_Tuyul/Run"))
    export("01_Kuntilanak", build_kuntilanak(), meta)
    export("02_Pocong", build_pocong(), meta)
    export("03_Tuyul", build_tuyul(load_run_frames(run_dir)), meta)
    export("04_Hantu_Api", build_hantu_api(), meta)
    with open(META_PATH, "w") as fp:
        json.dump(meta, fp, indent=2)


if __name__ == "__main__":
    main()
