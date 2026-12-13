import json
exec(open('scripts/briefgen_ch3v1.py').read().replace("json.dump(b,open('briefs/dsa_ch3v1.json','w'),ensure_ascii=False,indent=1)",""))
b['id']='dsa_ch3v2'
S={s['id']:s for s in b['scenes']}
def setc(sid,i,text,speech=None):
  c=S[sid]['narration'][i]; c['text']=text; c['speech']=speech or sp(text)
# opening visual
s=S['c3_s01']; s['template']='NumeralCompare'
s['data']={"left":{"title":"バラバラのまま","lines":["1回目","2回目","3回目","  …","100万回目"],"note":"運が悪いと100万回","at":0,"countAt":2},
 "right":{"title":"小さい順に並べる","lines":["1回目","2回目","  …","20回目"],"note":"たった20回ほど","at":3},
 "takeaway":{"text":"第3章 探す：並べておくと、探すのが劇的に速くなる","at":3}}
s=S['c3_s02']; s['data']['caption']="左から1つずつ確かめる"; 
s=S['c3_s04']; s['data']['events'][0]['label']="古代の粘土板"; s['data']['events'][0]['sub']="数の順に並んだ逆数表"
s=S['c3_s05']; c=s['narration'][2]; c['speech']=c['speech'].replace('値','あたい')
s=S['c3_s06']; s['data']['caption']="真ん中を見て、半分を捨てる"; s['data']['captionAt']=2
s=S['c3_s07']
for r in s['data']['rows']: r['note']=r['note'].replace('2^10','2¹⁰').replace('2^20','2²⁰')
c=s['narration'][4]; c['speech']=c['speech'].replace('絞り込めます','しぼりこめます')
s=S['c3_s09']; s['data']['events'][0]['label']="モークリーの講義"; s['data']['events'][2]['sub']="プロの約9割が誤答"
s['data']['events'][1]['label']="どの個数でも動く版"
s=S['c3_s11']
setc('c3_s11',3,"すると値がマイナスに壊れます。車の距離計が一周して0に戻るような現象です。","するとあたいがマイナスに壊れます。車の距離計が一周して0に戻るような現象です。")
setc('c3_s11',4,"今は、右端と左端の差を2で割って左端に足すなど、上限を超えない形に直されています。")
s['narration'].insert(4,{"text":"このバグは、約9年間も気づかれませんでした。","speech":"このバグは、約9年間も気づかれませんでした。"})
for r in s['data']['rows']:
  if r['at']==4: r['at']=5
s['data']['result']['at']=5
s['data']['rows'][4]['note']="上限を超えない書き方に"
s=S['c3_s13']
setc('c3_s13',0,"データの個数をnとすると、線形探索の手間はO(n)と表します。","データの個数をエヌとすると、線形探索の手間は、オー、エヌと表します。")
setc('c3_s13',2,"一方、二分探索の手間はO(log n)と書きます。","一方、二分探索の手間は、オー、ログエヌと書きます。")
setc('c3_s13',3,"ログは、2で何回割ると1になるかの回数です。8なら4、2、1で3回です。","ログは、2で何回割ると1になるかの回数です。8なら、4、2、1で、3回です。")
s=S['c3_s16']; c=s['narration'][2]; c['speech']=c['speech'].replace('ならべ替え','ならべかえ')
for sc in b['scenes']:
  for c in sc['narration']:
    if '値' in c['speech']: print('値!',sc['id'],c['speech'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
json.dump(b,open('briefs/dsa_ch3v2.json','w'),ensure_ascii=False,indent=1)
