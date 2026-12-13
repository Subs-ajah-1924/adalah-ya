# STORYBOARD GAME

## Journey To The Uninu

**Versi:** 0.6 — Penyatuan Mekanik Platformer dan Objektif Perlengkapan Kampus  
**Status:** Acuan storyboard terbaru; menggantikan Storyboard versi 0.5  
**Platform:** Mobile (Android / HTML5 Mobile)  
**Orientasi:** Landscape 16:9

---

## BAGIAN A – MENU UTAMA

### Layar 1 – Main Menu

- **Tujuan:** Menjadi layar pertama yang dilihat pemain.
- **Gambaran Visual:** Pagi hari di jalan desa menuju kampus Uninu. Yanto berdiri atau berjalan dengan hoodie merah marun dan tas ransel. Hutan gelap dapat ditampilkan samar di kejauhan sebagai petunjuk misteri Level 2. Tidak perlu menampilkan motor sebagai elemen utama.
- **Komponen UI:** Judul `Journey To The Uninu`, tombol Play, How to Play, Settings, dan Exit (opsional sesuai platform).
- **Interaksi:**
  - Play → `Layout_Level1` dan menampilkan Intro Level 1.
  - How to Play → `Layout_HowToPlay`.
  - Settings → membuka Settings Popup.
  - Exit → Exit Confirmation jika didukung platform.
- **Efek Visual:** Tombol dapat diberi umpan balik skala/animasi sederhana. LiteTween bersifat opsional jika waktu terbatas.

### Layar 2 – How to Play

- **Tujuan:** Menjelaskan kontrol dan objektif sebelum permainan.
- **Gambaran Visual:** Panel panduan dengan dua tab: Level 1 dan Level 2.
- **Isi Petunjuk Level 1:**
  - Left dan Right untuk menggerakkan Yanto.
  - Jump untuk melompat melewati rintangan dan celah.
  - Kumpulkan tiga perlengkapan kampus: Buku Catatan, Kartu Mahasiswa, dan Map Tugas.
  - Hindari batu dan batang pohon tumbang dengan melompat.
  - Waspadai lubang/celah dan genangan air.
  - Capai gerbang kampus setelah counter perlengkapan menunjukkan `3/3`.
- **Isi Petunjuk Level 2:**
  - Left dan Right untuk menggerakkan Yanto.
  - Jump untuk melompati platform dan jebakan.
  - Hindari hantu dan jebakan.
  - Kumpulkan `3 Spirit Item` untuk membuka portal.
  - Masuki portal yang sudah terbuka untuk menyelesaikan game.
- **Komponen UI:** Judul How to Play, tab Level 1/Level 2, ikon kontrol, ringkasan objektif, tombol Back, tombol Play.
- **Interaksi:** Tab mengganti petunjuk; Back kembali ke Main Menu; Play menuju Intro Level 1.

### Layar 3 – Settings Popup

- **Tujuan:** Mengatur musik dan efek suara.
- **Gambaran Visual:** Panel di tengah layar; latar belakang sedikit digelapkan.
- **Komponen UI:** Judul Settings, toggle Music ON/OFF, toggle SFX ON/OFF, tombol Close/Back.
- **Interaksi:** Toggle mengubah status audio; Close kembali ke layar sebelumnya.
- **Variabel:** `MusicOn` (Global Number: 1 ON, 0 OFF) dan `SFXOn` (Global Number: 1 ON, 0 OFF). Nilai tetap dipertahankan saat berpindah level.

### Layar 4 – Exit Confirmation (Opsional)

- **Tujuan:** Mencegah pemain keluar secara tidak sengaja.
- **Gambaran Visual:** Popup konfirmasi.
- **Teks:** “Apakah kamu yakin ingin keluar dari game?”
- **Komponen UI:** Yes dan No.
- **Interaksi:** Yes menutup aplikasi jika platform mendukung; No menutup popup. Layar ini dapat dihilangkan untuk build HTML5.

---

## BAGIAN B – LEVEL 1: PERJALANAN MENUJU KAMPUS

### Layar 5 – Intro Level 1

- **Tujuan:** Memperkenalkan Yanto dan misi mengumpulkan perlengkapan kuliah.
- **Gambaran Visual:** Overlay di atas `Layout_Level1`; Yanto berdiri di jalan desa pada pagi hari dengan rumah warga, sawah, pepohonan, dan jalan menuju kampus.
- **Teks Cerita:** “Pagi ini Yanto berangkat kuliah ke Uninu. Sepertinya beberapa perlengkapan kuliahnya terjatuh dari tas. Yanto harus menemukannya sebelum sampai di kampus!”
- **Teks Misi:** “Kumpulkan Buku Catatan, Kartu Mahasiswa, dan Map Tugas (3/3), lalu capai gerbang kampus.”
- **Komponen UI:** Judul Level 1, teks cerita, tiga ikon item, tombol Start.
- **Interaksi:** Start menutup overlay dan memulai gameplay (`Lives = 3`, `CampusItemCount = 0`, `GameEnded = 0`).

### Layar 6 – Gameplay Level 1

- **Tujuan:** Menjadi area utama permainan Casual Adventure Platformer.
- **Gambaran Visual:** Side-scrolling jalan desa yang cerah. Yanto berjalan di atas platform tanah/rumput, melewati rumah, semak, pohon, batu, batang pohon tumbang, lubang/celah, dan genangan air. Tiga perlengkapan kuliah ditempatkan di beberapa bagian jalur. Gerbang kampus berada di ujung kanan.
- **HUD Bagian Atas:** Tiga ikon nyawa, counter perlengkapan `0/3`, tombol Pause. Indikator progres jarak bersifat opsional.
- **Kontrol Bagian Bawah:** Left dan Right di kiri bawah; Jump di kanan bawah. Tombol Pause berada di area atas.
- **Urutan tantangan yang disarankan:**
  1. Area awal: batu kecil sebagai pengenalan lompatan; tempatkan Buku Catatan tidak jauh setelahnya.
  2. Area tengah awal: batang pohon tumbang; tempatkan Kartu Mahasiswa setelah rintangan.
  3. Area tengah akhir: lubang/celah yang harus dilompati dan genangan air yang memperlambat gerak; tempatkan Map Tugas setelah area tantangan.
  4. Area akhir: jalur yang relatif aman menuju gerbang kampus.
- **Aturan Gameplay:**
  - Yanto bergerak ke kiri/kanan dan melompat menggunakan kontrol sentuh.
  - Saat Yanto menyentuh salah satu dari tiga collectible, objek dihilangkan, `CampusItemCount` bertambah satu, dan HUD diperbarui.
  - Setiap collectible hanya boleh dihitung sekali.
  - Batu dan batang pohon tumbang menjadi penghalang yang harus dilompati; pada konfigurasi dasar, keduanya tidak mengurangi nyawa.
  - Lubang/celah harus dilompati. Jika Yanto jatuh melewati batas bawah Layout, nyawa berkurang satu dan Yanto dikembalikan ke titik aman/awal yang ditetapkan.
  - Genangan air memperlambat gerak sementara sekitar 1,5 detik dan tidak mengurangi nyawa.
  - Rintangan tambahan seperti spike trap, ayam bergerak, peti kayu, atau jembatan rusak hanya dimasukkan jika empat rintangan utama sudah berfungsi.
  - Pemain memulai dengan `Lives = 3`. Jika menerima damage, gunakan jeda kebal sekitar 1,5 detik agar nyawa tidak berkurang berulang kali dalam satu kontak.
  - Jika `Lives = 0`, tampilkan Game Over Level 1.
  - Jika `CampusItemCount = 3` dan Yanto menyentuh Finish, tampilkan Level 1 Completed.
  - Jika Yanto menyentuh Finish sebelum item lengkap, tampilkan notifikasi: “Perlengkapan belum lengkap! Cari item yang tersisa.” Gameplay tetap berjalan.
- **Catatan UI:** Counter perlengkapan harus mudah terlihat. Tombol tidak boleh menutupi karakter, item, atau rintangan yang akan dihadapi.

### Layar 7 – Pause Menu Level 1

- **Tujuan:** Menghentikan permainan sementara.
- **Gambaran Visual:** Popup di tengah layar; gameplay di belakangnya berhenti.
- **Komponen UI:** PAUSED, Resume, Restart Level, Settings, Main Menu.
- **Interaksi:** Resume melanjutkan permainan; Restart mengatur `Lives = 3` dan `CampusItemCount = 0`; Settings membuka Settings Popup; Main Menu kembali ke Main Menu.

### Layar 8 – Game Over Level 1

- **Tujuan:** Memberi tahu pemain bahwa Yanto gagal menyelesaikan perjalanan ke kampus.
- **Gambaran Visual:** Yanto berhenti/terjatuh, layar meredup, dan panel Game Over muncul.
- **Teks Utama:** “GAME OVER”.
- **Teks Tambahan:** “Yanto belum berhasil mengumpulkan semua perlengkapan dan mencapai kampus. Coba lagi!”
- **Komponen UI:** Informasi item yang terkumpul (`x/3`), Retry, Main Menu.
- **Interaksi:** Retry mengulang Level 1 (`Lives = 3`, `CampusItemCount = 0`); Main Menu kembali ke Main Menu.

### Layar 9 – Level 1 Completed

- **Tujuan:** Memberikan umpan balik keberhasilan.
- **Gambaran Visual:** Yanto berdiri di depan gerbang kampus Uninu. Tiga ikon perlengkapan tampil sebagai sudah terkumpul.
- **Teks Utama:** “LEVEL COMPLETED!”.
- **Teks Tambahan:** “Yanto berhasil mengumpulkan semua perlengkapan dan tiba di kampus!”
- **Komponen UI:** Tiga ikon item, ringkasan nyawa tersisa, tombol Continue.
- **Interaksi:** Continue membuka Transisi Cerita (Layar 10).

---

## BAGIAN C – TRANSISI CERITA

### Layar 10 – Perjalanan Pulang

- **Tujuan:** Menghubungkan akhir Level 1 dengan suasana horor Level 2.
- **Gambaran Visual:** Panel/slide cerita: aktivitas kuliah selesai, langit berubah dari sore ke malam, Yanto berjalan pulang, lalu memilih jalan pintas melalui hutan.
- **Teks Narasi:**
  1. “Setelah menyelesaikan aktivitas kuliah, Yanto bersiap pulang. Hari mulai gelap, dan ia ingin segera sampai di rumah.”
  2. “Untuk mempersingkat perjalanan, Yanto memilih jalan pintas melewati hutan. Namun, semakin jauh ia berjalan, suasana di sekelilingnya semakin aneh...”
- **Komponen UI:** Ilustrasi, kotak narasi, tombol Continue.
- **Interaksi:** Continue berpindah ke `Layout_Level2` dan menampilkan Intro Level 2.

---

## BAGIAN D – LEVEL 2: TERSESAT DI DUNIA HANTU

### Layar 11 – Intro Level 2

- **Tujuan:** Memperkenalkan dunia hantu dan misi baru Yanto.
- **Gambaran Visual:** Overlay di atas `Layout_Level2`; Yanto berada di hutan gelap berkabut, dengan pepohonan mati, cahaya bulan, makam, dan siluet hantu di kejauhan.
- **Teks Cerita:** “Tempat ini bukan jalan biasa. Aku harus menemukan cara untuk keluar dari dunia ini!” — Yanto.
- **Teks Misi:** “Kumpulkan 3 Spirit Item dan temukan portal untuk kembali ke dunia nyata.”
- **Komponen UI:** Judul Level 2, cerita, misi, tombol Start.
- **Interaksi:** Start memulai gameplay (`Lives = 3`, `SpiritCount = 0`, `GameEnded = 0`).

### Layar 12 – Gameplay Level 2

- **Tujuan:** Menjadi area utama permainan Horror Adventure Platformer.
- **Gambaran Visual:** Hutan gelap, area pemakaman, reruntuhan, platform tanah/batu, hantu, jebakan spikes/lubang, tiga Spirit Item, dan portal di ujung level.
- **HUD Bagian Atas:** Tiga ikon nyawa, counter Spirit Item `0/3`, tombol Pause.
- **Kontrol Bagian Bawah:** Left dan Right di kiri bawah; Jump di kanan bawah.
- **Aturan Gameplay:**
  - Yanto bergerak ke kiri/kanan dan melompat menggunakan kontrol sentuh.
  - Sentuhan dengan hantu atau jebakan berbahaya mengurangi satu nyawa.
  - Setelah damage, jeda kebal sekitar 1,5 detik dan efek Flash dapat digunakan.
  - Jika Yanto jatuh melewati batas bawah Layout, kurangi satu nyawa dan kembalikan ke titik aman/awal yang ditentukan.
  - Portal tetap terkunci sebelum `SpiritCount = 3`.
  - `Lives = 0` menampilkan Game Over Level 2.
  - Menyentuh portal yang sudah terbuka menampilkan Ending / Victory.

### Layar 13 – Status Spirit Item dan Portal

- **Tujuan:** Memberikan umpan balik progres misi Level 2.
- **Keadaan 1 – Belum Lengkap (`SpiritCount < 3`):** Portal gelap/tertutup. Jika Yanto mendekat, tampilkan notifikasi: “Portal masih terkunci. Cari Spirit Item yang tersisa.”
- **Keadaan 2 – Lengkap (`SpiritCount = 3`):** Portal berubah bercahaya, disertai notifikasi: “Portal berhasil dibuka!”
- **Keadaan 3 – Memasuki Portal:** Yanto menyentuh portal terbuka; tampilkan efek transisi dan layar Ending / Victory.

### Layar 14 – Pause Menu Level 2

- **Tujuan:** Menghentikan permainan sementara.
- **Gambaran Visual:** Popup di tengah layar; gameplay dan pergerakan musuh berhenti.
- **Komponen UI:** PAUSED, Resume, Restart Level, Settings, Main Menu.
- **Interaksi:** Resume melanjutkan; Restart mengatur `Lives = 3` dan `SpiritCount = 0`; Settings membuka Settings Popup; Main Menu kembali ke Main Menu.

### Layar 15 – Game Over Level 2

- **Tujuan:** Memberi tahu pemain bahwa Yanto gagal menemukan jalan keluar.
- **Gambaran Visual:** Yanto terjatuh, layar meredup, dan panel Game Over muncul.
- **Teks Utama:** “GAME OVER”.
- **Teks Tambahan:** “Yanto belum berhasil menemukan jalan keluar.”
- **Komponen UI:** Retry dan Main Menu.
- **Interaksi:** Retry mengulang Level 2 (`Lives = 3`, `SpiritCount = 0`); Main Menu kembali ke Main Menu.

### Layar 16 – Ending / Victory

- **Tujuan:** Menampilkan penutup cerita saat Yanto berhasil keluar dari dunia hantu.
- **Gambaran Visual:** Yanto keluar dari portal dan kembali ke jalan dunia nyata saat langit mulai terang.
- **Teks Utama:** “YOU ESCAPED!”.
- **Teks Cerita:** “Akhirnya aku berhasil keluar dari tempat misterius itu. Perjalanan pulang yang seharusnya biasa saja berubah menjadi pengalaman yang tidak akan pernah kulupakan.” — Yanto.
- **Komponen UI:** Ilustrasi ending, informasi keberhasilan, Play Again, Main Menu, Credits (opsional).
- **Interaksi:** Play Again memulai ulang dari Intro Level 1 (`Lives = 3`, `CampusItemCount = 0`); Main Menu kembali ke Main Menu.

---

## 3. Standar Visual dan Tata Letak UI

**Level 1 – Pagi Hari:**
- Warna dominan hijau, biru langit cerah, cokelat tanah, dan warna rumah desa.
- Suasana santai dan penuh petualangan.
- Item kampus harus kontras dengan background dan mudah dikenali.
- HUD menampilkan tiga nyawa dan counter perlengkapan `0/3`.
- Platform menggunakan rumput hijau dan tanah cokelat yang konsisten dengan background desa.

**Level 2 – Malam / Dunia Hantu:**
- Warna dominan ungu gelap, biru malam, dan abu-abu kabut.
- Suasana misterius dan menegangkan.
- Spirit Item bercahaya ungu.
- Portal gelap sebelum `3/3` dan bercahaya setelah semua item terkumpul.

**Konsistensi UI:** font, bentuk tombol, ikon, posisi popup, dan gaya animasi dibuat konsisten. Perbedaan suasana diperlihatkan melalui palet warna dan ilustrasi masing-masing level.

**Aturan Interaksi:**
1. HUD diperbarui setiap kali nyawa atau item berubah.
2. Popup menghentikan gameplay di belakangnya.
3. Notifikasi item/portal muncul singkat dan menghilang otomatis.
4. Kondisi menang dan kalah hanya boleh dijalankan sekali.
5. Kontrol sentuh tidak menutupi area karakter dan rintangan.

## 4. Pemetaan Storyboard ke Construct 2

Seluruh 16 layar menggunakan empat Layout utama:

| Layar | Layout Construct 2 | Layer |
|---|---|---|
| 1 Main Menu; 3 Settings; 4 Exit | `Layout_MainMenu` | `Background`, `UI`, `Popup` |
| 2 How to Play | `Layout_HowToPlay` | `Background`, `UI` |
| 5 Intro Level 1 | `Layout_Level1` | `Background`, `Popup` |
| 6 Gameplay Level 1 | `Layout_Level1` | `Background`, `Game`, `HUD` |
| 7 Pause; 8 Game Over; 9 Completed; 10 Transisi | `Layout_Level1` | `Popup` |
| 11 Intro Level 2 | `Layout_Level2` | `Background`, `Popup` |
| 12 Gameplay Level 2; 13 Status Portal | `Layout_Level2` | `Background`, `Game`, `HUD`, `Popup` |
| 14 Pause; 15 Game Over; 16 Ending | `Layout_Level2` | `Popup` |

## 5. Kondisi Keberhasilan dan Kegagalan

- **Level 1 berhasil:** `CampusItemCount = 3` dan Yanto menyentuh `Finish`.
- **Level 1 gagal:** `Lives = 0` akibat jatuh ke lubang/celah atau hazard damage yang diaktifkan.
- **Level 2 berhasil:** `SpiritCount = 3`, portal terbuka, dan Yanto memasuki portal.
- **Level 2 gagal:** `Lives = 0` akibat hantu, jebakan, atau jatuh dari jalur.
- **Aturan pemicu:** gunakan `Trigger once while true` atau variabel `GameEnded` agar popup dan perubahan layout tidak dipicu berulang.
