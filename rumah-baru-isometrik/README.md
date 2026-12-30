# JUBIMAS: Rumah baru pertama anda (isometrik 3D, 10 saat)

- `JUBIMAS_rumah_baru_9x16.mp4`: TikTok / Reels, 1080x1920
- `JUBIMAS_rumah_baru_16x9.mp4`: YouTube / korporat, 1920x1080

| Masa | Babak | Teks |
|---|---|---|
| 0.0–1.2 | Bandar miniatur, nombor 1–5 | Rumah baru pertama anda |
| 1.2–2.6 | Papan klip, syiling, kalkulator | 1 Rancang kewangan: Semak DSR, CCRIS dan CTOS |
| 2.6–4.0 | Galeri JUBIMAS, tiga unit, pin | 2 Pilih rumah: Lawati galeri dan rumah contoh |
| 4.0–5.4 | Borang masuk bank, tanda lulus | 3 Mohon pinjaman: Hantar ke beberapa bank |
| 5.4–6.8 | Dokumen ditandatangani | 4 Tandatangan perjanjian: SPA dan perjanjian pinjaman |
| 6.8–8.2 | Rumah dibina, kunci emas | 5 Terima kunci: Rumah siap, kunci di tangan |
| 8.2–10 | Logo dan telefon | Membimbing setiap langkah ke rumah pertama anda |

Fail: `scene.py` (Blender/Cycles), `overlay.html` + `overlay.js` (teks), `audio.py` (muzik dan bunyi asli), `build.sh` (gabung).
Logo dan fon diambil dari `../kos-rumah-283k`.

Bina semula:

    pip install bpy==5.3.1 numpy
    python3 scene.py v kerja/v --scale .75 --spp 6
    python3 scene.py h kerja/h --scale .75 --spp 6
    ./build.sh kerja

Tukar teks sahaja: ubah `overlay.html`, padam `kerja/ov` dan `kerja/oh`, kemudian jalankan `build.sh`. Render 3D tidak perlu diulang.
