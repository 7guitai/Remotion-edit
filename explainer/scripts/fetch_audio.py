#!/usr/bin/env python3
"""効果音（効果音ラボ）とBGM（甘茶の音楽工房）を public/ に取ってくる。どちらも無料・商用可、素材の再配布は不可"""
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SFX = {"anime": ['amount-display1', 'blink1', 'boyon1', 'correct1', 'correct2', 'cute-motion1', 'cute-pose1', 'cute-pose2', 'data-analysis1', 'dizzy1', 'don-1', 'dondonpafupafu1', 'doon1', 'drum-roll1', 'extend1', 'eye-shine1', 'hero1', 'hyun1', 'incorrect1', 'item-get1', 'jajean1', 'jean1', 'jump-anime1', 'kira1', 'kira2', 'levelup1', 'logo-animation1', 'machdash1', 'nyu1', 'nyu2', 'pa1', 'papa1', 'peta1', 'presentation-title1', 'puyon1', 'question1', 'question2', 'roll-finish1', 'sceneswitch1', 'sceneswitch2', 'shine1', 'shine3', 'shine5', 'shock1', 'shrink1', 'slide1', 'spotlight1', 'stunned1', 'surprise1', 'switch1', 'teardrop1', 'text-impact1', 'text-impact2', 'text-impact3', 'tin1', 'tirin1', 'title1', 'tsukkomi-1', 'typewriter-1'], "button": ['cursor1', 'cursor9', 'data-display1', 'data-display3', 'decision22', 'decision24', 'decision3', 'decision34', 'description-window1', 'menu1', 'message-display1', 'success1', 'warning1']}
BGM = ['happytime', 'houkagonoyuzora', 'lovelyflower', 'pugtoosanpo', 'ukiukilalala', 'wintercarnival']
def get(url, out, ref):
    if out.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-sf", "-o", str(out), "-H", f"Referer: {ref}", url], check=False)
for cat, names in SFX.items():
    for n in names:
        get(f"https://soundeffect-lab.info/sound/{cat}/mp3/{n}.mp3", ROOT / "public/sfx" / f"{n}.mp3", f"https://soundeffect-lab.info/sound/{cat}/")
for n in BGM:
    get(f"https://amachamusic.chagasi.com/mp3/{n}.mp3", ROOT / "public/bgm" / f"{n}.mp3", "https://amachamusic.chagasi.com/")
print("ok")
