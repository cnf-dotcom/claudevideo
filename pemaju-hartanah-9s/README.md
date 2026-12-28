# Pemaju hartanah: 9 s 3D explainer intro

Vertical 1080x1920, 30 fps, 9 s, Malay female voice-over. The terrace house is modelled in 3D from the client's photo.

Script: "Hi semua! Kami ingin jelaskan satu perkara. Kami merupakan pemaju hartanah."

- `pemaju_hartanah_9s_logo.mp4`: final video with the Jubimas logo
- `pemaju_hartanah_9s.mp4`: version without the logo
- `scene.py`: Blender/Cycles scene, animation timeline and render
- `compose.py`: turquoise radial background, glowing circles, audio mix, encode
- `voiceover.py`: voice-over (edge-tts, ms-MY-YasminNeural); `audio/` holds the takes used
- Music and sound effects: HeyGen audio catalogue

Rebuild (Python 3.13, `pip install bpy pillow numpy edge-tts`, plus ffmpeg):

    python scene.py FRAMES 0 270 1 100 10
    python compose.py FRAMES pemaju_hartanah_9s_logo.mp4
