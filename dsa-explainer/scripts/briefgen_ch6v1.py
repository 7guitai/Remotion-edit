import json,re
t=open('gemini/ch6-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch5v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch6v1'; b['title']='第6章 名前から一発で探す'
b['thumbnail']={"badge":"歴史で学ぶ・第6章","topTitle":"名前で一発","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["100万人の名簿","名前で探す"],"arrowLabel":"名前→番地を計算（ハッシュ）","kpiLabel":"探す回数","kpiBefore":"100万回","kpiAfter":"ほぼ1回","kpiFootnote":"線形探索 → ハッシュテーブル"}
S={s['id']:s for s in j['scenes']}
# chaining cell label
for st in S['c6_s08']['data']['ops'][0]['states']:
  st['cells']=[('K→M' if c=='K,M' else c) for c in st['cells']]
# Luhn panel: no empty diagram
S['c6_s12']['data'].update({"diagramType":"artifact","artifact":{"lines":["言葉（キー）","↓ 計算","番地","↓ ぶつかったら","鎖でつなぐ"],"at":[1,1,2,2,2]},"bulletsAt":[1,2,3]})
# fact: open addressing ~1954 (Amdahl et al.)
S['c6_s13']['data']['events'][1]['year']='1954年ごろ'
def sp(x):
  x=x.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび')
  x=x.replace('O(1)','オーいち').replace('O(n)','オーエヌ')
  x=x.replace('KEN','ケン').replace('MAI','マイ').replace('AOI','アオイ').replace('IBM','アイビーエム').replace('Python','パイソン').replace('ID','アイディー').replace('AVL','エーブイエル').replace('値','ち')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['speech'])
    if re.search(r'[A-Za-z]',c['speech']): print('LATIN',sc['id'],c['speech'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch6v1.json','w'),ensure_ascii=False,indent=1)
