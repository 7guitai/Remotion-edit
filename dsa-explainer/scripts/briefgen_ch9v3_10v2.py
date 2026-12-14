import json
b=json.load(open('briefs/dsa_ch9v2.json')); b['id']='dsa_ch9v3'
S={s['id']:s for s in b['scenes']}
for s in b['scenes']:
  for c in s['narration']:
    c['speech']=c['speech'].replace('しんかぎか','しんか、ぎか')
    c['text']=c['text'].replace('PノットイコールNP','P ≠ NP').replace('PイコールNP','P = NP')
d=S['c9_s08']['data']; d['branches'][1]['at']=2; d['branches'][2]['at']=2; d['pillAt']=3
json.dump(b,open('briefs/dsa_ch9v3.json','w'),ensure_ascii=False,indent=1)
b=json.load(open('briefs/dsa_ch10v1.json')); b['id']='dsa_ch10v2'
S={s['id']:s for s in b['scenes']}
for s in b['scenes']:
  for c in s['narration']:
    c['speech']=c['speech'].replace('価あたい','、かち').replace('数あたい','、すうち')
    c['text']=c['text'].replace('4000年','約3800年')
for sid in ('c10_s01','c10_s02'):
  S[sid]['data']=json.loads(json.dumps(S[sid]['data'],ensure_ascii=False).replace('約4000年','約3800年').replace('4000年','約3800年'))
rows=S['c10_s05']['data']['rows']
for r,(t,a) in zip(rows,[("分割：巨大なデータを何千台へ配る",0),("Map：各台が担当分を同時に処理",1),("仕分け：同じキーどうしを集める",2),("Reduce：集計して最終結果を出力",2)]): r['expr']=t; r['at']=a
n=S['c10_s05']['narration'][2]; n['text']='各台が処理するMapのあと、同じ項目を集めて合算するReduceで答えをまとめます。'; n['speech']='各台が処理するマップのあと、同じ項目を集めて合算するリデュースで答えをまとめます。'
S['c10_s10']['data']['rowsAt']=[0,1,2,2]
json.dump(b,open('briefs/dsa_ch10v2.json','w'),ensure_ascii=False,indent=1)
