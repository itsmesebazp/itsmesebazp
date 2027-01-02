import requests,csv,sys
H={'User-Agent':'EQ-LeadCheck/1.0 (research script)','Accept':'application/sparql-results+json'}
Q='''SELECT DISTINCT ?co ?coLabel ?site WHERE {
 VALUES ?t { wd:Q4830453 wd:Q6881511 wd:Q891723 wd:Q783794 wd:Q166280 } ?co wdt:P31 ?t; wdt:P159 ?hq; wdt:P856 ?site.
 { VALUES ?hq { wd:%s } } UNION { ?hq wdt:P131 wd:%s }
 FILTER NOT EXISTS { ?co wdt:P576 ?x } FILTER NOT EXISTS { ?co wdt:P582 ?y }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''
QI='''SELECT DISTINCT ?co ?coLabel ?site WHERE {
 VALUES ?ind { %s } ?co wdt:P452 ?ind; wdt:P17 wd:Q30; wdt:P856 ?site.
 FILTER NOT EXISTS { ?co wdt:P576 ?x }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''
jobs=[('NY',Q%('Q60','Q60')),('NY',Q%('Q11299','Q11299')),('NY',Q%('Q18419','Q18419')),('IL',Q%('Q1297','Q1297')),('CO',Q%('Q16554','Q16554')),('US',QI%'wd:Q1569195 wd:Q1373054 wd:Q2414398 wd:Q5419137')]
rows=[]
for st,q in jobs:
    try:
        j=requests.get('https://query.wikidata.org/sparql',params={'query':q},headers=H,timeout=70).json()
    except Exception as e:
        print(st,'failed',e,r.status_code if 'r' in dir() else ''); continue
    b=j['results']['bindings']; seen=set()
    for x in b:
        n=x['coLabel']['value']
        if n in seen or n.startswith('Q'): continue
        seen.add(n)
        rows.append({'company':n,'state':st,'hq_category':'wikidata','website':x['site']['value'],'employees_wikidata':'','employees_as_of':'','size_band':'','signal':'Wikidata HQ/industry','email_draft':'','source':x['co']['value'],'contact_route':'','status':'not contacted'})
    print(st,len(seen),flush=True)
w=csv.DictWriter(open(sys.argv[1],'w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
