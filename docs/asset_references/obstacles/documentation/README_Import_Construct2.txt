JOURNEY TO THE UNINU — LEVEL 1 OBSTACLES v0.6

Gaya visual: Cartoon 2D, warna cerah, outline bersih, tanah desa dan rumput hijau agar serasi dengan background serta platform Level 1.

ASET INDIVIDUAL:
01_Rocks: Rock_Cluster_Large, Rock_Cluster_Small.
02_Fallen_Logs: Fallen_Log_Large, Fallen_Log_Short.
03_Water_and_Mud: Water_Puddle, Mud_Puddle.
04_Spikes: Spike_Trap_Wood_Base, Spike_Trap_Rock_Base.
05_Wooden_Crates: Wooden_Crate_Large, Wooden_Crate_Small.
06_Chicken_Enemy: Chicken_Frame_01 sampai Chicken_Frame_04 (frame animasi sederhana).
07_Broken_Bridge: Broken_Bridge_Left, Broken_Bridge_Right.
08_Previews: Preview semua kategori.

SARAN IMPLEMENTASI CONSTRUCT 2:
- Batu, batang pohon, dan peti: gunakan Sprite; beri Solid jika objek harus menjadi penghalang yang tidak bisa ditembus, atau gunakan collision event jika pemain hanya perlu kehilangan HP/terpental.
- Water_Puddle/Mud_Puddle: gunakan Sprite dengan collision area; saat disentuh, dapat memperlambat gerakan Yanto sementara. Tidak harus Solid.
- Spike_Trap: gunakan Sprite dengan collision polygon mengikuti bagian runcing; saat disentuh, kurangi 1 HP dan aktifkan Flash/invincibility cooldown agar damage tidak berulang setiap tick.
- Chicken: empat PNG merupakan frame berurutan untuk animasi. Buat satu Sprite dan impor ke animation Walk, set speed sekitar 6–8 FPS sebagai titik awal; jika waktu terbatas, gunakan satu frame statis dahulu.
- Broken bridge: tempatkan bagian kiri dan kanan sebagai Sprite terpisah; buat celah di tengah dengan tidak memasang platform pada area tersebut. Platform harus memiliki Solid.
- Pit/lubang jalan tidak perlu file gambar khusus: cukup beri jarak antara dua platform agar ada gap yang bisa dijatuhi player.

PENTING:
- Semua file PNG dipotong dari concept sheet dan latar cream yang tersambung ke tepi crop dibuat transparan. Periksa tepi aset saat dibuka di editor game; jika ada halo tipis, atur collision polygon mengikuti bentuk objek, bukan seluruh kotak gambar.
- File PNG tidak menyimpan Behavior atau Collision Polygon Construct 2. Keduanya harus diatur setelah Sprite diimpor.
- Gunakan ukuran/scale yang sesuai dengan tinggi player Yanto dan jangan meregangkan proporsinya.
