# Klaenge: laedt freie Aufnahmen (alle CC0, archive.org) und schneidet daraus eine einzige Datei assets/klang/klang.mp3 mit Tabelle klang.json.
#   python3 -I klang.py hol ROH [teil/anzahl]     Aufnahmen holen, jede in einen eigenen Ordner ROH/<name>/
#   python  klang.py bau ROH ZIEL                 schneiden, entrauschen, Schleifen bauen, Fehlendes erzeugen, als MP3 sichern (numpy, scipy, ffmpeg)
import sys,os,subprocess,json,urllib.parse
R='Red_Library_';C='Designers-Choice-Collection-';G='GOLD_TAPE_'
Q={ # Name: (Sammlung auf archive.org, Datei)
'ofen':(R+'Ambience_3','R22-40-Factory Ambience - Large Furnace.wav'),'flamme':(R+'Fire','R09-61-Steady Flames.wav'),'thermit':(R+'Air_Industry','R30-16-Gas Flame Hisses and Sputters.wav'),'dampf':(R+'Air_Industry','R19-37-Steam Hiss.wav'),
'loren':(R+'Carts','R29-10-Large Cart or Ore Car Roll By.wav'),'loren2':(R+'Carts','R29-17-Huge Industrial Metal Ore Cart.wav'),'lok':(G+'47_48_49_Trains','G47-04-Steam Train Starts.wav'),'pfiff':(G+'47_48_49_Trains','G48-09-Foreign Steam Train Whistle.wav'),'fernzug':(G+'47_48_49_Trains','G48-07-Distant Steam Train Whistle.wav'),
'hammer':(R+'Metal','R27-37-Metal Clanks and Hits.wav'),'hammer2':(G+'16_17_18_Ambience','G16-10-Factory-Pounding Metal.wav'),'schrott':(R+'Metal','R09-22-Metal Banging and Clanging.wav'),'kran':(G+'16_17_18_Ambience','G16-09-Factory-Overhead Crane.wav'),
'seil':(R+'Machines_2','R20-11-Machine with Squeaking Metal Wheels.wav'),'seil2':(R+'Machines_2','R18-32-Distant Machine in Factory.wav'),'hacke':(R+'Tools','R28-57-Dig Tunnel with Pick and Shovel.wav'),'bruch':(R+'Foley_Props_4','R26-22-Hitting Objects on Stone Wall with Breakage.wav'),
'schicht':(R+'Bells_Horns_Whistles','R04-42-Deep Bell.wav'),'schicht2':(R+'Bells_Horns_Whistles','R04-35-Brass Bell.wav'),'turmuhr':(G+'19_20_Bells_Buzzers','G19-15-Single Clock Tower Hits.wav'),
'fluss':(R+'Water_1','R18-25-Heavy Running Stream.wav'),'muehlrad':(R+'Water_2','R29-22-Waterwheel Turns and Splashes.wav'),'wald':(C+'Ambiences',"AMBIENCES/RURAL/AMBRurl_Birds, Faint Room Tone Buzzing, Light Breeze Through Trees_The Designer's Choice_GNRL1.wav"),
'ziege':(R+'Animals_Farm','R01-36-Goats Bleating.wav'),'ziegenglocke':(R+'Bells_Horns_Whistles','R25-19-Foley Cow Bell.wav'),'fleder':(G+'12_Animals','G12-02-Bats Chirping.wav'),'fleder2':(G+'12_Animals','G12-03-Bats flying.wav'),
'kraehe2':(C+'Birds',"BIRDS/CROW/BIRDCrow-Samsung Galaxy Smartphone, CU and Distant_American, Cawing, Faint Cicada Hiss_The Designer's Choice_GNRL1.wav"),'fluegel':(R+'Animals_Birds','R21-40b-Bird Wings Flapping.wav'),'eule':(R+'Animals_Birds','R01-27-Great Horned Owl Hoot.wav'),
'stein':(R+'Footsteps_2','R10-50-Footsteps On Hard Stone.wav'),'holz':(R+'Footsteps_4','R19-07-Footsteps on wood with Leather.wav'),'kies':(R+'Footsteps_4','R17-11-Walking on Gravel.wav'),'erde':(R+'Footsteps_4','R19-19-Slow Footsteps Deep Dirt.wav'),
'zuenden':(R+'Foley_Props_1','R16-13-Match Being Struck and Lit.wav'),'klirren':(R+'Foley_Props_1','R15-86-Clinking and Bottle Down.wav'),
'giessen':(C+'Water','WATER/POUR/WATRPour_Water Pouring, Into Cup_Nicholas Judy_TDC.wav'),'kochen':(C+'Water','WATER/BUBBLES/WATRBubl-Samsung Galaxy Smartphone, CU_Large Cauldron, Small Bubbles_Nicholas Judy_TDC.wav'),'tropfen':(C+'Water','WATER/DRIP/WATRDrip_Bathtub Dripping_Nicholas Judy_TDC.wav'),
'uhr':(C+'Clocks','CLOCKS/TICK/CLOCKTick-Samsung Galaxy Smartphone, CU_Grandfather Clock, Looped_Nicholas Judy_TDC.wav'),'tuer':(C+'Doors','DOORS/WOOD/DOORWood-Samsung Galaxy Smartphone, CU_Shop, Open, Close, Bells Jingle_Nicholas Judy_TDC.wav'),
'schiff':(C+'Wood','WOOD/FRICTION/WOODFric-Blue Snowball Microphone, CU_Ship, Creaking, Sound Design_Nicholas Judy_TDC.wav'),'grillen':(C+'Ambiences','AMBIENCES/INSECT/AMBInsc-Samsung Galaxy Smartphone, CU_Crickets, Evening_Nicholas Judy_TDC.wav')}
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
L_=lambda n,a,b,hp,bl=1.2,o=2:schleife(hoch(lade(n,a,b),hp,o),bl)
# --- Erzberg: Hochofen (tiefes Rauschen, dazu leise der Heisswind), Loren, Seilscheiben, Kran, Fluss, Muehlrad, Dampf, gluehendes Eisen
o_,w_=hoch(lade('ofen',1,10.2),45),tief(hoch(lade('thermit',9,18.2),200),1500);m=min(len(o_),len(w_));L['ofen']=pegel(schleife(o_[:m]/o_[:m].std()+w_[:m]/w_[:m].std()*.20,1.5),-27)
L['loren']=pegel(L_('loren',21.0,30.0,60),-27);L['seil']=pegel(L_('seil',2,9.2,150,1),-29);L['kran']=pegel(L_('kran',92,98,70,1),-30);L['fluss']=pegel(L_('fluss',4,13.5,110,1.4),-29);L['muehlrad']=pegel(L_('muehlrad',1.2,10.2,90),-28)
L['dampf']=pegel(L_('dampf',.4,5.8,420,1),-30);L['glut']=pegel(L_('thermit',22,27.8,120,.9),-27);L['grillen']=pegel(schleife(tief(hoch(lade('grillen',5,12.5),2600,4),9000),1),-30)
# Lok: einzelne Auspuffschlaege, Pfeife (lang; kurz und lang) und ein Zug weit draussen im Tal
E['tschuff']=[pegel(einsatz('lok',t,d,140,.02,(5.42,5.64),.24,1.),-21,.1) for t,d in ((4.92,.52),(5.66,.50),(7.01,.44),(7.56,.42),(8.08,.42))]
E['pfiff']=[pegel(rand(leise(hoch(lade('pfiff',a,b),450,4),hoch(lade('pfiff',3.4,4.6),450,4),1.4),.02,.5),-20,.2) for a,b in ((4.95,7.0),(10.52,13.55))]
E['fernzug']=[pegel(rand(leise(hoch(lade('fernzug',8.3,15.5),260,4),hoch(lade('fernzug',5.3,6.6),260,4),1.2),.5,1.2),-22,.4)]
# Hammerwerk: Eisen auf Eisen, eine Terz tiefer, darunter der dumpfe Stoss des schweren Hammers
def wucht(x,f=52,st=.9,ab=.09):n=np.arange(len(x))/SR;return x/np.abs(x).max()+st*np.sin(2*np.pi*(f*n+f*.6*.05*(1-np.exp(-n/.05))))*np.exp(-n/ab)
E['hammer']=[pegel(rand(wucht(ton_hoeher(einsatz('hammer',t,d,90,.006,None,.30),.80)),.001,.3),-17,.1) for t,d in ((10.68,.47),(13.72,.62),(9.45,.50),(14.51,.30))]
E['schrott']=[pegel(rand(leise(hoch(lade('schrott',a,b),110),hoch(lade('schrott',22.3,23.2),110),1.3),.004,.5),-18,.1) for a,b in ((20.84,22.3),(14.95,16.4),(26.60,28.0),(24.30,25.8))]
# Magnet: Strom an, die Spule brummt, das Eisen springt an die Platte
n_=np.arange(int(SR*1.25))/SR;bru=sum(a*np.sin(2*np.pi*f*n_+f) for f,a in ((100,1),(200,.55),(300,.35),(400,.16),(600,.10)))*np.minimum(1,n_/.05)*np.exp(-np.maximum(0,n_-.45)/.25);kl=np.zeros(len(n_));q=einsatz('schrott',24.32,.22,150,.004,None,.12);kl[int(SR*.12):int(SR*.12)+len(q)]=q/np.abs(q).max();E['magnet']=[pegel(rand(bru*.16+kl,.004,.4),-20,.1)]
# Erz poltert in den Wagen: viele einzelne Steinschlaege, dicht am Anfang, dann einzelne Brocken
STEIN=[hoch(lade('bruch',t-.012,t+.34),130) for t in (7.50,11.40,15.30,19.06,24.07,27.97,32.06,38.83,42.46,51.84)]
def steine(dauer,zahl,k0,k1,ab):
    y=np.zeros(int(SR*(dauer+1)))
    for _ in range(zahl):
        x=STEIN[rn.integers(len(STEIN))];x=ton_hoeher(rand(x,.001,.2),k0*(k1/k0)**rn.random());t=dauer*min(1,rn.exponential(ab));i=int(t*SR);x=x[:len(y)-i]/np.abs(x).max();y[i:i+len(x)]+=x*np.exp(rn.normal(-.7,.6))
    return y
E['laden']=[pegel(rand(wucht(steine(2.3,z,.62,1.7,.30),70,.35,.5),.002,.7),-19,.2) for z in (60,)];E['kippen']=[pegel(rand(tief(steine(1.9,z,.50,1.25,.24),5200),.002,.7),-19,.2) for z in (52,56)]
# Schichtglocke: ein Schlag der tiefen Glocke; der Nachklang wird aus ihren eigenen Toenen weitergerechnet (in der Aufnahme kommt da schon der naechste Schlag)
def ausklang(x,ab,dauer,tau):
    m=int(SR*.55);i0=len(x)-m;w=np.hanning(m);F=np.fft.rfft(x[i0:]*w,m*4);A=np.abs(F);f=np.fft.rfftfreq(m*4,1/SR);y=np.zeros(int(SR*dauer));t=np.arange(len(y))/SR-m/SR/2;B=A.copy()
    for _ in range(14):
        k=int(B.argmax());y+=2*A[k]/w.sum()*np.sin(2*np.pi*f[k]*t+np.angle(F[k])+np.pi*f[k]*m/SR+np.pi/2)*np.exp(-np.maximum(t,0)/(tau*(500/max(f[k],300))**.6));B[max(0,k-14):k+15]=0
    b=int(SR*ab);u=np.linspace(0,1,b);z=np.zeros(i0+len(y));z[:len(x)]=x;z[len(x)-b:len(x)]*=1-u;y[:m-b]=0;y[m-b:m]*=u;z[i0:]+=y;return z
E['schicht']=[pegel(rand(ausklang(leise(hoch(lade('schicht',t,t+d),150),hoch(lade('schicht',12.82,12.99),150),.8),.25,3.4,1.1),.002,1.2),-19,.2) for t,d in ((3.865,1.27),)]
E['signal']=[pegel(rand(lade('schicht2',11.70,12.95),.002,.5),-22,.2)]                          # helle Anschlagglocke am Schacht
E['glocke']=[pegel(rand(lade('turmuhr',a,a+4.0),.002,1.4),-19,.2) for a in (13.88,)]
E['hacke']=[pegel(einsatz('hacke',t,.42,70,.01,(18.9,19.3),.3,1.2),-22,.1) for t in (14.31,16.04,17.80,23.22,26.68,28.31)]    # Spitzhacke tief im Berg
# --- Tiere
E['dohle']=[pegel(ton_hoeher(einsatz('kraehe2',t,d,500,.02,None,.06),k),-20,.08) for t,d,k in ((.96,.25,1.42),(1.67,.23,1.55),(15.88,.24,1.48),(22.42,.21,1.40),(23.23,.21,1.60),(31.73,.23,1.50))]   # Kraehenrufe, hoeher und kuerzer: Dohlen
E['flattern']=[pegel(rand(ton_hoeher(hoch(lade('fluegel',a,b),180),1.22),.01,.45),-20,.1) for a,b in ((8.73,10.3),(12.95,14.6),(18.29,19.6))]
E['eule']=[pegel(rand(tief(hoch(lade('eule',a,b),180),2400),.03,.25),-22,.3) for a,b in ((2.55,5.15),(6.60,9.10))]
E['ziege']=[pegel(rand(hoch(lade('ziege',a,b),170),.02,.12),-20,.2) for a,b in ((5.12,6.60),(11.12,12.45),(13.62,14.80),(1.05,2.02))]
E['ziegenglocke']=[pegel(einsatz('ziegenglocke',t,d,320,.006,(6.5,8.2),.30,1.4),-22,.1) for t,d in ((10.68,.62),(14.51,.80),(16.25,.48),(17.51,.85),(19.09,.80),(26.59,.80))]
E['fleder']=[pegel(rand(hoch(lade('fleder',a,b),1700,4),.02,.12),-23,.1) for a,b in ((1.33,2.18),(3.33,4.32),(6.02,6.46))];E['schwirren']=[pegel(rand(hoch(lade('fleder2',a,b),140),.25,.7),-23,.2) for a,b in ((4.3,7.0),)]
# --- Schritte und Haeuser
E['stein']=[pegel(einsatz('stein',t,.26,90,.012,(3.30,3.52),.16),-20,.1) for t in (.128,.844,2.92,4.312,5.052,13.852)]
E['holz']=[pegel(einsatz('holz',t,.26,60,.012,(6.9,7.35),.16),-20,.1) for t in (1.304,6.404,7.44,13.404,14.604,17.828)]
E['gras']=[pegel(einsatz('erde',t,.34,120,.04,(2.15,2.42),.22,1.5,5200),-20,.1) for t in (1.504,2.60,3.72,5.90,7.78,10.05)]
E['kies']=[pegel(einsatz('kies',t,.28,150,.03,(13.8,14.4),.16,1.5),-20,.1) for t in (10.72,14.75,15.42,16.42,22.92,24.24)]
E['knarren']=[pegel(rand(hoch(lade('schiff',9.05,12.2),140),.25,.9),-22,.4)]
E['tuer']=[pegel(rand(hoch(lade('tuer',.02,2.12),120),.004,.5),-20,.2)]
# --- Labor
L['giessen']=pegel(schleife(hoch(lade('giessen',.95,5.0),140),.7),-26);L['kochen']=pegel(schleife(hoch(lade('kochen',9.5,18.4),120),.9),-26);L['flamme']=pegel(schleife(hoch(lade('flamme',2.3,8.7),130),1),-28)
E['tropfen']=[pegel(einsatz('tropfen',t,.42,250,.008,(2.0,2.5),.25),-20,.1) for t in (1.632,4.864,8.104,14.472,17.712)]
E['zuenden']=[pegel(rand(hoch(lade('zuenden',5.85,7.15),90),.01,.7),-20,.1)];E['klirren']=[pegel(einsatz('klirren',.175,.42,300,.012,(2.68,3.05),.25),-22,.1)]
tick=lade('uhr');L['uhr']=pegel(np.pad(tick,(0,max(0,int(SR*1.64)-len(tick))))[:int(SR*1.64)],-34)
L['rieseln']=pegel(koerner(2.4,900,3000,11000,.0003,.0012),-28);L['klicken']=pegel(koerner(2.6,42,3400,9800,.0012,.006),-30)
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
