# Iklan: Rumah Teres 1 Tingkat, Kijal, Kemaman (RM283K)

Vertical 1080x1920 ad, 32 s, for Reels / TikTok / FB. Built from the 11 site photos, with original background music (tropical-house, 120 BPM; every scene change sits on a bar line).

**Status: version 2 (premium style) preview, waiting for approval before the HD render.**

- `preview_storyboard.png`: one key frame from each of the 12 scenes
- `preview_draft.mp4`: low-res draft (540x960) with music
- `ad.html`: all scenes and animations (`render(t)` draws the frame at time t)
- `music.py`: synthesizes the music (no samples, no credits)
- `prep.py`: upscales the photos into `assets/hd/` (not committed)

Scenes: 0-4 opening · 4-8 price RM283K · 8-10 porch · 10-12 living room · 12-16 3 bedrooms · 16-18 kitchen · 18-20 2 bathrooms · 20-22 surroundings · 22-24 Freehold · 24-26 strategic location · 26-32 Jubimas, price, phone.

Rebuild:

    python3 prep.py
    python3 music.py music.wav
    node render.js frames <frames_dir> 30 1      # HD (use 0.5 for a draft)
    ffmpeg -framerate 30 -i <frames_dir>/f_%05d.jpg -i music.wav -map 0:v -map 1:a \
      -c:v libx264 -crf 18 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k -shortest out.mp4

## Version 2: premium style (current)
- `preview_v2_storyboard.png`, `preview_v2_draft.mp4`: the previews to approve
- `ad_v2.html`: Playfair Display serif titles, champagne-gold line icons (no emoji), numbered lower thirds (01-06),
  mask text reveals, 0.5 s cross-dissolves, warm grade, vignette and film grain, light leak on the two musical hits
- `music_v2.py`: warm corporate piano with strings, soft half-time drums, bell melody, low impacts at 4 s, 24 s and 30 s
- Rebuild: `HTML=ad_v2.html node render.js frames <dir> 30 1` and `python3 music_v2.py music_v2.wav`, then the same ffmpeg line
- Fonts: Playfair Display and Inter (SIL OFL), from Fontsource
