"""Assemble the vertical video: animated slides + Ashraf voiceover + synced captions."""
import subprocess, sys, os
FR = sys.argv[1]            # folder of rendered slide frames (render_slides.js)
WORK = sys.argv[2]          # scratch folder
OUT = "kos_rumah_RM283K.mp4"
FPS, TOTAL = 30, 64.0

# word timings (start, end) from ElevenLabs, in spoken order (133 words)
W = [(0,.187),(.24,.56),(.64,.8),(.84,1.09),(1.12,1.4),(1.44,1.587),(1.6,1.813),(1.84,2.08),(2.12,2.56),
(2.76,3.12),(3.2,3.52),(3.6,3.68),(3.92,4.18),(5.6,5.92),(6,6.32),(6.4,6.64),(6.76,6.96),(7.04,7.16),
(7.2,7.44),(7.52,7.76),(7.84,7.96),(8,8.08),(8.24,8.88),(8.96,9.2),(9.32,9.44),(9.52,9.68),(9.92,10.04),
(10.08,10.32),(10.4,10.56),(10.64,10.72),(10.8,10.88),(11.04,11.92),(12,12.8),(12.96,13.2),(13.28,13.52),
(13.72,13.92),(14,14.08),(14.16,14.4),(14.48,14.88),(14.96,15.451),(16.4,17.12),(17.2,18.04),(18.32,18.88),
(19.12,19.36),(19.44,19.6),(19.72,19.84),(19.92,20.24),(20.32,20.64),(20.72,20.84),(20.88,21.56),(21.76,22.08),
(22.24,22.56),(22.64,23.04),(23.12,23.32),(23.36,23.6),(23.72,24.4),(24.48,24.96),(25.04,25.28),(25.36,25.84),
(25.92,26.32),(26.4,26.56),(26.64,26.72),(26.76,26.8),(26.88,27.04),(27.12,27.417),(28.28,28.96),(29.04,29.28),
(29.32,29.76),(29.84,30),(30.04,30.32),(30.44,31.04),(31.28,31.52),(31.6,31.8),(31.84,32.32),(32.4,32.48),
(32.56,33.2),(33.36,33.52),(33.6,33.84),(33.92,34.32),(34.4,34.72),(35.12,35.44),(35.52,35.68),(35.76,36.24),
(36.4,36.72),(36.84,37.04),(37.12,37.36),(37.4,38.08),(38.48,38.72),(38.8,39.04),(39.2,39.44),(40.24,40.96),
(41.08,41.36),(41.44,41.68),(41.72,42.16),(42.64,43.04),(43.12,43.36),(43.44,43.52),(43.6,44.4),(44.52,44.88),
(45,45.6),(45.68,46.48),(46.64,47.28),(47.44,47.84),(48.32,48.56),(48.64,49.28),(49.32,49.52),(49.6,49.76),
(49.92,50.48),(50.6,50.76),(50.8,51.28),(51.4,51.787),(52.68,52.8),(52.84,53.52),(53.6,54.08),(54.16,54.64),
(54.64,55.12),(55.2,55.6),(55.68,55.96),(56,56.32),(56.4,56.8),(57.08,57.56),(57.76,57.92),(58,58.32),
(58.36,58.6),(58.64,58.8),(58.88,59.12),(59.16,59.2),(59.28,59.44),(59.52,59.84),(60.24,60.56),(60.72,61.44),
(61.52,61.84),(62.16,62.8)]
assert len(W) == 133

G = r"{\c&H29B4F0&}"   # gold (BGR)
R = r"{\c&HFFFFFF&}"
# (number of spoken words, on-screen text) — numbers shown as written, not as spoken
CH = [(9,f"Beli rumah {G}RM283K{R},"),(4,"kena sedia duit berapa?"),(4,"Ramai ingat beli rumah"),
(6,f"{G}RM283K{R},"),(9,f"kos dia pun {G}RM283K{R}."),(4,"Sebenarnya, ada kos lain"),(4,"yang orang jarang cerita."),
(2,f"{G}Satu:{R} deposit."),(4,"Biasanya bank bagi loan"),(4,f"sampai {G}90%{R},"),(6,f"jadi {G}10%{R} kena bayar sendiri,"),
(9,"kecuali skim tertentu macam LPPSA."),(6,f"{G}Dua:{R} kos guaman dan duti setem."),(5,"Ada untuk perjanjian jual beli,"),
(4,"ada untuk perjanjian loan."),(3,"Pembeli rumah pertama"),(4,"mungkin layak dapat pengecualian."),(3,"Tanya peguam anda."),
(4,f"{G}Tiga:{R} lepas dapat kunci."),(4,"Deposit air dan elektrik,"),(2,"insurans rumah,"),(3,"langsir, kipas, dapur."),
(2,"Benda kecil,"),(3,"tapi bila campur,"),(3,f"boleh cecah {G}ribuan{R}."),(2,f"{G}Tips saya:{R}"),(3,"sediakan sekurang-kurangnya"),
(5,f"{G}beberapa ribu lagi{R} selain deposit."),(3,"Nak senarai penuh"),(5,"untuk rumah di projek kami?"),(4,f"Komen {G}\"KOS\"{R}, saya DM.")]
assert sum(n for n, _ in CH) == 133

def ts(t):
    cs = int(round(t * 100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

ev, i = [], 0
for k, (n, txt) in enumerate(CH):
    s = W[i][0] - 0.05; i += n
    e = W[i][0] - 0.05 if i < len(W) else TOTAL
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
Style: Cap,Inter,68,&H00FFFFFF,&H00FFFFFF,&H00521D14,&H00521D14,-1,0,0,0,100,100,0,0,3,22,0,2,100,100,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
open(f"{WORK}/caps.ass", "w").write(ass)

# slide cut points: where each section's first word starts
cuts = [0.0, W[13][0]-0.35, W[40][0]-0.35, W[65][0]-0.35, W[89][0]-0.35, W[110][0]-0.35, TOTAL]
lst = []
for s in range(6):
    d = cuts[s+1] - cuts[s]
    clip = f"{WORK}/clip{s}.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate",str(FPS),"-i",f"{FR}/s{s}_%03d.png",
        "-vf",f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},format=yuv420p","-r",str(FPS),
        "-c:v","libx264","-crf","18","-preset","medium",clip], check=True)
    lst.append(f"file '{clip}'")
open(f"{WORK}/list.txt","w").write("\n".join(lst))

# progress bar along the bottom + captions + voiceover
fc = (f"[0:v]drawbox=x=0:y=1904:w=1080:h=16:color=0x1e2a6e@0.25:t=fill[bg];"
      f"color=c=0xf0b429:s=1080x16:r={FPS}[bar];"
      f"[bg][bar]overlay=x='-W+W*t/{TOTAL}':y=1904:shortest=1,ass={WORK}/caps.ass[v]")
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{WORK}/list.txt",
    "-i","voiceover_ashraf.mp3","-filter_complex",fc,"-map","[v]","-map","1:a","-af","apad","-t",str(TOTAL),
    "-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
    "-movflags","+faststart",OUT], check=True)
print("wrote", OUT)
