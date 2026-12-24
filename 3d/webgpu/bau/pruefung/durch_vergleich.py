# Vergleicht die Protokolle aus durch.js: Spielstand (muss gleich sein) und Texte (Unterschiede werden gezeigt).  python3 durch_vergleich.py [-t]
import json,sys,re
alt=json.load(open('durch_alt.json'));neu=[]
for t in ['0-12','12-24','24-40']:neu+=json.load(open(f'durch_neu{t}.json'))
print('Schritte alt/neu',len(alt),len(neu));gut=0
def flach(o,p=''):
    if isinstance(o,dict):
        if not o:yield p,'{}'
        for k,v in o.items():yield from flach(v,p+'/'+k)
    elif isinstance(o,list) and any(isinstance(x,(dict,list)) for x in o):
        for i,v in enumerate(o):yield from flach(v,p+f'/{i}')
    elif isinstance(o,list):yield p,json.dumps(sorted(map(str,o)))
    else:yield p,json.dumps(o)
for i,(a,n) in enumerate(zip(alt,neu)):
    if a['s']!=n['s']:print('ANDERER SCHRITT',i,a['s'],n['s']);break
    if 'fehler' in a or 'fehler' in n:print(i,'FEHLER',a.get('fehler'),n.get('fehler'));continue
    for s in (a,n): # ohne Bedeutung: noch nie benutzter Futtervorrat, uebrig gebliebener Versuch eines schon erledigten Auftrags
        L=s['lager'];L['stoffmon3d-pflege']=L['stoffmon3d-pflege'] or {'b':1,'st':{},'lv':{}};c=(L['stoffmon3d-salzhafen'] or {}).get('lab',{}).get('c2',{});c['v']={k:v for k,v in c.get('v',{}).items() if c['m'].get(k)!=2}
    A=dict(flach(a['lager']));N=dict(flach(n['lager']));d=[(k,A.get(k),N.get(k)) for k in sorted(set(A)|set(N)) if A.get(k)!=N.get(k)]
    if d:print(i,' '.join(a['s'][:2]),'STAND ANDERS:',*[f'\n     {k}: alt {x} | neu {y}' for k,x,y in d])
    else:gut+=1
    if '-t' in sys.argv:
        g=lambda t:re.sub(r'\s+',' ',json.dumps(t,ensure_ascii=False))
        if len(a['aus'])!=len(n['aus']):print(i,' '.join(a['s'][:2]),'TEXTZAHL',len(a['aus']),len(n['aus']))
        for x,y in zip(a['aus'],n['aus']):
            if g(x)!=g(y):print(i,a['s'][:2],'\n   alt',g(x)[:420],'\n   neu',g(y)[:420])
        for y in n['aus'][len(a['aus']):]:print('   neu zusaetzlich',g(y)[:260])
print('gleicher Stand nach',gut,'von',len(alt),'Schritten')
