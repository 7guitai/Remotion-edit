import json,re
t=open('gemini/ch9-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch8v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch9v1'; b['title']='第9章 速く解けない問題'
b['thumbnail']={"badge":"歴史で学ぶ・第9章","topTitle":"解けない壁","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["都市が20個","全部の順路"],"arrowLabel":"解くのは難しく、確かめるのは一瞬","kpiLabel":"順路の数","kpiBefore":"5都市 12通り","kpiAfter":"20都市 約6京","kpiFootnote":"巡回セールスマン問題とP対NP"}
S={s['id']:s for s in j['scenes']}
c=S['c9_s10']['narration'][1]; c['text']='100点満点の完璧な答えをあきらめ、十分よい答えを速く出す工夫が使われています。'
S['c9_s06']['data'].update({"diagramType":"artifact","artifact":{"lines":["どんなNPの問題も","↓","SATに変換できる","↓","NP完全"],"at":[2,2,2,3,3]},"bulletsAt":[0,2,3],"bullets":["1971年の論文でNP完全の考えを示した","NPのどんな問題もSATに変換できると証明","1982年にチューリング賞を受賞"]})
def sp(x):
  x=x.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび').replace('値','あたい').replace('他の','ほかの').replace('辺','へん')
  x=x.replace('P＝NP','ピーイコールエヌピー').replace('P対NP','ピーたいエヌピー')
  x=re.sub(r'(?<![A-Za-z])NP(?![A-Za-z])','エヌピー',x); x=re.sub(r'(?<![A-Za-z])P(?![A-Za-z])','ピー',x)
  x=x.replace('SAT','サット').replace('AI','エーアイ').replace('100万件','ひゃくまんけん')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if re.search(r'[A-Za-z]',c['speech']): print('LATIN',sc['id'],c['speech'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
  dd=sc['data']
  if sc['template']=='SummaryTable' and all('at' in r for r in dd.get('rows',[])): dd['rowsAt']=[r['at'] for r in dd['rows']]; dd['pillAt']=len(sc['narration'])-1
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch9v1.json','w'),ensure_ascii=False,indent=1)
