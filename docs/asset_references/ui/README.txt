RUTE KAMPUS: JALAN PULANG — UI/HUD ASSETS v1

Paket ini berisi 36 PNG UI/HUD individual untuk kedua level.

00_Common/
  Buttons: Pause, Play, Home, Retry, Settings, Sound On/Off, Music, Close.
  Panels: dialog bubble, panel kayu, panel batu dunia hantu, banner judul, medali, bintang.
  Bars: frame HUD emas dan ungu serta fill orange, hijau, ungu.
01_Level1_HUD/
  Rem, Gas, ikon bensin, koin, checkpoint, finish.
02_Level2_HUD/
  Kiri, kanan, lompat, HP penuh/kosong, api roh, kunci, gembok.
03_Preview/: preview kategori dan keseluruhan.
04_Reference/: lembar sumber untuk referensi desain (bukan sprite individual).

CATATAN CONSTRUCT 2
- PNG individual menggunakan alpha transparan di luar objek.
- Angka dan label counter jangan dibuat sebagai gambar; gunakan Text object agar nilainya dinamis.
- Atur fuel/HP dengan mengubah lebar bar fill melalui event sheet.
- Level 1 HUD: bensin, koin, jarak/progress, pause; kontrol rem dan gas.
- Level 2 HUD: HP, api roh, progress/checkpoint, pause; kontrol kiri, kanan, lompat.
- Atur Touch object pada masing-masing tombol untuk input layar sentuh.
- Sesuaikan ukuran di layout sambil mempertahankan rasio aspek.
