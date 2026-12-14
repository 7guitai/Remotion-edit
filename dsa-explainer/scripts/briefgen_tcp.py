import json,re,sys
sys.path.insert(0,'scripts')
from tcp_norm import norm
n=sys.argv[1]
j=json.load(open(f'/mnt/project-files/tcpip/p{n}-gemini.json'))
ch=json.load(open('briefs/dsa_ch6v2.json'))
b={k:v for k,v in ch.items() if k!='scenes'}
b['id']=f'tcp_p{n}'; b['title']=j['chapterTitle']
b['thumbnail']={"badge":f"TCP/IP完全解説・パート{n}","topTitle":"TCP/IP","subTitle":"院試レベルまで","leftIcons":["disk","server"],"leftLabels":["送信","受信"],"arrowLabel":"プロトコル","kpiLabel":"パート","kpiBefore":n,"kpiAfter":"9","kpiFootnote":""}
R=[('TCP/IP','ティーシーピーアイピー'),('「',''),('」',''),('・',''),('並べ','ならべ'),('並び','ならび'),('値','あたい')]
for sc in j['scenes']:
  norm(sc)
  for c in sc['narration']:
    for a,x in R: c['speech']=c['speech'].replace(a,x)
    if re.search(r'[A-Za-z]',c['speech']): print('LATIN',sc['id'],c['speech'])
  sc.update({"startFrame":0,"durationFrames":0,"beat2Frame":0})
b['scenes']=j['scenes']
json.dump(b,open(f'briefs/tcp_p{n}.json','w'),ensure_ascii=False,indent=1)
