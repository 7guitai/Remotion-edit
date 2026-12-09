#!/usr/bin/env python3
# 台本テキスト(.txt)をエピソードJSONに変換する。使い方: python3 scripts/txt_to_episode.py episodes/<id>.txt episodes/sleep-overthinking-60min.json episodes/<id>.json
# 書式: "@ ラベル|写真" = はじめに/おわりに, "# NN  章ラベル|章タイトル(/で改行)|写真" = 章, その他 = セリフ（|で字幕改行）
import json,sys,re
src,base,out=sys.argv[1:4]
ep=json.load(open(base))
segs=[]
ep_meta=dict(id="sleep-kizukai-60min",
 title="【睡眠導入・聞き流し60分】人に気を使いすぎて疲れた夜に。心がほどけていく心理学の話｜ちょこっと日和",
 mainTitle="人に気を使いすぎて疲れた夜に。",subTitle="心がほどけていく心理学の話",
 thumbnailHeadline="気を使いすぎて\n疲れた夜に。",thumbnailPhoto="warm_candle",
 descriptionIntro="人の顔色を見て、言葉を選んで、気がつけば心がくたくたになっている。そんな夜のための、静かな心理学の話です。\n気疲れが起きる脳の仕組みから、相手の気持ちと自分の気持ちを分ける考え方、そして体の力を抜いて眠りへ向かう時間まで、20章でゆっくりお話しします。\n覚えようとしなくて大丈夫です。途中で眠ってしまっても、そのままラジオのように流しておいて構いません。\n最後の6分間は、音楽だけの静かな時間です。",
 hashtags=["睡眠導入","心理学","気疲れ","聞き流し","寝落ち","ちょこっと日和"])
ep.update(ep_meta)
def pace(ci):
    if ci<=4: return 0.89 if ci else 0.90, 2.05
    if ci<=15: return 0.87, 2.4
    if ci<=20: return 0.84, 2.9
    return 0.83, 3.0
def width(s): return len(s)
def rows_ok(rows): return len(rows)<=2 and all(width(r)<=28 for r in rows)
def chunk(parts):
    # greedily pack parts into segments of <=2 rows each <=28
    out=[];cur=[]
    for p in parts:
        if width(p)>28: raise SystemExit("too long row: "+p)
        if len(cur)==2: out.append(cur);cur=[]
        cur.append(p)
    if cur: out.append(cur)
    return out
ci=0;chap="";photo=None
title_photo=None
for ln in open(src,encoding='utf-8'):
    ln=ln.rstrip('\n')
    if not ln.strip(): continue
    if ln.startswith('@ '):
        chap,photo=ln[2:].split('|'); ci = 0 if chap=="はじめに" else 21
        if title_photo is None:
            title_photo=photo
            segs.append(dict(type="title_card",photo=photo,chapter="",duration=6.5,title=ep['mainTitle'],subtitle=ep['subTitle']))
        continue
    if ln.startswith('# '):
        label,title,photo=ln[2:].split('|'); ci=int(label[:2]); chap=label
        segs.append(dict(type="chapter_card",photo=photo,chapter=chap,duration=4.5,chapterNum=f"第 {ci} 章",title=title.replace('/','\n')))
        continue
    sp,ho=pace(ci)
    parts=ln.split('|')
    groups=[parts] if rows_ok(parts) else chunk(parts)
    for i,g in enumerate(groups):
        t='\n'.join(g)
        segs.append(dict(type="narration",photo=photo,chapter=chap,speed=sp,hold=(ho if i==len(groups)-1 else 0.6),text=t,speech=''.join(g)))
segs.append(dict(type="outro_music",photo="calm_night_sky",chapter="",duration=360.0,title="おやすみなさい",subtitle="ちょこっと日和  |  夜の心理学・脳科学"))
# chapter titles rows check
for s in segs:
    if s['type']=='chapter_card':
        for r in s['title'].split('\n'):
            if len(r)>24: print("long chapter row",r)
ep['segments']=segs
json.dump(ep,open(out,'w'),ensure_ascii=False,indent=1)
n=[s for s in segs if s['type']=='narration']
print(len(n),sum(len(s['speech']) for s in n))
