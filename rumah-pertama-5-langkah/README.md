# Jubimas: 5 Langkah ke Rumah Pertama

Reels/TikTok 9:16, 1080x1920, ~60 s. Host: Eugene (HeyGen photo avatar "Eugene - Office 2").

## Status
- [x] Eugene's voiceover: ElevenLabs v4, voice "Ashraf" (Malaysian Malay), 55 s, exact script
- [x] Voiceover split into 7 scenes (`audio/babak1.mp3`–`babak7.mp3`), uploaded to public URLs
- [x] Jubimas logo (`jubimas_logo.png`, transparent background) and overlay cards: `cards.html` + `render_cards.js` (opening title, step recap, end card); preview `preview_cards.png`
- [ ] 7 lip-sync clips in HeyGen (`create_video_from_avatar`, audioUrl per scene). **Waiting for a HeyGen plan upgrade** (Free plan: 0 videos left)
- [ ] Edit: punch-ins and camera angles, text, Jubimas logo, end card held 2 s, captions

## Files
- Cards: `node render_cards.js <out_dir>` gives transparent PNGs for compositing; add `preview` to put them over Eugene's photo. Title and step cards sit on the chest: the face and the lower third (captions) stay clear.
- `eugene_reference.webp`: reference photo
- `audio/voiceover_eugene_full.mp3`: full voiceover; `audio/timings_full.json`: word timings
- `scenes.json`: per-scene line, audio URL, movement direction for HeyGen and edit notes

The script says "Lot lima dua empat lapan kosong" so it is read digit by digit; captions and on-screen text show "Lot 52480".
Floor plans and Lot 52480 footage: real project material only. Nothing is generated.
