# Journey To The Uninu

Game 2D Adventure Platformer (Daytime Adventure + Horror Adventure) untuk platform Mobile (Android / HTML5 Mobile, Landscape 16:9), dikembangkan menggunakan **Godot 4.7**.

Acuan desain utama tersimpan di:
- [GDD v0.6](docs/gdd_journey_to_the_uninu_v0.6.md)
- [Storyboard v0.6](docs/storyboard_journey_to_the_uninu_v0.6.md)

---

## Struktur Direktori

```text
journey-to-uninu/
├── project.godot                   # Konfigurasi project Godot
├── icon.svg                        # Ikon project
├── README.md                       # Panduan struktur & alur kerja
│
├── autoload/                       # Singleton global (GameManager, AudioManager, SceneManager)
│
├── scenes/                         # Semua scene (.tscn)
│   ├── main/                       # Entry point & scene transition
│   ├── levels/
│   │   ├── level_1/                # Level 1: Perjalanan Menuju Kampus
│   │   └── level_2/                # Level 2: Tersesat di Dunia Hantu
│   ├── entities/
│   │   ├── player/                 # Karakter utama: Yanto
│   │   └── enemies/                # Kuntilanak, Pocong, Tuyul, Hantu Api, Ayam (opsional)
│   ├── objects/
│   │   ├── collectibles/           # Perlengkapan Kampus (L1) & Spirit Items (L2)
│   │   ├── obstacles/              # Batu, batang pohon, genangan, spike, peti, jembatan
│   │   └── interactables/          # Gerbang Kampus (Finish), Portal, Checkpoint/Respawn
│   └── ui/
│       ├── menus/                  # Main Menu, How to Play
│       ├── hud/                    # HUD Level 1, HUD Level 2, Kontrol Sentuh
│       ├── popups/                 # Pause, Settings, Game Over, Level Complete, Exit Confirm
│       └── story/                  # Intro L1, Transisi Cerita, Intro L2, Ending/Victory
│
├── scripts/                        # Script GDScript (.gd)
│   ├── core/                       # Komponen reusable (hitbox, hurtbox, health, state machine)
│   ├── player/                     # Pergerakan, animasi, damage/invulnerability Yanto
│   ├── enemies/                    # Pola gerak & perilaku musuh
│   ├── objects/                    # Logika collectible, obstacle, finish gate, portal
│   ├── levels/                     # Kontrol alur spesifik Level 1 & Level 2
│   └── ui/                         # Controller menu, HUD, popup, dan layar cerita
│
├── resources/                      # Resource Godot (.tres)
│   ├── tilesets/                   # TileSet Level 1 & Level 2
│   ├── sprite_frames/              # SpriteFrames karakter, musuh, & objek animasi
│   ├── themes/                     # UI Theme (tombol, panel, label)
│   └── audio_buses/                # Konfigurasi bus audio (Master, Music, SFX)
│
├── assets/                         # Aset mentah yang di-import oleh Godot
│   ├── sprites/
│   │   ├── player/                 # Sprite Yanto (Idle, Walk, Jump, Hurt, Death)
│   │   ├── enemies/                # Sprite hantu & hazards
│   │   ├── collectibles/           # Item Level 1 (Notebook, Student ID, Assignment Folder)
│   │   ├── interactables/          # Gerbang Kampus Uninu & Portal Level 2
│   │   ├── obstacles/              # Rintangan Level 1
│   │   ├── tiles/
│   │   │   ├── level_1/            # Tile & properti desa/siang
│   │   │   └── level_2/            # Tile, background, & properti hutan/pemakaman
│   │   └── ui/                     # Aset UI Common, HUD Level 1, HUD Level 2
│   ├── audio/
│   │   ├── bgm/                    # Musik latar (Menu, Level 1, Level 2)
│   │   └── sfx/                    # Efek suara gameplay & UI
│   ├── fonts/                      # Font kustom UI/HUD
│   └── shaders/                    # Shader visual (flash damage, kabut, efek portal)
│
├── docs/                           # Dokumentasi & referensi aset (diabaikan Godot via .gdignore)
│   ├── gdd_journey_to_the_uninu_v0.6.md
│   ├── storyboard_journey_to_the_uninu_v0.6.md
│   └── asset_references/           # Gambar preview, atlas referensi, CSV frame count, README pack
│
└── exports/                        # Output build hasil export (diabaikan Godot & Git)
    ├── android/                    # Build .apk / .aab
    └── web/                        # Build HTML5 Mobile
```

---

## Konvensi Penamaan

| Elemen | Konvensi | Contoh |
|---|---|---|
| Folder & File (`.tscn`, `.gd`, `.tres`) | `snake_case` | `level_1.tscn`, `player_yanto.gd`, `game_manager.gd` |
| Nama Node di Scene Tree | `PascalCase` | `PlayerYanto`, `FinishGate`, `HudLevel1` |
| `class_name` & Signal | `PascalCase` / `snake_case` | `class_name CollectibleItem`, `signal item_collected` |
| Variabel & Fungsi GDScript | `snake_case` | `campus_item_count`, `take_damage()` |
| Konstanta | `UPPER_SNAKE_CASE` | `MAX_LIVES = 3`, `TARGET_SPIRITS = 3` |

---

## Mapping Variabel Global (GDD v0.6 → Autoload)

Simpan state lintas-scene di `autoload/game_manager.gd` (didaftarkan di **Project Settings → Globals → Autoload**):
- `lives: int = 3` (reset ke `3` saat mulai/restart tiap level)
- `campus_item_count: int = 0` (`target_campus_items: int = 3`)
- `spirit_count: int = 0` (`target_spirit: int = 3`)
- `current_level: int = 1`
- `music_on: bool = true` & `sfx_on: bool = true`
- `is_paused: bool = false` & `game_ended: bool = false`

---

## Urutan Prioritas Pengembangan (Build Pertama)

1. **Setup Dasar**: Konfigurasi Input Map (`move_left`, `move_right`, `jump`, `pause`), Viewport 16:9, dan Autoload `GameManager`.
2. **Player (`scenes/entities/player/`)**: Buat `yanto.tscn` (`CharacterBody2D`) dengan animasi `Idle`, `Walk`, `Jump`, `Hurt`, `Death`, sistem 3 nyawa, dan jeda kebal 1,5 detik.
3. **Level 1 (`scenes/levels/level_1/`)**: TileMap jalan desa, 3 collectible perlengkapan kampus (`0/3`), 4 rintangan wajib (batu, batang pohon, lubang, genangan air), dan Gerbang Kampus.
4. **UI & HUD (`scenes/ui/`)**: Main Menu, HUD + tombol sentuh mobile, Pause, Game Over, dan Level 1 Completed.
5. **Level 2 (`scenes/levels/level_2/`)**: TileMap hutan gelap/pemakaman, minimal 1 jenis hantu & jebakan, 3 Spirit Item, Portal terkunci/terbuka, dan layar Ending/Victory.
6. **Polish**: Transisi cerita, audio BGM/SFX, Settings popup, dan rintangan opsional.
