# Texturen des Elementlabors: zwei Sammelblaetter mit je 4 Kleinteilen (512er Viertel). Waende, Tisch und Boden brauchen keine, sie werden gerechnet oder kommen aus den Schichten der Stadt.
# Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha). Schreibt auch den Auftrag fuer ktx.mjs und die Metallkarten fuer labor.py
import cv2,numpy as np,json,os,glob
BLATT=[['industrial_microscope','classic_laptop','potted_plant_04','bunsen_burner'],['wall_clock','clipboard','potted_plant_02/potted_plant_02_leaves','chemistry_set']]
R=1024
def bilder(q):
    d,p=q.split('/') if '/' in q else (q,q);le=lambda *s:next((cv2.imread(f) for x in s for f in glob.glob(f'ph/{d}/textures/{p}_{x}_1k.*')),None)
    c=le('diff');a=le('arm');n=le('nor_gl');r=le('rough','roughness')
    c=c.astype(np.float32);h,b=c.shape[:2];z=np.ones((h,b),np.float32)
    ao,ra,me=(a[...,2]/255.,a[...,1]/255.,a[...,0]/255.) if a is not None else (z,(r[...,0]/255. if r is not None else z*.6),z*0)
    if n is None:n=np.full((h,b,3),(255,128,128),np.uint8)
    f=lambda x:cv2.resize(x.astype(np.float32),(b,h),interpolation=cv2.INTER_AREA)
    return c*(f(ao)[...,None]**.45*.75+.25),f(ra),f(me),n
def blatt(l):
    G=[np.zeros((R,R,3),np.float32),np.zeros((R,R),np.float32),np.zeros((R,R),np.float32),np.full((R,R,3),(255,128,128),np.float32)];h=R//2
    for i,q in enumerate(l):
        for g,x in zip(G,bilder(q)):y0,x0=(i//2)*h,(i%2)*h;g[y0:y0+h,x0:x0+h]=cv2.resize(x.astype(np.float32),(h,h),interpolation=cv2.INTER_AREA)
    return G
if __name__=='__main__':
    os.makedirs('roh_labor',exist_ok=True);J=[]
    for i,(c,r,m,n) in enumerate(map(blatt,BLATT)):
        x,y=n[...,2],n[...,1];cv2.imwrite(f'roh_labor/{i:02d}_a.png',np.dstack([c.clip(0,255),r*255]).round().astype(np.uint8));cv2.imwrite(f'roh_labor/{i:02d}_n.png',np.dstack([x,x,x,y]).round().astype(np.uint8));cv2.imwrite(f'roh_labor/{i:02d}_m.png',(m*255).clip(0,255).astype(np.uint8))
        for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_labor/{i:02d}_{e}.png',aus=f'ktx/labor/{i:02d}_{e}.ktx2',art=t,q=140 if e=='a' else 120))
    json.dump(J,open('auftrag_labor.json','w'));print(len(BLATT),'Lagen')
