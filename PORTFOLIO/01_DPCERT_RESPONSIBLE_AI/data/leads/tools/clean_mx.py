import csv,re,sys,requests
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
def bd(u):
    h=urlparse(u if '//' in u else 'http://'+u).netloc.lower().split(':')[0]
    if h.startswith('www.'): h=h[4:]
    return '.'.join(h.split('.')[-2:])
FREE={'gmail.com','yahoo.com','aol.com','icloud.com','hotmail.com','outlook.com','live.com','msn.com','me.com','comcast.net','att.net','sbcglobal.net','verizon.net','protonmail.com','ymail.com'}
BADLOC=re.compile(r'(_jp|-italy|\.vn|informatie|fraud|salestax|accommodation|contactforms|benefits|customerservice|hrhelp|hr\.support|^partner|newsletter|marketing|events?$|editor|tips|letters|uk$|emea|apac|europe|india|canada|^de$|^fr$)',re.I)
rows=list(csv.DictReader(open(sys.argv[1]))); drop={}
def d(k): drop[k]=drop.get(k,0)+1
ok=[];seen=set()
for r in rows:
    e=r['email'].lower(); loc,ed=e.split('@')
    if ed in FREE: d('free'); continue
    if bd(r['website'])!=bd(r['final_site']) or bd('http://'+ed)!=bd(r['website']): d('wrong'); continue
    if BADLOC.search(loc): d('loc'); continue
    if e in seen: d('dup'); continue
    seen.add(e); ok.append(r)
def mx(r):
    dm=r['email'].split('@')[1]
    for _ in range(2):
        try:
            j=requests.get('https://dns.google/resolve',params={'name':dm,'type':'MX'},timeout=10).json()
            return r, j.get('Status')==0 and any(a.get('type')==15 and a['data'].split()[-1] not in ('.','') for a in j.get('Answer',[]))
        except Exception: pass
    return r, None
out=[]
with ThreadPoolExecutor(16) as ex:
    for r,m in ex.map(mx,ok):
        if m: out.append(r)
        else: d('nomx' if m is False else 'mxerr')
w=csv.DictWriter(open(sys.argv[2],'w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(out)
print(drop,len(out))
