"""python voice.py OUT_PREFIX REF_AUDIO "TEXT" SEED[,SEED...]  Same soft, relaxed Malay female voice for every clip; each take is transcribed for checking and timing."""
import torch, torchaudio, sys, json
_l = torch.load; torch.load = lambda *a, **k: _l(*a, **{**k, "map_location": "cpu"})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
out, ref, text, seeds = sys.argv[1:5]; m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); W = WhisperModel("large-v3", device="cpu", compute_type="int8")
for s in seeds.split(","):
    torch.manual_seed(int(s)); f = f"{out}{s}.wav"
    w = m.generate(text, language_id="ms", audio_prompt_path=ref, exaggeration=.25, cfg_weight=.3, temperature=.65); torchaudio.save(f, w, m.sr)
    seg, _ = W.transcribe(f, language="ms", word_timestamps=True); ws = [(x.word.strip(), round(float(x.start), 2), round(float(x.end), 2)) for q in seg for x in q.words]
    json.dump(ws, open(f+".json", "w"), ensure_ascii=False); print("TAKE", s, round(w.shape[-1]/m.sr, 2), "s |", " ".join(x[0] for x in ws), "|", ws[-1][2], flush=True)
