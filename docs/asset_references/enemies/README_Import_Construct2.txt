RUTE KAMPUS: JALAN PULANG — GHOST ENEMY ASSETS v2

Jenis musuh:
1. Kuntilanak — musuh melayang/ambush.
2. Pocong — musuh melayang dengan dash.
3. Tuyul — musuh kecil yang berjalan/mengejar.
4. Hantu Api — musuh terbang cepat.

Setiap folder musuh berisi folder animasi. Setiap folder animasi berisi PNG individual (frame 01, 02, dst.) dan satu PNG sprite sheet horizontal.
Semua frame animasi: 256 x 256 px, PNG RGBA dengan background transparan.

Animasi yang tersedia dari sumber:
- Kuntilanak: Idle, Attack, Hurt, Death.
- Pocong: Idle, Move, Hurt, Death.
- Tuyul: Idle, Move, Attack, Hurt, Death.
- Hantu Api: Idle, Move, Hurt, Death.

Tambahan hazard: Skull Spikes, Grave Hands, dan Ghost Wisps.

Saran Construct 2:
- Import sprite sheet atau frame individual ke Animation Editor pada Sprite masing-masing musuh.
- Loop: Idle dan Move. Non-loop: Attack, Hurt, Death.
- Gunakan Sine untuk musuh melayang; gunakan gerakan event/custom behavior untuk Pocong dan Tuyul.
- Gunakan collision polygon mengikuti tubuh musuh, bukan area transparan.
- Untuk serangan, gunakan boolean AttackActive/HasHit agar damage hanya dihitung satu kali per siklus serangan.

Catatan: Frame dipisahkan berdasarkan siluet alpha komponen dari lembar sumber, kemudian dinormalisasi ke sel 256x256. Periksa kontinuitas frame dan posisi origin di Construct 2 sebelum final build.
