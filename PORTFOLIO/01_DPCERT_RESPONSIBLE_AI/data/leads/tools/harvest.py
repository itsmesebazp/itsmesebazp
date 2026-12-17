"""Find business email addresses published on a company's own website.
Usage: python3 -I harvest.py employers.csv outreach_log.csv out.csv
Only keeps addresses whose domain matches the company's site domain."""
import csv, re, sys, html
from urllib.parse import urlparse, urljoin
from concurrent.futures import ThreadPoolExecutor
import requests

src, logp, outp = sys.argv[1:4]
rows = list(csv.DictReader(open(src)))
log = list(csv.DictReader(open(logp)))
used_co = {x['company'].strip().lower() for x in log}
used_dom = {x['email'].split('@')[-1].lower() for x in log if '@' in x['email']}

EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
BAD_LOCAL = re.compile(r'^(privacy|legal|abuse|noreply|no-reply|donotreply|press|media|pr|news|investor|ir|investors|accessibility|ada|dmca|copyright|webmaster|postmaster|security|unsubscribe|compliance|ethics|dataprotection|dpo|gdpr|billing|accounts?payable|ap|invoices?|fraud|whistleblow|example|you|name|email|user|test|sentry|wix|support|help|customerservice|customercare|service|orders?|returns?|feedback|reservations?|tickets?|donations?|giving|membership|subscriptions?)', re.I)
PRIORITY = [r'^(hr|humanresources|human\.resources|people|peopleops|peopleandculture|talent|recruit|recruiting|recruitment|careers?|jobs|hiring|employment|staffing)', r'^(info|contact|hello|inquiries|enquiries|general|office|admin|team|mail)', r'^(sales|partners?|partnerships|business|bd)']
PATHS = ['', '/contact', '/contact-us', '/careers', '/about', '/about-us', '/jobs', '/company/contact']
H = {'User-Agent': 'Mozilla/5.0 (compatible; EQ-LeadCheck/1.0)'}

def base_dom(host):
    host = host.lower().split(':')[0]
    if host.startswith('www.'): host = host[4:]
    parts = host.split('.')
    return '.'.join(parts[-2:]) if len(parts) >= 2 else host

def rank(local):
    for i, p in enumerate(PRIORITY):
        if re.match(p, local, re.I): return i
    return None

def check(r):
    site = r['website'].strip()
    if not site: return None
    if r['company'].strip().lower() in used_co: return None
    try:
        first = requests.get(site, headers=H, timeout=8, allow_redirects=True)
    except Exception:
        return None
    if first.status_code >= 400: return None
    final = first.url
    dom = base_dom(urlparse(final).netloc)
    if dom in used_dom: return None
    found = {}
    for i, path in enumerate(PATHS):
        url = final if i == 0 else urljoin(final, path)
        try:
            resp = first if i == 0 else requests.get(url, headers=H, timeout=8)
        except Exception:
            continue
        if resp.status_code >= 400 or 'html' not in resp.headers.get('content-type', ''): continue
        text = html.unescape(resp.text.replace('%40', '@'))
        for e in set(EMAIL.findall(text)):
            e = e.strip('.').lower()
            local, edom = e.split('@', 1)
            if base_dom(edom) != dom: continue
            if BAD_LOCAL.match(local): continue
            if re.search(r'\.(png|jpg|gif|svg|webp)$', e): continue
            rk = rank(local)
            if rk is None: continue
            if e not in found or rk < found[e][0]:
                found[e] = (rk, resp.url)
        if any(v[0] == 0 for v in found.values()): break
    if not found: return None
    e, (rk, url) = sorted(found.items(), key=lambda kv: kv[1][0])[0]
    return {**r, 'email': e, 'email_source': url, 'route_rank': rk, 'final_site': final}

out = []
with ThreadPoolExecutor(24) as ex:
    for i, res in enumerate(ex.map(check, rows)):
        if res: out.append(res)
        if i % 200 == 0: print(i, len(out), flush=True)
keys = list(rows[0].keys()) + ['email', 'email_source', 'route_rank', 'final_site']
with open(outp, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(out)
print('done', len(out))
