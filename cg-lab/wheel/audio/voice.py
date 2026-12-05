"""script.json のナレーションを VOICEVOX で読み上げ、audio/voice/<id>.wav に書き出す。"""
import json, urllib.parse, urllib.request, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:50021"
S = json.load(open(ROOT / "script.json", encoding="utf-8"))
v = S["voice"]
out = ROOT / "audio" / "voice"
out.mkdir(parents=True, exist_ok=True)
durs = {}
for ln in S["lines"]:
    q = urllib.parse.urlencode({"text": ln["speech"], "speaker": v["speaker"]})
    with urllib.request.urlopen(urllib.request.Request(f"{URL}/audio_query?{q}", method="POST")) as r:
        query = json.load(r)
    query.update(
        speedScale=v["speed"],
        pitchScale=v["pitch"],
        intonationScale=v["intonation"],
        prePhonemeLength=0.0,
        postPhonemeLength=0.05,
        outputSamplingRate=48000,
    )
    req = urllib.request.Request(
        f"{URL}/synthesis?speaker={v['speaker']}",
        data=json.dumps(query).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    p = out / f"{ln['id']}.wav"
    with urllib.request.urlopen(req) as r:
        p.write_bytes(r.read())
    with wave.open(str(p)) as w:
        durs[ln["id"]] = round(w.getnframes() / w.getframerate(), 3)
json.dump(durs, open(out / "durations.json", "w", encoding="utf-8"), indent=2)
print(durs, "total", round(sum(durs.values()), 2))
