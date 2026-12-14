import json
b=json.load(open('briefs/dsa_ch7v1.json')); b['id']='dsa_ch7v2'
S={s['id']:s for s in b['scenes']}
for s in b['scenes']:
  for c in s['narration']:
    c['speech']=c['speech'].replace('100万件','ひゃくまんけん').replace('読み直す','読み出す')
    c['text']=c['text'].replace('読み直す','読み出す')
d=S['c7_s11']['data']; d['rowsAt']=[1,2,3,4]; d['pillAt']=4
json.dump(b,open('briefs/dsa_ch7v2.json','w'),ensure_ascii=False,indent=1)
