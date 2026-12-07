"""1フレームおきにレンダリングしたカットの中間フレームを、双方向オプティカルフローで補間する。
（カメラだけが動く静止シーン用。カットをまたいでは補間しない）
  python3 tools/interpolate.py render/frames render/full      # 全フレームを render/full に揃える
  python3 tools/interpolate.py --test A B TRUE               # A,B から中間を作り TRUE と比較
"""
import json, sys, shutil
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def flow(a, b):
    ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
    dis.setFinestScale(0)
    dis.setPatchSize(12)
    dis.setPatchStride(4)
    dis.setGradientDescentIterations(25)
    dis.setVariationalRefinementIterations(10)
    return dis.calc(ga, gb, None)


def warp(img, fl, t):
    h, w = fl.shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(img, gx + fl[..., 0] * t, gy + fl[..., 1] * t, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def middle(a, b):
    fab = flow(a, b)
    fba = flow(b, a)
    # t=0.5 の画素 p は a の p - 0.5*f_ab(p) と b の p - 0.5*f_ba(p) に対応すると近似
    pa = warp(a, -fab, 0.5)
    pb = warp(b, -fba, 0.5)
    # 前後の一貫性で重み付け（遮蔽部分は整合する側を使う）
    ca = np.linalg.norm(fab + warp(fba, fab, 1.0), axis=2)
    cb = np.linalg.norm(fba + warp(fab, fba, 1.0), axis=2)
    ca, cb = warp(ca, -fab, 0.5), warp(cb, -fba, 0.5)
    wa_ = 1 / (1 + ca ** 2)
    wb_ = 1 / (1 + cb ** 2)
    s = wa_ + wb_
    out = (pa * (wa_ / s)[..., None] + pb * (wb_ / s)[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    if sys.argv[1] == "--test":
        a, b, t = (cv2.imread(p) for p in sys.argv[2:5])
        m = middle(a, b)
        blend = ((a.astype(np.float32) + b) / 2).astype(np.uint8)
        print("PSNR interp", cv2.PSNR(m, t), "PSNR naive blend", cv2.PSNR(blend, t))
        cv2.imwrite("/tmp/claude-0/interp_test.png", np.hstack([m, t, cv2.absdiff(m, t) * 4]))
        return
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    E = json.load(open(ROOT / "edit.json"))
    fps = E["fps"]
    for s in E["shots"]:
        f0, f1 = int(round(s["start"] * fps)) + 1, int(round(s["end"] * fps))
        for f in range(f0, f1 + 1):
            p, q = src / f"f{f:04d}.png", dst / f"f{f:04d}.png"
            if q.exists():
                continue
            if p.exists():
                shutil.copy(p, q)
                continue
            pa, pb = src / f"f{f-1:04d}.png", src / f"f{f+1:04d}.png"
            if not (pa.exists() and pb.exists() and f - 1 >= f0 and f + 1 <= f1):
                print("missing", f)
                continue
            cv2.imwrite(str(q), middle(cv2.imread(str(pa)), cv2.imread(str(pb))))
    print("done")


if __name__ == "__main__":
    main()
