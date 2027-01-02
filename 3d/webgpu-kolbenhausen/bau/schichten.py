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
TON=dict(pflaster=((.118,.110,.106),.45,1.05),asche=((.052,.045,.043),.50,1.),wald=((.150,.108,.058),.90,1.),weg=((.330,.250,.160),.80,.95),schnee=((.800,.830,.870),.45,.55),bruch=((.205,.176,.150),.55,1.05),sinter=((.800,.755,.670),.50,.80),
 putz_alt=((.610,.585,.545),.35,1.0),dachziegel=((.430,.178,.078),.85,1.05),lavastein=((.098,.089,.085),.45,1.05),basalt=((.066,.060,.060),.50,1.05),rinde=((.205,.120,.076),.90,1.05))
def kacheln():                                    # bemalte Kacheln wie in Sizilien: 4 x 4 Stueck auf 1,2 m, Blau und Gelb auf weisser Glasur, jede ein wenig anders
    q=np.random.default_rng(5);m=S//4;y,x=np.mgrid[0:m,0:m]/m-.5;r=np.hypot(x,y);w=np.arctan2(y,x);k=lambda d:np.clip(.5-d*m/2.2,0,1)[...,None]
    weiss,blau,gelb,gruen=(np.array(c) for c in ((.74,.72,.66),(.030,.095,.33),(.72,.36,.045),(.055,.24,.12)));C=np.zeros((S,S,3));Hh=np.zeros((S,S));R=np.zeros((S,S))
    eck=np.minimum.reduce([np.hypot(x-a,y-b) for a in(-.5,.5) for b in(-.5,.5)]);rand=.5-np.maximum(abs(x),abs(y))
    for i in range(4):
        for j in range(4):
            wa=q.normal(0,.006,4);w_=w+wa[0]*4;c=np.broadcast_to(weiss*(1+q.normal(0,.025)),(m,m,3)).copy();mal=lambda d,f:c*(1-k(d))+f*(1+q.normal(0,.05))*k(d)
            c=mal(abs(eck-.33+wa[1])-.030,blau);c=mal(abs(eck-.245+wa[1])-.012,gelb);c=mal(eck-.10,blau);c=mal(eck-.055,gelb)
            if (i+j)%2:
                blatt=r-(.10+.155*np.abs(np.cos(w_*2))**1.6);c=mal(blatt,blau);c=mal(r-(.06+.085*np.abs(np.cos(w_*2))**2.),weiss);c=mal(r-.052,gelb)
                for a in range(4):t=a*np.pi/2+np.pi/4;c=mal(np.hypot((x-np.cos(t)*.155)*1.,(y-np.sin(t)*.155))-.030,gruen)
            else:
                c=mal(r-(.13+.050*np.cos(w_*8)),gelb);c=mal(r-(.085+.030*np.cos(w_*8)),blau);c=mal(r-.036,weiss);c=mal(abs(r-.215)-.007,blau)
            c*=(1+weich(q.standard_normal((m,m)),9)[...,None]*.5);f=np.clip((rand-.012)*m/3,0,1);c=c*f[...,None]+np.array((.20,.18,.155))*(1-f[...,None]);s_=np.s_[i*m:i*m+m,j*m:j*m+m]
            C[s_]=c;Hh[s_]=f*(1-np.clip(.035-rand,0,.035)*9)+(x*q.normal(0,.10)+y*q.normal(0,.10))+weich(q.standard_normal((m,m)),14)*.5;R[s_]=.80-f*.62
    gy,gx=np.gradient(weich(Hh,1.,mode='wrap'));n=np.dstack([gx*3.2,gy*3.2,np.ones((S,S))]);n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(f'{Z}/14_a.png',(np.dstack([srgb(C[...,::-1]),R])*255+.5).clip(0,255).astype(np.uint8));nx=(-n[...,0]*.5+.5);ny=(n[...,1]*.5+.5);cv2.imwrite(f'{Z}/14_n.png',(np.dstack([nx,nx,nx,ny])*255+.5).clip(0,255).astype(np.uint8));print(14,'kacheln eigen')
if 'kacheln' in os.environ.get('NUR','kacheln').split():kacheln()
for i,s in enumerate(L):
    k=s['quelle']
    if k in ('','eigen') or s['name'] not in os.environ.get('NUR',s['name']).split():continue        # NUR='weg halde' = nur diese Schichten neu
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
    if nm in ('pflaster','asche','weg','schnee','bruch','putz_alt','lavastein'):g=grau(a)[...,0];a=a/(weich(g,S*.05,mode='wrap')/g.mean())[...,None]**.9      # helle und dunkle Flecken des Fotos ausgleichen, sonst sieht man, wie es sich wiederholt
    if nm in TON:a=ziel(a,*TON[nm])
    col=srgb(a);out=np.dstack([col,r]);cv2.imwrite(f'{Z}/{i:02d}_a.png',(out*255+.5).clip(0,255).astype(np.uint8))
    nn=np.dstack([n[...,0]]*3+[n[...,1]]);cv2.imwrite(f'{Z}/{i:02d}_n.png',(nn*255+.5).clip(0,255).astype(np.uint8))
    if h is not None and i<8:cv2.imwrite(f'{Z}/{i:02d}_h.png',(cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8))
    print(i,nm,'Farbe',[round(float(v),3) for v in a.reshape(-1,3).mean(0)[::-1]],'rauh',round(float(r.mean()),2),'hoehe' if h is not None else '')
