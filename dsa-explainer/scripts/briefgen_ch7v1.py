import json,re
t=open('gemini/ch7-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch6v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch7v1'; b['title']='第7章 枝分かれで探す'
b['thumbnail']={"badge":"歴史で学ぶ・第7章","topTitle":"枝分かれ","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["並び順を保つ","出し入れも速い"],"arrowLabel":"小さければ左、大きければ右（木）","kpiLabel":"100万件を探す","kpiBefore":"100万回","kpiAfter":"約20回","kpiFootnote":"一直線 → つり合った木"}
S={s['id']:s for s in j['scenes']}
FULL={'50':(0.5,0),'30':(0.25,1),'70':(0.75,1),'20':(0.125,2),'40':(0.375,2),'60':(0.625,2),'80':(0.875,2)}
PAR={'30':'50','70':'50','20':'30','40':'30','60':'70','80':'70'}
def tree(ids): return [{"id":i,"x":FULL[i][0],"y":FULL[i][1]} for i in ids],[[PAR[i],i] for i in ids if i in PAR and PAR[i] in ids]
def st(ids,**kw):
  n,e=tree(ids); d={"nodes":n,"edges":e}; d.update(kw); return d
order=['50','30','70','20','40','60','80']
# s03 insertion
rule={"nodes":[{"id":"r","label":"今","x":0.5,"y":0},{"id":"L","label":"小","x":0.3,"y":1},{"id":"R","label":"大","x":0.7,"y":1}],"edges":[["r","L"],["r","R"]]}
s3=[{"nodes":[{"id":"r","label":"根","x":0.5,"y":0}],"edges":[],"label":"てっぺんの根から枝分かれ"},
    dict(rule,label="小さければ左、大きければ右"),
    dict(rule,dim=["r","L","R"],label="50, 30, 70, 20, 40, 60, 80 の順に入れる"),
    st(order[:1],hi=['50'],label="最初の50が根"),st(order[:2],hi=['30'],path=['50','30'],label="30は50より小さい → 左"),st(order[:3],hi=['70'],path=['50','70'],label="70は50より大きい → 右"),
    st(order[:4],hi=['20'],path=['50','30','20'],label="20は50より小さく、30より小さい"),
    st(order[:5],hi=['40'],path=['50','30','40'],label="40は30の右"),st(order[:6],hi=['60'],path=['50','70','60'],label="60は70の左"),st(order,done=order,label="80は70の右")]
S['c7_s03'].update(template="TreeDiagram",data={"title":"二分探索木に 50, 30, 70, 20, 40, 60, 80 を入れる","states":s3,"stepsAt":[0,1,2,3,3,3,4,5,5,5],"caption":"どの節も「左の子 ＜ 自分 ＜ 右の子」"})
# s04 search + in-order
s4=[st(order,label="できあがった木から60を探す"),st(order,path=['50','70'],hi=['70'],label="50より大きい → 右の70へ"),
    st(order,path=['50','70','60'],hi=['60'],label="70より小さい → 左へ下りると60"),
    st(order,path=['50','70','60'],done=['60'],dim=['30','20','40','80'],label="3回の比較で発見"),
    st(order,done=['20','30','40'],label="左から順に：20 → 30 → 40"),st(order,done=['20','30','40','50','60'],label="20 → 30 → 40 → 50 → 60"),st(order,done=order,label="20 → 30 → 40 → 50 → 60 → 70 → 80"),
    st(order,done=order,label="入れても小さい順はそのまま")]
S['c7_s04'].update(template="TreeDiagram",data={"title":"60を探す／左から順に読む","states":s4,"stepsAt":[0,1,1,2,3,3,3,4],"caption":"探すのも入れるのも、枝をたどるだけ"})
# s05 skewed chain
CH=['20','30','40','50','60']
def chain(k,**kw):
  ids=CH[:k]; d={"nodes":[{"id":i,"x":0.1+0.2*n,"y":n} for n,i in enumerate(ids)],"edges":[[ids[n-1],ids[n]] for n in range(1,k)]}; d.update(kw); return d
s5=[chain(1,label="小さい順に入れると…"),chain(2,hi=['30'],label="30は20より大きい → 右"),chain(3,hi=['40'],label="40も右"),chain(4,hi=['50'],label="50も右"),chain(5,hi=['60'],label="すべて右の枝へ"),
    chain(5,hi=CH,label="一直線＝連結リストと同じ形"),chain(5,dim=CH[:4],hi=['60'],label="100万件なら最悪100万回")]
S['c7_s05'].update(template="TreeDiagram",data={"title":"小さい順に入れると一直線に偏る","states":s5,"stepsAt":[0,1,1,2,2,3,4],"levelGap":95,"nodeSize":40,"caption":"入れる順番しだいで木の背が高くなる"})
# s07 rotation
A={"id":"20","x":0.3,"y":0};B={"id":"30","x":0.5,"y":1};C={"id":"40","x":0.7,"y":2}
lin={"nodes":[A,B,C],"edges":[["20","30"],["30","40"]]}
bal={"nodes":[{"id":"30","x":0.5,"y":0},{"id":"20","x":0.3,"y":1},{"id":"40","x":0.7,"y":1}],"edges":[["30","20"],["30","40"]]}
s7=[dict(lin,label="20, 30, 40 と右へ一直線"),dict(lin,hi=["20"],label="20の左は0段、右は2段：差が2"),dict(bal,hi=["30"],label="30を持ち上げて根に、20を左へ"),dict(bal,done=["20","30","40"],label="左20・根30・右40：差は0"),dict(bal,done=["20","30","40"],label="少し回すだけで約20回の速さを保つ")]
S['c7_s07'].update(template="TreeDiagram",data={"title":"AVL木の回転","states":s7,"stepsAt":[0,1,2,3,4],"levelGap":160,"caption":"大小のルールは崩さずに、木の形だけを変える"})
# pioneer panels
S['c7_s06']['data'].update({"diagramType":"artifact","artifact":{"lines":["偏りを自動で直す","↓","左右の高さの差を","1以内に保つ"],"at":[0,0,3,3]},"bulletsAt":[1,2,3]})
d8=S['c7_s08']['data']
d8.update({"bullets":["1970年ごろボーイング研究所で考案","1972年に論文発表、データベースの礎に","「B」の由来は諸説あり"],"bulletsAt":[1,2,3],"diagramType":"artifact","artifact":{"lines":["巨大なデータ","↓","遅いディスクに保存","↓","読む回数を減らしたい"],"at":[0,0,0,0,0]}})
def sp(x):
  x=x.replace('「','').replace('」','').replace('『','').replace('』','').replace('＝','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび').replace('値','あたい')
  x=x.replace('O(log n)','オーログエヌ').replace('O(1)','オーいち')
  x=x.replace('A、V、L','エー、ブイ、エル').replace('AVL','エーブイエル').replace('B+木','ビープラス木').replace('B木','ビー木').replace('Bの','ビーの').replace('二分木','二分木')
  x=x.replace('1点検索','いってん検索').replace('他の','ほかの')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if re.search(r'[A-Za-z]',c['speech']): print('LATIN',sc['id'],c['speech'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch7v1.json','w'),ensure_ascii=False,indent=1)
