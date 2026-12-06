"""人形の顔（球の正距円筒）と胴（円筒）の模様を描いて assets/gen/ に書く。"""
import math
from pathlib import Path
import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent.parent
OUT = R / "assets" / "gen"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 顔: u = az/360+0.5, v = el/180+0.5（正面 +x が u=0.5）
W, H = 4096, 2048
az = (np.arange(W) + 0.5) / W * 360 - 180
el = 90 - (np.arange(H) + 0.5) / H * 180
AZ, EL = np.meshgrid(az, el)
CE = np.cos(np.radians(EL))
rgba = np.zeros((H, W, 4), np.float32)


def over(col, a):
    a = np.clip(a, 0, 1)[..., None]
    c = np.array(col + (1.0,), np.float32)
    rgba[:] = rgba * (1 - a) + c * a


def ell(a0, e0, ra, re):
    """角度の楕円（中心 a0,e0、半径 ra,re 度）の正規化距離"""
    return np.sqrt(((AZ - a0) * CE / ra) ** 2 + ((EL - e0) / re) ** 2)


def soft(d, edge=0.08):
    return np.clip((1 - d) / edge, 0, 1)


# 髪（おかっぱ）: 前は眉の上まで、横と後ろは下まで
aa = np.abs(AZ)
t = np.clip((aa - 42) / 30, 0, 1)
t = t * t * (3 - 2 * t)
bound = 19 * (1 - t) + (-34) * t
# 前髪の毛先をすこし波打たせる
bound += (1 - t) * 1.6 * np.cos(np.radians(AZ) * 26)
hair = np.clip((EL - bound) / 0.9, 0, 1)
over((0.035, 0.022, 0.016), hair)
# 髪のつや（細い筋）
shine = np.exp(-((EL - (bound + 9)) / 2.2) ** 2) * (aa < 70) * hair * 0.25
# (つやの筋はなし)
# 頬
for s in (-1, 1):
    d = ell(29 * s, -7, 8.5, 6.0)
    over((0.96, 0.45, 0.45), np.exp(-(d ** 2) * 2.2) * 0.75)
# 目
for s in (-1, 1):
    over((0.03, 0.025, 0.03), soft(ell(16.5 * s, 3.5, 3.0, 5.0), 0.12))
    over((1.0, 1.0, 1.0), soft(ell(16.5 * s - 1.0, 5.4, 0.85, 1.2), 0.25) * 0.95)
    # 眉
    db = np.abs(EL - (12.5 + 0.035 * (AZ - 16.5 * s) ** 2 * -1)) / 0.55
    over((0.10, 0.06, 0.04), soft(db, 0.5) * (np.abs(AZ - 16.5 * s) < 4.0))
# 口（にっこり）
dm = np.abs(EL - (-17.0 + 0.055 * AZ ** 2)) / 0.75
over((0.62, 0.12, 0.10), soft(dm, 0.5) * (np.abs(AZ) < 6.2))

img = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
Image.fromarray(img, "RGBA").resize((2048, 1024), Image.LANCZOS).save(OUT / "face.png")

# ---------------------------------------------------------------- 胴: u = 角度/360+0.5（正面 +x が u=0.5）、v = 高さ / 11.6cm
W, H = 4096, 2048
uu = (np.arange(W) + 0.5) / W
vv = 1 - (np.arange(H) + 0.5) / H
U, V = np.meshgrid(uu, vv)
rgb = np.zeros((H, W, 3), np.float32)
rgb[:] = (0.035, 0.30, 0.36)        # 青緑の漆
def band(v0, v1, col, e=0.002):
    a = np.clip((V - v0) / e, 0, 1) * np.clip((v1 - V) / e, 0, 1)
    rgb[:] = rgb * (1 - a[..., None]) + np.array(col) * a[..., None]
band(0.0, 0.07, (0.62, 0.42, 0.24))          # すそは木地
band(0.07, 0.085, (0.85, 0.62, 0.16))        # 金の線
band(0.80, 0.815, (0.85, 0.62, 0.16))
band(0.815, 1.0, (0.93, 0.90, 0.84))         # えり（白）
band(0.87, 0.885, (0.75, 0.16, 0.12))
# 花（5枚の花びら）を胴のまわりに2段
X = U * 2 * math.pi * 2.9     # cm（胴の半径 ~2.9cm）
Y = V * 11.6
def flower(cx, cy, r, col, core):
    dx = X - cx
    dx = (dx + math.pi * 2.9) % (2 * math.pi * 2.9) - math.pi * 2.9
    dy = Y - cy
    rr = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    pet = r * (0.62 + 0.38 * np.abs(np.cos(th * 2.5)))
    a = np.clip((pet - rr) / 0.06, 0, 1)
    rgb[:] = rgb * (1 - a[..., None]) + np.array(col) * a[..., None]
    a = np.clip((r * 0.28 - rr) / 0.05, 0, 1)
    rgb[:] = rgb * (1 - a[..., None]) + np.array(core) * a[..., None]
C = 2 * math.pi * 2.9
for k in range(6):
    flower(C * (0.5 + k / 6), 5.6, 1.35, (0.86, 0.22, 0.20), (0.98, 0.80, 0.25))
for k in range(6):
    flower(C * (0.5 + (k + 0.5) / 6), 2.7, 0.8, (0.97, 0.93, 0.86), (0.86, 0.22, 0.20))
    flower(C * (0.5 + (k + 0.5) / 6), 8.2, 0.7, (0.97, 0.93, 0.86), (0.86, 0.22, 0.20))
img = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
Image.fromarray(img, "RGB").resize((2048, 1024), Image.LANCZOS).save(OUT / "body.png")
print("ok")
