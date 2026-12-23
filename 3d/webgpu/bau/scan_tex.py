# Texturen der Scans zusammenfassen: Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha); schreibt auch den Auftrag fuer ktx.mjs
import cv2,numpy as np,json,os
K=['gross_takel','gross_segel','mittel_rumpf','mittel_takel','mittel_segel','fels5','fels2','fels3','fass1','fass2','kiste1','kiste2','eimer','truhe','boje','ring','kanone'];G=['gross_rumpf','klippe']
Q=dict(gross_takel='dutch_ship_large_01/*dutch_ship_large_01_rigging',gross_segel='dutch_ship_large_01/*dutch_ship_large_01_sails',gross_rumpf='dutch_ship_large_01/*dutch_ship_large_01_hull',mittel_rumpf='dutch_ship_medium/*dutch_ship_medium_hull',mittel_takel='dutch_ship_medium/*dutch_ship_medium_rigging',mittel_segel='dutch_ship_medium/*dutch_ship_medium_sails',fels5='coast_rocks_05',fels2='coast_land_rocks_02',fels3='coast_land_rocks_03',klippe='coastal_cliff_02',fass1='wooden_barrels_01/*wooden_barrels_01_barrel01',fass2='wooden_barrels_01/*wooden_barrels_01_barrel02',kiste1='wooden_crate_01',kiste2='wooden_crate_02',eimer='wooden_bucket_01',truhe='treasure_chest',boje='ocean_buoy',ring='lifebuoy',kanone='cannon_01')
if __name__=='__main__':
    os.makedirs('roh_scan',exist_ok=True);J=[]
    for art,l,res in (('k',K,1024),('g',G,2048)):
        for i,n in enumerate(l):
            q=Q[n];d,p=q.split('/*') if '/*' in q else (q,q);r='2k' if res==2048 else '1k';le=lambda s:cv2.imread(f'ph/{d}/textures/{p}_{s}_{r}.jpg',cv2.IMREAD_UNCHANGED)
            c=cv2.resize(le('diff'),(res,res),interpolation=cv2.INTER_AREA).astype(np.float32);a=cv2.resize(le('arm'),(res,res),interpolation=cv2.INTER_AREA).astype(np.float32)/255;ao=a[...,2:3];c=c[...,:3]*(ao**.45*.75+.25)
            if n.endswith('rumpf'):c*=1-.6*a[...,0:1]                       # Eisenbolzen: ohne Spiegelung wirkt helles Metall wie weisse Farbe
            b=f'scan_roh/{n}_n.png';no=cv2.imread(b) if os.path.exists(b) else cv2.resize(le('nor_gl'),(res,res),interpolation=cv2.INTER_AREA);x,y=no[...,2],no[...,1]
            cv2.imwrite(f'roh_scan/{art}{i:02d}_a.png',np.dstack([c.clip(0,255).astype(np.uint8),(a[...,1]*255).astype(np.uint8)]));cv2.imwrite(f'roh_scan/{art}{i:02d}_n.png',np.dstack([x,x,x,y]))
            for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_scan/{art}{i:02d}_{e}.png',aus=f'ktx/scan/{art}{i:02d}_{e}.ktx2',art=t,q=(150 if e=='a' else 130) if art=='k' else (190 if e=='a' else 175)))
    J.sort(key=lambda j:'/g' not in j['ein']);json.dump(J,open('auftrag_scan.json','w'));print(len(J),'Auftraege')
