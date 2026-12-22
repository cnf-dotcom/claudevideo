Word Search book clip (1080x1920, 16 s, silent).

1. `tex.py`, `cov.py`: flatten the two reference photos into page/cover textures (set `D` to the photo folder).
2. `sleeve.py`: adds sleeves to the green-screen hands (`hands.jpg`).
3. `npm i three` inside `three/`, then `node render.js all` renders frames from `scene.html`.
4. `encode.sh` grades and encodes the frames.

Highlighter clip (12 s): `pen.py`, then `sleeve_pen.py`, then `node render2.js all` (uses `scene2.html`), then `encode_highlighter.sh`.
