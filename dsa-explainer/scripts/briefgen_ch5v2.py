import json
exec(open('scripts/briefgen_ch5v1.py').read().replace("json.dump(b,open('briefs/dsa_ch5v1.json','w'),ensure_ascii=False,indent=1)",""))
b['id']='dsa_ch5v2'
S={s['id']:s for s in b['scenes']}
# opening: insert between B and C, no shifting in list view
s=S['c5_s01']
c=s['narration'][3]; c['text']="矢印をたった2本つけかえるだけで、1つもずらさずに入れられるのです。"; c['speech']=sp(c['text'])
c=s['narration'][0]; c['text']="100万個並んだ配列の途中に、新しいデータを1つ入れるとします。"; c['speech']=sp(c['text'])
c=s['narration'][1]; c['text']="配列では後ろの箱をすべてずらすため、最悪100万回近い移動が起きます。"; c['speech']=sp(c['text'])
s['data']['ops'][0]['states']=[
 {"cells":["A","B","C","D","E","F"],"label":"並んだ配列（100万個を想像）"},
 {"cells":["A","B","","C","D","E","F"],"hi":[3,4,5,6],"label":"後ろをすべて右へずらす"},
 {"cells":["A","B","X","C","D","E","F"],"hi":[2],"done":[3,4,5,6],"label":"ようやく1つ入った"},
 {"cells":["A","B","C","D","E","F"],"label":"次の場所だけ覚えておけば…"},
 {"cells":["A","B","C","D","E","F"],"hi":[1],"label":"B → X → C と矢印を2本つけかえるだけ"}]
s['data']['cells']=["A","B","C","D","E","F"]; s['data']['hideIndex']=True
s['data']['caption']="連結リストなら、ほかの箱は1つも動かない"; s['data']['captionAt']=3
S['c5_s05']['narration'][1]['speech']=S['c5_s05']['narration'][1]['speech'].replace('他の箱','ほかの箱')
for sid,ats in [('c5_s04',[0,1,2]),('c5_s11',[0,1,2])]:
  for br,a in zip(S[sid]['data']['branches'],ats): br['at']=a
ev=S['c5_s09']['data']['events']
ev[0]['sub']="リスト構造を利用"; ev[2]['label']="AIやOSの土台"; ev[2]['sub']="長さが変わるデータに"
s=S['c5_s10']; s['data']['vertical']=True; s['data']['hideIndex']=True
s=S['c5_s12']; s['data']['ops'][0]['states'][4]['cells']=["客3","客4","客5"]
json.dump(b,open('briefs/dsa_ch5v2.json','w'),ensure_ascii=False,indent=1)
