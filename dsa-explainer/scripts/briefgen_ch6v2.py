import json
b=json.load(open('briefs/dsa_ch6v1.json'))
b['id']='dsa_ch6v2'
S={s['id']:s for s in b['scenes']}
def fix(sid,i,old,new):
  c=S[sid]['narration'][i]; assert old in c['speech'],(sid,i,c['speech']); c['speech']=c['speech'].replace(old,new)
fix('c6_s01',0,'5番の札','5番のふだ')
fix('c6_s04',2,'30割る7は','30わる7は')
fix('c6_s16',2,'エーブイエルぎ','エーブイエル木'); fix('c6_s16',2,'ビーぎ','ビー木')
S['c6_s12']['data']['bullets'][0]='1953年1月の社内メモにハッシュの発想を記す'
S['c6_s13']['data']['events'][1]['sub']='同じIBMで\nオープンアドレス法を考案'
json.dump(b,open('briefs/dsa_ch6v2.json','w'),ensure_ascii=False,indent=1)
