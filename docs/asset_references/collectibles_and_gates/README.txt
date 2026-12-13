JOURNEY TO THE UNINU — ASET WAJIB v0.6 (TRANSPARENT RGBA)

Paket aset wajib yang sebelumnya belum tersedia sesuai GDD & Storyboard v0.6.
Seluruh file PNG sudah menggunakan latar transparan RGBA, defringed (bebas halo putih pada background gelap), dan siap langsung dipakai di Godot 4 maupun Construct 2.

ISI PAKET
1. 01_Level1_Collectibles/
   - Collectible_Notebook.png            (256x256) — Buku Catatan (sprite gameplay)
   - Collectible_Student_ID.png          (256x256) — Kartu Mahasiswa UNINU (sprite gameplay)
   - Collectible_Assignment_Folder.png   (256x256) — Map Tugas (sprite gameplay)
   - Collectible_*_HUD.png               (128x128) — Versi ikon lebih ringan untuk HUD / Level Completed

2. 02_Level1_Finish_Gate/
   - Gerbang_Kampus_Uninu.png            (640x404) — Tujuan akhir Level 1 (dasar rata siap diletakkan di ground)

3. 03_Level2_Portal/
   - Portal_Locked.png                   (512x512) — State portal terkunci sebelum 3/3 Spirit Item
   - Portal_Open.png                     (512x512) — State portal terbuka/bercahaya (posisi sejajar 100% dengan Portal_Locked)
   - Portal_Open_01.png s.d. _04.png     (512x512) — 4 frame animasi loop portal aktif
   - Portal_Open_Spritesheet.png         (2048x512) — Horizontal spritesheet 4 frame (512x512 per sel)

4. 04_Preview/
   - Preview_Assets_Wajib_v0.6.png       — Lembar pratinjau seluruh aset di atas latar gelap

SARAN PENGGUNAAN (GODOT 4 / CONSTRUCT 2)
- Collectibles: Pasang di node Area2D + Sprite2D (Godot) atau Sprite dengan event On collision (Construct 2). Tambahkan animasi melayang naik-turun halus (Sine / Tween) agar makin mencolok.
- Gerbang Kampus: Letakkan di ujung kanan Level 1 dengan origin di tengah-bawah (bottom-center). Aktifkan finish hanya saat CampusItemCount == 3.
- Portal Level 2: Karena Portal_Locked dan Portal_Open memiliki ukuran kanvas (512x512) & posisi batu yang identik, cukup ganti animasi dari "locked" (1 frame) ke "open" (4 frame loop, 6-8 FPS) ketika SpiritCount == 3 tanpa perlu menggeser posisi node.
