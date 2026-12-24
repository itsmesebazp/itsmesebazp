import csv,sys
kept,logp,listname=sys.argv[1:4]
DROP={'Y Combinator','Indie Rights','Last Gasp (publisher)','The Flenser','Feefighters','Kenzer & Company','Ning (website)','Heard Well','Hair Fairies','Traveling Spoon','Summit School Services','Integrity Music','Borro Private Finance','MidBoss','Wrapports','Divide/Conquer','Blindlight','SpectreVision','Rail World'}
log=list(csv.DictReader(open(logp))); f=list(log[0].keys())
have={x['email'].lower() for x in log}|{x['company'].lower() for x in log}
n=0
for r in csv.DictReader(open(kept)):
    if r['company'] in DROP or r['email'].lower() in have or r['company'].lower() in have: continue
    st=r['state'] if r['state'] in ('CA','IL','CO','NY') else 'US'
    log.append({'date':'','company':r['company'],'email':r['email'],'source':r['email_source'],'list':listname,'draft':'S2-'+st,'status':'queued'}); n+=1
w=csv.DictWriter(open(logp,'w',newline=''),fieldnames=f); w.writeheader(); w.writerows(log)
print('added',n,'queued now',sum(1 for x in log if x['status']=='queued'))
