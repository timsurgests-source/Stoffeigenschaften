# Texturen der Scans zusammenfassen: Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha); schreibt auch den Auftrag fuer ktx.mjs
import cv2,numpy as np,json,os
K=['stumpf','totholz','basalt1','basalt2','basalt3','fels5','fels2','fels3','fass1','fass2','kiste1','kiste2','eimer','hydrant','korb','kasten','ofen'];G=[]   # 05 bis 12 wie im Salzhafen: diese Bilder kommen aus dessen Ordner
LAGE={n:j for j,n in enumerate(n for n in K if n not in ('fass1','fass2','eimer','korb'))}   # Faesser, Eimer und Koerbe sind selbst gebaut (orte.py): ihre Bilder werden nicht geladen (dieselbe Auswahl steht als BILDER in src/scan.js)
Q=dict(stumpf='tree_stump_01',totholz='dead_tree_trunk_02',basalt1='rock_09',basalt2='rock_07',basalt3='namaqualand_boulder_02',fels5='coast_rocks_05',fels2='coast_land_rocks_02',fels3='coast_land_rocks_03',fass1='wooden_barrels_01/*wooden_barrels_01_barrel01',fass2='wooden_barrels_01/*wooden_barrels_01_barrel02',kiste1='wooden_crate_01',kiste2='wooden_crate_02',eimer='wooden_bucket_01',hydrant='fire_hydrant',korb='wicker_basket_01',kasten='planter_box_01',ofen='barrel_stove')
if __name__=='__main__':
    os.makedirs('roh_scan',exist_ok=True);J=[]
    for art,l,res in (('k',K,1024),('g',G,2048)):
        for i,n in enumerate(l):
            q=Q[n];d,p=q.split('/*') if '/*' in q else (q,q);r='2k' if res==2048 else '1k';le=lambda s:cv2.imread(f'ph/{d}/textures/{p}_{s}_{r}.jpg',cv2.IMREAD_UNCHANGED)
            c=cv2.resize(le('diff'),(res,res),interpolation=cv2.INTER_AREA).astype(np.float32);a=cv2.resize(le('arm'),(res,res),interpolation=cv2.INTER_AREA).astype(np.float32)/255;ao=a[...,2:3];c=c[...,:3]*(ao**.45*.75+.25)
            if n[:6]=='basalt':g=c.mean(2,keepdims=True);c=(c*.22+g*.78)*np.array([.60,.565,.55])*.92+6   # brauner Stein wird zu dunklem Basalt (BGR)
            if (n not in LAGE or 5<=i<=12) and not os.environ.get('ALLE'):continue   # nicht gebraucht oder unveraendert aus dem Salzhafen
            b=f'scan_roh/{n}_n.png';no=cv2.imread(b) if os.path.exists(b) else cv2.resize(le('nor_gl'),(res,res),interpolation=cv2.INTER_AREA);x,y=no[...,2],no[...,1]
            cv2.imwrite(f'roh_scan/{art}{i:02d}_a.png',np.dstack([c.clip(0,255).astype(np.uint8),(a[...,1]*255).astype(np.uint8)]));cv2.imwrite(f'roh_scan/{art}{i:02d}_n.png',np.dstack([x,x,x,y]))
            for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_scan/{art}{i:02d}_{e}.png',aus=f'ktx/scan/{art}{i:02d}_{e}.ktx2',art=t,q=(150 if e=='a' else 130) if art=='k' else (190 if e=='a' else 175)))
    J.sort(key=lambda j:'/g' not in j['ein']);json.dump(J,open('auftrag_scan.json','w'));print(len(J),'Auftraege')
