# JUBIMAS: Rumah baru pertama anda (isometrik 3D)

Versi 20 saat (kod semasa):
- `JUBIMAS_rumah_baru_20s_9x16.mp4`: TikTok / Reels, 1080x1920
- `JUBIMAS_rumah_baru_20s_16x9.mp4`: YouTube / korporat, 1920x1080

Versi 10 saat (kod dalam sejarah git, commit "Add final 16:9 video"):
- `JUBIMAS_rumah_baru_9x16.mp4`, `JUBIMAS_rumah_baru_16x9.mp4`

| Masa | Babak | Teks |
|---|---|---|
| 0.0–2.2 | Bandar miniatur, nombor 1–5 | Rumah baru pertama anda |
| 2.2–5.0 | Papan klip, syiling, kalkulator | 1 Rancang kewangan: Semak DSR, CCRIS dan CTOS. Sediakan dokumen pendapatan |
| 5.0–7.8 | Galeri JUBIMAS, tiga unit, pin | 2 Pilih rumah: Lawati galeri dan rumah contoh. Pilih unit yang sesuai bajet |
| 7.8–10.6 | Borang masuk bank, tanda lulus | 3 Mohon pinjaman: Hantar ke beberapa bank. Tunggu penilaian dan kelulusan |
| 10.6–13.4 | Dokumen ditandatangani | 4 Tandatangan perjanjian: SPA dan perjanjian pinjaman. Disemak bersama peguam |
| 13.4–17.6 | Rumah dibina, kunci emas | 5 Terima kunci: Bank bayar ikut peringkat binaan. Rumah siap, kunci di tangan |
| 17.6–20 | Logo JUBIMAS | Membimbing setiap langkah ke rumah pertama anda |

Fail: `scene.py` (Blender/Cycles), `overlay.html` + `overlay.js` (teks), `audio.py` (muzik dan bunyi asli), `build.sh` (gabung).
Logo dan fon diambil dari `../kos-rumah-283k`.

Bina semula:

    pip install bpy==5.3.1 numpy
    python3 scene.py v kerja/v --scale .75 --spp 6
    python3 scene.py h kerja/h --scale .75 --spp 6
    ./build.sh kerja

Tukar teks sahaja: ubah `overlay.html`, padam `kerja/ov` dan `kerja/oh`, kemudian jalankan `build.sh`. Render 3D tidak perlu diulang.
