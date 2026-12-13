import json,re
t=open('gemini/ch4-gemini-raw.txt').read()
j=json.loads(t[t.index('{'):t.rindex('}')+1])
ch=json.load(open('briefs/dsa_ch3v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']='dsa_ch4v1'; b['title']='第4章 並べる'
b['thumbnail']={"badge":"歴史で学ぶ・第4章","topTitle":"並べる","subTitle":"データ構造とアルゴリズムの歴史","leftIcons":["disk","server"],"leftLabels":["バラバラの100万個","小さい順に"],"arrowLabel":"分けて、並べて、合わせる","kpiLabel":"比べる回数","kpiBefore":"5000億回","kpiAfter":"2000万回","kpiFootnote":"挿入ソート → マージソート"}
S={s['id']:s for s in j['scenes']}
def fix(sid,i,t): S[sid]['narration'][i]['text']=t
fix('c4_s01',0,"バラバラの100万個を素朴に並べると、最悪で約5000億回も比べます。")
S['c4_s01']['data']['left']['countAt']=None; S['c4_s01']['data']['left'].pop('countAt')
fix('c4_s04',3,"100万個なら最悪で100万の2乗の半分、約5000億回の比較が必要です。")
fix("c4_s05",2,"活躍したのが、ハーマン・ホレリスが考案したパンチカード集計機でした。")
fix("c4_s10",2,"ロシア語の単語をアルファベット順に並べる必要があり、新しい方法を思いつきます。")
# insertion sort as animation
D=lambda n:list(range(n))
st=[(["5","2","4","1","3"],[],[0],"5から始める",0),(["5","2","4","1","3"],[1],[0],"2を取り出す",1),(["2","5","4","1","3"],[],D(2),"5の前に差し込む",1),
(["2","5","4","1","3"],[2],D(2),"4を取り出す",2),(["2","4","5","1","3"],[],D(3),"2と5の間へ",2),(["2","4","5","1","3"],[3],D(3),"1を取り出す",3),
(["1","2","4","5","3"],[],D(4),"先頭まで戻して差し込む",3),(["1","2","4","5","3"],[4],D(4),"3を取り出す",4),(["1","2","3","4","5"],[],D(5),"完成！",4)]
s=S['c4_s03']; s['template']='ArrayStrip'
s['data']={"title":"挿入ソート：1枚ずつ正しい位置へ","cells":["5","2","4","1","3"],"hideIndex":True,
 "ops":[{"type":"states","at":0,"per":50,"stepsAt":[x[4] for x in st],"states":[{"cells":c,"hi":h,"done":d,"label":l} for c,h,d,l,_ in st]}],
 "caption":"左の並んだ列に、1枚ずつ差し込んでいく"}
s=S['c4_s11']; s['template']='ArrayStrip'
s['data']={"title":"クイックソート：基準で2組に分ける","cells":["5","8","2","7","3"],"hideIndex":True,
 "ops":[{"type":"states","at":0,"stepsAt":[0,1,2],"states":[
  {"cells":["5","8","2","7","3"],"hi":[0],"label":"基準は5"},
  {"cells":["2","3","5","8","7"],"hi":[2],"dim":[],"label":"小さい組 ← 5 → 大きい組"},
  {"cells":["2","3","5","7","8"],"done":[0,1,2,3,4],"label":"左右も分けて、完成"}]}],
 "caption":"平均は O(n log n)、運が悪いと O(n²)","captionAt":3}
s=S['c4_s05']; s['data'].update({"diagramType":"artifact","artifact":{"lines":["国勢調査の紙の山","↓","カードの穴で記録","↓","機械が自動で集計"],"at":[0,1,3,3,4]},"bulletsAt":[3,3,4],"icon":"plug","iconAt":3})
s=S['c4_s07']; s['data'].update({"diagramType":"artifact","artifact":{"lines":["半分に分ける","↓","それぞれ並べる","↓","合わせる"],"at":[0,0,0,3,3]},"bulletsAt":[3,3,2]})
s=S['c4_s10']; s['data'].update({"diagramType":"artifact","artifact":{"lines":["ロシア語の単語","↓","順番に並べたい","↓","クイックソート"],"at":[0,1,2,2,3]},"bulletsAt":[2,3,3]})
s=S['c4_s16']; s['data']['caption']="後ろの箱を全部ずらしてから入れる"; s['data']['captionAt']=2
def sp(t):
  x=t.replace('「','').replace('」','').replace('『','').replace('』','')
  x=re.sub(r'(?<=[ァ-ヶー])・(?=[ァ-ヶー])','',x)
  x=x.replace('並べ','ならべ').replace('並ん','ならん').replace('並び','ならび')
  x=x.replace('O(n log n)','オーエヌログエヌ').replace('O(n²)','オーエヌにじょう').replace('O(n)','オーエヌ').replace('O記法','オー記法')
  x=x.replace('100万²','100万の2乗').replace('EDVAC','エドバック').replace('Timsort','ティムソート').replace('Python','パイソン').replace('Java','ジャバ').replace('値','あたい')
  return x
for sc in j['scenes']:
  for c in sc['narration']:
    c['speech']=sp(c['text'])
    if re.search(r'[A-Za-z]',c['speech']): print('LATIN',sc['id'],c['speech'])
    if len(c['text'])>44: print('LONG',sc['id'],len(c['text']),c['text'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
b['scenes']=j['scenes']
json.dump(b,open('briefs/dsa_ch4v1.json','w'),ensure_ascii=False,indent=1)
