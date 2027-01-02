# Texturen der Scans zusammenfassen: Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha); schreibt auch den Auftrag fuer ktx.mjs
import cv2,numpy as np,json,os
# Stelle in der Liste = Nummer der Datei. 05 bis 15 heissen wie im Salzhafen: diese Bilder kommen aus dessen Ordner und werden hier nicht noch einmal gebaut
K=['stumpf','totholz','block1','block2','block3','fels5','','fels3','','','kiste1','kiste2','','hydrant','','kasten','felswand','rundling','fass3','geraet']
ATLAS=dict(schweisswagen=(0,0),bohrer=(1,0),schraubstock=(0,1),felge=(1,1))                      # vier kleine Geraete teilen sich ein Bild: Spalte, Zeile
BILDER=[i for i,n in enumerate(K) if n];LAGE={K[i]:j for j,i in enumerate(BILDER)};LAGE.update({n:LAGE['geraet'] for n in ATLAS})   # Lage im Texturstapel (dieselbe Auswahl steht als BILDER in src/scan.js)
Q=dict(stumpf='tree_stump_01',totholz='dead_tree_trunk_02',block1='rock_09',block2='rock_07',block3='namaqualand_boulder_02',felswand='namaqualand_cliff_02',rundling='boulder_01',fass3='barrel_03',schweisswagen='portable_welding_cart',bohrer='old_drill_press',schraubstock='bench_vice_01',felge='rusted_wheel_rim_01')
ZIEL=dict(block1=(.170,.088,.056),block2=(.176,.096,.064),block3=(.168,.092,.060),felswand=(.182,.104,.073),rundling=(.186,.128,.098))   # mittlere Farbe (linear, RGB): Steine passen zum rostroten Berg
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
        if 5<=i<=15:continue
        if n=='geraet':
            c=np.zeros((R,R,3),np.float32);r,x,y=(np.zeros((R,R),np.float32) for _ in range(3));h=R//2
            for m,(u,v) in ATLAS.items():
                f=np.s_[v*h:v*h+h,u*h:u*h+h];c[f],r[f],x[f],y[f]=bild(m,h)
        else:c,r,x,y=bild(n,R)
        x,y=x.astype(np.uint8),y.astype(np.uint8);b=f'k{i:02d}';cv2.imwrite(f'roh_scan/{b}_a.png',np.dstack([c.clip(0,255).astype(np.uint8),(r*255).astype(np.uint8)]));cv2.imwrite(f'roh_scan/{b}_n.png',np.dstack([x,x,x,y]))
        for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_scan/{b}_{e}.png',aus=f'ktx/scan/{b}_{e}.ktx2',art=t,q=150 if e=='a' else 130))
    json.dump(J,open('auftrag_scan.json','w'));print(len(J),'Auftraege, Lagen',BILDER)
