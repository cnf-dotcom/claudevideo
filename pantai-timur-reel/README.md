# Pantai Timur reel (8 s, 9:16)

Hook: "Semua orang cakap pasal hartanah KL. Tapi dah tengok Pantai Timur?"
No host. Malay voiceover, word-highlighted subtitles, and the title "KENAPA PANTAI TIMUR?" from the word "Pantai" to the end.

- `pantai-timur-reel-8s.mp4`: the final video (1080x1920, 30 fps, 8.0 s)
- `credits.txt`: photo credits (CC BY / CC BY-SA). Paste them into the post caption.
- `voiceover_dewi.wav`: HeyGen Voice "Dewi", language ms, "KL" set to be read as "kay el"
- `render.py`: draws the frames (Ken Burns, title, subtitles) with Pillow and encodes them with ffmpeg. `python3 render.py 3.8` renders a still at that time.
- `img/`: the source photos from Wikimedia Commons, with `meta.json` (author, license, page)

The sound mix (voiceover delayed 0.4 s, whooshes, title impact, loudnorm -14 LUFS) was made with ffmpeg and muxed onto `frames.mp4`.
