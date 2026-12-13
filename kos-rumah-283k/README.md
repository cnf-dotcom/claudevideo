# #2 Harga rumah RM283K — kos tambahan

Vertical 1080x1920 video, 64 s, Malay voiceover ("Ashraf", ElevenLabs v4 via Creative Claw).

- `kos_rumah_RM283K.mp4` — final video
- `voiceover_ashraf.mp3` — voiceover track
- `slides.html` — the six animated slides
- `render_slides.js` — renders slide entrance animations to PNG frames (Playwright)
- `build.py` — builds per-slide clips, captions synced to word timings, progress bar, and muxes audio

Rebuild:
    node render_slides.js <frames_dir>
    python3 build.py <frames_dir> <work_dir>

Caption: Harga rumah tu baru permulaan 😅 Ini kos yang ramai pembeli rumah pertama terlepas pandang. Komen "KOS" untuk senarai penuh!

## Version 2: opening line on screen only, not spoken
- `kos_rumah_RM283K_v2.mp4`: final video, 57 s
- `voiceover_ashraf_v2.mp3` + `timings_v2.json`: voiceover and word timings
- `preview_v2_storyboard.png`: the approved preview
- Rebuild: `python3 build_v2.py <frames_dir> <work_dir>`

## Theme B: Tropika Segar (teal/yellow/coral, Montserrat)
- `kos_rumah_RM283K_v2_themeb.mp4`: version 2 in theme B, 57 s
- Rebuild: `node render_slides.js <frames_dir> b` then `THEME=b python3 build_v2.py <frames_dir> <work_dir>`
- Theme A (purple neon, Poppins) is also available: use `a` / `THEME=a`
