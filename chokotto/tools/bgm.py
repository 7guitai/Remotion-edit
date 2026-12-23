"""OpenTracks のBGMを取る。曲は再配布できないのでリポジトリに入れない。
  bgm.py find 切ない ピアノ      曲を探す（番号と曲名）
  bgm.py check 23986             曲名・作曲者と「利用条件」を見る
  bgm.py get 23986 [track]       bgm.mp3 に保存（track は省略時 1）
"""
import html,http.cookiejar,re,sys,urllib.parse as p,urllib.request as u
B='https://opentracks.com'
o=u.build_opener(u.HTTPCookieProcessor(http.cookiejar.CookieJar()));o.addheaders=[('User-Agent','Mozilla/5.0')]
page=lambda x:o.open(B+x,timeout=60).read().decode()
def info(i):
    h=page(f'/bgm/detail/{i}');t=re.search(r'『(.+?)』',h);c=re.search(r'href="(/creator/detail/\d+)"[^>]*>([^<]+)<',h)
    return (html.unescape(t[1]) if t else '?'),(html.unescape(c[2]).strip() if c else '?'),(c[1] if c else None)
cmd,a=sys.argv[1],sys.argv[2:]
if cmd=='find':
    for i in list(dict.fromkeys(re.findall(r'/bgm/detail/(\d+)',page('/bgm?keywords='+p.quote(' '.join(a))))))[:12]: print(i,*info(i)[:2],sep='  ')
elif cmd=='check':
    t,c,l=info(a[0]);print(f'曲：{t}　作曲者：{c}')
    x=' '.join(re.sub(r'<[^>]+>',' ',page(l)).split()) if l else '';k=x.find('利用条件');print('作曲者ページ：',x[k:k+120] if k>=0 else '「利用条件」の記載は見つからない');print('「利用条件有」なら使わない')
elif cmd=='get':
    d=f'/bgm/detail/{a[0]}/download';tok=re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"',page(d))[1]
    r=o.open(u.Request(B+d,data=p.urlencode({'csrfmiddlewaretoken':tok,'track':a[1] if len(a)>1 else 1}).encode(),headers={'Referer':B+d}),timeout=120);b=r.read()
    if b[:15].lstrip().lower().startswith((b'<!doc',b'<html')): sys.exit('曲ではなくページが返ってきました。track番号を確かめてください')
    open('bgm.mp3','wb').write(b);t,c,_=info(a[0]);print(f'bgm.mp3 {len(b)/1e6:.1f}MB  概要欄に書く → BGM：{t}／{c}')
