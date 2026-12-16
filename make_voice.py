# Generates Salma (ar-EG-SalmaNeural) narration as mp3 files for the film.
# Usage:  pip install edge-tts   then   python make_voice.py spoken.json
import asyncio, json, os, sys
import edge_tts

VOICE = "ar-EG-SalmaNeural"
RATE = "-5%"
OUT = os.path.join("media", "voice")

def vh(t):  # same hash as the film's JavaScript
    x = 5381
    data = t.encode("utf-16-le")
    for i in range(0, len(data), 2):
        c = data[i] | (data[i + 1] << 8)
        x = ((x * 33) ^ c) & 0xFFFFFFFF
    n, s = x, ""
    d = "0123456789abcdefghijklmnopqrstuvwxyz"
    if n == 0: return "0"
    while n: s = d[n % 36] + s; n //= 36
    return s

async def one(sem, h, text):
    path = os.path.join(OUT, h + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return h
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
                return h
            except Exception as e:
                print("retry", h, e); await asyncio.sleep(2)
    return None

async def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "spoken.json"
    spoken = json.load(open(src, encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    sem = asyncio.Semaphore(4)
    res = await asyncio.gather(*[one(sem, vh(t), t) for t in spoken.values()])
    ok = sorted(h for h in res if h)
    with open(os.path.join(OUT, "map.js"), "w", encoding="utf-8") as f:
        f.write("window.VOICE_MAP={" + ",".join(f'"{h}":1' for h in ok) + "};\n")
    print(f"Done: {len(ok)}/{len(spoken)} clips -> {OUT}")

asyncio.run(main())
