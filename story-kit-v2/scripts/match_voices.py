"""声ごとの音量・音色をそろえる（VOICEVOX と AivisSpeech を混ぜると距離感がずれるため）。
  .venv/bin/python scripts/match_voices.py <id>
- すべてのカットを 48kHz・モノラル・-19 LUFS（2 パス loudnorm）・トゥルーピーク -3dB に
- AivisSpeech（speaker ≥ 1 億）は 44.1kHz で高音が明るく近く聞こえるので、VOICEVOX（24kHz＝12kHz まで）に合わせて 11.5kHz で丸める
"""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ep = json.loads((ROOT / "src/episodes" / f"{sys.argv[1]}.json").read_text(encoding="utf-8"))
vdir = ROOT / "public/voice" / ep["id"]
for i, s in enumerate(ep["slides"]):
    f = vdir / f"{i:03d}.wav"
    if not f.exists():
        continue
    spk = s.get("speaker", ep.get("voice", {}).get("speaker", 0))
    pre = "highpass=f=80" + (",lowpass=f=11500" if spk >= 100_000_000 else "")
    m = subprocess.run(["ffmpeg", "-i", str(f), "-af", pre + ",loudnorm=I=-19:TP=-3:LRA=7:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    if j["input_i"] in ("-inf", "inf") or float(j["input_i"]) < -70:
        # 0.4 秒未満の短い声は LUFS が測れない → 平均音量で合わせる（-19 LUFS ≈ 平均 -21 dB）
        v = subprocess.run(["ffmpeg", "-i", str(f), "-af", pre + ",volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
        mean = float(re.findall(r"mean_volume: (-?[\d.]+) dB", v)[-1])
        tmp = f.with_suffix(".m.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-af", f"{pre},volume={-21 - mean}dB,alimiter=limit=0.7",
                        "-ar", "48000", "-ac", "1", str(tmp)], check=True)
        tmp.replace(f)
        print(i, spk, "short clip, mean", mean)
        continue
    ln = (f"loudnorm=I=-19:TP=-3:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    tmp = f.with_suffix(".m.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-af", pre + "," + ln, "-ar", "48000", "-ac", "1", str(tmp)], check=True)
    tmp.replace(f)
    print(i, spk, "->", j["input_i"])

# 読み上げの長さを台本に書く（timing.ts が使う。書き出し中に長さの取得が失敗してカットが縮むのを防ぐ）
for i, s in enumerate(ep["slides"]):
    f = vdir / f"{i:03d}.wav"
    s["voiceSec"] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                         capture_output=True, text=True).stdout) if f.exists() else 0
(ROOT / "src/episodes" / f"{sys.argv[1]}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
print("voiceSec written")
