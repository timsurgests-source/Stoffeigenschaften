# Texturen des Trennlabors: Stapel aus 3 kachelnden Hoelzern, 3 Moebeln und 4 Sammelblaettern (je 4 Kleinteile, 512er Viertel).
# Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha). Schreibt auch den Auftrag fuer ktx.mjs und die Metallkarten fuer labor.py
import cv2,numpy as np,json,os,glob
KACHEL=['wood_table_worn','wood_floor_worn','wood_cabinet_worn_long'];MOEBEL=['painted_wooden_cabinet_02','wooden_bookshelf_worn','vintage_wooden_drawer_01']
BLATT=[['book_encyclopedia_set_01/book_encyclopedia_set_01_cover','vintage_grandfather_clock_01','vintage_microscope','hanging_industrial_lamp'],
 ['potted_plant_02/potted_plant_02_leaves','potted_plant_02/potted_plant_02_pot','potted_plant_04','wooden_stool_01'],
 ['bunsen_burner','brass_pot_01','lambis_shell','fancy_picture_frame_01'],
 ['industrial_pipe_lamp','bronze_whale_statue','ceramic_pot','seadogs_compass']]
EXTRA=dict(binder_notebook=(9,0),magnifying_glass_01=(9,1),wooden_ladder_02=(9,2))   # noch ein Blatt
R=1024
def bilder(q):
    d,p=q.split('/') if '/' in q else (q,q);le=lambda *s:next((cv2.imread(f) for x in s for f in glob.glob(f'ph/{d}/textures/{p}_{x}_1k.*')),None)
    c=le('diff');a=le('arm');n=le('nor_gl');r=le('rough','roughness')
    c=c.astype(np.float32);h,b=c.shape[:2];z=np.ones((h,b),np.float32)
    ao,ra,me=(a[...,2]/255.,a[...,1]/255.,a[...,0]/255.) if a is not None else (z,(r[...,0]/255. if r is not None else z*.6),z*0)
    if n is None:n=np.full((h,b,3),(255,128,128),np.uint8)
    f=lambda x:cv2.resize(x.astype(np.float32),(b,h),interpolation=cv2.INTER_AREA)
    return c*(f(ao)[...,None]**.45*.75+.25),f(ra),f(me),n
def auf(x,s):
    if x.shape[0]*2==x.shape[1]:x=np.concatenate([x,x],0)      # halb so hohes Bild: zweimal untereinander
    return cv2.resize(x,(s,s),interpolation=cv2.INTER_AREA)
def blatt(l):
    G=[np.zeros((R,R,3),np.float32),np.zeros((R,R),np.float32),np.zeros((R,R),np.float32),np.full((R,R,3),(255,128,128),np.float32)];h=R//2
    for i,q in enumerate(l):
        if not q:continue
        for g,x in zip(G,bilder(q)):y0,x0=(i//2)*h,(i%2)*h;g[y0:y0+h,x0:x0+h]=auf(x.astype(np.float32),h)
    return G
if __name__=='__main__':
    os.makedirs('roh_labor',exist_ok=True);J=[]
    L=[[auf(x.astype(np.float32),R) for x in bilder(n)] for n in KACHEL+MOEBEL]+[blatt(b) for b in BLATT]+[blatt(['binder_notebook','magnifying_glass_01','wooden_ladder_02','fancy_picture_frame_01/fancy_picture_frame_01_canvas'])]
    for i,(c,r,m,n) in enumerate(L):
        x,y=n[...,2],n[...,1];cv2.imwrite(f'roh_labor/{i:02d}_a.png',np.dstack([c.clip(0,255),r*255]).round().astype(np.uint8));cv2.imwrite(f'roh_labor/{i:02d}_n.png',np.dstack([x,x,x,y]).round().astype(np.uint8));cv2.imwrite(f'roh_labor/{i:02d}_m.png',(m*255).clip(0,255).astype(np.uint8))
        for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_labor/{i:02d}_{e}.png',aus=f'ktx/labor/{i:02d}_{e}.ktx2',art=t,q=(170 if i<3 else 140) if e=='a' else (150 if i<3 else 120)))
    json.dump(J,open('auftrag_labor.json','w'));print(len(L),'Lagen')
    b=[cv2.resize(cv2.imread(f'roh_labor/{i:02d}_a.png'),(300,300)) for i in range(len(L))]
    while len(b)%6:b.append(b[0]*0)
    cv2.imwrite('labor_lagen.jpg',np.vstack([np.hstack(b[i:i+6]) for i in range(0,len(b),6)]))
