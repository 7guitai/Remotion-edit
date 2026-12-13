import json
exec(open('scripts/briefgen_ch4v1.py').read().replace("json.dump(b,open('briefs/dsa_ch4v1.json','w'),ensure_ascii=False,indent=1)",""))
b['id']='dsa_ch4v2'
S={s['id']:s for s in b['scenes']}
for sc in b['scenes']:
  for c in sc['narration']:
    c['speech']=c['speech'].replace('手札','てふだ').replace('1の位','1のくらい')
c=S['c4_s09']['narration'][0]; c['text']="合わせる手順、マージを小さな例で見ます。2、5、8と、1、4、7です。"; c['speech']=c['text']
c=S['c4_s10']['narration'][2]; c['text']="ロシア語の単語を辞書順に並べる必要があり、新しい方法を思いつきます。"; c['speech']=sp(c['text'])
S['c4_s15']['data']['events'][1]['label']="マージソート"; S['c4_s15']['data']['events'][1]['sub']="ノイマン：分けて合わせる"
S['c4_s15']['data']['events'][2]['label']="クイックソート"; S['c4_s15']['data']['events'][2]['sub']="ホーア：基準で分ける"
s16=S['c4_s16']; s16['data']['title']="小さい順に並べた配列"
last=s16['narration'].pop()
nxt={"id":"c4_s17","template":"BigStatement","chapter":s16['chapter'],"heading":"次章「つなぐ」へ","sfx":"pon",
 "narration":[last],"data":{"kicker":"NEXT CHAPTER 05","text":"箱を鎖のように\nつないだら？","sub":"第5章：連結リスト","tone":"mint"},
 "startFrame":0,"durationFrames":0,"beat2Frame":0}
b['scenes'].append(nxt)
json.dump(b,open('briefs/dsa_ch4v2.json','w'),ensure_ascii=False,indent=1)
