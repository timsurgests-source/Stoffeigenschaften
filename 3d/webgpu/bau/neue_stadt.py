#!/usr/bin/env python3
# Legt das Geruest fuer eine neue Stadt an:   python3 3d/webgpu/bau/neue_stadt.py funkenstadt Funkenstadt 3        -> 3d/webgpu-funkenstadt/
# Es ist eine lauffaehige Kopie des neuen Salzhafens: src/ und bau/ gehoeren danach der neuen Stadt und werden Stueck fuer Stueck umgebaut.
# Bilder und Netze kommen aus ../webgpu/assets, bis die Stadt eigene hat (bau/uebernehmen.sh legt nur ab, was anders ist als dort).
# Auf einer fertigen Stadt aufbauen, mit allem was sie kann:   python3 3d/webgpu/bau/neue_stadt.py neonstadt Neonstadt 6 funkenstadt
import os,re,shutil,subprocess,sys
if len(sys.argv) not in (4,5) or not re.fullmatch('[a-z]+',sys.argv[1]):sys.exit(open(__file__).read().split('import os')[0])
kurz,name,nr,*vorlage=sys.argv[1:];A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));Z=A+'-'+kurz
if os.path.exists(Z):sys.exit('Gibt es schon: '+Z)
if vorlage:   # ganzer Ordner der fertigen Stadt samt Bildern. Sie laeuft sofort, noch mit dem Inhalt der alten Welt; wo deren Nummer steht, zeigt die Liste am Ende
    alt=vorlage[0];V=A+'-'+alt
    if not os.path.isdir(V):sys.exit('Die Vorlage fehlt noch: '+V)
    shutil.copytree(V,Z,ignore=shutil.ignore_patterns('__pycache__','STAND.md','README.md'));texte={}
    for d,_,fs in os.walk(Z):
        for f in fs:
            if f.endswith(('.js','.mjs','.py','.sh','.json','.html','.md')):
                p=os.path.join(d,f);s=open(p,encoding='utf8').read();n=s.replace('webgpu-'+alt,'webgpu-'+kurz)
                if f=='index.html':n=re.sub('<title>.*?</title>',f'<title>Stoffmon · {name}</title>',n)
                if f=='buendeln.mjs':n=re.sub(r'Stoffmon \w+ \(WebGPU\)',f'Stoffmon {name} (WebGPU)',n)
                if n!=s:open(p,'w',encoding='utf8').write(n)
                texte[os.path.relpath(p,Z)]=n
    subprocess.run(['node',f'{Z}/bau/kern.mjs'],check=True);print(f'Angelegt: 3d/webgpu-{kurz}/ nach dem Vorbild von 3d/webgpu-{alt}/. Weiter:  3d/webgpu-{kurz}/bau/einrichten.sh <Arbeitsordner>')
    a=re.search(r'loadCore\((\d+),',''.join(t for p,t in texte.items() if p.startswith('src/') and p!='src/kern.js')).group(1);spiel=set(re.findall(r'\w+',open(f'{A}/../../index.html',encoding='utf8').read()))
    print(f'Hier steht noch die alte Welt {a}, gebraucht wird {nr} (ausserdem alles, was es nur in der alten Welt gab):')
    for p,t in sorted(texte.items()):
        w=set(re.findall(rf'loadCore\({a}|webgpu-{a}\b',t))|{x for x in re.findall(rf'\b(?!mp)(?:[clmuw]|[A-Za-z_]{{2,}}){a}(?:[A-Z_]\w*|end)?\b',t) if x.replace(a,nr) in spiel}
        if w and p.startswith(('src/','bau/')) and p!='src/kern.js':print('  '+p+': '+' '.join(sorted(w)))
    sys.exit()
for d in ('src','bau'):shutil.copytree(f'{A}/{d}',f'{Z}/{d}',ignore=shutil.ignore_patterns('__pycache__','neue_stadt.py','inventar.mjs','vergleich.mjs','durch.js','durch_vergleich.py','LIESMICH.md'))
shutil.copy(f'{A}/index.html',f'{Z}/index.html');os.makedirs(f'{Z}/assets')
def rep(datei,*paare):
    s=open(f'{Z}/{datei}',encoding='utf8').read()
    for a,b in paare:
        assert s.count(a)==1,(datei,s.count(a),a);s=s.replace(a,b)
    open(f'{Z}/{datei}','w',encoding='utf8').write(s)
# Eigene Datei, sonst die gemeinsame aus dem Salzhafen. Die Liste EIGENE setzt bau/buendeln.mjs beim Buendeln ein
rep('src/welt.js',("export const U={","const GEMEINSAM=new URL('../webgpu/assets/',document.baseURI||location.href).href,woher=n=>new URL(n,EIGENE.includes(n)?BASIS:GEMEINSAM);\nexport const U={"),('fetch(new URL(name,BASIS))','fetch(woher(name))'))
rep('src/schichten.js',("'./lib/basis/'","'../webgpu/lib/basis/'"))
rep('bau/buendeln.mjs',("import path from 'path';","import path from 'path';import fs from 'fs';"),('const r=await esbuild.build({',"const eigen=fs.readdirSync(path.join(hier,'../assets'),{recursive:true,withFileTypes:true}).filter(d=>d.isFile()).map(d=>path.relative(path.join(hier,'../assets'),path.join(d.parentPath,d.name)));   // was die Stadt selbst hat, den Rest holt src/welt.js aus ../webgpu/assets\nconst r=await esbuild.build({define:{EIGENE:JSON.stringify(eigen)},"),('Stoffmon Salzhafen (WebGPU)',f'Stoffmon {name} (WebGPU)'),('Siehe LIZENZEN.md','Siehe ../webgpu/LIZENZEN.md'))
rep('bau/uebernehmen.sh',('kop(){ ','kop(){ cmp -s "$1" "$A/../../webgpu/assets/${2#$A/}" && { rm -f "$2"; return 0; }; '))
rep('bau/pruefung/srv.js',("'../../..'","'../../../..'"),('Wurzel: der Ordner 3d','Wurzel: das ganze Projekt, der Kern liegt in index.html'))
for f in ('stueck.js','echt.js'):rep('bau/pruefung/'+f,("/webgpu/index.html",f"/3d/webgpu-{kurz}/index.html"))
Q="const Q=new URL('../../',import.meta.url).pathname,"
rep('bau/pruefung/weg_test.mjs',(Q,Q+"lies=n=>fs.readFileSync(fs.existsSync(Q+'assets/'+n)?Q+'assets/'+n:Q+'../webgpu/assets/'+n),"),*[(f"fs.readFileSync(Q+'assets/{n}')",f"lies('{n}')") for n in ('karte.gz','gelaende/gelaende.json','gelaende/hoehe.bin.gz')])
s=open(f'{Z}/index.html',encoding='utf8').read();open(f'{Z}/index.html','w',encoding='utf8').write(re.sub('<title>.*?</title>',f'<title>Stoffmon · {name}</title>',s))
subprocess.run(['node',f'{Z}/bau/kern.mjs'],check=True)
print(f'Angelegt: 3d/webgpu-{kurz}/ (Welt {nr}). Weiter:  3d/webgpu-{kurz}/bau/einrichten.sh <Arbeitsordner>')
