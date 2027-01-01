# Texturen des Salzlabors. Lagen 0 bis 10 sind dieselben wie im Trennlabor des Salzhafens (3 Hoelzer, 3 Moebel, 5 Sammelblaetter) und werden von dort geladen;
# hier entstehen nur ihre Rohbilder fuer die Lichtrechnung. Eigene Lagen: 11 = Kacheln in Eisblau, 12 = Blatt mit Feuerloescher, Wandtafeln und Etiketten.
# Farbe x Verschattung + Rauheit im Alpha, Normale als x (RGB) / y (Alpha). Schreibt auch den Auftrag fuer ktx.mjs und die Metallkarten fuer labor.py
import cv2,numpy as np,json,os,glob
from PIL import Image,ImageDraw,ImageFont
KACHEL=['wood_table_worn','wood_floor_worn','wood_cabinet_worn_long'];MOEBEL=['painted_wooden_cabinet_02','wooden_bookshelf_worn','vintage_wooden_drawer_01']
BLATT=[['book_encyclopedia_set_01/book_encyclopedia_set_01_cover','vintage_grandfather_clock_01','vintage_microscope','hanging_industrial_lamp'],
 ['potted_plant_02/potted_plant_02_leaves','potted_plant_02/potted_plant_02_pot','potted_plant_04','wooden_stool_01'],
 ['bunsen_burner','brass_pot_01','lambis_shell','fancy_picture_frame_01'],
 ['industrial_pipe_lamp','bronze_whale_statue','ceramic_pot','seadogs_compass'],
 ['binder_notebook','magnifying_glass_01','wooden_ladder_02','fancy_picture_frame_01/fancy_picture_frame_01_canvas']]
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
def leer():return [np.zeros((R,R,3),np.float32),np.zeros((R,R),np.float32),np.zeros((R,R),np.float32),np.full((R,R,3),(255,128,128),np.float32)]
def viertel(G,i,l):
    h=R//2;y0,x0=(i//2)*h,(i%2)*h
    for g,x in zip(G,l):g[y0:y0+h,x0:x0+h]=auf(x.astype(np.float32),h)
def blatt(l):
    G=leer();[viertel(G,i,bilder(q)) for i,q in enumerate(l)];return G
def kacheln():                                                          # glasierte Kacheln 15 x 7,5 cm im halben Verband, 60 cm je Bild
    rng=np.random.default_rng(4);y,x=np.mgrid[0:R,0:R].astype(np.float32);bw,bh=R/4,R/8;zeile=np.floor(y/bh);xx=(x+(zeile%2)*bw/2)%R;spalte=np.floor(xx/bw)
    d=np.minimum(np.minimum(xx%bw,bw-xx%bw),np.minimum(y%bh,bh-y%bh));k=np.clip((d-3.2)/2.2,0,1);nr=(zeile*4+spalte).astype(int)
    def rauschen(s,seed):
        q=np.random.default_rng(seed).random((s,s)).astype(np.float32);q=np.tile(q,(3,3));q=cv2.resize(q,(3*R,3*R),interpolation=cv2.INTER_CUBIC);return q[R:2*R,R:2*R]
    n=rauschen(7,1)*.5+rauschen(23,2)*.3+rauschen(90,3)*.2;ton=(rng.random(32)*.30+.86)[nr];stich=(rng.random(32)-.5)[nr]
    rand=np.clip(1-(d-3)/16,0,1)                                        # am Rand ist die Glasur duenner und heller
    c=np.stack([(172+8*stich),(154+8*stich),(112+14*stich)],-1)*(ton*(.80+.40*n)+rand*.16)[...,None]        # BGR, Eisblau
    fuge=np.stack([150+0*x,158+0*x,160+0*x],-1)*(.75+.5*rauschen(120,5))[...,None];c=c*k[...,None]+fuge*(1-k[...,None])
    rau=(.10+.10*n+.10*rand)*k+.86*(1-k)
    h=(np.clip((d-2.5)/9,0,1)**.6*3.2+(rauschen(9,7)-.5)*2.4).astype(np.float32);kx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;ky=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
    kip=((rng.random((32,2))-.5)*.05)[nr];nx=-kx+kip[...,0]*k;ny=ky+kip[...,1]*k;l=np.sqrt(nx*nx+ny*ny+1);N=np.stack([1/l,ny/l,nx/l],-1)*127.5+127.5
    ao=np.clip((d+3)/8,.86,1);return c*ao[...,None],rau,np.zeros((R,R),np.float32),N
F_=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/truetype/{n}.ttf',s);SERIF,SANS='liberation/LiberationSerif-Bold','liberation/LiberationSans-Bold'
def mitte(d,t,x,y,f,farbe,anker='mm'):d.text((x,y),t,font=f,fill=farbe,anchor=anker)
FLAMME=[(0,-1),(.10,-.72),(.36,-.42),(.52,-.06),(.55,.30),(.42,.66),(.18,.92),(0,1),(-.20,.92),(-.44,.66),(-.56,.28),(-.50,-.02),(-.36,-.26),(-.24,-.10),(-.16,-.34),(-.10,-.70)]
def flamme(d,x,y,h,f):d.polygon([(x+a*h,y+b*h) for a,b in FLAMME],fill=f)
def papier(b,h,grund):                                                  # etwas vergilbt, Flecken zum Rand hin
    q=cv2.resize(np.random.default_rng(b).random((9,7)).astype(np.float32),(b,h),interpolation=cv2.INTER_CUBIC);y,x=np.mgrid[0:h,0:b];r=np.minimum(np.minimum(x,b-x)/b,np.minimum(y,h-y)/h);m=np.clip(.80+.20*np.clip(r*9,0,1)+(q-.5)*.10,0,1);return Image.fromarray((np.array(grund)[None,None]*m[...,None]).astype(np.uint8))
def loescher():
    c,r,m,n=bilder('korean_fire_extinguisher_01/korean_fire_extinguisher_01_body');im=c.clip(0,255).astype(np.uint8)
    a=im[4:112,4:324].copy();im[4:112,4:324]=cv2.inpaint(a,cv2.dilate((a.min(-1)>58).astype(np.uint8)*255,np.ones((7,7),np.uint8)),9,cv2.INPAINT_TELEA)                       # fremde Schrift weg
    im[90:165,945:990]=np.median(im[60:90,945:990],(0,1));im[190:330,650:812]=cv2.GaussianBlur(im[190:330,650:812],(0,0),15)
    p=Image.new('RGB',(244,96),(236,232,220));d=ImageDraw.Draw(p);d.rectangle((0,0,244,30),fill=(168,20,16));mitte(d,'FEUERLÖSCHER',122,16,F_(SANS,23),(255,250,240));mitte(d,'Pulver · 6 kg',8,44,F_(SANS,15),(30,30,30),'lm')
    for i,t in enumerate('ABC'):d.rectangle((8+i*30,58,32+i*30,86),outline=(30,30,30),width=2);mitte(d,t,20+i*30,72,F_(SANS,18),(30,30,30))
    for i in range(5):d.rectangle((110,42+i*10,110+(118,104,122,96,70)[i],45+i*10),fill=(120,120,116))
    im[596:692,194:438]=np.array(p)[...,::-1];m[596:692,194:438]=0;r[596:692,194:438]=.55
    return im.astype(np.float32),r,m,n
TINTE=(18,58,92)
def tafel(titel,g):b,h=356,512;p=papier(b,h,(236,232,216));d=ImageDraw.Draw(p);d.rectangle((9,9,b-10,h-10),outline=TINTE,width=3);mitte(d,titel,b/2,42,F_(SERIF,g),TINTE);return p,d,b
def salze():                                                            # Wandtafel: Salze und die Form ihrer Kristalle
    p,d,b=tafel('Kristalle und ihre Form',30);hell=lambda f,k:tuple(min(255,int(c*k)) for c in f);K=dict(outline=(40,46,56),width=2)
    def flaechen(l,f):
        for P,k in l:d.polygon(P,fill=hell(f,k),**K)
    for i,(n,t,f) in enumerate((('Steinsalz','Würfel',(206,216,226)),('Flussspat','Oktaeder',(150,120,196)),('Kalkspat','schiefer Quader',(232,206,150)),('Gips','flache Tafeln',(222,226,214)))):
        x,y=84,112+i*104
        if i==0:e=30;q=15;flaechen([([(x-e-6,y-e+12),(x+e-14,y-e+12),(x+e-14,y+e+12),(x-e-6,y+e+12)],1.0),([(x-e-6,y-e+12),(x-e-6+q+4,y-e-4),(x+e-14+q+4,y-e-4),(x+e-14,y-e+12)],1.14),([(x+e-14,y-e+12),(x+e-14+q+4,y-e-4),(x+e-14+q+4,y+e-4),(x+e-14,y+e+12)],.80)],f)
        if i==1:flaechen([([(x,y-42),(x-40,y+4),(x-6,y+12)],1.18),([(x,y-42),(x-6,y+12),(x+40,y-2)],1.0),([(x,y+44),(x-40,y+4),(x-6,y+12)],.86),([(x,y+44),(x-6,y+12),(x+40,y-2)],.70)],f)
        if i==2:flaechen([([(x-48,y-8),(x+14,y-8),(x+30,y+30),(x-32,y+30)],1.0),([(x-48,y-8),(x-22,y-30),(x+40,y-30),(x+14,y-8)],1.12),([(x+14,y-8),(x+40,y-30),(x+54,y+6),(x+30,y+30)],.80)],f)
        if i==3:
            for q,k in ((-24,.84),(0,.96),(24,1.10)):flaechen([([(x+q-10,y+34),(x+q-18,y-14),(x+q-2,y-40),(x+q+14,y-14),(x+q+8,y+34)],k)],f);d.line((x+q-2,y-40,x+q-1,y+34),fill=(120,124,120),width=1)
        mitte(d,n,158,y-13,F_(SANS,25),(28,34,42),'lm');mitte(d,t,158,y+16,F_(SANS,19),(70,84,100),'lm')
    return np.array(p)[...,::-1]
def regeln():                                                           # Wandtafel: sicher arbeiten
    p,d,b=tafel('Sicher im Labor',36);bl=(20,86,150);w=(250,250,246);rot=(186,30,22)
    for i,t in enumerate(('Schutzbrille tragen','Haare zusammenbinden','Im Abzug arbeiten','Nichts probieren')):
        x,y=62,116+i*102;d.ellipse((x-38,y-38,x+38,y+38),fill=bl if i<3 else w)
        if i==0:
            for s in (-1,1):d.rounded_rectangle((x+s*13-12,y-10,x+s*13+12,y+10),5,outline=w,width=4)
            d.line((x-36,y-6,x-25,y-4),fill=w,width=4);d.line((x+25,y-4,x+36,y-6),fill=w,width=4)
        elif i==1:d.ellipse((x-14,y-18,x+12,y+10),fill=w);d.ellipse((x+8,y-20,x+22,y-6),fill=w);d.polygon([(x+16,y-10),(x+32,y+20),(x+22,y+20),(x+10,y-6)],fill=w);d.pieslice((x-24,y+10,x+22,y+46),180,360,fill=w)
        elif i==2:                                                      # Abzug: Kasten mit Haube, darin ein Glas
            d.polygon([(x-10,y-32),(x+10,y-32),(x+10,y-24),(x+25,y-12),(x-25,y-12),(x-10,y-24)],fill=w);d.rectangle((x-24,y-9,x+24,y+24),outline=w,width=4);d.polygon([(x-3,y),(x+3,y),(x+3,y+7),(x+10,y+19),(x-10,y+19),(x-3,y+7)],fill=w)
        else:                                                           # Mund und Loeffel, durchgestrichen
            d.pieslice((x-26,y-20,x+6,y+20),35,325,fill=(40,44,50));d.ellipse((x+2,y-7,x+18,y+7),fill=(40,44,50));d.line((x+14,y,x+33,y),fill=(40,44,50),width=4);d.ellipse((x-38,y-38,x+38,y+38),outline=rot,width=7);d.line((x-26,y-26,x+26,y+26),fill=rot,width=7)
        z=t.split(' ');z=[z[0],' '.join(z[1:])]
        for j,q in enumerate(z):mitte(d,q,116,y-15+j*30,F_(SANS,24),(28,34,40),'lm')
    return np.array(p)[...,::-1]
def etiketten():                                                        # 4 x 4 Felder zu 128 Punkten
    p=Image.new('RGB',(512,512),(226,214,184));d=ImageDraw.Draw(p);o=lambda i:((i%4)*128,(i//4)*128)
    def feld(i,f):x,y=o(i);d.rectangle((x,y,x+127,y+127),fill=f);return x+64,y+64
    w=(250,248,240);x,y=feld(0,(186,22,16));d.rounded_rectangle((x-26,y-20,x+16,y+50),10,fill=w);d.rectangle((x-12,y-36,x+2,y-20),fill=w);d.line((x,y-30,x+32,y-20,x+36,y+18),fill=w,width=7);d.line((x-14,y-38,x+18,y-46),fill=w,width=7);flamme(d,x+44,y+34,18,w)
    x,y=feld(1,(186,22,16));mitte(d,'LÖSCH-',x,y-20,F_(SANS,32),w);mitte(d,'DECKE',x,y+18,F_(SANS,32),w)
    x,y=feld(2,(186,22,16));mitte(d,'LÖSCH-',x,y-20,F_(SANS,32),w);mitte(d,'SAND',x,y+18,F_(SANS,34),w)
    for i,(t,u,f,s) in enumerate((('O','2',(238,238,234),(20,40,90)),('Cl','2',(236,206,40),(20,22,26)))):
        x,y=feld(3+i,f);g=len(t)>1;mitte(d,t,x-(12 if g else 10),y-10,F_(SANS,58 if g else 76),s);mitte(d,u,x+(43 if g else 34),y+(15 if g else 20),F_(SANS,34 if g else 40),s);mitte(d,('SAUERSTOFF','CHLOR')[i],x,y+48,F_(SANS,16),s)
    x,y=feld(6,(240,238,228));d.ellipse((x-60,y-60,x+60,y+60),outline=(30,30,30),width=4)                    # Manometer
    for i in range(13):a=np.radians(135+i*22.5);l=44 if i%3==0 else 50;d.line((x+l*np.cos(a),y+l*np.sin(a),x+56*np.cos(a),y+56*np.sin(a)),fill=(190,20,20) if i>10 else (30,30,30),width=4 if i%3==0 else 2)
    a=np.radians(135+22.5*8);d.line((x,y,x+44*np.cos(a),y+44*np.sin(a)),fill=(20,20,20),width=5);d.ellipse((x-7,y-7,x+7,y+7),fill=(20,20,20));mitte(d,'bar',x,y+34,F_(SANS,18),(40,40,40))
    x,y=feld(7,(200,46,22));flamme(d,x,y-10,40,(250,190,50));flamme(d,x,y+4,24,(255,236,170));mitte(d,'ZÜNDHÖLZER',x,y+48,F_(SANS,18),w)          # Streichholzschachtel
    x,y=feld(8,(232,222,196));mitte(d,'Protokoll',x,y-30,F_(SERIF,26),(70,30,20));[d.line((x-46,y+k,x+46,y+k),fill=(120,100,80),width=2) for k in range(-6,54,14)]
    for i,(u,t) in enumerate((('NaCl','Kochsalz'),('KCl','Kaliumchlorid'),('MgO','Magnesiumoxid'),('Zucker','zum Vergleich'),('Mg','Magnesium'))):
        x,y=feld(9+i,(240,238,228));d.rectangle((x-60,y-60,x+59,y+59),outline=TINTE,width=4);g=next(g for g in range(50,20,-2) if F_('dejavu/DejaVuSerif-Bold',g).getlength(u)<106);mitte(d,u,x,y-12,F_('dejavu/DejaVuSerif-Bold',g),(26,32,42));k=next(k for k in range(20,8,-1) if F_(SANS,k).getlength(t)<108);mitte(d,t,x,y+34,F_(SANS,k),(26,32,42))
    x,y=feld(15,(196,22,16));q=[(x,y-56),(x+56,y),(x,y+56),(x-56,y)];d.polygon(q,fill=(252,250,244));flamme(d,x,y-8,24,(20,20,20));d.line((x-22,y+24,x+22,y+24),fill=(20,20,20),width=4)          # Gefahrenzeichen Flamme
    return np.array(p)[...,::-1]
def eigenes_blatt():
    G=leer();h=R//2;viertel(G,0,loescher());z=np.zeros((h,h),np.float32);n=np.full((h,h,3),(255,128,128),np.float32)
    for i,t in ((1,salze()),(2,regeln()),(3,etiketten())):q=np.zeros((h,h,3),np.float32);q[:,:t.shape[1]]=t;q[:,t.shape[1]:]=t.mean((0,1));viertel(G,i,(q,z+.62,z,n))
    return G
if __name__=='__main__':
    os.makedirs('roh_labor',exist_ok=True);J=[];L=[[auf(x.astype(np.float32),R) for x in bilder(n)] for n in KACHEL+MOEBEL]+[blatt(b) for b in BLATT]+[kacheln(),eigenes_blatt()]
    for i,(c,r,m,n) in enumerate(L):
        x,y=n[...,2],n[...,1];cv2.imwrite(f'roh_labor/{i:02d}_a.png',np.dstack([c.clip(0,255),r*255]).round().astype(np.uint8));cv2.imwrite(f'roh_labor/{i:02d}_m.png',(m*255).clip(0,255).astype(np.uint8))
        if i>10:
            cv2.imwrite(f'roh_labor/{i:02d}_n.png',np.dstack([x,x,x,y]).round().astype(np.uint8))
            for e,t in (('a','farbe'),('n','normal')):J.append(dict(ein=f'roh_labor/{i:02d}_{e}.png',aus=f'ktx/labor/{i:02d}_{e}.ktx2',art=t,q=190 if e=='a' else 140))
    json.dump(J,open('auftrag_labor.json','w'));print(len(L),'Lagen, eigene:',len(J)//2)
