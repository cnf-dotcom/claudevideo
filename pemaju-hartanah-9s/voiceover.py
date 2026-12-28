"""Malay voice-over with word timings. usage: python voiceover.py NAME RATE "TEXT"  ->  audio/NAME.mp3 + audio/NAME.json
Takes used: scene 1 voiceover_osman -14%, scenes 2-4 voiceover_osman_s2, _s3, _s4 -10%"""
import asyncio, edge_tts, json, sys
NAME,RATE,T=sys.argv[1:4]
async def m():
    c=edge_tts.Communicate(T,"ms-MY-OsmanNeural",rate=RATE,boundary="WordBoundary"); w=[]
    with open(f"audio/{NAME}.mp3","wb") as f:
        async for x in c.stream():
            if x["type"]=="audio": f.write(x["data"])
            elif x["type"]=="WordBoundary": w.append((x["text"],round(x["offset"]/1e7,2),round((x["offset"]+x["duration"])/1e7,2)))
    json.dump(w,open(f"audio/{NAME}.json","w")); print(w)
asyncio.run(m())
