# Intro: 5 Langkah Membeli Rumah Pertama

`intro_5_langkah_jubimas.mp4`: 1080x1920, 24 fps, 6.7 s. Text is synced to the speech; the "5" sits behind the speaker.

- `intro.html`: layout and animation (word times are in the script)
- `matte.py`: cuts out the speaker with Robust Video Matting (`rvm_mobilenetv3_fp32.onnx`, saved as `rvm.onnx`)
- `sfx.py`: synthesised sound effects
- `render.js`, `build.sh`: render frames and mux

Rebuild, in a work dir holding `src.mp4` and `rvm.onnx`:

    python3 matte.py    # run inside the work dir, writes fg/
    mkdir bg && ffmpeg -i src.mp4 -start_number 0 -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4" -q:v 2 bg/%04d.jpg
    ./build.sh <absolute work dir>
