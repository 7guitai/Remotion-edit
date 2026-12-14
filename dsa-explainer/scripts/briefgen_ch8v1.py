import json,re
t=open('gemini/ch8-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch7v1.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch8v1'; b['title']='第8章 つながりをたどる'
b['thumbnail']={"badge":"歴史で学ぶ・第8章","topTitle":"最短の道","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["何万もの駅","全部の道順"],"arrowLabel":"近い点から確定（ダイクストラ法）","kpiLabel":"最短経路","kpiBefore":"総当たり","kpiAfter":"一瞬","kpiFootnote":"1736年オイラー → 1956年ダイクストラ"}
S={s['id']:s for s in j['scenes']}
# Konigsberg multi-edges (7 bridges)
KE=[["N","A"],["N","A"],["A","S"],["A","S"],["A","D"],["N","D"],["D","S"]]
for k,st in enumerate(S['c8_s03']['data']['states']):
  if st['edges']: st['edges']=KE
  st['path']=[]
# Dijkstra weights
W={("S","A"):4,("S","B"):2,("B","A"):1,("B","C"):5,("A","C"):2,("A","G"):6,("C","G"):1}
for sid in ('c8_s09','c8_s10'):
  for st in S[sid]['data']['states']:
    st['edges']=[[a,b2,W.get((a,b2),W.get((b2,a)))] for a,b2,*_ in st['edges']]
  S[sid]['data']['caption']='線の数字は距離。「：」の後ろは出発点からの最短の記録'
d=S['c8_s07']['data']
d.update({"diagramType":"artifact","artifact":{"lines":["1956年 アムステルダム","↓","カフェで約20分","↓","1959年 3ページの論文"],"at":[1,1,2,2,3]}})
if len(d.get('bullets',[]))==3: d['bulletsAt']=[0,2,3]
def sp(x):
  x=x.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび').replace('値','あたい').replace('他の','ほかの')
  x=x.replace('P対NP','ピーたいエヌピー').replace('100万件','ひゃくまんけん')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
  dd=sc['data']
  if sc['template']=='SummaryTable' and 'rowsAt' not in dd and all('at' in r for r in dd.get('rows',[])): dd['rowsAt']=[r['at'] for r in dd['rows']]; dd['pillAt']=len(sc['narration'])-1
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch8v1.json','w'),ensure_ascii=False,indent=1)
b=json.load(open('briefs/dsa_ch8v1.json')); S={s['id']:s for s in b['scenes']}
S['c8_s07']['data'].update(bullets=["1956年、カフェで約20分で考えたとされる","1959年に論文で発表","未確定で一番近い点を確定し、隣を更新"],bulletsAt=[2,3,3])
S['c8_s13']['data']['rowsAt']=[1,2,3]
json.dump(b,open('briefs/dsa_ch8v1.json','w'),ensure_ascii=False,indent=1)
