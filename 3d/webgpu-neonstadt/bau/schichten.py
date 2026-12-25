# Baut aus den CC0-Scans (Poly Haven) die Quellbilder der Textur-Schichten:
#   <n>_a.png = Farbe + Rauheit (Alpha), <n>_n.png = Normale x (rgb) + y (Alpha), hoehe.png = Hoehen 512 (nur Boden)
import cv2,numpy as np,json,glob,os,sys
from scipy.ndimage import gaussian_filter as weich
W=os.environ.get('ROH','ph');Z=os.environ.get('ZIEL','roh_tex');os.makedirs(Z,exist_ok=True)
L=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'schichten.json')))['schichten'];S=1024
def bild(k,*m):
    for f in sorted(glob.glob(f'{W}/{k}/textures/*')):
        if any(x in os.path.basename(f) for x in m):return cv2.imread(f,cv2.IMREAD_UNCHANGED)
def f1(i):
    i=i.astype(np.float32)/(65535. if i.dtype==np.uint16 else 255.)
    return cv2.resize(i,(S,S),interpolation=cv2.INTER_AREA) if i.shape[0]!=S else i
def lin(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c):c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def grau(c):return (c*[.0722,.7152,.2126]).sum(-1,keepdims=True)
def ziel(c,mittel,satt=1.,kontrast=1.):  # auf Ziel-Mittelfarbe (linear, RGB) bringen, Struktur behalten
    m=np.array(mittel[::-1]);g=c.reshape(-1,3).mean(0);d=(c/g)
    l=grau(d);d=np.maximum(l+(d-l)*satt,0);return np.clip((d**kontrast)*m,0,1)
def wellen(h,sig):return h-weich(h,sig,mode='wrap')
for i,s in enumerate(L):
    k=s['quelle']
    if not k or not os.path.isdir(f'{W}/{k}'):continue      # nur Schichten, deren Vorlage geladen ist (der Rest ist mit dem Salzhafen gemeinsam)
    a=lin(f1(bild(k,'_diff'))[...,:3]);n=f1(bild(k,'_nor_gl'))[...,:3][...,::-1]
    arm=bild(k,'_arm');ao=None
    if arm is not None:arm=f1(arm)[...,::-1];ao=arm[...,0];r=arm[...,1]
    else:
        r=f1(bild(k,'_rough'));r=r if r.ndim==2 else r[...,0]
    h=bild(k,'_disp');h=None if h is None else f1(h if h.ndim==2 else h[...,0])
    if h is not None:h=(h-np.percentile(h,.5))/(np.percentile(h,99.5)-np.percentile(h,.5));h=np.clip(h,0,1)
    if ao is None and h is not None:ao=np.clip(1+wellen(h,14)*1.6,.35,1)
    if ao is not None:a=a*(.45+.55*ao[...,None])
    nm=s['name']
    if nm=='granit':a=ziel(a,(.082,.086,.098),.6,1.1)
    if nm=='wiese':a=ziel(a,(.060,.078,.022),1.05,1.05)
    if nm=='platten':a=ziel(a,(.150,.148,.150),.6,1.1)
    if nm=='asphalt':a=ziel(a,(.050,.052,.058),.5,1.0)
    if nm=='sechseck':a=ziel(a,(.190,.172,.150),.7,1.05)
    if nm=='kies':a=ziel(a,(.33,.30,.255),.6,1.0)
    if nm=='salz':a=ziel(a,(.74,.70,.71),.25,.9)
    if nm=='erde':a=ziel(a,(.085,.058,.036),.9,1.0)
    if nm=='ziegel':a=ziel(a,(.090,.058,.046),.9,.95)
    if nm=='ziegel2':a=ziel(a,(.225,.078,.045),.9,1.0)
    if nm=='beton':a=ziel(a,(.30,.29,.28),.6,1.1)
    if nm=='putz':a=ziel(a,(.60,.58,.53),.5,.9)
    if nm=='rippen':a=ziel(a,(.105,.108,.120),.5,.8)
    if nm=='staebe':a=ziel(a,(.110,.128,.118),.8,.95)
    if nm=='wellblech':a=ziel(a,(.30,.31,.31),.4,1.2);r=np.clip(r*.7+.1,.2,1)
    if nm=='streifen':a=ziel(a,(.150,.088,.066),.9,1.0)
    if nm=='planken':a=ziel(a,(.105,.066,.044),.9,1.1)
    if nm=='mosaik':a=ziel(a,(.33,.30,.26),.8,1.0)
    if nm=='lack':
        g=grau(a);a=ziel(np.repeat(g,3,-1),(.42,.42,.42),1,.9)
    if nm=='quader':a=ziel(a,(.300,.280,.255),.45,.95)
    if nm=='salzfels':a=ziel(a,(.70,.62,.63),.30,.75);r=np.clip(r*.75,.2,1)
    if nm=='eisen':a=ziel(a,(.085,.058,.043),.5,.9)
    if nm=='kacheln':a=ziel(a,(.60,.60,.58),.6,1.0)
    if nm=='riffel':a=ziel(a,(.150,.152,.158),.22,.9);r=np.clip(r*.75,.2,1)
    col=srgb(a);out=np.dstack([col,r]);cv2.imwrite(f'{Z}/{i:02d}_a.png',(out*255+.5).clip(0,255).astype(np.uint8))
    nn=np.dstack([n[...,0]]*3+[n[...,1]]);cv2.imwrite(f'{Z}/{i:02d}_n.png',(nn*255+.5).clip(0,255).astype(np.uint8))
    if h is not None and i<8:cv2.imwrite(f'{Z}/{i:02d}_h.png',(cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8))
    print(i,nm,'Farbe',[round(float(v),3) for v in a.reshape(-1,3).mean(0)[::-1]],'rauh',round(float(r.mean()),2),'hoehe' if h is not None else '')
# Auftrag fuer ktx.mjs; was mit dem Salzhafen gleich ist (gleiche Nummer, gleiche Vorlage), entsteht dort und wird nicht doppelt abgelegt (uebernehmen.sh vergleicht)
json.dump([dict(ein=f'{Z}/{i:02d}_{e}.png',aus=f'ktx/schicht/{i:02d}_{e}.ktx2',art=t,q=q) for i in range(len(L)) for e,t,q in (('a','farbe',170),('n','normal',150),('h','daten',150)) if e!='h' or i<8],open('auftrag_schicht.json','w'))
