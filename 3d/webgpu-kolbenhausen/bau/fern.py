# Land rundum: Raster von 2 m bis 2048 m, daraus macht gelaende_netz.mjs ein Netz, das in der Ferne grober wird; dazu Bilder der nahen Berge (1280 m): Richtung der Flaeche, Stoffe, Sonnenstand
import numpy as np,cv2,os,sys
from scipy.ndimage import map_coordinates
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;from landform import *
Z=os.environ.get('ZIEL','welt_roh');os.makedirs(Z,exist_ok=True);H=128.
NF=2049;gf=np.linspace(-2048,2048,NF);ff=Feld(gf,gf,True);FX,FZ=ff.x,ff.z;rm=np.maximum(np.abs(FX),np.abs(FZ));fy,fm=land(ff);fy=fy.astype(np.float32)
# Regen graebt Rinnen in die hohen Berge: viele Tropfen laufen gleichzeitig bergab, nehmen Gestein mit und lassen es unten liegen. Gerechnet auf 4 m; nahe der Karte bleibt alles, wie es ist
def regen(y,wo,runden=30,schritte=46):
    q=np.random.default_rng(8);M=y.shape[0];h=(y/4).ravel().astype(np.float32);kz,kx=np.nonzero(wo[::4,::4]>.02);n=min(110000,len(kz)*3);kz=kz*4;kx=kx*4        # nicht zu viele Tropfen auf einmal, sonst schaukelt sich die Rechnung auf
    def lese(p):i=p.astype(np.int32);f=(p-i).astype(np.float32);k=i[:,0]*M+i[:,1];return k,f[:,0],f[:,1],h[k],h[k+1],h[k+M],h[k+M+1]
    for _ in range(runden):
        w=q.integers(0,len(kz),n);p=np.stack([kz[w],kx[w]],1)+q.random((n,2))*4;p=p.clip(2,M-4).astype(np.float32);v=np.zeros((n,2),np.float32);s_=np.zeros(n,np.float32);t=np.ones(n,np.float32)
        for k_ in range(schritte):
            k,b,a,h0,h1,h2,h3=lese(p);g=np.stack([(h2-h0)*(1-a)+(h3-h1)*a,(h1-h0)*(1-b)+(h3-h2)*b],1);v=v*.25-g*.75;l=np.sqrt((v*v).sum(1))+1e-6;v/=l[:,None];y0=(h0*(1-a)+h1*a)*(1-b)+(h2*(1-a)+h3*a)*b;pn=(p+v).clip(2,M-4);_,b1,a1,e0,e1,e2,e3=lese(pn);dy=(e0*(1-a1)+e1*a1)*(1-b1)+(e2*(1-a1)+e3*a1)*b1-y0
            kann=np.maximum(-dy,.02)*t*2.6;d=np.where(dy>0,np.minimum(s_,dy),np.where(s_>kann,(s_-kann)*.22,-np.minimum((kann-s_)*.30,-dy*.30)));s_-=d;t*=.975
            for o,g_ in ((0,(1-a)*(1-b)),(1,a*(1-b)),(M,(1-a)*b),(M+1,a*b)):h+=np.bincount(k+o,d*g_*.16,M*M).astype(np.float32)
            p=pn
    return h.reshape(M,M)*4-y
wo_=ss(200,330,rm)*ss(24,60,fm)*ss(1750,1500,rm);dl=regen(fy[::2,::2],wo_[::2,::2]);dl=cv2.resize(cv2.GaussianBlur(dl.astype(np.float32),(0,0),1.1),(NF+1,NF+1),interpolation=cv2.INTER_CUBIC)[:NF,:NF]*wo_;fy=(fy+dl).astype(np.float32);print('Rinnen',round(float(dl.min()),1),'bis',round(float(dl.max()),1),'m')
np.save(f'{Z}/fern_y.npy',fy);np.save(f'{Z}/fern_mass.npy',fm.astype(np.float16))
if os.environ.get('FORM'):sys.exit()                                   # nur die Form ansehen
# Was sieht man ueberhaupt? Strahlen von einigen Orten des Dorfs ueber das Raster; der Rest wird weggelassen. Meeresgrund braucht man nicht
sicht=np.zeros((NF,NF),np.uint8);wi=np.linspace(0,2*np.pi,2600,endpoint=False);di=np.concatenate([np.arange(130,500,2.5),np.arange(500,2030,4)]);co,si=np.cos(wi),np.sin(wi)
for ex,ez,ey_ in ((0,10,60),(0,40,16),(0,78,13),(-38,104,12),(70,-62,20),(104,2,24),(-118,8,16),(-62,-90,32),(20,-90,24),(60,100,13),(0,-10,16),(-90,-60,40),(90,60,20)):
    px=ex+np.outer(di,co);pz=ez+np.outer(di,si);yy=cv2.remap(fy,((px+2048)/2).astype(np.float32),((pz+2048)/2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);w_=(yy-ey_)/di[:,None];mxw=np.maximum.accumulate(w_,0);ok=(w_>=mxw-.012)&(np.abs(px)<2048)&(np.abs(pz)<2048)
    sicht[((pz[ok]+2048)/2).astype(int).clip(0,NF-1),((px[ok]+2048)/2).astype(int).clip(0,NF-1)]=1
sicht=cv2.dilate(sicht,np.ones((9,9),np.uint8));sicht[(fy<Y_MEER-1.5)&(rm>H+20)]=0;sicht=cv2.dilate(sicht,np.ones((3,3),np.uint8));sicht[rm<=H+8.1]=0
fn_=np.where(rm<=H,np.minimum(fy,4.),fy).astype(np.float32);fn_.tofile(f'{Z}/fern_y.bin');sicht.tofile(f'{Z}/fern_s.bin');print('Berge bis',round(float(fy.max())),'m, sichtbar',round(float(sicht.mean()*100),1),'%')
# Bilder der nahen Berge (1280 m, 1024 Punkte): Richtung der Flaeche und Himmelsanteil; je Himmelsrichtung der Sonne (Morgen, Mittag, Abend) der Winkel, ueber dem sie frei steht; Anteile von Asche, Schnee, Wald und Fels
FB=dict(x0=-640.,z0=-900.,m=1280.)
q=np.arange(1024)*1.25+.625;fq=Feld(q+FB['x0'],q+FB['z0'],True);yq,mq=land(fq);yq=(yq+map_coordinates(dl.astype(np.float32),[(fq.z+2048)/2,(fq.x+2048)/2],order=3)).astype(np.float32);gz,gx=np.gradient(yq,1.25);l_=np.sqrt(gx*gx+gz*gz+1);ao=np.zeros_like(yq)
def horizont(y,az,schritt,weit):                 # groesster Steigungswinkel (tan) in Richtung az
    m=np.full(y.shape,-1.,np.float32);d=schritt*1.
    while d<weit:
        dx,dz=np.cos(np.radians(az))*d/schritt,np.sin(np.radians(az))*d/schritt;m=np.maximum(m,(cv2.warpAffine(y,np.float32([[1,0,dx],[0,1,dz]]),y.shape[::-1],flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)-y)/d);d*=1.14 if d>6 else 1.5
    return m
for a_ in range(0,360,30):ao+=1/(1+np.maximum(horizont(yq,a_,1.25,90),0)**2)/12
hw=[horizont(yq,a_,1.25,900) for a_ in SONNE_AZ]
cv2.imwrite(f'{Z}/fern_n.png',np.dstack([ao*255,(-gz/l_*.5+.5)*255,(-gx/l_*.5+.5)*255]).clip(0,255).astype(np.uint8));cv2.imwrite(f'{Z}/fern_h.png',cv2.resize(np.dstack([hw[2],hw[1],hw[0]]).clip(0,1)*255,(512,512),interpolation=cv2.INTER_AREA).astype(np.uint8))
# Stoffe: Asche um den Vulkan (am Fuss waechst Wald hinein), Schnee oben auf den Bergen und im Nordwesten bis ans Dorf, Wald auf den runden Bergen, Fels an steilen Stellen
steil=np.hypot(gx,gz);wr,wa=vulkan_r(fq);w1,w2,w3=fq.w(150,201),fq.w(52,202),fq.w(17,203);hoehe_=vulkan_y(fq)
asche=ss(9,26,hoehe_+w1*6+w2*5+w3*2);asche=np.maximum(asche,ss(46,8,np.hypot((fq.x-112)/1.,(fq.z+150)/1.9)-28+w2*9+w3*5))
talschnee=ss(-26,-46,fq.x+w1*10+w2*6+np.clip(-fq.z-128,0,400)*.10)*ss(-46,-66,fq.z+w2*5)*ss(-330,-215,fq.x+w1*24)     # der Schnee des Schneefelds laeuft nach Norden in die Berge hinein
sgr=ss(-330,40,fq.z+w1*40)*64+ss(-60,260,fq.x)*ss(-900,-500,-fq.z)*30              # die Schneegrenze steigt nach Sueden an
schnee=np.maximum(ss(76,114,yq-sgr+w1*15+w2*9+w3*4),talschnee)*ss(1.62,1.05,steil+w3*.2+w2*.12)*(1-asche)
fels=np.maximum(ss(.62,.90,steil+w3*.12),ss(66,108,yq-sgr*.8+w1*12+w2*8)*.85)*(1-asche);walddichte=ss(-.25,.30,w1*.7+w2*.55+w3*.15+ss(14,40,yq)*.42-ss(66,92,yq-sgr*.8)*.9)*ss(.95,.55,steil)*(1-asche)*ss(-9,-4,yq)
def band(L,innen,aussen):                         # 1 auf der Linie, aussen 0; innen und aussen sind Abstaende (je Punkt der Linie erlaubt)
    o=np.zeros_like(yq);innen=np.broadcast_to(innen,len(L));aussen=np.broadcast_to(aussen,len(L))
    for i in range(len(L)-1):
        a_,b_=L[i],L[i+1];R=aussen[i]+14;m=np.s_[int(max(0,(min(a_[1],b_[1])-R-FB['z0'])/1.25)):int(max(0,(max(a_[1],b_[1])+R-FB['z0'])/1.25)),int(max(0,(min(a_[0],b_[0])-R-FB['x0'])/1.25)):int(max(0,(max(a_[0],b_[0])+R-FB['x0'])/1.25))];x,z=fq.x[m],fq.z[m]
        if x.size:vx,vz=b_[0]-a_[0],b_[1]-a_[1];t=np.clip(((x-a_[0])*vx+(z-a_[1])*vz)/(vx*vx+vz*vz),0,1);d=np.hypot(x-a_[0]-t*vx,z-a_[1]-t*vz);o[m]=np.maximum(o[m],ss(mix(aussen[i],aussen[i+1],t),mix(innen[i],innen[i+1],t),d+w3[m]*(1.5 if aussen[i]>9 else 0)))
    return o
L=np.array(kurve(LAVA['strom'],8));lavaweg=band(L,3.,16.);glut=band(L,L[:,3]*.15,L[:,3]*1.25+.6)*ss(-127,-130,fq.z);strasse=np.maximum(*[band(np.array(kurve(q_,10)),2.9,4.2) for q_ in STRASSE_FERN])*ss(126,129,np.maximum(np.abs(fq.x),np.abs(fq.z)))
cv2.imwrite(f'{Z}/fern_w.png',(np.dstack([fels,strasse,glut]).clip(0,1)*255).astype(np.uint8))                      # Datei: R Lavastrom, G Landstrasse, B Fels
asche=np.maximum(asche,lavaweg*ss(-118,-140,fq.z));walddichte*=(1-lavaweg)*(1-strasse)
cv2.imwrite(f'{Z}/fern_m.png',(np.dstack([walddichte,schnee,asche]).clip(0,1)*255).astype(np.uint8))             # Datei: R Asche, G Schnee, B Wald
c=np.zeros((1024,1024,3))+[.34,.44,.17];c=mix(c,np.array([.16,.25,.10]),walddichte[...,None]);c=mix(c,np.array([.45,.41,.38]),fels[...,None]);c=mix(c,np.array([.20,.17,.17]),asche[...,None]);c=mix(c,np.array([.92,.94,.98]),schnee[...,None]);c=mix(c,np.array([.45,.42,.40]),strasse[...,None]);c=mix(c,np.array([1.,.4,.08]),glut[...,None]);c=np.where((yq<Y_MEER)[...,None],np.array([.10,.34,.46]),c)
so=np.array([.70,.5,.55]);c=c*(np.clip((-gx*so[0]+so[1]-gz*so[2])/l_,0,1)*1.1+.3)[...,None];cv2.imwrite('vor/_fern.jpg',(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1])
