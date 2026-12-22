#!/usr/bin/env python3
"""Voice synth for hashira.  `python3 voice.py` = all lines, `python3 voice.py 1 14` = only those.
Needs: VOICEVOX on :50021 (container vv), AivisSpeech on :10101 (container aivis),
with AIVMX models 阿井田 茂 / morioki installed.  Text comes from script.md."""
import io, json, re, sys, wave, urllib.request, urllib.parse
from pathlib import Path
import numpy as np, pyloudnorm
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets"
SR = 48000
AIVIS, VV = 10101, 50021
# port, style id, audio_query overrides, resample pitch factor (<1 = lower and slower)
CAST = {
    "語り":     (AIVIS, 1310138977, dict(speedScale=1.21, intonationScale=1.0), 1.0),   # 阿井田 茂 / Calm
    "ぼく":     (AIVIS, 1310138976, dict(speedScale=1.23, intonationScale=1.1), 1.0),   # 阿井田 茂 / ノーマル
    "母":       (AIVIS, 497929760,  dict(speedScale=1.10, intonationScale=1.0), 1.0),   # morioki
    "母(老)":   (AIVIS, 497929760,  dict(speedScale=1.00, intonationScale=0.95), 0.955),
    "ぼく(13)": (VV,    34,         dict(speedScale=1.12, intonationScale=1.05), 1.0),  # VOICEVOX 白上虎太郎 / おこ
}
# kana spellings to force readings (display text in lines.json is unchanged)
SAY = {"背くらべ": "せくらべ"}
# per-line overrides of the query, e.g. {14: dict(speedScale=0.95)}
TWEAK = {6: dict(speedScale=1.08), 12: dict(speedScale=1.04)}   # these slur when fast
# accent nucleus overrides {line: {accent phrase index: nucleus}}
ACCENT = {29: {0: 2}}   # バレ↓タ
MAX_PAUSE = 0.26   # seconds, longest silence kept inside a line

def lines():
    s = (ROOT / "script.md").read_text(encoding="utf-8")
    return {int(n): (w, t.strip()) for n, w, t in re.findall(r"^(\d+) (.+?): (.+)$", s, re.M)}

def post(url, body=None):
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json"} if body else {})
    return urllib.request.urlopen(req, timeout=300).read()

def tts(n, who, text):
    port, style, params, shift = CAST[who]
    for a, b in SAY.items():
        text = text.replace(a, b)
    base = f"http://127.0.0.1:{port}"
    q = json.loads(post(f"{base}/audio_query?" + urllib.parse.urlencode({"text": text, "speaker": style})))
    for i, a in ACCENT.get(n, {}).items():
        q["accent_phrases"][i]["accent"] = a
        q["accent_phrases"] = json.loads(post(f"{base}/mora_data?speaker={style}",
                                              json.dumps(q["accent_phrases"]).encode()))
    q.update(params)
    q.update(TWEAK.get(n, {}))
    q.update(volumeScale=0.7, prePhonemeLength=0.1, postPhonemeLength=0.1,
             outputSamplingRate=44100 if port == AIVIS else 24000, outputStereo=False)
    w = wave.open(io.BytesIO(post(f"{base}/synthesis?speaker={style}", json.dumps(q).encode())))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    sr = w.getframerate()
    # treat the source as sr*shift -> resampled to 48k, which lowers pitch when shift < 1
    src = int(round(sr * shift / 50) * 50)
    g = np.gcd(SR, src)
    return resample_poly(x, SR // g, src // g)

def trim(x):
    """trim ends to 40 ms of pad and shorten long internal pauses"""
    hop = SR // 200  # 5 ms
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)])
    voiced = env > env.max() * 10 ** (-46 / 20)
    idx = np.flatnonzero(voiced)
    # ends: cut to <=40 ms around the first/last sample above -38 dB of peak
    loud = np.flatnonzero(np.abs(x) > np.abs(x).max() * 10 ** (-38 / 20))
    pad = int(0.040 * SR)
    a, b = max(0, loud[0] - pad), min(len(x), loud[-1] + pad)
    keep = np.ones(len(x), bool)
    for i, j in zip(idx[:-1], idx[1:]):
        gap = (j - i - 1) * hop
        excess = gap - int(MAX_PAUSE * SR)
        if excess > 0:
            mid = (i + 1) * hop + gap // 2
            keep[mid - excess // 2: mid + excess // 2] = False
    y = x[a:b][keep[a:b]].copy()
    f = int(0.008 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y

def loudness(x):
    return pyloudnorm.Meter(SR).integrated_loudness(x)

def normalise(x, target=-18.0, ceil=10 ** (-1 / 20)):
    for _ in range(3):
        x = x * 10 ** ((target - loudness(x)) / 20)
        over = np.abs(x) > 0.7
        x = np.where(over, np.sign(x) * (0.7 + (ceil - 0.7) * np.tanh((np.abs(x) - 0.7) / (ceil - 0.7))), x)
    return x

def write(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.round(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def main():
    L = lines()
    todo = [int(a) for a in sys.argv[1:]] or sorted(L)
    meta_path = OUT / "lines.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    for n in todo:
        who, text = L[n]
        x = normalise(trim(tts(n, who, text)))
        write(OUT / f"v{n:02d}.wav", x)
        meta[str(n)] = {"who": who, "text": text, "dur": round(len(x) / SR, 3)}
        print(f"{n:2d} {who:8s} {len(x)/SR:5.2f}s {loudness(x):6.1f}LUFS peak {20*np.log10(np.abs(x).max()):5.1f}  {text}")
    meta = {k: meta[k] for k in sorted(meta, key=int)}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print("total speech %.2fs" % sum(v["dur"] for v in meta.values()))

if __name__ == "__main__":
    main()
