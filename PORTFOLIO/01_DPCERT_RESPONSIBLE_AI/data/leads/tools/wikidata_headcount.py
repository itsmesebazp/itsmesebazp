import requests,csv,sys,time
H={'User-Agent':'EQ-LeadCheck/1.0 (research script)','Accept':'application/sparql-results+json'}
Q='''SELECT ?co ?coLabel ?site (MAX(?emp) AS ?e) WHERE {
 ?co wdt:P1128 ?emp; wdt:P856 ?site; wdt:P159 ?hq. ?hq wdt:P131* wd:%s.
 FILTER NOT EXISTS { ?co wdt:P576 ?x } FILTER NOT EXISTS { ?co wdt:P582 ?y }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } } GROUP BY ?co ?coLabel ?site'''
rows=[]
for st,q in [('CA','Q99'),('NY','Q1384'),('IL','Q1204'),('CO','Q1261')]:
    for t in range(3):
        try:
            r=requests.get('https://query.wikidata.org/sparql',params={'query':Q%q},headers=H,timeout=90); j=r.json(); break
        except Exception as e: print(st,'retry',e,flush=True); time.sleep(10)
    else: continue
    seen=set()
    for x in j['results']['bindings']:
        n=x['coLabel']['value']; e=float(x['e']['value'])
        if n in seen or n.startswith('Q') : continue
        seen.add(n)
        rows.append({'company':n,'state':st,'website':x['site']['value'],'employees':int(e),'wd':x['co']['value']})
    print(st,len(seen),flush=True)
w=csv.DictWriter(open(sys.argv[1],'w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
