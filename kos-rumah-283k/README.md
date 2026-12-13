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
