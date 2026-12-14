import json
b=json.load(open('briefs/dsa_ch9v1.json')); b['id']='dsa_ch9v2'
S={s['id']:s for s in b['scenes']}
for s in b['scenes']:
  for c in s['narration']:
    c['speech']=c['speech'].replace('最終章','さいしゅうしょう').replace('数独','すうどく').replace('真か偽か','しんかぎか')
S['c9_s01']['data']['rows'][0]['at']=0
S['c9_s03']['data']['cards'][0]['at']=0
S['c9_s04']['data']['cards'][0]['at']=0
S['c9_s11']['data']['left']['at']=0
d=S['c9_s06']['data']
d['artifact']={"lines":["SAT（充足可能性問題）","↓","どんなNPの問題も","SATに変換できる","↓","NP完全"],"at":[0,1,2,2,3,3]}
d['bullets'][2]='SATが最初のNP完全問題に'
S['c9_s07']['data']['events'][1]['sub']='21の難問がNP完全と証明'
st=S['c9_s12']['data']
if 'rowsAt' in st: st['rowsAt'][0]=0
for br in S['c9_s08']['data']['branches']:
  if br['label']=='巡回セールスマン': br['sublabel']='地図の色分けなども仲間'
json.dump(b,open('briefs/dsa_ch9v2.json','w'),ensure_ascii=False,indent=1)
