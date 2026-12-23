"""script2.json の掛け合いを VOICEVOX で読み上げ → audio/voice2/<id>.wav, durations.json"""
import json, urllib.parse, urllib.request, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:50021"
S = json.load(open(ROOT / "script2.json"))
out = ROOT / "audio" / "voice2"; out.mkdir(parents=True, exist_ok=True)
durs = {}
for ln in S["lines"]:
    v = S["voices"][ln["who"]]
    q = urllib.parse.urlencode({"text": ln["speech"], "speaker": v["speaker"]})
    with urllib.request.urlopen(urllib.request.Request(f"{URL}/audio_query?{q}", method="POST")) as r:
        query = json.load(r)
    query.update(speedScale=v["speed"], pitchScale=v["pitch"], intonationScale=v["intonation"],
                 prePhonemeLength=(ln.get("pre") or (0.45 if ln["text"].startswith("……") else 0.0)), postPhonemeLength=0.05, outputSamplingRate=48000)
    req = urllib.request.Request(f"{URL}/synthesis?speaker={v['speaker']}", data=json.dumps(query).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    p = out / f"{ln['id']}.wav"
    with urllib.request.urlopen(req) as r: p.write_bytes(r.read())
    with wave.open(str(p)) as w: durs[ln["id"]] = round(w.getnframes() / w.getframerate(), 3)
json.dump(durs, open(out / "durations.json", "w"), indent=1)
print("total", round(sum(durs.values()), 2))
