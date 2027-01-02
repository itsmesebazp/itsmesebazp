import requests,csv,sys
H={'User-Agent':'EQ-LeadCheck/1.0 (research script)','Accept':'application/sparql-results+json'}
Q='''SELECT ?co ?coLabel ?site (MAX(?emp) AS ?e) (SAMPLE(?stL) AS ?st) WHERE {
 ?co wdt:P17 wd:Q30; wdt:P1128 ?emp; wdt:P856 ?site. FILTER(?emp>=100 && ?emp<=5000)
 OPTIONAL { ?co wdt:P159 ?hq. ?hq wdt:P131* ?s. ?s wdt:P31 wd:Q35657. ?s wdt:P5087 ?stL }
 FILTER NOT EXISTS { ?co wdt:P576 ?x } FILTER NOT EXISTS { ?co wdt:P582 ?y }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } } GROUP BY ?co ?coLabel ?site'''
j=requests.get('https://query.wikidata.org/sparql',params={'query':Q},headers=H,timeout=90).json()
rows=[];seen=set()
for x in j['results']['bindings']:
    n=x['coLabel']['value']
    if n in seen or n.startswith('Q'): continue
    seen.add(n); rows.append({'company':n,'state':x.get('st',{}).get('value',''),'website':x['site']['value'],'emp':int(float(x['e']['value'])),'list':'wikidata_us_headcount'})
w=csv.DictWriter(open(sys.argv[1],'w',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows); print(len(rows))
