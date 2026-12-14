import json,re,sys
TONES={'sky','peach','mint'}
TM={'neutral':'sky','accent':'sky','good':'mint','ok':'mint','warn':'peach','bad':'peach'}
TITLES={1:'数の表現',2:'ブール代数と論理ゲート',3:'カルノー図と簡単化',4:'組合せ回路',5:'加算器と算術回路',6:'ラッチとフリップフロップ',7:'レジスタとカウンタ',8:'状態機械',9:'タイミングとまとめ'}
def fix_tone(o):
  if isinstance(o,dict):
    for k,v in list(o.items()):
      if k=='tone' and isinstance(v,str) and v not in TONES: o[k]=TM.get(v,'sky')
      else: fix_tone(v)
  elif isinstance(o,list):
    for v in o: fix_tone(v)
def sp(x):
  x=re.sub(r'[「」『』]','',x)
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  return x.replace('並べ','ならべ').replace('並ん','ならん').replace('値','あたい')
base=json.load(open('briefs/dsa_ch10v1.json'))
for n in range(1,10):
  t=open(f'gemini/logic/logic_p{n}_gemini_raw.txt',encoding='utf-8-sig').read()
  t=re.sub(r'\}\}\s*\n\s*\{"id"','}},\n{"id"',t[t.index('{'):t.rindex('}')+1])
  j=json.loads(t)
  b={k:v for k,v in base.items() if k!='scenes'}
  b['id']=f'logic_p{n}'; b['title']=f'パート{n} {TITLES[n]}'
  b['thumbnail']=dict(base['thumbnail'],badge='院試対策',topTitle='論理回路',subTitle='完全解説',kpiLabel='全9パート')
  for sc in j['scenes']:
    fix_tone(sc)
    for c in sc['narration']: c['speech']=sp(c.get('speech') or c['text'])
    sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
    d=sc.setdefault('data',{})
    if sc['template']=='StepTrace':
      d.setdefault('title',sc.get('heading',''))
      for r in d.get('rows',[]):
        if 'step' in r and 'note' not in r: r['note']=r.pop('step')
        r.setdefault('tone','sky')
      d['rows']=d.get('rows',[])[:6]
    if sc['template']=='SummaryTable' and all('at' in r for r in d.get('rows',[])): d['rowsAt']=[r['at'] for r in d['rows']]; d['pillAt']=len(sc['narration'])-1
    if sc['template']=='CompareStack':
      cs=d.get('cards',[])
      if cs and cs[0].get('at',0)!=0: cs[0]['at']=0
  b['scenes']=j['scenes']
  json.dump(b,open(f'briefs/logic_p{n}.json','w'),ensure_ascii=False,indent=1)
  print(n,len(b['scenes']),sorted({s['template'] for s in b['scenes']}))
