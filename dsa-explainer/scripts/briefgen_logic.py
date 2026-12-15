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
  x=re.sub(r'(?<![一-龥])正(?=[＋+、。とがはもでのた→]|$)','せい',x)
  x=re.sub(r'(?<![一-龥])負(?=[＋+、。とがはもでのた→]|$)','ふ',x)
  x=re.sub(r'([0-9０-９一二三四五六七八九十]+)発目',r'\1回目',x)
  x=re.sub(r'([0-9０-９一二三四五六七八九十]+)行目',r'\1ぎょうめ',x).replace('の行','のぎょう').replace('1行ずつ','いちぎょうずつ').replace('行ずつ','ぎょうずつ')
  x=re.sub(r'(?<![A-Za-z])([A-Za-z0-9]+)=([0-9A-Za-z])',r'\1イコール\2',x)
  x=re.sub(r'(?<=[絶対最大小数理期待])あたい','ち',x)
  return x.replace('並べ','ならべ').replace('並ん','ならん')

def first(d,*ks,default=''):
  for k in ks:
    if d.get(k) not in (None,''): return d[k]
  return default
def norm(sc):
  t=sc['template']; d=sc['data']
  if t=='TitleCover':
    d.setdefault('eyebrow',first(d,'part','partLabel',default='LOGIC CIRCUITS'))
    d.setdefault('subtitle',first(d,'tagline',default=''))
    d.setdefault('badges',['論理回路','院試対策'])
  elif t=='BigStatement':
    d.setdefault('text',first(d,'statement',default=sc.get('heading','')))
    if 'lead' in d: d.setdefault('kicker',d['lead'])
    d.setdefault('tone','sky')
  elif t=='CompareStack':
    for i,c in enumerate(d.get('cards',[])):
      body=first(c,'body','desc')
      c.setdefault('points',[p for p in body.replace('。','。\n').split('\n') if p.strip()][:3] if body else [])
      c.setdefault('badge',first(c,'tag',default=chr(65+i)))
      c.setdefault('subtitle',''); c.setdefault('metric',first(c,'tag',default=''))
      c.setdefault('tone',['peach','sky','mint'][i%3])
      c['beat']=1 if i==0 else (c['beat'] if c.get('beat') in (1,2) else 2)
    d.setdefault('takeaway',{"text":d.get('title',sc.get('heading','')),"tone":"mint"})
  elif t=='AnatomyBox':
    d.setdefault('mode','branchTree'); d.setdefault('rootLabel',first(d,'root',default=sc.get('heading','')))
    d.setdefault('rootSublabel',''); d.setdefault('rootTone','sky')
    for i,b in enumerate(d.get('branches',[])):
      b.setdefault('sublabel',first(b,'desc','note')); b.setdefault('tone',['peach','sky','mint'][i%3]); b.setdefault('beat',1)
  elif t=='SummaryTable':
    if 'headers' in d and 'columns' not in d:
      h=d['headers']; d['columns']=[h[0],h[1] if len(h)>1 else '',' / '.join(h[2:])]
      rr=[]
      for r in d['rows']:
        if isinstance(r,list): r={'cells':r,'at':0}
        c=r.get('cells',[])+['','','']
        rr.append({"problem":c[0],"mechanism":c[1],"effect":' / '.join(x for x in r.get('cells',[])[2:]),"tone":"sky","at":r.get('at',0)})
      d['rows']=rr; d['rowsAt']=[r['at'] for r in rr]
    for r in d.get('rows',[]): r.setdefault('tone','sky')
    d.setdefault('synthesisPill',d.get('title',sc.get('heading','')))
  elif t=='NumeralCompare':
    if 'leftLines' in d:
      d['left']={"title":d.get('leftTitle',''),"lines":d['leftLines'][:7],"note":"","at":0}
      d['right']={"title":d.get('rightTitle',''),"lines":d.get('rightLines',[])[:7],"note":"","at":1}
    d.setdefault('takeaway',{"text":d.get('title',sc.get('heading','')),"at":len(sc['narration'])-1})
  elif t=='Timeline':
    if 'events' not in d:
      src=d.get('items') or d.get('steps') or []
      d['events']=[{"year":e.get('label',''),"label":first(e,'title','label'),"sub":first(e,'desc','note'),"tone":"sky","at":e.get('at',0)} for e in src][:6]
  elif t=='PioneerProfile':
    d.setdefault('yearBadge',first(d,'years',default=''))
    if 'bullets' not in d:
      hs=d.get('highlights')
      d['bullets']=[h['text'] if isinstance(h,dict) else h for h in hs] if hs else [first(d,'achievement')]
    d.setdefault('diagramType','none'); d.setdefault('tone','peach')
  elif t=='ArrayStrip':
    if 'states' in d and 'ops' not in d and d['states'] and isinstance(d['states'][0],dict):
      st=[{"cells":x['cells'],"hi":x.get('highlight',x.get('hi',[])),"done":x.get('done',[]),"dim":x.get('dim',[]),"label":x.get('label','')} for x in d['states']]
      d['cells']=st[0]['cells']; d['ops']=[{"type":"states","at":0,"stepsAt":[x.get('at',0) for x in d['states']],"states":st}]
      d.setdefault('mode','array')
    elif 'states' in d and 'ops' not in d:
      hi=[i for i,x in enumerate(d['states']) if x in('active','warn')]
      d['ops']=[{'type':'states','at':0,'stepsAt':[0],'states':[{'cells':d['cells'],'hi':hi,'done':[],'dim':[],'label':''}]}]; d.pop('states'); d.setdefault('mode','array')
base=json.load(open('briefs/dsa_ch10v1.json'))
for n in range(1,10):
  t=open(f'gemini/logic/logic_p{n}_gemini_raw.txt',encoding='utf-8-sig').read()
  t=re.sub(r'\}\}\s*\n\s*\{"id"','}},\n{"id"',t[t.index('{'):t.rindex('}')+1])
  j=json.loads(t)
  b={k:v for k,v in base.items() if k!='scenes'}
  b['id']=f'logic_p{n}'; b['title']=f'パート{n} {TITLES[n]}'
  b['thumbnail']=dict(base['thumbnail'],badge='院試対策',topTitle='論理回路',subTitle='完全解説',kpiLabel='全9パート')
  for sc in j['scenes']:
    fix_tone(sc); norm(sc)
    for c in sc['narration']: c['speech']=sp(c.get('speech') or c['text'])
    sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
    d=sc.setdefault('data',{})
    if sc['template']=='StepTrace':
      d.setdefault('title',sc.get('heading',''))
      for r in d.get('rows',[]):
        if 'step' in r and 'note' not in r: r['note']=r.pop('step')
        r.setdefault('tone','sky')
      d['rows']=d.get('rows',[])[:6]
      if n in (4,5):
        if len(d.get('title',''))>22 and len(sc.get('heading',''))<len(d['title']): d['title']=sc['heading'][:22]
        for r in d['rows']:
          if len(r['expr'])>32: r['note']=''
          elif len(r.get('note',''))>14: r['note']=r['note'][:14]
        res=d.get('result')
        if isinstance(res,dict) and len(res.get('text',''))>34: res['text']=res['text'].split('（')[0].split('(多数決')[0][:34]
    if sc['template']=='SummaryTable' and all('at' in r for r in d.get('rows',[])): d['rowsAt']=[r['at'] for r in d['rows']]; d['pillAt']=len(sc['narration'])-1
    if sc['template']=='CompareStack':
      cs=d.get('cards',[])
      if cs and cs[0].get('at',0)!=0: cs[0]['at']=0
  b['scenes']=j['scenes']
  json.dump(b,open(f'briefs/logic_p{n}.json','w'),ensure_ascii=False,indent=1)
  print(n,len(b['scenes']),sorted({s['template'] for s in b['scenes']}))
