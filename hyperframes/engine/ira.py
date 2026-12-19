"""python3 ira.py "<query>" [n]  -> list candidates and download thumbs to /tmp/cand/<q>_<k>.png ; ira.py get <url> <name>"""
import json, sys, urllib.parse, urllib.request, os, re
UA={"User-Agent":"Mozilla/5.0"}
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
if sys.argv[1]=="get":
    u=re.sub(r"/s\d+/","/s1600/",sys.argv[2]); open("/home/user/hf/engine/img/"+sys.argv[3],"wb").write(fetch(u)); print("ok",sys.argv[3]); sys.exit()
q=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 8
d=json.loads(fetch(f"https://www.irasutoya.com/feeds/posts/default?alt=json&max-results={n}&q={urllib.parse.quote(q)}"))
k=0
for e in d["feed"].get("entry",[]):
    t=e["title"]["$t"]; c=e.get("content",{}).get("$t","")
    for u in re.findall(r'https://blogger\.googleusercontent\.com/img/[^"\']+?\.(?:png|jpg)',c)[:3]:
        if any(x in u for x in ("thumbnail","button","logo")): continue
        print(k,t,u); 
        try: open(f"/tmp/cand/{q.replace(' ','_')}_{k}.png","wb").write(fetch(u))
        except Exception: pass
        k+=1
