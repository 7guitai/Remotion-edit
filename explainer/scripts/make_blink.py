#!/usr/bin/env python3
"""立ち絵から「目を閉じた」差分（まばたき用）を作る: <pose>_blink.png / <pose>_talk_blink.png
目（黒目）を暗い画素のかたまりとして見つけ、肌色で塗ってから黒目を縦に潰して1本の線にする。
使い方: python3 scripts/make_blink.py konoha idle point surprise [--preview out.png]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from collections import deque

ROOT = Path(__file__).resolve().parent.parent


def blobs(mask):
    h, w = mask.shape
    seen = np.zeros_like(mask, bool)
    out = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                q = deque([(y, x)]); seen[y, x] = True; pts = []
                while q:
                    cy, cx = q.popleft(); pts.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True; q.append((ny, nx))
                out.append(pts)
    return out


def find_eyes(im, box=(340, 250, 660, 430)):
    """黒目（縦長で中が詰まった暗いかたまり）と、その上のまつげ線をまとめた範囲を返す"""
    a = np.asarray(im.convert('RGBA')).astype(int)
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1]
    lum = (sub[..., 0] * 0.3 + sub[..., 1] * 0.59 + sub[..., 2] * 0.11)
    mask = (lum < 70) & (sub[..., 3] > 200)
    info = []
    for b in blobs(mask):
        ys = [p[0] for p in b]; xs = [p[1] for p in b]
        bx0, by0, bx1, by1 = x0 + min(xs), y0 + min(ys), x0 + max(xs) + 1, y0 + max(ys) + 1
        info.append((bx0, by0, bx1, by1, len(b)))
    eyes = [i for i in info if 18 < i[2] - i[0] < 45 and 35 < i[3] - i[1] < 75 and i[4] / ((i[2] - i[0]) * (i[3] - i[1])) > 0.55]
    out = []
    for (ex0, ey0, ex1, ey1, _) in sorted(eyes)[:2]:
        ux0, uy0, ux1, uy1 = ex0, ey0, ex1, ey1
        for (bx0, by0, bx1, by1, n) in info:
            if n < 80 or (bx1 - bx0) > 75 or (by1 - by0) > 60:
                continue
            if bx1 > ex0 - 12 and bx0 < ex1 + 12 and ey0 - 25 <= by0 <= ey0 + 10 and by1 < ey1:
                ux0, uy0, ux1, uy1 = min(ux0, bx0), min(uy0, by0), max(ux1, bx1), max(uy1, by1)
        out.append(((ex0, ey0, ex1, ey1), (ux0, uy0, ux1, uy1)))
    return out


def close_eyes(im, eyes, skin):
    im = im.copy()
    d = ImageDraw.Draw(im)
    for (ex0, ey0, ex1, ey1), (ux0, uy0, ux1, uy1) in eyes:
        w, h = ex1 - ex0, ey1 - ey0
        # 目のまわりを肌色でぬりつぶす
        d.ellipse((ux0 - 7, uy0 - 6, ux1 + 7, ey1 + 7), fill=skin)
        # 閉じた目: 下向きにゆるい弧の線
        cy = ey0 + h * 0.66
        lx0, lx1 = ex0 - w * 0.32, ex1 + w * 0.32
        pts = [(lx0 + (lx1 - lx0) * t / 20, cy + 4 * (t / 20) * (1 - t / 20) * h * 0.2) for t in range(21)]
        d.line(pts, fill=(42, 34, 30, 255), width=7, joint='curve')
    return im


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    prev = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    if prev in args:
        args.remove(prev)
    ch, poses = args[0], args[1:]
    d = ROOT / 'public' / 'chars' / ch
    tiles = []
    for p in poses:
        base = Image.open(d / f'{p}.png').convert('RGBA')
        eyes = find_eyes(base)
        if len(eyes) != 2:
            print(p, 'eyes not found', eyes); continue
        # 肌色: 両目のあいだの肌
        (ex0, ey0, ex1, ey1), _ = eyes[0]
        (fx0, _, _, _), _ = eyes[1]
        mx, my = (ex1 + fx0) // 2, (ey0 + ey1) // 2
        a = np.asarray(base)[my - 6:my + 6, mx - 6:mx + 6, :3].reshape(-1, 3)
        skin = tuple(int(v) for v in np.median(a, axis=0)) + (255,)
        print(p, eyes, skin)
        for suf in ('', '_talk'):
            src = d / f'{p}{suf}.png'
            if src.exists():
                close_eyes(Image.open(src).convert('RGBA'), eyes, skin).save(d / f'{p}{suf}_blink.png')
        if prev:
            b = Image.open(d / f'{p}_blink.png')
            bg = Image.new('RGBA', b.size, 'white'); bg.alpha_composite(b)
            tiles.append(bg.crop((300, 180, 700, 480)))
    if prev and tiles:
        W = Image.new('RGB', (400 * len(tiles), 300), 'white')
        for i, t in enumerate(tiles):
            W.paste(t, (i * 400, 0))
        W.save(prev)


if __name__ == '__main__':
    main()
