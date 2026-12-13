import json,re
t=open('gemini/ch3-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch2=json.load(open('briefs/dsa_ch2v3.json'))
b={k:v for k,v in ch2.items() if k!='scenes'}
b['id']='dsa_ch3v1'; b['title']='第3章 探す'
b['thumbnail']={"badge":"歴史で学ぶ・第3章","topTitle":"探す","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["100万個のデータ","目的の1つ"],"arrowLabel":"真ん中を見て半分捨てる","kpiLabel":"確かめる回数","kpiBefore":"100万回","kpiAfter":"20回","kpiFootnote":"線形探索 → 二分探索"}
S={s['id']:s for s in j['scenes']}
def N(t,sp=None): return {"text":t,"speech":sp}
def fix(sc,i,t): sc['narration'][i]['text']=t
s=S['c3_s02']; s['data']['caption']="左から1つずつ確認 → 7番目で25を発見"
fix(S['c3_s03'],4,"平均しても、およそ50万回は調べることになります。")
s=S['c3_s04']; fix(s,3,"最初の英語辞書とされ、言葉をABC順に並べる便利さを広げました。")
fix(s,4,"今の辞書や電話帳でも、真ん中あたりを開いて前か後ろかを決めますね。")
s=S['c3_s06']; s['data']['ops'][0]['stepsAt']=[1,3,4]
s['data']['caption']="5番目(42) → 2番目(19) → 3番目(25)"
s=S['c3_s08']; s['data']['diagramType']='artifact'
s['data']['artifact']={"lines":["真ん中を見る","↓","半分を捨てる","↓","くり返すだけ"],"at":[0,0,0,3,3]}
s['data']['bulletsAt']=[1,1,4]; s['data']['diagramCaption']="発想は単純、実装は難しい"
s=S['c3_s09']
fix(s,0,"ただ初期の二分探索は、データの数が特別な数のときだけを想定していました。")
fix(s,3,"約14年かかったわけです。それでも、正しく書くのは簡単ではありませんでした。")
s['data']['events'][0]['sub']="当初は特別な個数だけを想定"
s=S['c3_s10']; fix(s,1,"講習会でプロのプログラマに書かせると、約9割が正しく書けなかったのです。")
fix(s,3,"範囲の更新を誤ると縮まらなくなり、同じ場所を永遠に調べる罠に陥ります。")
s=S['c3_s11']; fix(s,3,"すると値がマイナスに壊れます。このバグは約9年間も気づかれませんでした。")
def sp(t):
  x=t.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび')
  x=x.replace('O(log n)','オーログエヌ').replace('O(n)','オーエヌ').replace('O記法','オー記法')
  x=x.replace('Java','ジャバ').replace('ENIAC','エニアック').replace('ABC','エービーシー').replace('n とすると','エヌとすると').replace('をnと','をエヌと')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
  if sc['template']=='PioneerProfile' and 'bulletsAt' not in sc['data']: pass
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch3v1.json','w'),ensure_ascii=False,indent=1)
