#!/usr/bin/env python3
"""素材取得（フォント・Unsplash無料写真・OpenTracks BGM）＋ VOICEVOX音声合成。

使い方:
    python3 scripts/fetch_and_voice.py --script episodes/<id>.json

- ローカルで VOICEVOX (http://127.0.0.1:50021) が起動していれば自動で高速合成します（60分向け推奨）。
- 未起動の場合は api.tts.quest へ自動フォールバックします。
- 既存の正常なWAVは自動スキップするため、途中で止まってもそのまま再実行で再開できます。
"""
import argparse
import hashlib
import shutil
import http.cookiejar
import json
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PHOTOS_DIR = ASSETS / "photos"
FONTS_DIR = ASSETS / "fonts"
BGM_DIR = ASSETS / "bgm"

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
LOCAL_VV = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021").rstrip("/")
WEB_VV = "https://api.tts.quest/v3/voicevox/synthesis"

ENV = os.environ.copy()
ENV["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{ENV.get('PATH', '')}"


def fetch_bytes(url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 60) -> bytes:
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_json(url: str, data: bytes | None = None, headers: dict | None = None) -> dict:
    return json.loads(fetch_bytes(url, data=data, headers=headers).decode("utf-8"))


def check_local_voicevox() -> bool:
    try:
        fetch_bytes(f"{LOCAL_VV}/version", timeout=2)
        return True
    except Exception:
        return False


def download_fonts():
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    base = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
    fonts = {
        "ShipporiMincho-Regular.ttf": base + "shipporimincho/ShipporiMincho-Regular.ttf",
        "ShipporiMincho-Medium.ttf": base + "shipporimincho/ShipporiMincho-Medium.ttf",
        "ShipporiMincho-SemiBold.ttf": base + "shipporimincho/ShipporiMincho-SemiBold.ttf",
        "MPLUSRounded1c-Regular.ttf": base + "mplusrounded1c/MPLUSRounded1c-Regular.ttf",
    }
    for fname, url in fonts.items():
        dst = FONTS_DIR / fname
        if dst.exists() and dst.stat().st_size > 100_000:
            print(f"[font] cached: {fname}")
            continue
        print(f"[font] downloading {fname}...")
        dst.write_bytes(fetch_bytes(url))
        print(f"[font] saved {fname} ({dst.stat().st_size:,} bytes)")


def download_photos(ep: dict):
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    catalog_path = ASSETS / "photos_catalog.json"
    catalog = {}
    if catalog_path.exists():
        for p in json.loads(catalog_path.read_text(encoding="utf-8")).get("photos", []):
            catalog[p["id"]] = p

    # Collect photos explicitly listed in ep["photos"] plus any referenced in segments
    photos_by_id = {p["id"]: p for p in ep.get("photos", [])}
    for seg in ep.get("segments", []):
        pid = seg.get("photo")
        if pid and pid not in photos_by_id and pid in catalog:
            photos_by_id[pid] = catalog[pid]
    tp = ep.get("thumbnailPhoto")
    if tp and tp not in photos_by_id and tp in catalog:
        photos_by_id[tp] = catalog[tp]

    for pid, p in photos_by_id.items():
        dst = PHOTOS_DIR / f"{pid}.jpg"
        if dst.exists() and dst.stat().st_size > 20_000:
            print(f"[photo] cached: {dst.name}")
            continue
        candidates = []
        if p.get("url"):
            candidates.append(p["url"])
        if p.get("slug"):
            candidates.append(f"https://images.unsplash.com/{p['slug']}?fm=jpg&q=85&w=1920&auto=format&fit=crop")
        if p.get("fallback"):
            fb = p["fallback"]
            candidates.append(fb if fb.startswith("http") else f"https://images.unsplash.com/{fb}?fm=jpg&q=85&w=1920&auto=format&fit=crop")
        ok = False
        for url in candidates:
            try:
                print(f"[photo] downloading {pid}...")
                dst.write_bytes(fetch_bytes(url))
                print(f"[photo] saved {dst.name} ({dst.stat().st_size:,} bytes)")
                ok = True
                break
            except Exception as e:
                print(f"[photo] fallback after error ({e})")
        if not ok:
            raise RuntimeError(f"Failed to download photo: {pid}")


def download_bgm(ep: dict):
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    b = ep["bgm"]
    dst = BGM_DIR / b["file"]
    if dst.exists() and dst.stat().st_size > 50_000:
        print(f"[bgm] cached: {dst.name}")
        return
    for tid in [b["opentracks"], 18602]:
        try:
            page = f"https://opentracks.com/bgm/detail/{tid}/download"
            opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            opener.addheaders = [("User-Agent", UA), ("Connection", "close")]
            html = opener.open(page).read().decode("utf-8", errors="ignore")
            m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html)
            if not m:
                raise RuntimeError("csrfmiddlewaretoken not found")
            data = urllib.parse.urlencode({"csrfmiddlewaretoken": m.group(1), "track": b.get("track", 1)}).encode()
            with opener.open(urllib.request.Request(page, data=data, headers={"Referer": page})) as res:
                dl_url = res.geturl()
            print(f"[bgm] downloading OpenTracks #{tid} ({b.get('title', '')})...")
            dst.write_bytes(fetch_bytes(dl_url))
            print(f"[bgm] saved {dst.name} ({dst.stat().st_size:,} bytes)")
            return
        except Exception as e:
            print(f"[bgm] failed track {tid}: {e}")
    raise RuntimeError("Failed to download BGM")


def postprocess_wav(raw_wav: Path, dst: Path, speed: float) -> float:
    # 44.1kHz mono 16-bit PCM + gentle lowpass for warm sleep-friendly voice
    af = (
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
        f"atempo={speed:.3f},lowpass=f=7500"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav), "-af", af, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(dst)],
        check=True,
        env=ENV,
    )
    raw_wav.unlink(missing_ok=True)
    return probe_duration(dst)


def probe_duration(wav: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)],
            env=ENV,
        ).decode().strip()
    )


def synth_local(speaker: int, text: str, speed: float, dst: Path) -> float:
    q = urllib.parse.urlencode({"text": text, "speaker": speaker})
    aq = fetch_bytes(f"{LOCAL_VV}/audio_query?{q}", data=b"")
    wav_bytes = fetch_bytes(
        f"{LOCAL_VV}/synthesis?speaker={speaker}",
        data=aq,
        headers={"Content-Type": "application/json"},
        timeout=120,
    )
    tmp = dst.with_suffix(".raw.wav")
    tmp.write_bytes(wav_bytes)
    return postprocess_wav(tmp, dst, speed)


def synth_web(speaker: int, text: str, speed: float, dst: Path) -> float:
    cur_text = text
    for attempt in range(8):
        try:
            params = urllib.parse.urlencode({"speaker": speaker, "text": cur_text})
            res = fetch_json(f"{WEB_VV}?{params}")
            if not res.get("success"):
                wait = max(int(res.get("retryAfter", 4)), 3)
                time.sleep(wait)
                continue
            for _ in range(45):
                st = fetch_json(res["audioStatusUrl"])
                if st.get("isAudioReady"):
                    tmp = dst.with_suffix(".raw.wav")
                    tmp.write_bytes(fetch_bytes(res["wavDownloadUrl"]))
                    return postprocess_wav(tmp, dst, speed)
                if st.get("isAudioError"):
                    if "audioConcatFailed" in str(st) and ("、" in cur_text or "。" in cur_text[:-1]):
                        cur_text = cur_text.replace("、", "").replace("。", " ").strip()
                    raise RuntimeError(f"TTS error: {st}")
                time.sleep(0.6)
        except Exception as e:
            if attempt == 7:
                raise
            print(f"  [retry {attempt + 1}] {e}")
            time.sleep(3 + attempt * 2)
    raise RuntimeError("Failed web VOICEVOX synthesis")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True, help="Path to episode JSON (e.g. episodes/my-ep.json)")
    parser.add_argument("--force", action="store_true", help="Re-synthesize existing WAVs")
    args = parser.parse_args()

    ep_path = Path(args.script).resolve()
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = ep["id"]
    work_dir = ROOT / "work" / ep_id
    voice_dir = work_dir / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = work_dir / "voice_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    download_fonts()
    download_photos(ep)
    download_bgm(ep)

    use_local = check_local_voicevox()
    print(f"[voice] backend: {'LOCAL VOICEVOX (' + LOCAL_VV + ')' if use_local else 'Web API (api.tts.quest)'}")

    speaker = int(ep.get("speaker", 13))
    total = 0.0
    durations = {}
    lead_sec = 0.35

    segs = ep["segments"]
    for i, seg in enumerate(segs):
        if seg["type"] != "narration":
            d = float(seg["duration"])
            total += d
            durations[str(i)] = round(d, 3)
            print(f"[{i:03d}/{len(segs)-1:03d}] {seg['type']:12s} dur={d:.2f}s")
            continue

        wav = voice_dir / f"{i:04d}.wav"
        speed = float(seg.get("speed", 0.87))
        # セリフ・話者・話速のハッシュでキャッシュする（台本の行を足したり削ったりしても、
        # 変わっていないセリフは再合成しない）
        key = hashlib.sha1(f"{speaker}|{speed:.3f}|{seg['speech']}".encode("utf-8")).hexdigest()[:16]
        cached = cache_dir / f"{key}.wav"
        if not args.force and cached.exists() and cached.stat().st_size > 2000:
            shutil.copyfile(cached, wav)
            dur = probe_duration(wav)
            print(f"[{i:03d}/{len(segs)-1:03d}] cached {dur:.2f}s | {seg['speech'][:28]}")
        else:
            if use_local:
                dur = synth_local(speaker, seg["speech"], speed, cached)
            else:
                dur = synth_web(speaker, seg["speech"], speed, cached)
                time.sleep(1.1)
            shutil.copyfile(cached, wav)
            print(f"[{i:03d}/{len(segs)-1:03d}] synth  {dur:.2f}s | {seg['speech'][:28]}")

        seg_dur = lead_sec + dur + float(seg.get("hold", 1.7))
        durations[str(i)] = round(seg_dur, 3)
        total += seg_dur

    timings_path = work_dir / "timings.json"
    timings_path.write_text(
        json.dumps({"id": ep_id, "lead": lead_sec, "total": round(total, 2), "durations": durations}, indent=2),
        encoding="utf-8",
    )
    print(f"=== Done! Total duration: {total:.2f}s ({total / 60:.2f} min) -> {timings_path} ===")


if __name__ == "__main__":
    main()
