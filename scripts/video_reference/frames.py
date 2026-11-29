"""frames ステージ: 各カットの代表フレームと境界前後のフレームを抽出し、コンタクトシートを作る。

フレームはデコード順の index（ffmpeg select の n）で指定するため、PTS と 1:1 に対応する。
切り替え直後のフレーム（トランジション混入）を避けるため、"start" はカット2枚目、"end" は最後から2枚目。
"""
from __future__ import annotations

from pathlib import Path

from .common import REPO_ROOT, StageError, require_tool, rel, run

POSITIONS_BASIC = ["start", "mid", "end"]
POSITIONS_DENSE = ["start", "q25", "mid", "q75", "end"]


def pick_indices(first: int, last: int, dense: bool) -> dict[str, int]:
    n = last - first + 1
    if n <= 0:
        return {}
    if n <= 2:
        idx = {"start": first, "end": last}
        return idx if first != last else {"mid": first}
    out = {
        "start": first + 1,
        "q25": first + round((n - 1) * 0.25),
        "mid": first + (n - 1) // 2,
        "q75": first + round((n - 1) * 0.75),
        "end": last - 1,
    }
    keep = POSITIONS_DENSE if dense else POSITIONS_BASIC
    return {k: v for k, v in out.items() if k in keep}


def extract_frames(input_path: Path, indices: dict[int, Path], width: int) -> None:
    """index → 出力パス。1 回のデコードで全フレームを取り出す。"""
    require_tool("ffmpeg")
    if not indices:
        return
    order = sorted(indices)
    tmp_dir = next(iter(indices.values())).parent / ".tmp_extract"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for p in tmp_dir.glob("*"):
        p.unlink()
    # select 式が長くなりすぎないよう分割
    for chunk_start in range(0, len(order), 200):
        chunk = order[chunk_start:chunk_start + 200]
        expr = "+".join(f"eq(n\\,{i})" for i in chunk)
        pattern = tmp_dir / "f_%06d.jpg"
        run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", str(input_path), "-map", "0:v:0",
             "-vf", f"select={expr},scale={width}:-2:flags=bicubic", "-fps_mode", "passthrough", "-q:v", "3",
             "-start_number", "0", str(pattern)])
        produced = sorted(tmp_dir.glob("f_*.jpg"))
        if len(produced) != len(chunk):
            raise StageError(f"抽出フレーム数が一致しません（要求 {len(chunk)} / 実際 {len(produced)}）")
        for idx, src in zip(chunk, produced):
            dst = indices[idx]
            dst.parent.mkdir(parents=True, exist_ok=True)
            src.replace(dst)
    tmp_dir.rmdir()


def frames_stage(input_path: Path, job_dir: Path, detect: dict, *, dense: bool, width: int = 360) -> dict:
    frames_dir = job_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    pts = detect["pts_s"]
    requests: dict[int, Path] = {}
    per_cut = []
    for cut in detect["cuts"]:
        picks = pick_indices(cut["first_frame"], cut["last_frame"], dense)
        items = []
        for pos, idx in picks.items():
            path = frames_dir / f"{cut['id']}_{pos}_f{idx:06d}.jpg"
            requests[idx] = path
            t_ms = min(max(int(round(pts[idx] * 1000)), cut["start_ms"]), cut["end_ms"] - 1)
            items.append({"position": pos, "index": idx, "time_ms": t_ms, "path": path})
        boundary = []
        if cut["first_frame"] > 0:
            for tag, idx in (("before", cut["first_frame"] - 1), ("after", cut["first_frame"])):
                path = frames_dir / f"{cut['id']}_boundary-{tag}_f{idx:06d}.jpg"
                requests[idx] = requests.get(idx, path)
                boundary.append({"tag": tag, "index": idx, "time_ms": int(round(pts[idx] * 1000)), "path": requests[idx]})
        per_cut.append({"id": cut["id"], "frames": items, "boundary": boundary})
    extract_frames(input_path, requests, width)
    # 同じ index を複数用途で使う場合はパスを共有
    for c in per_cut:
        for it in c["frames"]:
            it["path"] = rel(requests[it["index"]], job_dir)
        for b in c["boundary"]:
            b["path"] = rel(requests[b["index"]], job_dir)
    return {"cuts": per_cut, "width": width, "dense": dense}


def _font(size: int):
    from PIL import ImageFont

    for cand in (REPO_ROOT / "public/fonts/MPLUSRounded1c-Medium.ttf",):
        if cand.exists():
            try:
                return ImageFont.truetype(str(cand), size)
            except OSError:
                pass
    return ImageFont.load_default()


def contact_sheets(job_dir: Path, frames: dict, *, thumb_w: int = 200, rows_per_sheet: int = 24) -> list[str]:
    """カット1行のコンタクトシート。カットID・位置・時刻を焼き込む（分析用のみ。公開しない）。"""
    from PIL import Image, ImageDraw

    cuts = frames["cuts"]
    if not cuts:
        return []
    cols = max(len(c["frames"]) for c in cuts) + 2  # 境界前後の2枚
    font = _font(14)
    small = _font(12)
    first = next((it for c in cuts for it in c["frames"]), None)
    if first is None:
        return []
    with Image.open(job_dir / first["path"]) as im:
        thumb_h = int(im.height * thumb_w / im.width)
    label_h = 22
    head_w = 70
    outputs = []
    for page, start in enumerate(range(0, len(cuts), rows_per_sheet)):
        rows = cuts[start:start + rows_per_sheet]
        sheet = Image.new("RGB", (head_w + cols * (thumb_w + 6) + 6, 30 + len(rows) * (thumb_h + label_h + 8)), "#202020")
        d = ImageDraw.Draw(sheet)
        d.text((8, 6), "analysis only / 分析用（公開・再配布しない）  [boundary-before | boundary-after | start mid end]", fill="#ffcc66", font=small)
        for r, c in enumerate(rows):
            y = 30 + r * (thumb_h + label_h + 8)
            d.text((8, y + thumb_h // 2), c["id"], fill="#ffffff", font=font)
            entries = [(f"|<{b['tag']}", b) for b in c["boundary"]]
            if not c["boundary"]:
                entries = [("(start)", None), ("", None)]
            elif len(entries) == 1:
                entries.append(("", None))
            entries += [(it["position"], it) for it in c["frames"]]
            for col, (label, it) in enumerate(entries):
                x = head_w + 6 + col * (thumb_w + 6)
                if it is None:
                    d.rectangle([x, y, x + thumb_w, y + thumb_h], outline="#444444")
                    d.text((x + 6, y + 6), label, fill="#888888", font=small)
                    continue
                with Image.open(job_dir / it["path"]) as im:
                    im = im.convert("RGB").resize((thumb_w, thumb_h))
                    sheet.paste(im, (x, y))
                t = it.get("time_ms")
                if t is None:
                    idx = it["index"]
                    t_label = f"f{idx}"
                else:
                    t_label = f"{t / 1000:.3f}s"
                d.text((x + 2, y + thumb_h + 3), f"{label} {t_label}", fill="#dddddd", font=small)
        name = "contact-sheet.png" if page == 0 else f"contact-sheet-{page + 1:02d}.png"
        out = job_dir / name
        tmp = out.with_suffix(".tmp.png")
        sheet.save(tmp)
        tmp.replace(out)
        outputs.append(name)
    return outputs
