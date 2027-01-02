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
# leere Quelle = Schicht kommt aus dem gemeinsamen Vorrat des Salzhafens
TON=dict(pflaster=((.150,.140,.130),.60,1.08),halde=((.168,.092,.060),.95,1.),wald=((.172,.108,.050),.95,1.),fels=((.178,.100,.070),.78,1.10),weg=((.205,.105,.068),.90,.95),platten=((.088,.092,.102),.7,1.05),
 bruch=((.235,.205,.168),.75,1.05),blech=((.300,.310,.320),.6,1.),schiefer=((.082,.088,.100),.7,1.),schindel=((.098,.094,.090),.7,1.),rost=((.360,.215,.125),1.05,1.),rinde=((.470,.455,.425),.25,1.))
for i,s in enumerate(L):
    k=s['quelle']
    if not k or s['name'] not in os.environ.get('NUR',s['name']).split():continue        # NUR='weg halde' = nur diese Schichten neu
    a=lin(f1(bild(k,'_diff'))[...,:3]);n=f1(bild(k,'_nor_gl'))[...,:3][...,::-1]
    arm=bild(k,'_arm');ao=None
    if arm is not None:arm=f1(arm)[...,::-1];ao=arm[...,0];r=arm[...,1]
    else:
        r=f1(bild(k,'_rough'));r=r if r.ndim==2 else r[...,0]
    h=bild(k,'_disp');h=None if h is None else f1(h if h.ndim==2 else h[...,0])
    if h is not None:h=(h-np.percentile(h,.5))/(np.percentile(h,99.5)-np.percentile(h,.5));h=np.clip(h,0,1)
    if s['name']=='schiefer':sn=lambda q:None if q is None else cv2.resize(q[68:988],(S,S),interpolation=cv2.INTER_LINEAR);a,n,r,h,ao=map(sn,(a,n,r,h,ao))   # die Firstreihe der Vorlage wegschneiden, sonst laeuft alle 3 m ein heller Streifen uebers Dach
    if ao is None and h is not None:ao=np.clip(1+wellen(h,14)*1.6,.35,1)
    if ao is not None:a=a*(.45+.55*ao[...,None])
    nm=s['name']
    if nm=='blech':a=a*(.42+.58*h[...,None])                  # Wellblech: in den Taelern dunkler
    if nm in TON:a=ziel(a,*TON[nm])
    if nm=='weg':g_=grau(a)/grau(a).mean();v=np.where(g_>1.25,1.25+(g_-1.25)*.16,g_);w_=np.clip((g_-1.25)/.6,0,1);a=a*(v/np.maximum(g_,1e-4));a=a*(1-w_*.6)+grau(a)*np.array((.80,.98,1.20))*w_*.6   # weisse Kiesel abdunkeln, sonst liegen im Gras lauter weisse Schnipsel
    if nm=='rinde':g_=grau(a)/grau(a).mean();dun=np.clip((.88-cv2.GaussianBlur(g_[...,0],(0,0),1.2))*5,0,1)[...,None];a=a*(1-dun*.86)   # Birke: weisse Rinde mit dunklen Querstreifen
    col=srgb(a);out=np.dstack([col,r]);cv2.imwrite(f'{Z}/{i:02d}_a.png',(out*255+.5).clip(0,255).astype(np.uint8))
    nn=np.dstack([n[...,0]]*3+[n[...,1]]);cv2.imwrite(f'{Z}/{i:02d}_n.png',(nn*255+.5).clip(0,255).astype(np.uint8))
    if h is not None and i<8:cv2.imwrite(f'{Z}/{i:02d}_h.png',(cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8))
    print(i,nm,'Farbe',[round(float(v),3) for v in a.reshape(-1,3).mean(0)[::-1]],'rauh',round(float(r.mean()),2),'hoehe' if h is not None else '')
