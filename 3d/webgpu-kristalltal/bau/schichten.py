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
TON=dict(pflaster=((.168,.158,.150),.42,1.05),schnee=((.735,.765,.815),.35,.42),wald=((.46,.47,.49),.55,.92),fels=((.400,.392,.385),.30,.92),weg=((.520,.545,.590),.35,.50),acker=((.42,.42,.42),.55,.92),
 bruch=((.250,.236,.222),.42,1.05),salzfels=((.640,.560,.560),.30,.80),schiefer=((.082,.088,.100),.7,1.),schindel=((.098,.082,.070),.8,1.),rost=((.360,.215,.125),1.05,1.),rinde=((.470,.455,.425),.25,1.),blockholz=((.120,.072,.044),.9,1.))
def norm(h,st):                                  # Normale (0..1) aus einem Hoehenbild, kachelbar
    x=(np.roll(h,-1,1)-np.roll(h,1,1))*st;y=(np.roll(h,-1,0)-np.roll(h,1,0))*st;l=np.sqrt(x*x+y*y+1);return np.dstack([-x/l,y/l,1/l])*.5+.5
def striche(b,p,farbe,dick):                      # Linienzug, der an den Raendern weiterlaeuft
    p=np.asarray(p,float)
    for dx in (-S,0,S):
        for dy in (-S,0,S):
            q=p+(dx,dy)
            if q.min(0).max()<S+40 and q.max(0).min()>-40:cv2.polylines(b,[np.round(q*16).astype(np.int32)],False,farbe,dick,cv2.LINE_AA,4)
def rau(s,seed):v=weich(np.random.default_rng(seed).standard_normal((S,S)),s,mode='wrap');return v/v.std()
def eis():                                       # Eis: dunkles Blaugruen, weisse Risse mit Schleier in die Tiefe, Luftblasen, Reif
    r=np.random.default_rng(12);a=np.zeros((S,S),np.float32);tief=np.zeros((S,S),np.float32);fein=np.zeros((S,S),np.float32)
    def riss(x,y,w,n,d,k):
        p=[(x,y)]
        for i in range(n):
            w+=r.normal(0,.21)+(r.random()<.10)*r.normal(0,.55);x+=np.cos(w)*17;y+=np.sin(w)*17;p.append((x,y))
            if k and r.random()<.07:riss(x,y,w+r.choice([-1,1])*r.uniform(.5,1.2),int(n*r.uniform(.25,.6)),max(1,d-1),k-1)
        striche(a,p,float(r.uniform(.35,.85)),d);striche(tief,np.asarray(p)+(4,8),float(r.uniform(.35,.9)),d*9+4)
    for i in range(6):riss(*r.uniform(0,S,2),r.uniform(0,6.28),int(r.uniform(26,64)),int(r.integers(1,3)),2)
    for i in range(150):x,y=r.uniform(0,S,2);w=r.uniform(0,6.28);k=r.uniform(-.03,.03);n=int(r.uniform(6,26));t=np.cumsum(np.full(n,k))+w;striche(fein,np.stack([x+np.cumsum(np.cos(t)*12),y+np.cumsum(np.sin(t)*12)],1),1.,1)
    bl=np.zeros((S,S),np.float32)
    for i in range(46):
        x,y=r.uniform(0,S,2)
        for j in range(int(r.integers(2,9))):q=r.uniform(1.5,8);p=(int(x+r.normal(0,26)),int(y+r.normal(0,26)));[cv2.circle(bl,(p[0]+dx,p[1]+dy),int(q),float(r.uniform(.4,1)),-1,cv2.LINE_AA) for dx in (-S,0,S) for dy in (-S,0,S)]
    a=weich(a,.7,mode='wrap');tief=weich(tief,9,mode='wrap');bl=weich(bl,1.2,mode='wrap');fein=weich(fein,.6,mode='wrap');reif=np.clip(rau(60,1)*.35+rau(18,2)*.22+rau(3,3)*.12-.12,0,1);w=np.clip(rau(90,4)*.5+rau(30,5)*.2,-1,1)
    f=np.array([.078,.160,.195])*(1+.30*w[...,None])+np.array([.10,.16,.165])*np.clip(tief,0,1)[...,None]*.8;f=f+(np.array([.62,.72,.76])-f)*np.clip(a*.85+bl*.30+fein*.16+reif*.55,0,1)[...,None];ho=.5-a*.35-fein*.05+reif*.12+rau(120,6)*.02
    return f[...,::-1],norm(ho,2.2),np.clip(.07+a*.35+fein*.16+reif*.55+bl*.05,.05,1),np.clip(ho,0,1)
def reisig():                                    # Wand aus gebuendeltem Schwarzdornreisig: tausende Zweige uebereinander, die vorderen heller, an den Spitzen weisser Salzstein
    r=np.random.default_rng(8);ho=np.zeros((S,S),np.float32);f=np.zeros((S,S,3),np.float32);f[:]=(.010,.012,.016);sz=np.zeros((S,S),np.float32)
    for i in range(5200):
        t=(i/5200)**.8;x,y=r.uniform(0,S,2);w=r.normal(0,.42)+(np.pi if r.random()<.5 else 0)+(r.normal(0,1.) if r.random()<.22 else 0);n=int(r.uniform(5,17));k=np.cumsum(r.normal(0,.13,n))+w;p=np.stack([x+np.cumsum(np.cos(k)*10),y+np.cumsum(np.sin(k)*10)],1);d=1+int(r.random()*2.6*(1-t*.35))
        c=np.array([.052,.070,.098])*(.16+1.02*t)*r.uniform(.65,1.35);g=r.random();c=c*(1-g*.35)+c.mean()*g*.35;striche(ho,p+(0,2),float(t*.82),d+2);striche(f,p+(0,2.4),tuple(float(v)*.25 for v in c),d+2);striche(f,p,tuple(float(v) for v in c),d);striche(ho,p,float(.18+t*.82),d);s=t>.35 and r.random()<.42;striche(sz,p[-3:] if s else p,1. if s else 0.,d)
    sz=weich(sz,.8,mode='wrap')*np.clip(rau(26,3)*.35+.62,0,1);f=f+(np.array([.66,.62,.60])-f)*np.clip(sz*.72,0,1)[...,None];return f,norm(weich(ho,.6,mode='wrap'),3.2),np.clip(.88-sz*.3,.3,1),ho
for i,s in enumerate(L):
    k=s['quelle']
    if not k or s['name'] not in os.environ.get('NUR',s['name']).split():continue        # NUR='weg halde' = nur diese Schichten neu
    if k=='code':
        a,n,r,h=dict(eis=eis,reisig=reisig)[s['name']]();out=np.dstack([srgb(a),r]);cv2.imwrite(f'{Z}/{i:02d}_a.png',(out*255+.5).clip(0,255).astype(np.uint8));cv2.imwrite(f'{Z}/{i:02d}_n.png',(np.dstack([n[...,0]]*3+[n[...,1]])*255+.5).clip(0,255).astype(np.uint8));i<8 and cv2.imwrite(f'{Z}/{i:02d}_h.png',(cv2.resize(h.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)*255+.5).clip(0,255).astype(np.uint8));print(i,s['name'],'Farbe',[round(float(v),3) for v in a.reshape(-1,3).mean(0)[::-1]],'rauh',round(float(r.mean()),2));continue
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
    if nm in TON:a=ziel(a,*TON[nm])
    if nm=='weg':                                 # festgetretener Schnee: Splitt daempfen, Stiefelabdruecke hinein
        r_=np.random.default_rng(5);t_=np.zeros((S,S),np.float32)
        for q in range(46):
            x,y=r_.uniform(0,S,2);w=np.degrees(r_.uniform(0,6.28));[cv2.ellipse(t_,((x+dx,y+dy),(52,128),w),float(r_.uniform(.45,1)),-1,cv2.LINE_AA) for dx in (-S,0,S) for dy in (-S,0,S)]
        t_=weich(t_,4,mode='wrap');pr=np.sin(np.arange(S)[:,None]/S*6.283*46)*.5+.5;a=a*(1-t_*.13)[...,None];h=np.clip(h*.35+.55-t_*.42-t_*pr*.06,0,1);nn_=norm(h,7.);n=np.dstack([n[...,0]*.35+nn_[...,0]*.65,n[...,1]*.35+nn_[...,1]*.65,n[...,2]])
    if nm in ('schnee','wald'):g_=grau(a)/grau(a).mean();a=a*np.where(g_<.80,(.80+(g_-.80)*(.15 if nm=='schnee' else .75))/np.maximum(g_,1e-3),1)
    if nm=='pflaster':a=a*(.55+.45*np.clip(h*1.6,0,1)[...,None])     # Fugen dunkler, das Moos ist entfaerbt
    if nm=='rinde':g_=grau(a)/grau(a).mean();dun=np.clip((.88-cv2.GaussianBlur(g_[...,0],(0,0),1.2))*5,0,1)[...,None];a=a*(1-dun*.86)   # Birke: weisse Rinde mit dunklen Querstreifen
    col=srgb(a);out=np.dstack([col,r]);cv2.imwrite(f'{Z}/{i:02d}_a.png',(out*255+.5).clip(0,255).astype(np.uint8))
    nn=np.dstack([n[...,0]]*3+[n[...,1]]);cv2.imwrite(f'{Z}/{i:02d}_n.png',(nn*255+.5).clip(0,255).astype(np.uint8))
    if h is not None and i<8:cv2.imwrite(f'{Z}/{i:02d}_h.png',(cv2.resize(h,(512,512),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8))
    print(i,nm,'Farbe',[round(float(v),3) for v in a.reshape(-1,3).mean(0)[::-1]],'rauh',round(float(r.mean()),2),'hoehe' if h is not None else '')
