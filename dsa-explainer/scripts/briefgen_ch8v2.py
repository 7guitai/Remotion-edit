import json
b=json.load(open('briefs/dsa_ch8v1.json')); b['id']='dsa_ch8v2'
S={s['id']:s for s in b['scenes']}
for s in b['scenes']:
  for c in s['narration']:
    c['speech']=c['speech'].replace('辺','へん').replace('レオンハルト・オイラー','レオンハルト、オイラー').replace('レオンハルトオイラー','レオンハルト、オイラー')
d=S['c8_s01']['data']; d['cards'][1]['at']=3; d['takeaway']['at']=3
for n in S['c8_s09']['data']['states'][2]['nodes']:
  if n['id']=='C': n['label']='C:∞'
S['c8_s13']['data']['rowsAt']=[0,2,3]
json.dump(b,open('briefs/dsa_ch8v2.json','w'),ensure_ascii=False,indent=1)
