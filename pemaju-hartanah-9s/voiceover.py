import asyncio, edge_tts, json, sys
RATE=sys.argv[1] if len(sys.argv)>1 else "-14%"
T="Hi semua! Kami ingin jelaskan satu perkara. Kami merupakan pemaju hartanah."
async def m():
    c=edge_tts.Communicate(T,"ms-MY-OsmanNeural",rate=RATE,pitch="+0Hz",boundary="WordBoundary")
    w=[]
    with open("audio/voiceover_osman.mp3","wb") as f:
        async for x in c.stream():
            if x["type"]=="audio": f.write(x["data"])
            elif x["type"]=="WordBoundary": w.append((x["text"],round(x["offset"]/1e7,2),round((x["offset"]+x["duration"])/1e7,2)))
    json.dump(w,open("audio/voiceover_osman_timings.json","w")); print(w)
asyncio.run(m())
