# Texturen der Scans zusammenfassen: Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha); schreibt auch den Auftrag fuer ktx.mjs
import cv2,numpy as np,json,os
# Stelle in der Liste = Nummer der Datei. 05 bis 11 heissen wie im Salzhafen: diese Bilder kommen aus dessen Ordner und werden hier nicht noch einmal gebaut
K=['stumpf','totholz','block1','block2','block3','fels5','','fels3','','','kiste1','kiste2','','','','','','rundling','fass3','geraet','geraet2']
BOGEN=dict(geraet=dict(korb=(0,0),giesskanne=(1,0),holzeimer=(0,1),besen=(1,1)),geraet2=dict(vase=(0,0),katzenstein=(1,0),weinfass=(0,1),krug=(1,1)))   # je vier kleine Dinge teilen sich ein Bild: Spalte, Zeile
ATLAS={n:p for b in BOGEN.values() for n,p in b.items()}
BILDER=[i for i,n in enumerate(K) if n];LAGE={K[i]:j for j,i in enumerate(BILDER)};LAGE.update({n:LAGE[b] for b,l in BOGEN.items() for n in l})   # Lage im Texturstapel (dieselbe Auswahl steht als BILDER in src/scan.js)
Q=dict(stumpf='tree_stump_01',totholz='dead_tree_trunk_02',block1='rock_09',block2='rock_07',block3='namaqualand_boulder_02',rundling='boulder_01',fass3='barrel_03',korb='wicker_basket_01',giesskanne='watering_can_metal_01',holzeimer='wooden_bucket_02',besen='wooden_broom',vase='antique_ceramic_vase_01',katzenstein='concrete_cat_statue',weinfass='wine_barrel_01',krug='jug_01')
ZIEL=dict(block1=(.165,.150,.132),block2=(.170,.154,.136),block3=(.165,.148,.128),rundling=(.180,.168,.150))   # mittlere Farbe (linear, RGB): graubraune Steine, der Farbton je Gegend kommt aus kulisse.py
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def bild(n,res):                                                                                # Farbe (BGR 0..255), Rauheit (0..1), Normale x, y
    p=Q[n];le=lambda s:cv2.resize(cv2.imread(f'ph/{p}/textures/{p}_{s}_1k.jpg'),(res,res),interpolation=cv2.INTER_AREA)
    a=le('arm').astype(np.float32)/255;c=le('diff').astype(np.float32)*(a[...,2:3]**.45*.75+.25)
    if n in ZIEL:l=lin(c/255);g=l.mean(2,keepdims=True);l=l*.72+g*.28;c=srgb(np.clip(l*np.array(ZIEL[n][::-1])/l.reshape(-1,3).mean(0),0,1))*255
    no=le('nor_gl');return c,a[...,1],no[...,2],no[...,1]
if __name__=='__main__':
    os.makedirs('roh_scan',exist_ok=True);J=[];R=1024
    for i in BILDER:
        n=K[i]
        if 5<=i<=11:continue
        if n in BOGEN:
            c=np.zeros((R,R,3),np.float32);r,x,y=(np.zeros((R,R),np.float32) for _ in range(3));h=R//2
            for m,(u,v) in BOGEN[n].items():
                f=np.s_[v*h:v*h+h,u*h:u*h+h];c[f],r[f],x[f],y[f]=bild(m,h)
        else:c,r,x,y=bild(n,R)
        x,y=x.astype(np.uint8),y.astype(np.uint8);b=f'k{i:02d}';cv2.imwrite(f'roh_scan/{b}_a.png',np.dstack([c.clip(0,255).astype(np.uint8),(r*255).astype(np.uint8)]));cv2.imwrite(f'roh_scan/{b}_n.png',np.dstack([x,x,x,y]))
        for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_scan/{b}_{e}.png',aus=f'ktx/scan/{b}_{e}.ktx2',art=t,q=150 if e=='a' else 130))
    json.dump(J,open('auftrag_scan.json','w'));print(len(J),'Auftraege, Lagen',BILDER)
