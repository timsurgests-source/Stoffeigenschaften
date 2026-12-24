# Klaenge: laedt freie Aufnahmen (alle CC0, archive.org) und schneidet daraus eine einzige Datei assets/klang/klang.mp3 mit Tabelle klang.json.
#   python3 -I klang.py hol ROH [teil/anzahl]     Aufnahmen holen, jede in einen eigenen Ordner ROH/<name>/
#   python  klang.py bau ROH ZIEL                 schneiden, entrauschen, Schleifen bauen, Fehlendes erzeugen, als MP3 sichern (numpy, scipy, ffmpeg)
import sys,os,subprocess,json,urllib.parse
Q={ # Name: (Sammlung auf archive.org, Datei)
'pier':('GOLD_TAPE_53_54_Water','G54-04-Pier Lap.wav'),'strand':('GOLD_TAPE_53_54_Water','G53-02-Light to Medium Surf.wav'),
'moewe3':('Red_Library_Animals_Birds','R01-71-Close up Seagull.wav'),'moewen4':('Red_Library_Animals_Birds','R04-46-Seagulls at Beach.wav'),
'stein':('Red_Library_Footsteps_2','R10-50-Footsteps On Hard Stone.wav'),'holz':('Red_Library_Footsteps_4','R19-07-Footsteps on wood with Leather.wav'),'kies':('Red_Library_Footsteps_4','R17-11-Walking on Gravel.wav'),'erde':('Red_Library_Footsteps_4','R19-19-Slow Footsteps Deep Dirt.wav'),
'zuenden':('Red_Library_Foley_Props_1','R16-13-Match Being Struck and Lit.wav'),'klirren':('Red_Library_Foley_Props_1','R15-86-Clinking and Bottle Down.wav'),'flamme':('Red_Library_Fire','R09-61-Steady Flames.wav'),
'giessen':('Designers-Choice-Collection-Water','WATER/POUR/WATRPour_Water Pouring, Into Cup_Nicholas Judy_TDC.wav'),'kochen':('Designers-Choice-Collection-Water','WATER/BUBBLES/WATRBubl-Samsung Galaxy Smartphone, CU_Large Cauldron, Small Bubbles_Nicholas Judy_TDC.wav'),'tropfen':('Designers-Choice-Collection-Water','WATER/DRIP/WATRDrip_Bathtub Dripping_Nicholas Judy_TDC.wav'),
'glocke':('Designers-Choice-Collection-Bells','BELLS/MISC/BELLMisc-Samsung Galaxy Smartphone, CU_Ship, Ringing_Nicholas Judy_TDC.wav'),'uhr':('Designers-Choice-Collection-Clocks','CLOCKS/TICK/CLOCKTick-Samsung Galaxy Smartphone, CU_Grandfather Clock, Looped_Nicholas Judy_TDC.wav'),
'hahn':('Designers-Choice-Collection-Metal','METAL/FRICTION/METLFric-Samsung Galaxy Smartphone, CU_Valve Squeaks_Nicholas Judy_TDC.wav'),'tuer':('Designers-Choice-Collection-Doors','DOORS/WOOD/DOORWood-Samsung Galaxy Smartphone, CU_Shop, Open, Close, Bells Jingle_Nicholas Judy_TDC.wav'),
'schiff':('Designers-Choice-Collection-Wood','WOOD/FRICTION/WOODFric-Blue Snowball Microphone, CU_Ship, Creaking, Sound Design_Nicholas Judy_TDC.wav'),'grillen':('Designers-Choice-Collection-Ambiences','AMBIENCES/INSECT/AMBInsc-Samsung Galaxy Smartphone, CU_Crickets, Evening_Nicholas Judy_TDC.wav')}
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
# --- Hafen
L['wasser']=pegel(schleife(hoch(lade('pier',38.6,74.6),70),3),-30);L['strand']=pegel(schleife(hoch(lade('strand',13.2,29.5),70),1.6),-30)
L['grillen']=pegel(schleife(tief(hoch(lade('grillen',5,14),2600,4),9000),1),-30)
r3=(3.02,3.40);r4=(1.10,1.65);E['moewe']=[pegel(einsatz(n,t,d,600,.05,r,.25,1.9),-20,.1) for n,t,d,r in [('moewe3',.56,.46,r3),('moewe3',1.90,.90,r3),('moewe3',3.60,1.12,r3),('moewen4',1.76,1.10,r4),('moewen4',8.38,.74,r4),('moewen4',10.05,.92,r4)]]
E['stein']=[pegel(einsatz('stein',t,.26,90,.012,(3.30,3.52),.16),-20,.1) for t in (.128,.844,2.92,4.312,5.052,13.852)]
E['holz']=[pegel(einsatz('holz',t,.26,60,.012,(6.9,7.35),.16),-20,.1) for t in (1.304,6.404,7.44,13.404,14.604,17.828)]
E['gras']=[pegel(einsatz('erde',t,.34,120,.04,(2.15,2.42),.22,1.5,5200),-20,.1) for t in (1.504,2.60,3.72,5.90,7.78,10.05)]
E['kies']=[pegel(einsatz('kies',t,.28,150,.03,(13.8,14.4),.16,1.5),-20,.1) for t in (10.72,14.75,15.42,16.42,22.92,24.24)]
E['knarren']=[pegel(rand(hoch(lade('schiff',a,b),140),.25,.9),-22,.4) for a,b in ((9.05,12.2),(29.2,32.2),(38.3,41.6))]
E['glocke']=[pegel(rand(lade('glocke',0,3.2),.001,.6),-18,.2)];E['tuer']=[pegel(rand(hoch(lade('tuer',.02,2.12),120),.004,.5),-20,.2)]
# --- Labor
L['giessen']=pegel(schleife(hoch(lade('giessen',.95,5.0),140),.7),-26);L['kochen']=pegel(schleife(hoch(lade('kochen',9.5,18.4),120),.9),-26);L['flamme']=pegel(schleife(hoch(lade('flamme',2.3,8.7),130),1),-28)
E['tropfen']=[pegel(einsatz('tropfen',t,.42,250,.008,(2.0,2.5),.25),-20,.1) for t in (1.632,4.864,8.104,14.472,17.712)]
E['zuenden']=[pegel(rand(hoch(lade('zuenden',5.85,7.15),90),.01,.7),-20,.1)];E['klirren']=[pegel(einsatz('klirren',.175,.42,300,.012,(2.68,3.05),.25),-22,.1)]
tick=lade('uhr');L['uhr']=pegel(np.pad(tick,(0,max(0,int(SR*1.64)-len(tick))))[:int(SR*1.64)],-34);E['drehen']=[pegel(rand(ton_hoeher(hoch(lade('hahn',3.12,3.40),400),.82),.02,.06),-26,.1)]
# Sieb: zwei Schwuenge je Schuettelbewegung (3,1 je Sekunde, wie im Bild), aus echten Kiesgeraeuschen und kleinen Koernern
f=3.1;N=int(SR*6/f);t=np.arange(N)/SR;hu=np.abs(np.sin(2*np.pi*f*t+.4))**1.6;kr=hoch(lade('kies',10.6,18),1500);y=np.zeros(N)
for i in range(12):m=int(SR/f/2);a=int(rn.random()*(len(kr)-m));p=int(i*SR/f/2);e=min(m,N-p);y[p:p+e]+=(kr[a:a+m]/np.sqrt((kr[a:a+m]**2).mean()))[:e]*(.8+.4*rn.random())
y*=hu;z=koerner(N/SR,1500,2600,9500,.0004,.0016,lambda q:abs(np.sin(2*np.pi*f*q+.4))**1.4);L['schuetteln']=pegel(y/y.std()*.6+z/z.std(),-26)
L['rieseln']=pegel(koerner(2.4,900,3000,11000,.0003,.0012),-28);L['klicken']=pegel(koerner(2.6,42,3400,9800,.0012,.006),-30)
# Glasstab: vier Runden (7,5 rad/s wie im Bild), je ein bis zwei leise Glasklaenge und etwas bewegtes Wasser
R=2*np.pi/7.5;N=int(SR*4*R);y=np.zeros(N+SR);gl=E['klirren'][0]
for i in range(4):
    for dt,s in ((.05,1),(.46,.5)):
        if s<1 and i%2:continue
        q=ton_hoeher(gl,1.25+.12*rn.random());p=int(SR*(i*R+dt+rn.random()*.05));y[p:p+len(q)]+=q*s*(.6+.4*rn.random())
y[:SR]+=y[N:N+SR];y=y[:N];w=schleife(hoch(lade('giessen',.95,.95+4*R+.5),300),.5)[:N];w=np.pad(w,(0,N-len(w)));L['ruehren']=pegel(y+w/w.std()*y.std()*.30,-28)
# --- Feuerwerk: dumpfer Knall mit Nachrollen, dann Prasseln
N=int(SR*1.9);t=np.arange(N)/SR;kn=np.sin(2*np.pi*(34*t+26*.09*(1-np.exp(-t/.09))))*np.exp(-t/.22)+tief(rn.normal(0,1,N),420)*3.2*np.exp(-t/.16)+tief(rn.normal(0,1,N),150)*3.5*np.exp(-t/.55)*(1-np.exp(-t/.08))
E['knall']=[pegel(rand(kn,.002,.5),-22,.2)];E['prasseln']=[pegel(rand(koerner(1.7,900,1800,9000,.0006,.004,lambda q:np.exp(-q/.55)*min(1,q/.12),False),.01,.3),-24,.2)]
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
