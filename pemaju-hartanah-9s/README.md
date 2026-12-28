# Pemaju hartanah: 9 s 3D explainer intro

Vertical 1080x1920, 30 fps, 9 s, Malay voice-over. The terrace house is modelled in 3D from the client's photo.

Script: "Hi semua! Kami ingin jelaskan satu perkara. Kami merupakan pemaju hartanah."

- `pemaju_hartanah_9s_lelaki.mp4`: latest version, male voice, small logo at top centre
- `pemaju_hartanah_9s_logo.mp4`: female voice, logo under the platform
- `pemaju_hartanah_9s.mp4`: female voice, no logo
- `scene2_kunci_harga_tapak.mp4`: scene 2 (7 s), one house with golden key, green checkmark and price tag, male voice.
  Script: "Kami menjual rumah baharu terus daripada pemaju, dengan harga tapak!"
- `scene3_bukan_ejen_terus_pemaju.mp4`: scene 3 (8.5 s), negotiator and agent icons get a red X, then developer building -> green arrow -> homebuyer.
  Script: "Kami bukan REN dan bukan ejen hartanah. Anda berurusan terus dengan pihak pemaju."
- `scene4_hubungi_kami.mp4`: scene 4, closing (8 s), zoom in on the house; smartphone, message icon and golden key pop in, then "SELAMAT DATANG" and confetti.
  Script: "Kalau anda sedang mencari rumah baharu, hubungi kami untuk maklumat lanjut!"
- `jubimas_penuh_32s.mp4`: all four scenes joined (32.5 s), with one continuous background, logo and music
- `jubimas_gabungan_16s.mp4`: scenes 1 and 2 joined, with one continuous background, logo and music
- `kit.py`: shared Blender/Cycles kit (materials, house, props, pop-up animation, signs, lights, render)
- `scene.py`, `scene2.py`, `scene3.py`, `scene4.py`: layout and timeline of each scene
- `compose.py`: turquoise background, glowing circles, logo, audio mix, encode (settings per scene at the top)
- `voiceover.py`: voice-over (edge-tts, ms-MY-OsmanNeural; the female takes used ms-MY-YasminNeural); `audio/` holds the takes used
- `audio/voiceover_osman_timed.wav`: scene 1 male take with its three sentences moved onto the animation cues
- Music and sound effects: HeyGen audio catalogue

Rebuild (Python 3.13, `pip install bpy pillow numpy edge-tts`, plus ffmpeg):

    python scene.py FRAMES1 0 270 1 100 10 && python compose.py 1 FRAMES1 pemaju_hartanah_9s_lelaki.mp4
    python scene2.py FRAMES2 0 210 1 100 10 && python compose.py 2 FRAMES2 scene2_kunci_harga_tapak.mp4
    python scene3.py FRAMES3 0 255 1 100 10 && python compose.py 3 FRAMES3 scene3_bukan_ejen_terus_pemaju.mp4
    python scene4.py FRAMES4 0 240 1 100 10 && python compose.py 4 FRAMES4 scene4_hubungi_kami.mp4
    python compose.py 1+2 FRAMES1,FRAMES2 jubimas_gabungan_16s.mp4
    python compose.py 1+2+3+4 FRAMES1,FRAMES2,FRAMES3,FRAMES4 jubimas_penuh_32s.mp4
