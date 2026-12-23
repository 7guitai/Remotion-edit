"""src/ai-shorts/<id>/script.json の声を VOICEVOX で作り、timing.json（行の開始、口の開閉、息継ぎの位置）を書く。"""
import io, json, os, sys, urllib.parse, urllib.request, wave
EP = sys.argv[1]
URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SPK = {"z": (3, 1.22), "m": (2, 1.18)}
base = f"src/ai-shorts/{EP}"
out = f"public/voice/{EP}"
os.makedirs(out, exist_ok=True)

def post(path, body=None, **q):
    r = urllib.request.Request(f"{URL}/{path}?{urllib.parse.urlencode(q)}", data=json.dumps(body).encode() if body else b"",
                               headers={"Content-Type": "application/json"}, method="POST")
    return urllib.request.urlopen(r).read()

t, rows = 0.0, []
for i, l in enumerate(json.load(open(f"{base}/script.json"))["lines"]):
    spk, speed = SPK[l["who"]]
    q = json.loads(post("audio_query", text=l["speech"], speaker=spk))
    q.update(speedScale=l.get("speed", speed), intonationScale=1.25, prePhonemeLength=0.03, postPhonemeLength=0.08,
             outputSamplingRate=48000, outputStereo=False)
    for p in q["accent_phrases"]:
        if p["pause_mora"]:
            p["pause_mora"]["vowel_length"] = min(p["pause_mora"]["vowel_length"], 0.28)
    data = post("synthesis", q, speaker=spk)
    open(f"{out}/{i:02d}.wav", "wb").write(data)
    w = wave.open(io.BytesIO(data)); dur = w.getnframes() / w.getframerate()
    c, mouth, pauses = 0.03 , [], []
    s = q["speedScale"]
    for p in q["accent_phrases"]:
        for m in p["moras"]:
            c += (m["consonant_length"] or 0) / s
            e = c + m["vowel_length"] / s
            if m["vowel"] in "aeoAEO":
                mouth.append([round(c, 3), round(e, 3)])
            c = e
        if p["pause_mora"]:
            c += p["pause_mora"]["vowel_length"] / s
            pauses.append(round(c, 3))
    rows.append(dict(start=round(t, 3), dur=round(dur, 3), mouth=mouth, pauses=pauses))
    print(i, round(t, 2), round(dur, 2), pauses, q["kana"])
    t += dur + l["gap"]
json.dump({"total": round(t, 3), "lines": rows}, open(f"{base}/timing.json", "w"))
print("total", t)
