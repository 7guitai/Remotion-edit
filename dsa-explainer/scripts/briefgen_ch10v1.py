import json,re
t=open('gemini/ch10-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch9v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch10v1'; b['title']='第10章 手順は世界をどう変えたか'
b['thumbnail']={"badge":"歴史で学ぶ・最終章","topTitle":"手順が世界を","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["粘土板","検索・暗号・AI"],"arrowLabel":"約3800年つづく「手順」の物語","kpiLabel":"全10章","kpiBefore":"紀元前1800年","kpiAfter":"いま","kpiFootnote":"PageRank・RSA・MapReduce・Transformer"}
S={s['id']:s for s in j['scenes']}
d=S['c10_s11']['data']
d.update({"bullets":["インドの数字と計算の手順を本にまとめた","名前がラテン語で Algoritmi と書かれた","それが「アルゴリズム」の語源に"],"bulletsAt":[0,0,0],"diagramType":"artifact","artifact":{"lines":["9世紀 バグダード","↓","アル＝フワーリズミー","↓","アルゴリズム"],"at":[0,0,0,0,0]},"diagramCaption":"約3800年の手順の歴史は、今もあなたの目の前で続いている"})
def sp(x):
  x=x.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび').replace('値','あたい').replace('他の','ほかの').replace('辺','へん').replace('最終章','さいしゅうしょう')
  x=x.replace('PageRank','ページランク').replace('RSA','アールエスエー').replace('MapReduce','マップリデュース').replace('Map','マップ').replace('Reduce','リデュース').replace('Google','グーグル').replace('Transformer','トランスフォーマー').replace('AI','エーアイ').replace('P対NP','ピーたいエヌピー').replace('アル＝フワーリズミー','アルフワーリズミー').replace('O(1)','オーいち').replace('AVL','エーブイエル').replace('B木','ビー木')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if re.search(r'[A-Za-z]',c['speech']): print('LATIN',sc['id'],c['speech'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
  dd=sc['data']
  if sc['template']=='SummaryTable' and all('at' in r for r in dd.get('rows',[])): dd['rowsAt']=[r['at'] for r in dd['rows']]; dd['pillAt']=len(sc['narration'])-1
  if sc['template']=='CompareStack':
    cs=dd.get('cards',[])
    if cs and cs[0].get('at',0)!=0: cs[0]['at']=0
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch10v1.json','w'),ensure_ascii=False,indent=1)
