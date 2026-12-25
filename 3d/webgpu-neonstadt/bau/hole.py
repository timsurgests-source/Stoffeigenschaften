# Freie Vorlagen (alle CC0) von Poly Haven finden und laden. Im Arbeitsordner aufrufen:
#   python3 -I bau/hole.py suche copper metal       Namen finden (englische Woerter; Zusatz art=textures, art=models oder art=hdris)
#   ./bl/bin/python bau/hole.py schau name ...      Vorschaubilder nebeneinander -> schau.jpg (Name=Bildunterschrift)
#   python3 -I bau/hole.py 1k name ...              laden -> ph/<name>/ (1k, 2k, 4k oder 8k; Oberflaechen samt Hoehenbild)
#   python3 -I bau/hole.py schichten scans ...      alles, was Funkenstadt davon benutzt (Listen in schichten.json, scans.json, labor_scans.json)
import sys,os,json,urllib.request,concurrent.futures as cf
API='https://api.polyhaven.com/'
_l=lambda f:json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f)))
GRUPPEN=dict(   # was diese Stadt benutzt; Mittag, Sonnenuntergang und die Zweige der Baeume kommen fertig aus ../webgpu/assets
 schichten=('1k',' '.join(dict.fromkeys(x['quelle'] for x in _l('schichten.json')['schichten']))),
 scans=('1k',' '.join(dict.fromkeys(x[1] for x in _l('scans.json')))),
 labor=('1k',' '.join(dict.fromkeys([x[1] for x in _l('labor_scans.json')]+['wood_cabinet_worn_long','wood_floor_worn','wood_table_worn']))),
 himmel=('8k','qwantani_night_puresky qwantani_moonrise_puresky'),
 baeume=('1k','island_tree_02 periwinkle_plant pine_tree_01 tree_small_02'))
def get(u,roh=False):
    r=urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'})
    for k in range(4):
        try:
            d=urllib.request.urlopen(r,timeout=120).read();return d if roh else json.loads(d)
        except Exception as e:err=e
    raise err
def lade(a):
    res,k=a;f=get(API+'files/'+k);out=f'ph/{k}';jobs=[]
    if 'gltf' in f:   # Modelle und Oberflaechen: gltf mit Texturen, dazu das Hoehenbild (schichten.py)
        d=f['gltf'][res if res in f['gltf'] else sorted(f['gltf'])[0]]['gltf'];jobs=[(d['url'],f'{out}/{k}.gltf')]+[(v['url'],f'{out}/{p}') for p,v in d['include'].items()]
        if 'Displacement' in f:h=f['Displacement']['1k'];e='png' if 'png' in h else 'jpg';jobs.append((h[e]['url'],f'{out}/textures/{k}_disp.{e}'))
    elif 'hdri' in f:jobs=[(f['hdri'][res]['hdr']['url'],f'{out}/{k}_{res}.hdr')]
    n=0
    for u,p in jobs:
        q=os.path.normpath(p)
        if not q.startswith(os.path.normpath(out)+os.sep):raise ValueError('Pfad ausserhalb: '+p)
        if os.path.exists(q):continue
        os.makedirs(os.path.dirname(q),exist_ok=True);b=get(u,True);open(q,'wb').write(b);n+=len(b)
    return k,res,len(jobs),'Dateien',round(n/1e6,1),'MB neu'
if __name__=='__main__':
    a=sys.argv[1:]
    if not a:sys.exit(open(__file__).read().split('import sys')[0])
    if a[0]=='suche':
        art=next((w[4:] for w in a if w[:4]=='art='),'all');w=[x.lower() for x in a[1:] if x[:4]!='art=']
        for k,v in sorted(get(API+'assets?t='+art).items()):
            if all(x in ' '.join([k,v['name'],*v['categories'],*v['tags']]).lower() for x in w):print(k,'|',('hdri','textur','modell')[v['type']],'|',', '.join(v['categories'][:4]))
    elif a[0]=='schau':
        import numpy as np,cv2
        def bild(n):
            try:im=cv2.imdecode(np.frombuffer(get(f'https://cdn.polyhaven.com/asset_img/thumbs/{n}.png?width=300&height=300',True),np.uint8),cv2.IMREAD_UNCHANGED)
            except Exception:im=np.zeros((240,240,3),np.uint8)       # kein Vorschaubild vorhanden
            if im.shape[2]==4:d=im[...,3:]/255.;im=(im[...,:3]*d+90*(1-d)).astype(np.uint8)
            im=cv2.resize(im,(240,240));cv2.rectangle(im,(0,0),(240,16),(0,0,0),-1);cv2.putText(im,n,(3,12),cv2.FONT_HERSHEY_SIMPLEX,.38,(255,255,255),1);return im
        with cf.ThreadPoolExecutor(8) as ex:t=list(ex.map(bild,a[1:]))
        while len(t)%6:t.append(np.zeros((240,240,3),np.uint8))
        cv2.imwrite('schau.jpg',np.vstack([np.hstack(t[i:i+6]) for i in range(0,len(t),6)]));print('schau.jpg')
    else:
        J=[(GRUPPEN[w][0],n) for w in a if w in GRUPPEN for n in GRUPPEN[w][1].split()] if a[0] in GRUPPEN else [(a[0],n) for n in a[1:]]
        with cf.ThreadPoolExecutor(6) as ex:
            for r in ex.map(lade,J):print(*r,flush=True)
