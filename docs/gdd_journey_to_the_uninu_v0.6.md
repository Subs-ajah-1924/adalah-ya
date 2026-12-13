# GAME DESIGN DOCUMENT (GDD)

## Journey To The Uninu

**Versi:** 0.6 — Penyatuan Mekanik Platformer dan Penambahan Objektif Perlengkapan Kampus  
**Status:** Acuan desain terbaru; menggantikan GDD versi 0.5  
**Genre:** 2D Adventure Platformer (Daytime Adventure + Horror Adventure)  
**Platform:** Mobile (Android / HTML5 Mobile)  
**Game Engine:** Construct 2  
**Orientasi:** Landscape 16:9  
**Karakter utama:** Yanto

---

## 1. Konsep Game

**Journey To The Uninu** adalah game 2D tentang perjalanan seorang mahasiswa bernama **Yanto**. Game terdiri dari dua level yang menggunakan dasar mekanik yang sama, yaitu **Adventure Platformer**: bergerak ke kiri, bergerak ke kanan, dan melompat.

Walaupun kontrol dasarnya sama, kedua level memiliki tujuan, suasana, dan tantangan yang berbeda:

- **Level 1 – Perjalanan Menuju Kampus:** petualangan siang/pagi dengan suasana desa yang cerah. Yanto harus mengambil kembali tiga perlengkapan kuliah yang terjatuh dari tasnya, melewati rintangan lingkungan, lalu mencapai gerbang kampus.
- **Level 2 – Tersesat di Dunia Hantu:** petualangan horor pada malam hari. Yanto harus menghindari hantu dan jebakan, mengumpulkan tiga Spirit Item, membuka portal, lalu memasuki portal untuk kembali ke dunia nyata.

Penyatuan mekanik ini dilakukan agar pengembangan lebih sederhana dan stabil di Construct 2. Identitas kedua level tetap dibedakan melalui lingkungan, collectible, rintangan, suasana audio, dan objektif.

## 2. Latar Belakang Cerita

Pada pagi hari, Yanto berjalan kaki menuju kampus Uninu. Karena terburu-buru, tas ranselnya tidak tertutup dengan benar. Tiga perlengkapan kuliahnya terjatuh di sepanjang jalan desa: **buku catatan, kartu mahasiswa, dan map tugas**.

Yanto harus menelusuri jalan desa, menghindari batu, batang pohon tumbang, lubang, serta genangan air, dan mengambil kembali ketiga perlengkapan tersebut sebelum tiba di kampus. Setelah semua perlengkapan terkumpul, ia dapat menyelesaikan perjalanan dengan mencapai gerbang kampus.

Setelah menyelesaikan aktivitas kuliah, Yanto berjalan pulang ketika hari mulai senja. Untuk mempersingkat perjalanan, ia memilih jalan pintas melewati hutan. Namun, semakin jauh ia berjalan, suasana semakin aneh dan ia tanpa sadar memasuki dunia hantu.

Untuk kembali ke dunia nyata, Yanto harus menjelajahi hutan gelap dan area pemakaman, menghindari hantu serta jebakan, dan mengumpulkan **3 Spirit Item** untuk membuka portal keluar.

## 3. Tujuan Utama Game

**Level 1:** Mengumpulkan tiga perlengkapan kuliah—buku catatan, kartu mahasiswa, dan map tugas—kemudian mencapai gerbang kampus Uninu.

**Level 2:** Mengumpulkan tiga Spirit Item, membuka portal, dan memasuki portal untuk kembali ke dunia nyata.

Pemain memiliki tiga nyawa pada setiap level. Nyawa Level 2 di-reset menjadi tiga ketika Level 2 dimulai.

## 4. Karakter dan Objek Utama

### 4.1 Karakter Utama – Yanto

Yanto adalah mahasiswa laki-laki dengan rambut pendek agak berantakan, hoodie merah marun, celana jeans hitam, sneakers putih, dan tas ransel. Yanto menjadi karakter yang dapat dimainkan pada kedua level.

Animasi yang digunakan:
- `Idle`: berdiri saat tidak bergerak.
- `Walk`: berjalan ke kiri atau kanan.
- `Jump`: melompat.
- `Hurt`: terkena rintangan atau musuh.
- `Death`: animasi kalah/jatuh jika tersedia. Jika tidak tersedia, kondisi Game Over tetap ditampilkan melalui UI.

### 4.2 Objek Level 1 – Perlengkapan Kampus

| Objek | Fungsi |
|---|---|
| Buku Catatan (`Collectible_Notebook`) | Perlengkapan pertama; menambah CampusItemCount satu kali. |
| Kartu Mahasiswa (`Collectible_Student_ID`) | Perlengkapan kedua; menambah CampusItemCount satu kali. |
| Map Tugas (`Collectible_Assignment_Folder`) | Perlengkapan ketiga; menambah CampusItemCount satu kali. |
| Gerbang Kampus (`Finish`) | Tujuan akhir; hanya menyelesaikan level jika ketiga item sudah dikumpulkan. |

### 4.3 Rintangan Level 1

**Rintangan utama untuk versi pertama:**

| Rintangan | Perilaku / Tantangan | Efek terhadap pemain |
|---|---|---|
| Batu besar | Menghalangi jalur; Yanto harus melompatinya. | Tidak mengurangi nyawa pada konfigurasi dasar; berfungsi sebagai penghalang fisik. |
| Batang pohon tumbang | Melintang di jalur; Yanto harus melompatinya. | Tidak mengurangi nyawa pada konfigurasi dasar; berfungsi sebagai penghalang fisik. |
| Lubang / celah jalan | Memutus platform; pemain harus melompat melewatinya. | Jika jatuh, kurangi satu nyawa lalu kembalikan Yanto ke titik aman/awal yang ditentukan. |
| Genangan air / lumpur | Area licin/basah pada permukaan jalur. | Memperlambat gerakan Yanto sementara, sekitar 1,5 detik pada pengaturan awal; tidak mengurangi nyawa. |

**Rintangan tambahan (opsional, hanya jika fitur utama sudah stabil):**
- `Spike Trap`: jebakan yang mengurangi satu nyawa saat disentuh; gunakan jeda kebal agar damage tidak berulang.
- `Ayam Menyeberang`: objek bergerak bolak-balik; tabrakan dapat mengurangi satu nyawa. Ini merupakan fitur tambahan karena memerlukan logika gerakan musuh.
- `Peti Kayu`: penghalang statis yang harus dilompati.
- `Jembatan Rusak`: beberapa platform dipisahkan oleh celah; tantangannya adalah melompat dengan waktu yang tepat.

Rintangan opsional tidak wajib ada pada build pertama. Jangan menambahkan semuanya sebelum empat rintangan utama berhasil diuji.

### 4.4 Objek Level 2

- **Musuh Hantu:** makhluk misterius yang menjadi ancaman dan harus dihindari.
- **Jebakan (`Spikes` / lubang):** rintangan berbahaya yang harus dihindari atau dilompati.
- **Spirit Item:** tiga benda roh yang harus dikumpulkan untuk membuka portal.
- **Portal:** tujuan akhir Level 2; hanya aktif setelah seluruh Spirit Item terkumpul.

### 4.5 Aset Kendaraan dari Versi Sebelumnya

Aset motor dan pengendara dari versi sebelumnya tetap disimpan sebagai aset cadangan/arsip. Motor **tidak digunakan sebagai mekanik gameplay pada versi 0.6**. Aset tersebut hanya boleh dipakai sebagai dekorasi atau ilustrasi cerita jika diperlukan dan tidak menimbulkan ketidaksesuaian cerita.

## 5. Rancangan Level

### 5.1 Level 1 – Perjalanan Menuju Kampus

- **Genre:** Casual Adventure Platformer.
- **Waktu:** pagi hari.
- **Lingkungan:** jalan desa, rumah warga, pepohonan, semak, platform tanah/rumput, bebatuan, dan gerbang kampus Uninu.
- **Gameplay:** Yanto berjalan kaki dari kiri ke kanan. Pemain menjelajahi jalur, melompati rintangan, mengambil tiga perlengkapan kuliah, lalu mencapai gerbang kampus.

**Kontrol:**
- `Left`: menggerakkan Yanto ke kiri.
- `Right`: menggerakkan Yanto ke kanan.
- `Jump`: membuat Yanto melompat.
- `Pause`: menghentikan permainan sementara.

**Objektif dan aturan collectible:**
1. Kumpulkan Buku Catatan.
2. Kumpulkan Kartu Mahasiswa.
3. Kumpulkan Map Tugas.
4. Setelah HUD menunjukkan `3/3`, capai Gerbang Kampus.
5. Setiap collectible hanya dihitung satu kali. Saat Yanto menyentuh item, objek dihilangkan/dihancurkan, `CampusItemCount` bertambah satu, dan counter HUD diperbarui.
6. Jika Yanto menyentuh gerbang sebelum item lengkap, tampilkan pesan: **“Perlengkapan belum lengkap! Cari item yang tersisa.”** Gameplay tetap berjalan dan gerbang belum menyelesaikan level.

**Aturan nyawa dan damage:**
- Yanto memulai Level 1 dengan `Lives = 3`.
- Jatuh ke lubang/celah hingga melewati batas bawah layout mengurangi satu nyawa.
- Jika rintangan tambahan Spike Trap diaktifkan, menyentuhnya mengurangi satu nyawa.
- Setelah terkena damage, aktifkan jeda kebal sementara sekitar 1,5 detik dan efek `Flash` jika tersedia.
- Setelah jatuh, kembalikan Yanto ke posisi aman yang telah ditentukan (untuk versi sederhana, gunakan titik respawn awal atau platform aman terdekat).
- Batu dan batang pohon pada konfigurasi dasar menjadi penghalang yang harus dilompati; keduanya tidak otomatis mengurangi nyawa.
- Genangan air memperlambat gerakan sekitar 1,5 detik dan tidak mengurangi nyawa.
- `Lives = 0` menampilkan Game Over Level 1.

**Kondisi berhasil:** `CampusItemCount = 3` dan Yanto menyentuh objek `Finish` di gerbang kampus.

**HUD Level 1:**
- Indikator nyawa (`Lives`, maksimum tiga).
- Counter perlengkapan kampus (`CampusItemCount`, format `0/3`).
- Tombol Left, Right, Jump, dan Pause.
- Indikator progres perjalanan bersifat opsional.

### 5.2 Level 2 – Tersesat di Dunia Hantu

- **Genre:** Horror Adventure Platformer.
- **Waktu:** malam hari.
- **Lingkungan:** hutan gelap, pemakaman, kabut, reruntuhan, cahaya bulan, platform tanah/batu, dan portal.
- **Gameplay:** Yanto berjalan kaki menjelajahi platform, melompati jebakan, menghindari hantu, mengumpulkan tiga Spirit Item, dan memasuki portal.

**Kontrol:**
- `Left`: bergerak ke kiri.
- `Right`: bergerak ke kanan.
- `Jump`: melompat.
- `Pause`: menghentikan permainan sementara.

**Aturan nyawa dan damage:**
- Saat Level 2 dimulai atau di-restart, `Lives` di-reset menjadi `3` dan `SpiritCount` menjadi `0`.
- Sentuhan dengan hantu atau jebakan berbahaya mengurangi satu nyawa.
- Setelah terkena damage, aktifkan jeda kebal sekitar 1,5 detik dan efek `Flash` jika tersedia.
- Jika Yanto jatuh melewati batas bawah layout, kurangi satu nyawa dan kembalikan ke titik aman/awal yang ditentukan.
- `Lives = 0` menampilkan Game Over Level 2.

**Objektif:**
1. Kumpulkan `3/3 Spirit Item`.
2. Setelah `SpiritCount = TargetSpirit`, ubah tampilan portal menjadi terbuka/bercahaya.
3. Yanto harus menyentuh portal yang sudah terbuka untuk menampilkan Ending / Victory.

**HUD Level 2:** indikator tiga nyawa, counter Spirit Item (`0/3`), tombol Left, Right, Jump, dan Pause.

**Fitur opsional Level 2:** Flashlight, Ghost Chase, Hidden Path, Checkpoint, serta petunjuk cerita selama eksplorasi. Tidak wajib untuk build pertama.

## 6. Rancangan UI dan UX

| Halaman / Komponen | Fungsi |
|---|---|
| Main Menu | Halaman utama berisi judul `Journey To The Uninu`, tombol Play, How to Play, Settings, dan Exit (opsional sesuai platform). Ilustrasi utama menampilkan Yanto berjalan membawa tas. |
| How to Play | Menampilkan kontrol dan objektif kedua level melalui tab. Level 1 menjelaskan tiga perlengkapan kampus dan rintangan desa; Level 2 menjelaskan hantu, jebakan, Spirit Item, dan portal. |
| Settings Popup | Mengatur Music ON/OFF dan SFX ON/OFF; dapat dibuka dari Main Menu maupun Pause Menu. |
| Exit Confirmation | Popup konfirmasi keluar; opsional dan bergantung pada platform ekspor. |
| HUD Level 1 | Tiga nyawa, counter perlengkapan `0/3`, tombol Left/Right/Jump/Pause. |
| HUD Level 2 | Tiga nyawa, counter Spirit Item `0/3`, tombol Left/Right/Jump/Pause. |
| Pause Menu | Resume, Restart Level, Settings, dan Main Menu. |
| Game Over | Menjelaskan kegagalan; menyediakan Retry dan Main Menu. |
| Level 1 Completed | Menampilkan tiga perlengkapan terkumpul dan keberhasilan Yanto mencapai kampus; tombol Continue. |
| Transisi Cerita | Narasi Yanto pulang setelah kuliah dan memasuki jalan pintas hutan. |
| Ending / Victory | Menampilkan keberhasilan Yanto keluar dari dunia hantu; Play Again dan Main Menu. Credits opsional. |

**Prinsip UI/UX:**
1. Kontrol sentuh berada di sisi bawah layar dan berukuran nyaman untuk ibu jari.
2. Tombol tidak boleh menutupi Yanto, collectible, atau rintangan yang perlu dilihat pemain.
3. Counter item harus selalu mudah dibaca dan diperbarui setelah collectible diambil.
4. Popup menghentikan gameplay di belakangnya.
5. Tombol memberikan umpan balik visual; SFX dapat ditambahkan jika waktu memungkinkan.
6. Kondisi menang/kalah hanya dieksekusi satu kali.

## 7. Alur Permainan

`Main Menu → How to Play (opsional) → Intro Level 1 → Gameplay Level 1 → Level 1 Completed → Transisi Cerita → Intro Level 2 → Gameplay Level 2 → Ending / Victory`

1. Pemain membuka game dan masuk ke Main Menu.
2. Pemain dapat membuka How to Play atau langsung menekan Play.
3. Intro Level 1 memperkenalkan perjalanan Yanto dan misi mengumpulkan tiga perlengkapan kampus.
4. Pemain menyelesaikan Level 1 dengan mengumpulkan ketiga item dan mencapai gerbang kampus.
5. Level 1 Completed menampilkan keberhasilan; Continue membuka Transisi Cerita.
6. Dalam transisi, Yanto menyelesaikan kuliah dan berjalan pulang saat senja/malam. Ia mengambil jalan pintas melalui hutan.
7. Intro Level 2 memperkenalkan dunia hantu dan misi mengumpulkan tiga Spirit Item.
8. Setelah `SpiritCount = 3`, portal terbuka. Pemain memasuki portal untuk menampilkan Ending / Victory.
9. Jika `Lives = 0` pada salah satu level, tampilkan Game Over untuk level tersebut dengan opsi Retry atau Main Menu.

## 8. Variabel dan Sistem Permainan (Construct 2)

Global Variable Construct 2 menggunakan tipe Number atau Text. Status ON/OFF disimpan sebagai Number (`1` = ON, `0` = OFF).

| Nama Variabel | Cakupan / Tipe | Nilai Awal | Fungsi |
|---|---|---:|---|
| `Lives` | Global Number | 3 | Nyawa Yanto; di-reset ke 3 saat memulai/restart setiap level. |
| `CampusItemCount` | Global Number | 0 | Jumlah perlengkapan kampus yang sudah dikumpulkan di Level 1 (`0–3`). |
| `TargetCampusItems` | Global Number | 3 | Jumlah perlengkapan wajib Level 1. |
| `SpiritCount` | Global Number | 0 | Jumlah Spirit Item yang sudah dikumpulkan di Level 2 (`0–3`). |
| `TargetSpirit` | Global Number | 3 | Jumlah Spirit Item wajib Level 2. |
| `CurrentLevel` | Global Number | 1 | Penanda level aktif (`1` atau `2`). |
| `MusicOn` | Global Number | 1 | Status musik latar. |
| `SFXOn` | Global Number | 1 | Status efek suara. |
| `IsPaused` | Global Number | 0 | Status pause (`1` aktif, `0` normal). |
| `GameEnded` | Global Number | 0 | Mencegah kondisi menang/kalah dieksekusi berulang. |
| `IsInvulnerable` | Global Number atau Instance Boolean/Number pada Player | 0 | Menandai jeda kebal setelah menerima damage. |
| `SlowTimer` | Instance Number pada Player (opsional) | 0 | Menghitung durasi perlambatan setelah terkena genangan. |

**Catatan implementasi:** gunakan satu variabel yang konsisten untuk setiap fungsi; jangan membuat nama alternatif yang berbeda di Event Sheet. Setiap collectible harus dihancurkan/dinonaktifkan setelah diambil agar tidak dihitung dua kali.

## 9. Audio dan Efek Visual

**Level 1:** BGM ceria bernuansa pagi/desa. SFX opsional: mengambil item, melompat/mendarat, terkena rintangan, dan genangan air. Efek visual: animasi Idle/Walk/Jump, efek Flash ketika menerima damage, serta efek singkat saat item diambil.

**Level 2:** BGM misterius/menegangkan. SFX opsional: langkah kaki, lompatan, suara hantu, mengambil Spirit Item, dan portal terbuka. Efek visual: Flash ketika menerima damage, kabut, cahaya Spirit Item, dan portal yang berubah ketika terbuka.

Jika waktu terbatas, prioritaskan gameplay dan UI yang berfungsi sebelum menambahkan seluruh audio dan efek.

## 10. Rencana Implementasi Construct 2

Gunakan empat Layout utama:

1. `Layout_MainMenu` — Layer: `Background`, `UI`, `Popup`.
2. `Layout_HowToPlay` — Layer: `Background`, `UI`.
3. `Layout_Level1` — Layer: `Background`, `Game`, `HUD`, `Popup`.
4. `Layout_Level2` — Layer: `Background`, `Game`, `HUD`, `Popup`.

Gunakan Event Sheet:
- `ES_MainMenu`: navigasi Main Menu dan How to Play.
- `ES_Level1`: Platform control, collectible kampus, rintangan, nyawa, gerbang Finish, dan Level Complete.
- `ES_Level2`: Platform control, musuh, jebakan, Spirit Item, portal, dan Ending.
- `ES_UI`: Pause, Settings, HUD bersama, serta popup yang digunakan lintas layout.

**Dasar implementasi gerakan:** gunakan Behavior `Platform` pada Yanto. Untuk kontrol mobile, tambahkan objek `Touch`, nonaktifkan Default controls pada Platform Behavior, lalu gunakan aksi `Simulate control` untuk Left, Right, dan Jump. Gunakan objek `Solid` pada platform/terrain yang menjadi pijakan.

**Kamera:** gunakan `Scroll To` pada Yanto di layout side-scrolling. HUD dan Popup ditempatkan pada layer dengan Parallax `0,0` agar tetap di posisi layar.

**Ukuran project:** target tampilan tetap Landscape 16:9. Layout Level 1 yang sedang digunakan pada project Construct 2 adalah area dunia horizontal `5000 × 480`; ukuran Window/viewport merupakan pengaturan terpisah. Jangan menyamakan panjang dunia dengan ukuran layar. Ukuran Layout Level 2 dapat disesuaikan dengan panjang area platformer yang dibangun.

## 11. Prioritas Pengembangan

### Prioritas Wajib – Build Pertama
1. Main Menu sederhana dan navigasi Play.
2. Level 1: Yanto dapat berjalan dan melompat; terrain Solid; tiga collectible; counter `0/3`; empat rintangan utama; gerbang Finish hanya aktif jika `3/3`; HP dan Game Over.
3. Level 2: Yanto dapat berjalan dan melompat; platform; minimal satu jenis hantu atau hazard; tiga Spirit Item; portal; HP dan Game Over.
4. Intro sederhana, Pause/Resume, Level 1 Completed, Transisi Cerita, dan Ending.
5. HUD yang jelas dan kontrol mobile berfungsi.

### Rintangan Level 1 – Prioritas
- **Wajib/utama:** batu, batang pohon tumbang, lubang/celah, genangan air.
- **Tambahan jika waktu cukup:** spike trap, ayam yang bergerak, peti kayu, jembatan rusak.

### Pengembangan Opsional
- Settings Music/SFX penuh, animasi LiteTween pada seluruh tombol, efek partikel, checkpoint, variasi musuh, flashlight, Ghost Chase, Hidden Path, Credits, serta indikator progres lanjutan.

## 12. Target Akhir Proyek

**Journey To The Uninu** diharapkan menjadi game mobile 2D dengan dua level platformer yang memiliki kontrol dasar serupa tetapi objektif dan suasana berbeda. Level 1 menantang pemain mengumpulkan perlengkapan kuliah dan melewati rintangan desa; Level 2 menantang pemain bertahan di dunia hantu, mengumpulkan Spirit Item, dan menemukan portal. Keberhasilan proyek dinilai dari gameplay yang benar-benar dapat dimainkan, objektif yang jelas, kontrol mobile yang responsif, serta UI/HUD dan alur menang/kalah yang berfungsi.
