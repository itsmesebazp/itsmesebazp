import requests,re,csv,html,sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote_plus
H={'User-Agent':'Mozilla/5.0 (compatible; EQ-LeadCheck/1.0)'}
SKIP=('americanstaffing','asamarketplace','cloudfront','staffingtoday','twitter.com','facebook.com','linkedin.com','youtube.com','google.com','instagram.com','x.com')
urls=[u.strip() for u in open('asa_urls.txt') if '/members-directory/' in u]
def get(u):
    try: t=requests.get(u,headers=H,timeout=20).text
    except Exception: return None
    m=re.search(r'<title>(.*?) - American Staffing',t); name=html.unescape(m.group(1)).strip() if m else ''
    site=next((h for h in re.findall(r'href="(https?://[^"]+)"',t) if not any(s in h for s in SKIP)),'')
    a=re.search(r'maps\?daddr=([^"&]+)',t); addr=unquote_plus(a.group(1)) if a else ''
    st=re.search(r',\s*([A-Z]{2})\b',addr); st=st.group(1) if st else ''
    city=addr.split(',')[-2].strip() if addr.count(',')>=1 else ''
    return {'company':name,'state':st,'hq_category':city,'website':site,'employees_wikidata':'','employees_as_of':'','size_band':'','signal':'ASA member staffing firm','email_draft':'','source':u,'contact_route':'','status':'not contacted'} if name and site else None
out=[]
with ThreadPoolExecutor(10) as ex:
    for i,r in enumerate(ex.map(get,urls)):
        if r: out.append(r)
        if i%1000==0: print(i,len(out),flush=True)
w=csv.DictWriter(open('asa_firms.csv','w',newline=''),fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)
print('done',len(out))
