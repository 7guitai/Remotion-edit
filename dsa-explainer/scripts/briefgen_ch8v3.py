import json
b=json.load(open('briefs/dsa_ch8v2.json')); b['id']='dsa_ch8v3'
S={s['id']:s for s in b['scenes']}
for n in S['c8_s10']['data']['states'][0]['nodes']:
  if n['id']=='G': n['label']='G:∞'
S['c8_s07']['data']['artifact']['at']=[0,0,2,2,3]
for r in S['c8_s11']['data']['rows']:
  if r['expr'].startswith('5.'): r['at']=1
json.dump(b,open('briefs/dsa_ch8v3.json','w'),ensure_ascii=False,indent=1)
