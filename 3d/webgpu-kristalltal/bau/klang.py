# Klaenge: laedt freie Aufnahmen (alle CC0, archive.org) und schneidet daraus eine einzige Datei assets/klang/klang.mp3 mit Tabelle klang.json.
#   python3 -I klang.py hol ROH [teil/anzahl]     Aufnahmen holen, jede in einen eigenen Ordner ROH/<name>/
#   python  klang.py bau ROH ZIEL                 schneiden, entrauschen, Schleifen bauen, Fehlendes erzeugen, als MP3 sichern (numpy, scipy, ffmpeg)
import sys,os,subprocess,json,urllib.parse
R='Red_Library_';C='Designers-Choice-Collection-';G='GOLD_TAPE_'
Q={ # Name: (Sammlung auf archive.org, Datei)
'flamme':(R+'Fire','R09-61-Steady Flames.wav'),'gasflamme':(R+'Air_Industry','R30-16-Gas Flame Hisses and Sputters.wav'),'dampf':(R+'Air_Industry','R19-37-Steam Hiss.wav'),'sieden':(G+'39_Miscellaneous','G39-25-Oil Boil.wav'),
'loren':(R+'Carts','R29-10-Large Cart or Ore Car Roll By.wav'),'hammer':(R+'Metal','R27-37-Metal Clanks and Hits.wav'),'hacke':(R+'Tools','R28-57-Dig Tunnel with Pick and Shovel.wav'),'bruch':(R+'Foley_Props_4','R26-22-Hitting Objects on Stone Wall with Breakage.wav'),
'schicht2':(R+'Bells_Horns_Whistles','R04-35-Brass Bell.wav'),'turmuhr':(G+'19_20_Bells_Buzzers','G19-15-Single Clock Tower Hits.wav'),
'rinnsal':(G+'53_54_Water','G53-17-Water Trickle.wav'),'wind':(R+'Nature_Wind','R27-28-Big Cold Winter Wind.wav'),
'kuh':(G+'12_Animals','G12-16-Cows Mooing.wav'),'kuhglocke':(R+'Bells_Horns_Whistles','R25-19-Foley Cow Bell.wav'),'ente':(R+'Animals_Birds','R30-32-Ducks Quack on Pond.wav'),
'kraehe2':(C+'Birds',"BIRDS/CROW/BIRDCrow-Samsung Galaxy Smartphone, CU and Distant_American, Cawing, Faint Cicada Hiss_The Designer's Choice_GNRL1.wav"),'fluegel':(R+'Animals_Birds','R21-40b-Bird Wings Flapping.wav'),'eule':(R+'Animals_Birds','R01-27-Great Horned Owl Hoot.wav'),'vogel':(R+'Animals_Birds','R01-24-Birds Chirping Outside.wav'),
'schnee':(R+'Footsteps_2','R10-35-Footsteps in Deep Snow.wav'),'stein':(R+'Footsteps_2','R10-50-Footsteps On Hard Stone.wav'),'holz':(R+'Footsteps_4','R19-07-Footsteps on wood with Leather.wav'),'kies':(R+'Footsteps_4','R17-11-Walking on Gravel.wav'),'erde':(R+'Footsteps_4','R19-19-Slow Footsteps Deep Dirt.wav'),
'schiff':(C+'Wood','WOOD/FRICTION/WOODFric-Blue Snowball Microphone, CU_Ship, Creaking, Sound Design_Nicholas Judy_TDC.wav'),
'zuenden':(R+'Foley_Props_1','R16-13-Match Being Struck and Lit.wav'),'klirren':(R+'Foley_Props_1','R15-86-Clinking and Bottle Down.wav'),
'kochen':(C+'Water','WATER/BUBBLES/WATRBubl-Samsung Galaxy Smartphone, CU_Large Cauldron, Small Bubbles_Nicholas Judy_TDC.wav'),'tropfen':(C+'Water','WATER/DRIP/WATRDrip_Bathtub Dripping_Nicholas Judy_TDC.wav'),
'uhr':(C+'Clocks','CLOCKS/TICK/CLOCKTick-Samsung Galaxy Smartphone, CU_Grandfather Clock, Looped_Nicholas Judy_TDC.wav'),'tuer':(C+'Doors','DOORS/WOOD/DOORWood-Samsung Galaxy Smartphone, CU_Shop, Open, Close, Bells Jingle_Nicholas Judy_TDC.wav')}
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
# --- Kristalltal: Winterwind, Sole im Gradierwerk (viele Tropfen: dieselbe Aufnahme dreimal, verschieden hoch), Siedepfanne, Dampf, Loren
L['wind']=pegel(L_('wind',19.5,32.,70,1.6),-29);L['loren']=pegel(L_('loren',21.0,30.0,60),-27);L['dampf']=pegel(L_('dampf',.4,5.8,420,1),-30)
t_=leise(hoch(lade('rinnsal',3.,49.),700,4),hoch(lade('rinnsal',9.6,10.4),700,4),1.0,.12);n_=int(SR*10);L['sole']=pegel(schleife(sum(ton_hoeher(t_[int(SR*a):int(SR*a)+int(n_*k)+9],k)[:n_] for a,k in ((0,.80),(9,1.),(19,1.24),(32,1.))),1.2),-28)
a_,b_=hoch(lade('sieden',5,14.4),110),ton_hoeher(hoch(lade('kochen',9.5,17.5),70),.72);m=min(len(a_),len(b_));L['pfanne']=pegel(schleife(a_[:m]/a_[:m].std()*.7+b_[:m]/b_[:m].std(),1.2),-27)
# Hammerwerk: Eisen auf Eisen, eine Terz tiefer, darunter der dumpfe Stoss des schweren Hammers
def wucht(x,f=52,st=.9,ab=.09):n=np.arange(len(x))/SR;return x/np.abs(x).max()+st*np.sin(2*np.pi*(f*n+f*.6*.05*(1-np.exp(-n/.05))))*np.exp(-n/ab)
E['hammer']=[pegel(rand(wucht(ton_hoeher(einsatz('hammer',t,d,90,.006,None,.30),.80)),.001,.3),-17,.1) for t,d in ((10.68,.47),(13.72,.62),(9.45,.50),(14.51,.30))]
# Salzbrocken poltern in den Wagen: viele einzelne Steinschlaege, dicht am Anfang, dann einzelne Brocken
STEIN=[hoch(lade('bruch',t-.012,t+.34),130) for t in (7.50,11.40,15.30,19.06,24.07,27.97,32.06,38.83,42.46,51.84)]
def steine(dauer,zahl,k0,k1,ab):
    y=np.zeros(int(SR*(dauer+1)))
    for _ in range(zahl):
        x=STEIN[rn.integers(len(STEIN))];x=ton_hoeher(rand(x,.001,.2),k0*(k1/k0)**rn.random());t=dauer*min(1,rn.exponential(ab));i=int(t*SR);x=x[:len(y)-i]/np.abs(x).max();y[i:i+len(x)]+=x*np.exp(rn.normal(-.7,.6))
    return y
E['laden']=[pegel(rand(wucht(steine(2.3,z,.75,1.9,.30),75,.28,.5),.002,.7),-19,.2) for z in (60,)];E['kippen']=[pegel(rand(tief(steine(1.9,z,.62,1.5,.24),6500),.002,.7),-19,.2) for z in (52,56)]
E['signal']=[pegel(rand(lade('schicht2',11.70,12.95),.002,.5),-22,.2)]                          # helle Anschlagglocke am Schacht
E['glocke']=[pegel(rand(lade('turmuhr',a,a+4.0),.002,1.4),-19,.2) for a in (13.88,)]
E['hacke']=[pegel(einsatz('hacke',t,.42,70,.01,(18.9,19.3),.3,1.2),-22,.1) for t in (14.31,16.04,17.80,23.22,26.68,28.31)]    # Spitzhacke tief im Berg
# --- Tiere
E['dohle']=[pegel(ton_hoeher(einsatz('kraehe2',t,d,500,.02,None,.06),k),-20,.08) for t,d,k in ((.96,.25,1.42),(1.67,.23,1.55),(15.88,.24,1.48),(22.42,.21,1.40),(23.23,.21,1.60),(31.73,.23,1.50))]   # Kraehenrufe, hoeher und kuerzer: Dohlen
E['flattern']=[pegel(rand(ton_hoeher(hoch(lade('fluegel',a,b),180),1.22),.01,.45),-20,.1) for a,b in ((8.73,10.3),(12.95,14.6),(18.29,19.6))]
E['eule']=[pegel(rand(tief(hoch(lade('eule',a,b),180),2400),.03,.25),-22,.3) for a,b in ((2.55,5.15),(6.60,9.10))]
E['vogel']=[pegel(rand(leise(hoch(lade('vogel',a,b),1700,4),hoch(lade('vogel',7.35,8.25),1700,4),1.8,.03),.03,.30),-22,.2) for a,b in ((1.62,3.55),(4.45,7.20),(8.90,12.40),(12.84,15.40),(17.55,20.60))]    # fuenf Strophen kleiner Singvoegel
E['kuh']=[pegel(rand(leise(hoch(lade('kuh',a,b),110),hoch(lade('kuh',6.05,6.35),110),1.2,.06),.06,.30),-20,.3) for a,b in ((8.36,10.08),(13.72,15.38),(1.92,3.20),(4.35,5.85))]
E['kuhglocke']=[pegel(einsatz('kuhglocke',t,d,320,.006,(6.5,8.2),.30,1.4),-22,.1) for t,d in ((10.68,.62),(14.51,.80),(16.25,.48),(17.51,.85),(19.09,.80),(26.59,.80))]
E['ente']=[pegel(rand(tief(hoch(lade('ente',a,b),420),6500),.02,.12),-21,.1) for a,b in ((8.02,8.42),(8.60,8.98),(9.20,9.60),(9.88,10.24),(10.52,10.86))]
# --- Schritte und Haeuser
E['schnee']=[pegel(einsatz('schnee',t,.40,90,.03,(17.75,17.95),.20,1.1),-20,.1) for t in (10.62,11.55,13.36,14.30,15.37,23.05,26.72,33.31)]
E['stein']=[pegel(einsatz('stein',t,.26,90,.012,(3.30,3.52),.16),-20,.1) for t in (.128,.844,2.92,4.312,5.052,13.852)]
E['holz']=[pegel(einsatz('holz',t,.26,60,.012,(6.9,7.35),.16),-20,.1) for t in (1.304,6.404,7.44,13.404,14.604,17.828)]
E['gras']=[pegel(einsatz('erde',t,.34,120,.04,(2.15,2.42),.22,1.5,5200),-20,.1) for t in (1.504,2.60,3.72,5.90,7.78,10.05)]
E['kies']=[pegel(einsatz('kies',t,.28,150,.03,(13.8,14.4),.16,1.5),-20,.1) for t in (10.72,14.75,15.42,16.42,22.92,24.24)]
E['knarren']=[pegel(rand(hoch(lade('schiff',9.05,12.2),140),.25,.9),-22,.4)]
E['tuer']=[pegel(rand(hoch(lade('tuer',.02,2.12),120),.004,.5),-20,.2)]
def ticks(l,dauer): # kurze, gedaempfte Toene: [(Zeit, Hoehe in Hz, Abklingzeit, Staerke)]
    y=np.zeros(int(SR*dauer))
    for t0,f,d,v in l:i=int(t0*SR);n=np.arange(len(y)-i)/SR;y[i:]+=v*np.sin(2*np.pi*f*n)*np.exp(-n/d)
    return y
def dazwischen(x,y,k=.35):m=min(len(x),len(y));z=x.copy();z[:m]+=y[:m]/np.abs(y).max()*np.abs(x).max()*k;return z
E['eis']=[pegel(rand(dazwischen(ton_hoeher(einsatz('stein',t,.26,240,.012,(3.30,3.52),.16),1.12),koerner(.22,900,2600,8800,.0004,.0016,lambda q:np.exp(-q/.05),False)),.002,.1),-21,.1) for t in (.128,.844,2.92,4.312,5.052)]   # harter Tritt, feines Knistern
# Schlittschuhe: die Kufe schneidet ins Eis, das Zischen wird heller und verklingt. Lange Risse im See singen: hohe Toene laufen im Eis schneller als tiefe
def kufe(d,f0,f1):n=int(SR*d);q=np.arange(n)/SR;w=rn.normal(0,1,n);a,b=hoch(tief(w,f0*1.6),f0*.6),hoch(tief(w,min(16000,f1*1.6)),f1*.6);u=q/d;return (a*(1-u)+b*u)*np.minimum(1,q/.05)*np.exp(-np.maximum(0,q-.10)/(d*.30))*(1+.45*tief(rn.normal(0,1,n),60)/.05)
E['schlittschuh']=[pegel(rand(kufe(d,a,b),.01,.15),-23,.15) for d,a,b in ((.55,1900,4200),(.48,2200,4800),(.62,1700,3900),(.50,2400,5200))]
def seeeis(f0,f1,tau,ab):q=np.arange(int(SR*1.5))/SR;return tief(np.sin(2*np.pi*(f1*q+(f0-f1)*tau*(1-np.exp(-q/tau))))*np.exp(-q/ab)*(1-np.exp(-q/.0015)),2600)
E['seeeis']=[pegel(rand(seeeis(a,b,c,d)+.45*np.roll(seeeis(a*.8,b*.9,c*1.3,d),int(SR*.13)),.001,.5),-22,.1) for a,b,c,d in ((3000,150,.050,.22),(2300,120,.075,.30),(3600,190,.040,.18),(1700,95,.100,.36))]
# Schnee rutscht vom Dach: viele Schneetritte uebereinander, tiefer, am Ende ein dumpfer Aufschlag
def lawine(d):
    y=np.zeros(int(SR*(d+1.6)));q=np.arange(int(SR*1.1))/SR
    for _ in range(46):x=E['schnee'][rn.integers(8)];x=ton_hoeher(x,.45+.5*rn.random());t=d*rn.random()**.6;i=int(t*SR);y[i:i+len(x)]+=x[:len(y)-i]*(.25+t/d)
    b=tief(rn.normal(0,1,len(q)),190)*np.exp(-q/.16)*(1-np.exp(-q/.006));i=int(SR*d*.93);y[i:i+len(q)]+=b/np.abs(b).max()*np.abs(y).max()*.8;return tief(y,5200)
E['dachschnee']=[pegel(rand(lawine(d),.05,.6),-20,.2) for d in (1.0,1.35)]
# Holzrutsche: Reiben, das mit dem Tempo heller wird, und die Stoesse der Bretter (Fahrt wie in spiel.js: 3,9 s)
def rutsche():
    v,s_,V_,st=1.,0.,[],[]
    while s_<20.8:v=min(7.2,max(1.4,v+(3.4 if s_<17.9 else -4.5)/SR));s0=s_;s_+=v/SR;V_.append(v);st+=[len(V_)] if int(s_/.62)>int(s0/.62) else []
    V_=np.array(V_);w=rn.normal(0,1,len(V_));u=(V_-1)/6.2;y=(hoch(tief(w,700),160)*(1-u)+hoch(tief(w,2300),260)*u*1.1)*(.25+.75*u)*(1+1.2*tief(rn.normal(0,1,len(V_)),25)/.03*.3);y/=np.abs(y).max()
    for i in st:n=np.arange(min(len(V_)-i,4000))/SR;f=150+30*rn.random();y[i:i+len(n)]+=(.55*np.sin(2*np.pi*f*n)+.25*np.sin(2*np.pi*f*2.7*n))*np.exp(-n/.022)*(.35+.65*u[i])
    return y
E['rutsche']=[pegel(rand(rutsche(),.05,.5),-19,.3)]
# --- Labor
E['schalter']=[pegel(rand(ticks([(.0,2350,.0035,1),(.0,3900,.0022,.7),(.0,240,.011,.8),(.034,1850,.0045,.75),(.034,3300,.0025,.5),(.034,190,.014,.6)],.16),.0005,.05),-20,.05)]
L['kochen']=pegel(schleife(hoch(lade('kochen',9.5,18.4),120),.9),-26);L['flamme']=pegel(schleife(hoch(lade('flamme',2.3,8.7),130),1),-28);L['zischen']=pegel(L_('gasflamme',22,27.8,260,.9),-27)
E['tropfen']=[pegel(einsatz('tropfen',t,.42,250,.008,(2.0,2.5),.25),-20,.1) for t in (1.632,4.864,8.104,14.472,17.712)]
E['zuenden']=[pegel(rand(hoch(lade('zuenden',5.85,7.15),90),.01,.7),-20,.1)];E['klirren']=[pegel(einsatz('klirren',.175,.42,300,.012,(2.68,3.05),.25),-22,.1)]
tick=lade('uhr');L['uhr']=pegel(np.pad(tick,(0,max(0,int(SR*1.64)-len(tick))))[:int(SR*1.64)],-34)
L['rieseln']=pegel(koerner(2.4,900,3000,11000,.0003,.0012),-28)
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
