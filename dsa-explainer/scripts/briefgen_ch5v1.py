import json,re
t=open('gemini/ch5-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch4v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch5v1'; b['title']='第5章 つなぐ'
b['thumbnail']={"badge":"歴史で学ぶ・第5章","topTitle":"つなぐ","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["100万個の配列","先頭に1つ追加"],"arrowLabel":"矢印でつなぐ（連結リスト）","kpiLabel":"動かす回数","kpiBefore":"100万回","kpiAfter":"矢印2本","kpiFootnote":"配列 → 連結リスト"}
S={s['id']:s for s in j['scenes']}
s=S['c5_s08']; s['data'].update({"diagramType":"artifact","artifact":{"lines":["長さが変わる記号の列","↓","次の場所を指す矢印","↓","リスト構造"],"at":[0,0,4,4,5]},"bulletsAt":[3,4,5],"name":"ニューウェル、ショー、サイモン"})
def sp(t):
  x=t.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび')
  x=x.replace('O(1)','オーいち').replace('O(n)','オーエヌ').replace('O記法','オー記法')
  x=x.replace('IPL','アイピーエル').replace('LISP','リスプ').replace('IBM','アイビーエム').replace('OS','オーエス').replace('値','あたい')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if re.search(r'[A-Za-z]',c['speech']) and not re.search(r'[A-Z]と|[A-Z]の|[A-Z]を|[A-Z]に',c['speech']): print('LATIN',sc['id'],c['speech'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch5v1.json','w'),ensure_ascii=False,indent=1)
