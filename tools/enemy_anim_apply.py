"""Tulis ulang resources/sprite_frames/enemy_*_frames.tres dari tools/enemy_anim_meta.json"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta = json.load(open(os.path.join(ROOT, "tools/enemy_anim_meta.json")))

TARGETS = {
    "01_Kuntilanak": "enemy_kuntilanak_frames.tres",
    "02_Pocong": "enemy_pocong_frames.tres",
    "03_Tuyul": "enemy_tuyul_frames.tres",
    "04_Hantu_Api": "enemy_hantu_api_frames.tres",
}

for enemy, fname in TARGETS.items():
    info = meta[enemy]
    ext_lines, ext_ids, anim_blocks = [], {}, []
    for anim, a in info["anims"].items():
        frames = []
        for p in a["frames"]:
            assert os.path.exists(os.path.join(ROOT, p)), p
            if p not in ext_ids:
                ext_ids[p] = f"{len(ext_ids) + 1}_tex"
                ext_lines.append(f'[ext_resource type="Texture2D" path="res://{p}" id="{ext_ids[p]}"]')
            frames.append('{\n"duration": 1.0,\n"texture": ExtResource("' + ext_ids[p] + '")\n}')
        anim_blocks.append(
            "{\n\"frames\": [" + ", ".join(frames) + "],\n"
            f"\"loop\": {'true' if a['loop'] else 'false'},\n"
            f"\"name\": &\"{anim}\",\n"
            f"\"speed\": {a['fps']:.1f}\n}}"
        )
    content = (
        '[gd_resource type="SpriteFrames" format=3]\n\n'
        + "\n".join(ext_lines)
        + "\n\n[resource]\nanimations = ["
        + ", ".join(anim_blocks)
        + "]\n"
    )
    out = os.path.join(ROOT, "resources/sprite_frames", fname)
    open(out, "w").write(content)
    print(f"{fname}: {len(ext_ids)} frames, offset={info['offset']}")
