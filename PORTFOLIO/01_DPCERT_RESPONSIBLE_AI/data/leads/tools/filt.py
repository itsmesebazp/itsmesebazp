import csv,re,sys
from urllib.parse import urlparse
def bd(u):
    h=urlparse(u if '//' in u else 'http://'+u).netloc.lower().split(':')[0]
    if h.startswith('www.'): h=h[4:]
    return '.'.join(h.split('.')[-2:])
BADLOC=re.compile(r'(_jp|-italy|\.vn|informatie|fraud|salestax|accommodation|contactforms|benefits|customerservice|hrhelp|hr\.support|^partner)',re.I)
POOR=re.compile(r'(capital|venture|partners$|advisory|pictures|films|records|press|publication|productions|studios$|games|lodge|theatre|gallery|ceramics|yoga|culinistas|ycombinator|xfund|lightbank|1871)',re.I)
rows=list(csv.DictReader(open(sys.argv[1]))); out=[]; seen=set(); drop={'wrong':0,'loc':0,'dup':0,'poor':0}
for r in rows:
    if bd(r['website'])!=bd(r['final_site']) or bd(r['email'].split('@')[1])!=bd(r['website']): drop['wrong']+=1; continue
    if BADLOC.search(r['email'].split('@')[0]): drop['loc']+=1; continue
    if r['email'] in seen: drop['dup']+=1; continue
    if POOR.search(r['company']) and r['route_rank']!='0': drop['poor']+=1; continue
    seen.add(r['email']); out.append(r)
w=csv.DictWriter(open(sys.argv[2],'w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(out)
print(drop,len(out))
