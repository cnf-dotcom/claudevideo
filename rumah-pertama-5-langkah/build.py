"""Assemble 'Jubimas: 5 Langkah ke Rumah Pertama' (1080x1920, 30 fps).

Usage: python3 build.py <cards_dir> <work_dir> [out.mp4]
  cards_dir: transparent PNGs from `node render_cards.js <cards_dir>`
  clips/babak1.mp4 ... babak7.mp4: HeyGen lip-sync clips. A missing clip falls back to
  Eugene's still photo (preview only, no lip-sync), so the edit can be checked before the clips exist.
"""
import json, os, subprocess, sys

CARDS, WORK = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else "jubimas_5_langkah.mp4"
os.makedirs(WORK, exist_ok=True)
FPS, END_HOLD = 30, 2.5
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

def run(*a): subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True)
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

# Scenes are the exact cuts made from the full voiceover (babak7 has 0.6 s of silence added),
# so voiceover word timings are timeline times. Trimming to these lengths stops mp3 padding drift.
CUTS = [0.0, 6.88, 15.48, 25.94, 34.60, 42.64, 47.28, 54.99 + 0.6]
D = [round(CUTS[i + 1] - CUTS[i], 3) for i in range(7)]
START = [sum(D[:i]) for i in range(7)]
SPEECH = sum(D)
TOTAL = round(SPEECH + END_HOLD, 2)

# Camera per scene: (zoom at start, zoom at end, horizontal offset of the crop centre in px).
# The avatar is a fixed photo framing, so the prompt's close-ups and angles are punch-ins in the edit.
CAM = [(1.15, 1.15, 0), (1.00, 1.00, 0), (1.10, 1.10, 60), (1.00, 1.18, 0),
       (1.20, 1.20, -90), (1.18, 1.18, 0), (1.00, 1.00, 0)]
CY = 700  # crop centre height: keeps the face in the upper third

parts = []
for i in range(7):
    n, d = i + 1, D[i]
    clip = f"clips/babak{n}.mp4"
    z0, z1, off = CAM[i]
    frames = int(round(d * FPS))
    z = f"{z0}+({z1}-{z0})*on/{max(frames - 1, 1)}"
    zp = (f"zoompan=z='{z}':d=1:s=1080x1920:fps={FPS}"
          f":x='max(0,min(iw-iw/zoom,{540 + off}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{CY}-ih/zoom/2))'")
    out = f"{WORK}/v{n}.mp4"
    # the scene's audio: the clip's own track (keeps its lip-sync), else the scene mp3
    asrc = clip if os.path.exists(clip) else f"audio/babak{n}.mp3"
    run("-i", asrc, "-vn", "-af", f"apad,atrim=duration={d:.3f}", "-ar", "48000", "-ac", "1", f"{WORK}/a{n}.wav")
    if os.path.exists(clip):
        src = ["-i", clip]
    else:
        print(f"babak{n}: no clip, using still photo (preview)")
        src = ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", "eugene_reference.webp"]
    run(*src, "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,{zp},"
        f"trim=duration={d:.3f},setpts=PTS-STARTPTS,format=yuv420p", "-an", "-r", str(FPS),
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", out)
    parts.append(f"file '{os.path.abspath(out)}'")
open(f"{WORK}/list.txt", "w").write("\n".join(parts))
run("-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt", "-c", "copy", f"{WORK}/aroll.mp4")
open(f"{WORK}/alist.txt", "w").write("\n".join(f"file '{os.path.abspath(WORK)}/a{n}.wav'" for n in range(1, 8)))
run("-f", "concat", "-safe", "0", "-i", f"{WORK}/alist.txt", "-c", "copy", f"{WORK}/voice.wav")

# Captions: word groups timed from the voiceover; numbers shown as written, not as spoken.
W = json.load(open("audio/timings_full.json"))
G, R = r"{\c&H00D4F5&}", r"{\c&HFFFFFF&}"   # brand yellow #f5d400 (ASS is BGR), white
CH = [(5, "Takut nak beli rumah pertama?"), (3, "Jom, saya tunjuk"), (2, f"{G}lima langkah{R}"),
      (3, "supaya anda tahu"), (4, "nak mula dari mana."),
      (2, f"{G}Langkah pertama:{R}"), (2, "pilih unit."), (5, "Tengok rumah yang anda suka"),
      (4, "dan semak dengan admin"), (6, "sama ada unit tu masih tersedia."),
      (2, f"{G}Langkah kedua:{R}"), (2, "mohon pembiayaan"), (4, f"dengan bank atau {G}LPPSA{R}"),
      (3, "jika anda layak."), (4, "Mereka akan semak gaji"), (3, "dan komitmen anda"), (3, "sebelum beri tawaran."),
      (3, f"{G}Langkah ketiga: SPA,{R}"), (4, "iaitu Perjanjian Jual Beli."), (3, "Ini kontrak rasmi"),
      (4, "antara anda dengan pemaju."),
      (2, f"{G}Langkah keempat:{R}"), (3, "urusan dengan peguam."), (4, "Peguam akan bantu uruskan"),
      (2, "dokumen SPA"), (3, "dan perjanjian pembiayaan."),
      (3, f"Dan {G}langkah kelima,{R}"), (3, "yang paling best…"), (3, f"{G}ambil kunci rumah!{R}"),
      (5, "Nak kami bantu dari awal?"), (8, f"Jom tengok {G}Lot 52480{R}"), (3, "di Kijal, Kemaman."),
      (4, f"WhatsApp je admin {G}Jubimas{R}.")]
assert sum(c for c, _ in CH) == len(W) == 114
assert W[93]["text"] == "rumah!" and W[101]["text"] == "Lot"

def ts(t):
    cs = int(round(t * 100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

ev, i = [], 0
for n, txt in CH:
    s = W[i]["start"] - 0.05; i += n
    e = min(W[i]["start"] - 0.05 if i < len(W) else SPEECH, W[i - 1]["end"] + 0.5)
    pop = r"{\fscx85\fscy85\t(0,120,\fscx100\fscy100)}"
    ev.append(f"Dialogue: 0,{ts(max(s, 0))},{ts(e)},Cap,,0,0,0,,{pop}{txt}")
open(f"{WORK}/caps.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,78,&H00FFFFFF,&H00FFFFFF,&H006E1A14,&H006E1A14,0,0,0,0,100,100,0,0,3,22,0,2,90,90,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")

# Overlay cards: (card, start, end, fade). Steps recap follows the key line; end card holds 2 s+ after speech.
kunci = W[93]["end"]              # end of "rumah!" in "ambil kunci rumah!"
lot = W[101]["start"]             # "Lot"
OV = [("logo", 0.0, SPEECH, 0.0),
      ("title", 0.15, 6.6, 0.25),
      ("steps", kunci + 0.05, W[101]["start"] - 0.2, 0.25),
      ("cta", lot - 0.1, SPEECH, 0.25),
      ("end", SPEECH, TOTAL, 0.3)]
inputs, fc, last = ["-i", f"{WORK}/aroll.mp4"], f"[0:v]tpad=stop_mode=clone:stop_duration={END_HOLD}[a0];", "[a0]"
for k, (name, s, e, f) in enumerate(OV, start=1):
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(TOTAL), "-i", f"{CARDS}/card_{name}.png"]
    fades = f",fade=t=in:st={s:.2f}:d={f}:alpha=1,fade=t=out:st={e - f:.2f}:d={f}:alpha=1" if f and name != "end" else \
            (f",fade=t=in:st={s:.2f}:d={f}:alpha=1" if f else "")
    fc += f"[{k}:v]format=rgba{fades}[c{k}];"
    nxt = f"[o{k}]"
    fc += f"{last}[c{k}]overlay=0:0:enable='between(t,{s:.2f},{e:.2f})'{nxt};"
    last = nxt
fc += f"{last}ass={WORK}/caps.ass:fontsdir=../kos-rumah-283k/fonts[v]"

run(*inputs, "-i", f"{WORK}/voice.wav", "-filter_complex", fc,
    "-map", "[v]", "-map", f"{len(OV) + 1}:a", "-af", "apad", "-t", str(TOTAL),
    "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
print(f"wrote {OUT} ({TOTAL}s)")
