# Pemaju hartanah: 3D marketing video (clip 1 of 4)

Vertical 1080x1920, 30 fps, 10 s per clip. All clips share one 3D world, background, voice and palette.

- `scene.py`: Blender (bpy) scene and animation; houses follow the developer's reference photo
- `overlay.html` + `composite.js`: blue background, titles and word-synced Malay subtitles (Playwright)
- `mux.sh`: voice-over, ducked music and final encode
- `clip1/timing.json`: camera, cues, titles and subtitles
- `clip1/voiceover.wav`: Malay female voice (Chatterbox Multilingual, `ms`)

Rebuild:

    python scene.py F3D --clip clip1/timing.json --frames 0-299 --size 900x1600 --spp 16
    node composite.js clip1 F3D JPG
    ./mux.sh JPG clip1/voiceover.wav MUSIC.wav clip1/clip1_pengenalan_pemaju.mp4 10 250

Clip 2 ("Bukan Ejen") uses `scene2.py`, which starts on clip 1's last frame, with `clip2/timing.json` and `clip2/voiceover.wav` (voice delay 150 ms; "REN" is spoken as one word).
`voice.py` generates and transcribes takes of the shared soft, relaxed voice (seed 11); `soften.sh` warms the tone and sets the tempo (1.07 for clip 2, 1 for the rest). Clip 1 is generated with "Hai semua!" so the greeting is pronounced correctly, while the subtitle reads "Hi semua!".

Clip 3 ("Harga Pemaju") uses `scene3.py` with `clip3/timing.json` and `clip3/voiceover.wav` (voice delay 600 ms). Pass `10*(clip-1)` as the last `mux.sh` argument so the music stays continuous. Render frames 24-44 again with `LZ=0.9` and cross-fade frames 36-44 into the normal render; otherwise the growing lawn covers the porch floor.

Clip 4 ("Hubungi Kami") uses `scene4.py` with `clip4/timing.json` and `clip4/voiceover.wav` (voice delay 800 ms).

`pemaju_hartanah_gabungan_40s.mp4` is all four clips joined with `join.sh`.

The Jubimas logo (`assets/jubimas_logo.png`) sits without a background at the top centre of every clip; `logo_in` in `clip1/timing.json` sets when it pops in.
