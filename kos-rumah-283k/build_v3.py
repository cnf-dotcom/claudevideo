"""Version 3 (Jubimas logo + end card, Komen RUMAH, new deposit line). Assemble the vertical video: animated slides + Ashraf voiceover + synced captions."""
import subprocess, sys, os
FR = sys.argv[1]            # folder of rendered slide frames (render_slides.js)
WORK = sys.argv[2]          # scratch folder
THEME = os.environ.get("THEME", "")   # "", "a" or "b" (must match render_slides.js)
# caption font, caption box colour, highlight colour (ASS BGR), progress track, progress bar
TH = {"":  ("Inter", 68, "521D14", "29B4F0", "0x1e2a6e", "0xf0b429"),
      "a": ("Poppins ExtraBold", 84, "38061C", "3EFFC8", "0x3b0f73", "0xc8ff3e"),
      "b": ("Montserrat ExtraBold", 84, "373B05", "3FD2FF", "0x0b5d56", "0xffd23f")}[THEME]
OUT = f"kos_rumah_RM283K_v3_theme{THEME or '0'}.mp4"
FPS = 30

import json
D = 0.3                      # voice starts 0.3s in, over the on-screen opening text
W = [(x+D, y+D) for x, y in json.load(open("timings_v3.json"))]
assert len(W) == 127
END = 3.5                     # end card length
CTA_END = round(W[-1][1] + 0.9, 2)
TOTAL = round(CTA_END + END, 2)
G = "{\\c&H" + TH[3] + "&}"   # highlight (BGR)
R = r"{\c&HFFFFFF&}"
# (number of spoken words, on-screen text) — numbers shown as written, not as spoken
CH = [(4,"Ramai ingat beli rumah"),
(6,f"{G}RM283K{R},"),(9,f"kos dia pun {G}RM283K{R}."),(4,"Sebenarnya, ada kos lain"),(4,"yang orang jarang cerita."),
(2,f"{G}Satu:{R} deposit."),(4,"Biasanya bank bagi loan"),(4,f"sampai {G}90%{R}."),(13,f"Kalau loan lulus {G}90%{R}, baki {G}10%{R} tu kita bayar sendiri,"),
(9,"kecuali skim tertentu macam LPPSA."),(6,f"{G}Dua:{R} kos guaman dan duti setem."),(5,"Ada untuk perjanjian jual beli,"),
(4,"ada untuk perjanjian loan."),(3,"Pembeli rumah pertama"),(4,"mungkin layak dapat pengecualian."),(3,"Tanya peguam anda."),
(4,f"{G}Tiga:{R} lepas dapat kunci."),(4,"Deposit air dan elektrik,"),(2,"insurans rumah,"),(3,"langsir, kipas, dapur."),
(2,"Benda kecil,"),(3,"tapi bila campur,"),(3,f"boleh cecah {G}ribuan{R}."),(2,f"{G}Tips saya:{R}"),(3,"sediakan sekurang-kurangnya"),
(5,f"{G}beberapa ribu lagi{R} selain deposit."),(3,"Nak senarai penuh"),(5,"untuk rumah di projek kami?"),(4,f"Komen {G}\"RUMAH\"{R}, saya DM.")]
assert sum(n for n, _ in CH) == 127

def ts(t):
    cs = int(round(t * 100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

ev, i = [], 0
for k, (n, txt) in enumerate(CH):
    s = W[i][0] - 0.05; i += n
    e = W[i][0] - 0.05 if i < len(W) else CTA_END
    e = min(e, W[i-1][1] + 0.6)  # don't linger over long pauses
    pop = r"{\fscx85\fscy85\t(0,120,\fscx100\fscy100)}"
    ev.append(f"Dialogue: 0,{ts(max(s,0))},{ts(e)},Cap,,0,0,0,,{pop}{txt}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{TH[0]},{TH[1]},&H00FFFFFF,&H00FFFFFF,&H00{TH[2]},&H00{TH[2]},{-1 if not THEME else 0},0,0,0,100,100,0,0,3,{22 if not THEME else 24},0,2,{100 if not THEME else 80},{100 if not THEME else 80},{520 if not THEME else 420},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
open(f"{WORK}/caps.ass", "w").write(ass)

# slide cut points: where each section's first word starts
cuts = [0.0, 2.0, W[27][0]-0.35, W[59][0]-0.35, W[84][0]-0.35, W[105][0]-0.35, CTA_END, TOTAL]
lst = []
for s in range(7):
    d = cuts[s+1] - cuts[s]
    clip = f"{WORK}/clip{s}.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",f"{FR}/s{s}_%03d.png",
        "-vf",f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},format=yuv420p","-r",str(FPS),
        "-c:v","libx264","-crf","18","-preset","medium",clip], check=True)
    lst.append(f"file '{clip}'")
open(f"{WORK}/list.txt","w").write("\n".join(lst))

# progress bar along the bottom + captions + voiceover
fc = (f"[0:v]drawbox=x=0:y=1904:w=1080:h=16:color={TH[4]}@0.25:t=fill[bg];"
      f"color=c={TH[5]}:s=1080x16:r={FPS}[bar];"
      f"[bg][bar]overlay=x='-W+W*t/{TOTAL}':y=1904:shortest=1,ass={WORK}/caps.ass:fontsdir=fonts[v]")
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{WORK}/list.txt",
    "-i","voiceover_ashraf_v3.mp3","-filter_complex",fc,"-map","[v]","-map","1:a","-af",f"adelay={int(D*1000)}:all=1,apad","-t",str(TOTAL),
    "-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
    "-movflags","+faststart",OUT], check=True)
print("wrote", OUT)
