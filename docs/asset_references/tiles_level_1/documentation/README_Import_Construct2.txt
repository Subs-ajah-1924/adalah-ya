JOURNEY TO THE UNINU — LEVEL 1 PLATFORM ASSETS (MATCHING BACKGROUND) v2 CLEAN

Perubahan & Perapihan pada v2:
1. Pembersihan total seluruh sisa potongan tidak sengaja pada 21 dari 23 PNG:
   - Menghapus label/header teks yang ikut terpotong ("Platforms", "Standalone", "Terrain Slopes", "Pit (Gap)", "Ground Sample (Tileable)", "Spike (Hazard)") dan garis abu-abu di bagian atas.
   - Menghapus irisan aset tetangga di pinggir kiri/kanan sprite.
2. Pemulihan otomatis (exact pixel stitch) pada 6 aset yang sebelumnya terpotong tepinya:
   - Floating_Platform_Small.png (sisi kanan dipulihkan utuh)
   - Platform_Flat_Long_B.png (sisi kiri dipulihkan utuh)
   - Gap_Platform_Right.png (sisi kanan dipulihkan utuh)
   - Prop_Rock_Cluster.png (sisi batu kanan dipulihkan utuh)
   - Prop_Fallen_Log.png (ujung batang & cabang kanan dipulihkan utuh)
   - Prop_Tree_Stump.png (akar kanan dipulihkan utuh)
3. Tight Crop (margin transparan 0px):
   - Seluruh sprite dipotong rapat tepat pada batas piksel objek agar langsung menempel rapi (snap) tanpa celah saat disusun berdampingan di Construct 2.

Cara Import ke Construct 2:
1. Import tiap PNG sebagai objek Sprite pada layer Game.
2. Beri behavior Solid untuk platform dan terrain yang bisa dipijak.
3. Atur Collision Polygon pada Sprite Image Editor:
   - Platform datar: bentuk persegi mengikuti permukaan rumput atas.
   - Tanjakan/turunan (Slopes): tambahkan titik poligon mengikuti kemiringan rumput.
   - Platform_With_Spikes: buat objek hitbox duri terpisah di atas rumput untuk event damage agar pemain tidak terkena damage dari sisi tanah bawah.
4. Jangan beri behavior Solid pada folder 04_Environment_Props (hanya dekorasi).
