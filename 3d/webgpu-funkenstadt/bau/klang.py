# Klaenge: laedt freie Aufnahmen (alle CC0, archive.org) und schneidet daraus eine einzige Datei assets/klang/klang.mp3 mit Tabelle klang.json.
#   python3 -I klang.py hol ROH [teil/anzahl]     Aufnahmen holen, jede in einen eigenen Ordner ROH/<name>/
#   python  klang.py bau ROH ZIEL                 schneiden, entrauschen, Schleifen bauen, Fehlendes erzeugen, als MP3 sichern (numpy, scipy, ffmpeg)
import sys,os,subprocess,json,urllib.parse
_DC='Designers-Choice-Collection-';_NJ='_Nicholas Judy_TDC.wav';_SG='-Samsung Galaxy Smartphone, '
Q={ # Name: (Sammlung auf archive.org, Datei)
'pier':('GOLD_TAPE_53_54_Water','G54-04-Pier Lap.wav'),'grillen':(_DC+'Ambiences','AMBIENCES/INSECT/AMBInsc'+_SG+'CU_Crickets, Evening'+_NJ),
'stein':('Red_Library_Footsteps_2','R10-50-Footsteps On Hard Stone.wav'),'kies':('Red_Library_Footsteps_4','R17-11-Walking on Gravel.wav'),'erde':('Red_Library_Footsteps_4','R19-19-Slow Footsteps Deep Dirt.wav'),
'vogel1':('Red_Library_Animals_Birds','R30-35-Small Bird Singing.wav'),'vogel2':('Red_Library_Animals_Birds','R30-38-Small Bird Calling.wav'),'vogel3':('Red_Library_Animals_Birds','R04-34-Bird Songs.wav'),'eule':('Red_Library_Animals_Birds','R01-27-Great Horned Owl Hoot.wav'),
'gurren':('Red_Library_Animals_Birds','R01-28-Pigeon Coos.wav'),'enten':('Red_Library_Animals_Birds','R30-32-Ducks Quack on Pond.wav'),'flattern':(_DC+'Wings','WINGS/BIRD/WINGBird'+_SG+'MCU_Pigeon, Flap Away, Simulated'+_NJ),'schnurren':(_DC+'Animals','ANIMALS/CAT DOMESTIC/ANMLCat_Cat Purring, Looped'+_NJ),
'funken':(_DC+'Electricity','ELECTRICITY/ARC/ELECArc'+_SG+'CU_Tesla Coil'+_NJ),'summen':(_DC+'Electricity','ELECTRICITY/BUZZ & HUM/ELECBuzz'+_SG+'CU_Ballast, Hum'+_NJ),'panel':('GOLD_TAPE_32_Electricity','G32-11-Sparks from Panel.wav'),
'feuer':(_DC+'Fire','FIRE/BURNING/FIREBurn'+_SG+'CU_Campfire Crackling'+_NJ),'clang':(_DC+'Metal','METAL/IMPACT/METLImpt-Blue Snowball Microphone_Metal, Clang 03'+_NJ),'braten':('GOLD_TAPE_39_Miscellaneous','G39-25-Oil Boil.wav'),
'dampf':('Red_Library_Air_Industry','R17-34-Close Steam.wav'),'dampf2':('Red_Library_Air_Industry','R19-40-Steam Hiss.wav'),'zug':('Red_Library_Trains','R20-40-Constant Steam Train.wav'),'pfiff':('GOLD_TAPE_47_48_49_Trains','G48-07-Distant Steam Train Whistle.wav'),
'knallfrei':(_DC+'Fireworks','FIREWORKS/COMMERCIAL/FRWKComr'+_SG+'CU_Firework, Explosions, X4'+_NJ),'prassel':(_DC+'Fireworks','FIREWORKS/RECREATIONAL/FRWKRec'+_SG+'CU_Fireworks, Sizzle, Crackle, Whistle'+_NJ),
'zuenden':('Red_Library_Foley_Props_1','R16-13-Match Being Struck and Lit.wav'),'klirren':('Red_Library_Foley_Props_1','R15-86-Clinking and Bottle Down.wav'),'flamme':('Red_Library_Fire','R09-61-Steady Flames.wav'),
'giessen':(_DC+'Water','WATER/POUR/WATRPour_Water Pouring, Into Cup'+_NJ),'kochen':(_DC+'Water','WATER/BUBBLES/WATRBubl'+_SG+'CU_Large Cauldron, Small Bubbles'+_NJ),'tropfen':(_DC+'Water','WATER/DRIP/WATRDrip_Bathtub Dripping'+_NJ),
'brause':(_DC+'Water','WATER/FIZZ/WATRFizz'+_SG+'MCU_Antacid, Tablet, Drop, Fizz'+_NJ),'schalter':(_DC+'Mechanical','MECHANICAL/CLICK/MECHClik'+_SG+'CU_Light Switch, Button'+_NJ),'knack':(_DC+'Objects','OBJECTS/WRITING/OBJWrite'+_SG+'CU_Pencil, Snap In Half'+_NJ),
'uhr':(_DC+'Clocks','CLOCKS/TICK/CLOCKTick'+_SG+'CU_Grandfather Clock, Looped'+_NJ),'tuer':(_DC+'Doors','DOORS/WOOD/DOORWood'+_SG+'CU_Shop, Open, Close, Bells Jingle'+_NJ)}
if sys.argv[1]=='hol':
    t,n=map(int,(sys.argv[3] if len(sys.argv)>3 else '0/1').split('/'))
    for i,(name,(item,datei)) in enumerate(Q.items()):
        d=f'{sys.argv[2]}/{name}'
        if i%n!=t or os.path.exists(d+'/ton.wav') and os.path.getsize(d+'/ton.wav')>1000:continue
        os.makedirs(d,exist_ok=True);print(name,subprocess.run(['curl','-sL','-m','170','-A','asset-fetch/1.0','-o',d+'/ton.wav','-w','%{http_code} %{size_download}','https://archive.org/download/'+item+'/'+urllib.parse.quote(datei)],capture_output=True,text=True).stdout)
    sys.exit()
import numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt,stft,istft,resample
from scipy.ndimage import uniform_filter
ROH,ZIEL=sys.argv[2:4];SR=44100;rn=np.random.default_rng(7)
def lade(n,von=0,bis=None):
    a=['ffmpeg','-v','error','-ss',str(von)]+(['-t',str(bis-von)] if bis else [])+['-i',f'{ROH}/{n}/ton.wav','-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.float32).astype(float)
hoch=lambda x,f,o=2:sosfiltfilt(butter(o,f/(SR/2),'high',output='sos'),x)
tief=lambda x,f,o=2:sosfiltfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def leise(x,r,st=1.7,boden=.05): # Grundrauschen abziehen; r = ruhige Stelle derselben Aufnahme
    n=512 if len(r)<2048 else 1024;_,_,X=stft(x,SR,nperseg=n,noverlap=n*3//4);_,_,R=stft(r,SR,nperseg=n,noverlap=n*3//4)
    g=np.clip(1-st*np.sqrt((np.abs(R)**2).mean(1,keepdims=True))/(np.abs(X)+1e-9),boden,1);_,y=istft(X*uniform_filter(g,(5,3)),SR,nperseg=n,noverlap=n*3//4);return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
def gehoer(x): # A-Bewertung: so laut, wie das Ohr es empfindet
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR)+1e-9;f2=f*f;A=(12194**2*f2*f2)/((f2+20.6**2)*np.sqrt((f2+107.7**2)*(f2+737.9**2))*(f2+12194**2))*1.2589;return np.fft.irfft(F*A,len(x))
def pegel(x,ziel,fenster=None): # auf gleiche Lautheit bringen; Einzelklaenge nach ihrer lautesten Zehntelsekunde
    a=gehoer(x)**2
    if fenster:n=int(SR*fenster);c=np.cumsum(np.r_[0,a]);w=((c[n:]-c[:-n])/n).max() if len(a)>n else a.mean()
    else:w=a.mean()
    x=x*10**(ziel/20)/np.sqrt(w);s=np.abs(x).max();return x*min(1,.89/s)
def rand(x,ein=.003,aus=.10):
    x=x.copy();e,a=int(SR*ein),min(len(x),int(SR*aus));x[:e]*=np.linspace(0,1,e);x[-a:]*=np.cos(np.linspace(0,np.pi/2,a))**2;return x
def schleife(x,blende): # Ende weich in den Anfang blenden: danach wiederholt sich das Stueck ohne Naht
    b=int(SR*blende);w=np.linspace(0,1,b);y=x[b:].copy();y[-b:]=y[-b:]*np.sqrt(1-w)+x[:b]*np.sqrt(w);return y
def einsatz(n,t,dauer,hp=90,vor=.03,rausch=None,aus=.12,st=1.7,tp=None):
    x=lade(n,max(0,t-.30),t+dauer+.1);o=int(SR*min(.30,t));x=hoch(x,hp);x=leise(x,hoch(lade(n,*rausch),hp),st) if rausch else x
    if tp:x=tief(x,tp)
    return rand(x[max(0,o-int(SR*vor)):o+int(SR*dauer)],.004,aus)
def koerner(dauer,dichte,f0,f1,ab0,ab1,huell=None,kreis=True): # viele kleine Ticks: rieselnde Koerner, Metallspaene, Prasseln
    N=int(SR*dauer);y=np.zeros(N+4000)
    for _ in range(int(dichte*dauer)):
        t=rn.random()*dauer
        if huell is not None and rn.random()>huell(t):continue
        f=f0*(f1/f0)**rn.random();d=ab0*(ab1/ab0)**rn.random();m=min(3900,int(SR*d*7));i=np.arange(m)/SR;p=int(t*SR);y[p:p+m]+=np.exp(-i/d)*np.sin(2*np.pi*f*i+rn.random()*6)*np.exp(rn.normal(0,.8))*.2
    if kreis:y[:4000]+=y[N:N+4000]
    return y[:N]
def ton_hoeher(x,k):return resample(x,int(len(x)/k))
E={};L={}   # Einzelklaenge (Listen) und Schleifen
# --- Stadt: Dauerklaenge
L['wasser']=pegel(schleife(hoch(lade('pier',38.6,58),70),3),-30);L['grillen']=pegel(schleife(tief(hoch(lade('grillen',5,14),2600,4),9000),1),-30)
t=np.arange(int(SR*7))/SR;L['summen']=pegel(schleife(tief(hoch(lade('summen',4,11),60),2600),1)/10**(20/20)+np.sum([a*np.sin(2*np.pi*f*t[:int(SR*6)]) for f,a in ((50,.05),(100,.12),(200,.05),(300,.035))],0),-32)   # Netzbrummen: 100 Hz und Obertoene
L['funken']=pegel(schleife(hoch(lade('funken',5,17.5),90),1.5),-26);L['feuer']=pegel(schleife(hoch(lade('feuer',24,39.5),90),1.5),-28)
L['dampf']=pegel(schleife(hoch(lade('dampf',2,9),300),1),-30);L['braten']=pegel(schleife(hoch(lade('braten',8,18.5),200),1.5),-28);L['zug']=pegel(schleife(hoch(lade('zug',18,37.5),60),1.5),-24);L['schnurren']=pegel(schleife(hoch(lade('schnurren',2,9.5),60),1.5),-30)
# --- Stadt: einzelne Klaenge
rv=(9.6,10.4);E['vogel']=[pegel(rand(einsatz(n,a,b-a,hp,.03,r,.15,1.6),.01,.15),-24,.1) for n,a,b,hp,r in (('vogel1',0,1.05,1200,None),('vogel1',2.7,3.95,1200,None),('vogel1',4.85,6.1,1200,None),('vogel2',2.72,4.5,1500,(4.9,5.35)),('vogel2',5.45,6.4,1500,(4.9,5.35)),('vogel2',8.22,9.7,1500,(4.9,5.35)),('vogel3',2.68,4.4,900,(4.8,6.2)),('vogel3',6.55,7.2,900,(4.8,6.2)),('vogel3',13.8,14.5,900,(4.8,6.2)))]
E['eule']=[pegel(einsatz('eule',a,b-a,150,.05,(.1,.55),.3,1.6,2400),-24,.15) for a,b in ((2.62,5.1),(6.64,9.15))]
E['gurren']=[pegel(einsatz('gurren',a,b-a,180,.05,(2.6,3.2),.25,1.6),-24,.15) for a,b in ((.78,2.4),(3.44,5.3),(5.94,7.7),(8.58,10.3))]
E['quaken']=[pegel(einsatz('enten',a,b-a,250,.03,(13.2,14.2),.15,1.5),-22,.1) for a,b in ((1.9,2.35),(2.46,3.0),(8.66,9.15),(10.62,11.15),(11.22,11.8))]
E['flattern']=[pegel(einsatz('flattern',.1,2.3,250,.03,(2.6,2.85),.4,1.5),-24,.1)]
E['funke']=[pegel(rand(hoch(lade('panel',a,a+d),200),.002,.12),-22,.05) for a,d in ((2.94,.5),(12.97,.4),(14.12,.6),(17.36,.45))]
E['pfiff']=[pegel(rand(hoch(lade('pfiff',1.0,3.9),300),.02,.8),-26,.4)]
# Hammer auf Amboss: Metallschlag, hoeher gestimmt und kurz, dazu der helle Klang des Ambosses
def amboss(k,s,hell):
    N=int(SR*1.5);t=np.arange(N)/SR;x=ton_hoeher(lade('clang',.0,3.1),2.15*k);x=np.pad(x,(0,N))[:N]*np.exp(-t/.10)
    for f,a,d in ((1180,.30,.30),(2740,1*hell,.26),(4470,.50*hell,.17),(6120,.28*hell,.09)):x+=s*a*np.sin(2*np.pi*f*k*t+rn.random()*6)*np.exp(-t/d)*np.minimum(1,t/.0006)
    return pegel(rand(x,.0008,.4),-20,.1)
E['hammer']=[amboss(k,.42,h) for k,h in ((1,1),(1.012,.75),(.991,.85),(1.006,.6))]
f=lambda a,d,**k:pegel(rand(hoch(lade('knallfrei',a,a+d),40),.001,.5),-20,.2)
E['knall']=[f(.0,1.7),f(1.76,1.9),f(3.86,1.6),f(5.52,1.7)];E['prasseln']=[pegel(rand(hoch(lade('prassel',a,b),700),.05,.5),-24,.2) for a,b in ((5.4,8.2),(8.7,11.4))]
# --- Schritte
E['stein']=[pegel(einsatz('stein',t,.26,90,.012,(3.30,3.52),.16),-20,.1) for t in (.128,.844,2.92,4.312,5.052,13.852)]
E['gras']=[pegel(einsatz('erde',t,.34,120,.04,(2.15,2.42),.22,1.5,5200),-20,.1) for t in (1.504,2.60,3.72,5.90,7.78,10.05)]
E['kies']=[pegel(einsatz('kies',t,.28,150,.03,(13.8,14.4),.16,1.5),-20,.1) for t in (10.72,14.75,15.42,16.42,22.92,24.24)]
E['tuer']=[pegel(rand(hoch(lade('tuer',.02,2.12),120),.004,.5),-20,.2)]
# --- Labor
L['kochen']=pegel(schleife(hoch(lade('kochen',9.5,18.4),120),.9),-26);L['flamme']=pegel(schleife(hoch(lade('flamme',2.3,8.7),130),1),-28);L['sprudeln']=pegel(schleife(leise(hoch(lade('brause',5,14),500),hoch(lade('brause',.5,1.4),500),1.3),1),-28)
E['tropfen']=[pegel(einsatz('tropfen',t,.42,250,.008,(2.0,2.5),.25),-20,.1) for t in (1.632,4.864,8.104,14.472,17.712)]
E['zuenden']=[pegel(rand(hoch(lade('zuenden',5.85,7.15),90),.01,.7),-20,.1)];E['klirren']=[pegel(einsatz('klirren',.175,.42,300,.012,(2.68,3.05),.25),-22,.1)]
E['platsch']=[pegel(rand(hoch(lade('brause',.0,.75),120),.002,.3),-20,.1)];E['schalter']=[pegel(rand(hoch(lade('schalter',a,a+.24),250),.004,.1),-22,.05) for a in (3.40,6.12,13.92,16.26)];E['knacken']=[pegel(rand(hoch(lade('knack',0,.42),200),.001,.2),-22,.05)]
x=hoch(lade('dampf2',.35,2.4),500);E['zischen']=[pegel(rand(x,.03,1.6)*np.exp(-np.arange(len(x))/SR/.7),-24,.2)]
tick=lade('uhr');L['uhr']=pegel(np.pad(tick,(0,max(0,int(SR*1.64)-len(tick))))[:int(SR*1.64)],-34)
L['rieseln']=pegel(koerner(2.4,900,3000,11000,.0003,.0012),-28);L['klicken']=pegel(koerner(2.6,42,3400,9800,.0012,.006),-30)
# Glasstab: vier Runden (7,5 rad/s wie im Bild), je ein bis zwei leise Glasklaenge und etwas bewegtes Wasser
R=2*np.pi/7.5;N=int(SR*4*R);y=np.zeros(N+SR);gl=E['klirren'][0]
for i in range(4):
    for dt,s in ((.05,1),(.46,.5)):
        if s<1 and i%2:continue
        q=ton_hoeher(gl,1.25+.12*rn.random());p=int(SR*(i*R+dt+rn.random()*.05));y[p:p+len(q)]+=q*s*(.6+.4*rn.random())
y[:SR]+=y[N:N+SR];y=y[:N];w=schleife(hoch(lade('giessen',.95,.95+4*R+.5),300),.5)[:N];w=np.pad(w,(0,N-len(w)));L['ruehren']=pegel(y+w/w.std()*y.std()*.30,-28)
# --- alles hintereinander, vorn ein Merkton: daran findet das Spiel den Anfang (MP3-Dateien beginnen je nach Browser etwas spaeter)
PA=.12;teile=[np.zeros(int(SR*.10)),.9*np.sin(2*np.pi*3000*np.arange(int(SR*.004))/SR),np.zeros(int(SR*.4))];pos=sum(map(len,teile));T={}
def dazu(x,rund):
    global pos
    if rund:k=int(SR*.07);x=np.r_[x[-k:],x,x[:k]]
    else:k=0
    teile.extend([x,np.zeros(int(SR*PA))]);s=pos+k;pos+=len(x)+int(SR*PA);return[round(s/SR-.10,6),round((len(x)-2*k)/SR,6)]
for n,x in L.items():T[n]=[dazu(x,True)]
for n,l in E.items():T[n]=[dazu(x,False) for x in l]
alles=np.concatenate(teile);os.makedirs(ZIEL,exist_ok=True);print('Spitze',np.abs(alles).max(),'Laenge',round(len(alles)/SR,1))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-q:a','4','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0',f'{ZIEL}/klang.mp3'],input=alles.astype(np.float32).tobytes(),check=True)
json.dump(T,open(f'{ZIEL}/klang.json','w'),separators=(',',':'));print(os.path.getsize(f'{ZIEL}/klang.mp3')//1000,'kB',{k:len(v) for k,v in T.items()})
