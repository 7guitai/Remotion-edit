def norm(sc):
  D=sc['data']; T=sc['template']
  if T=='TitleCover' and 'badges' not in D:
    D.update({'eyebrow':D.get('eyebrow',D.get('part','')),'badges':[D.get('badge','TCP/IP 完全解説')]})
  if T=='SummaryTable' and 'columns' not in D:
    h=D.get('headers',[]); D['columns']=(h[:2]+[' / '.join(h[2:])]) if len(h)>3 else h
    D['rows']=[dict(problem=r['cells'][0],mechanism=r['cells'][1] if len(r['cells'])>1 else '',effect=' / '.join(r['cells'][2:]),tone=r.get('tone','sky'),at=r.get('at',0)) if 'cells' in r else r for r in D['rows']]
  if T=='StepTrace':
    for r in D.get('rows',[]):
      if 'step' in r: r['expr']=str(r.pop('step'))+'： '+r.get('expr','')
  if T=='AnatomyBox':
    D.setdefault('mode','branchTree'); D.setdefault('rootLabel',D.get('root',''))
    for i,b in enumerate(D.get('branches',[])):
      if 'sublabel' not in b: b['sublabel']=b.get('detail',b.get('description',''))
      b.setdefault('beat',min(i+1,3))
  if T=='BigStatement' and 'text' not in D:
    D['text']=D.get('statement',D.get('title','')); D.setdefault('sub',D.get('subtext',D.get('subtitle','')))
    D.setdefault('kicker',D.get('accent',D.get('badge','')))
  if T=='PioneerProfile' and 'bullets' not in D:
    D['bullets']=[x for x in [D.get('contribution'),D.get('affiliation'),D.get('quote')] if x]
    D.setdefault('yearBadge',D.get('era','')); D.setdefault('role',D.get('englishName',''))
    D.setdefault('diagramType','none')
  if T=='CompareStack':
    for i,c in enumerate(D.get('cards',[])):
      if 'points' not in c: c['points']=[c['body']] if c.get('body') else []
      c.setdefault('beat',1 if i==0 else 2)
    if isinstance(D.get('takeaway'),str): D['takeaway']={'text':D['takeaway']}
  if T=='Timeline':
    for e in D.get('events',[]): e.setdefault('sub',e.get('detail',''))
  if T=='NumeralCompare' and isinstance(D.get('left'),list):
    for side in ('left','right'):
      L=D[side]; D[side]={'title':D.get(side+'Title',''),'lines':[x['text'] if isinstance(x,dict) else x for x in L],'note':'','at':min([x.get('at',0) for x in L if isinstance(x,dict)] or [0])}
  if T=='ArrayStrip' and 'cells' not in D and D.get('states'):
    st=D['states']; D['cells']=st[0]['cells']; D.setdefault('mode','array')
    D['ops']=[{'type':'states','at':st[0].get('at',0),'stepsAt':[s.get('at',0) for s in st],'states':[{'cells':s['cells'],'hi':s.get('highlight',s.get('hi',[])),'done':s.get('done',[]),'dim':s.get('dim',[]),'label':s.get('label','')} for s in st]}]
  if T=='ArrayStrip' and D.get('states') and 'ops' not in D:
    st=D['states']
    D['ops']=[{'type':'states','at':st[0].get('at',0),'stepsAt':[s.get('at',0) for s in st],'states':[{'cells':s.get('cells',D['cells']),'hi':s.get('highlight',s.get('hi',[])),'done':s.get('done',[]),'dim':s.get('dim',[]),'label':s.get('label','')} for s in st]}]
