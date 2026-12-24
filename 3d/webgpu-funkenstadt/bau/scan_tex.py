# Texturen der Scans zusammenfassen: Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha); schreibt auch den Auftrag fuer ktx.mjs
# G = Stapel mit 1024 Bildpunkten, K = Stapel mit 512; ALIAS: Scans, die sich ein Bild teilen
import cv2,numpy as np,json,os
G=['auto','herd','generator','kasten1','kasten2','hydrant','feuertonne','erdsack','zwerg','fass_rot','pflanzkasten','strahler','werkzeugwagen','tonne']
K=['stuhl','tisch','bank_holz','bank_fuss','bank_lehne','picknick_u','picknick_o','giesskanne','sackkarre','fass_blau','kiste_gelb','erstehilfe','fussball','erdbeertorte','kuchen','croissant','apfel','katzenstatue','schraubstock','hammer','gasflasche','karton','kiste1','kiste2','fass1']
ALIAS=dict(strahler_glas='strahler');M_='modular_street_seating/*modular_street_seating_';O_='outdoor_table_chair_set_01/*outdoor_table_chair_set_01_';P_='wooden_picnic_table/*wooden_picnic_table_'
Q=dict(auto='covered_car',herd='electric_stove',generator='portable_generator',kasten1='utility_box_01',kasten2='utility_box_02',hydrant='fire_hydrant',feuertonne='barrel_stove',erdsack='compost_bags',zwerg='garden_gnome',fass_rot='Barrel_01/*Barrel_01_explosive',pflanzkasten='planter_box_01',strahler='flood_lights',werkzeugwagen='tool_cart',tonne='metal_trash_can',
 stuhl=O_+'chair',tisch=O_+'table',bank_holz=M_+'timber',bank_fuss=M_+'supports',bank_lehne=M_+'armrests',picknick_u=P_+'bottom',picknick_o=P_+'top',giesskanne='watering_can_metal_01',sackkarre='hand_truck',fass_blau='barrel_03',kiste_gelb='plastic_crate_02',erstehilfe='medical_box',fussball='football',erdbeertorte='strawberry_chocolate_cake',kuchen='carrot_cake',croissant='croissant',apfel='food_apple_01',katzenstatue='concrete_cat_statue',schraubstock='bench_vice_01',hammer='cross_pein_hammer',gasflasche='propane_tank',karton='cardboard_box_01',kiste1='wooden_crate_01',kiste2='wooden_crate_02',fass1='wooden_barrels_01/*wooden_barrels_01_barrel01')
def ebene(n):n=ALIAS.get(n,n);return G.index(n) if n in G else K.index(n)+128      # ab 128: kleiner Stapel
if __name__=='__main__':
    os.makedirs('roh_scan',exist_ok=True);J=[]
    for l,res in ((G,1024),(K,512)):
        for n in l:
            q=Q[n];d,p=q.split('/*') if '/*' in q else (q,q)
            def le(s):
                f=f'ph/{d}/textures/{p}_{s}_1k.jpg';b=cv2.imread(f,cv2.IMREAD_COLOR) if os.path.exists(f) else None
                return None if b is None else cv2.resize(b,(res,res),interpolation=cv2.INTER_AREA).astype(np.float32)
            c=le('diff');a=le('arm')
            if a is None:ro=le('rough');a=np.dstack([np.zeros((res,res)),ro[...,1] if ro is not None else np.full((res,res),180.),np.full((res,res),255.)]).astype(np.float32)
            a/=255;c=c*(a[...,2:3]**.45*.75+.25)
            if n in('feuertonne','sackkarre','schraubstock','strahler','giesskanne'):c*=1-.35*a[...,0:1]     # blankes Metall ohne Spiegelung wirkt sonst wie weisse Farbe
            no=le('nor_gl');x,y=no[...,2],no[...,1];cv2.imwrite(f'roh_scan/{n}_a.png',np.dstack([c.clip(0,255),a[...,1]*255]).astype(np.uint8));cv2.imwrite(f'roh_scan/{n}_n.png',np.dstack([x,x,x,y]).astype(np.uint8))
            for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_scan/{n}_{e}.png',aus=f'ktx/scan/{n}_{e}.ktx2',art=t,q=165 if e=='a' else 140))
    json.dump(J,open('auftrag_scan.json','w'));print(len(J),'Auftraege')
