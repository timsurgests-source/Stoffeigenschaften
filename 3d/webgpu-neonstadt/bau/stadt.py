# Baut ganz Neonstadt, berechnet Verschattung und farbiges Licht (6 Gruppen: 0 immer, 1-5 ab dem Kapitel), schreibt welt_roh/{stadt,scan}, fertig/{stadt,orte}.json und das Bodenlicht
# Aufruf im Arbeitsordner: python bau/stadt.py      SCHNELL=1 rechnet das Licht grob, NUR=s1,l2 baut nur diese Teile
import sys,os,json,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
from hochhaus import *
import sonderbauten as so,platz as pz,orte,plan,packen as pk
from scan_tex import ebene,G as GROSS,K as KLEIN
t0=time.time();SCHNELL=os.environ.get('SCHNELL')=='1';NUR=set(filter(None,os.environ.get('NUR','').split(',')));BODEN=plan.BODEN;R3=lambda p:[round(float(v),3) for v in p]
h=np.load('welt_roh/h.npy')
def boden(x,z):                                   # Gelaendehoehe wie im Spiel
    u,v=min(max((x+128)*2,0),511.999),min(max((z+128)*2,0),511.999);i,j=int(u),int(v);a,b=u-i,v-j;q=lambda y,x:float(h[min(y,h.shape[0]-1),min(x,h.shape[1]-1)]);return (q(j,i)*(1-a)+q(j,i+1)*a)*(1-b)+(q(j+1,i)*(1-a)+q(j+1,i+1)*a)*b
T={}
def teil(n,seed=1):
    if n not in T:T[n]=Netz();T[n].rng=np.random.default_rng(seed)
    return T[n]
soll=lambda n:not NUR or n in NUR
ALLE=plan.HAEUSER+plan.NEBEN;Z_=lambda **k:dict(farbe=k.pop('f'),**k)
# ---------- Hochhaeuser ----------
D1=(.10,.085,.075);D2=(.045,.06,.085);D3=(.055,.10,.095);D4=(.13,.045,.040);D5=(.09,.07,.12);D6=(.14,.12,.09)
HOCH=dict(
 s1=dict(stil='ziegel',Z=54,laeden=[[.5,12.5,dict(art=1,farbe=D2,name='CAFÉ XENON',schrift_=dict(farbe=XENON),tuer=.5,seed=.31,hell=1.25,neonh=.60)],[13.2,17.6,dict(art=2,farbe=D1,name='KIOSK',schrift_=dict(farbe=GELB),tuer=.7,seed=.62)]],
   seitenladen={2:[[.6,8.4,dict(art=1,farbe=D2,name='CAFÉ XENON',schrift_=dict(farbe=XENON),seed=.35,hell=1.25,neonh=.60)],[9.0,11.4,dict(typ='tuer',farbe=(.08,.16,.20))]]},leiter=(2,3.4,8.6),tank=True,klimas=.12),
 s2=dict(stil='streifen',Z=36,laeden=[[.6,17.4,dict(art=1,farbe=(.12,.05,.13),name='KINO KRYPTON',schrift_=dict(farbe=KRYPTON,licht=1.3),tuer=.5,seed=.77,hell=1.3,neonh=.66)]],
   seitenladen={1:[[.5,4.6,dict(typ='wand',bilder=[(.5,2.3,.55,3.25,'kino',1.1),(2.7,3.9,.95,2.75,'helium',.9)])],[5.0,11.4,dict(art=0,farbe=(.10,.06,.05),name='POPCORN',schrift_=dict(farbe=GELB),tuer=.78,seed=.15,neonh=.55)]]},krone=KRYPTON),
 w0=dict(stil='mosaik',Z=47,laeden=[[.4,7.6,dict(art=3,farbe=D1,name='SILBER FOTO',schrift_=dict(farbe=KALT),tuer=.8,seed=.44)]],tank=True),
 l2=dict(stil='ziegelrot',Z=53,laeden=[[.5,8.4,dict(art=2,farbe=D3,name='IOD APOTHEKE',schrift_=dict(farbe=GRUEN),tuer=.5,seed=.51)],[8.9,11.5,dict(typ='tuer',farbe=(.05,.12,.10))]],balkone=((1,0),(3,2)),tank=True),
 l4=dict(stil='glas',Z=14,laeden=[[.4,9.2,dict(art=3,farbe=(.05,.055,.065),name='SILICIUM COMPUTER',schrift_=dict(farbe=XENON),tuer=.25,seed=.23,hell=1.1)],[9.8,13.6,dict(art=3,farbe=(.05,.055,.065),name='CHIPS',schrift_=dict(farbe=TUERKIS),tuer=.5,seed=.29)]],krone=TUERKIS),
 l6=dict(stil='ziegel',Z=18,laeden=[[.5,5.6,dict(art=1,farbe=D4,name='BAR',schrift_=dict(farbe=ROSA),tuer=.7,seed=.83)],[6.2,15.5,dict(art=1,farbe=(.10,.06,.14),name='HOTEL ARGON',schrift_=dict(farbe=ARGON,licht=1.2),tuer=.5,seed=.91,hell=1.2,neonh=.60)]],klimas=.14),
 l3=dict(stil='gruen',Z=31,laeden=[[.5,10.4,dict(art=3,farbe=(.06,.04,.12),name='GALLIUM GAMES',schrift_=dict(farbe=ROSA),tuer=.5,seed=.67,hell=1.1)],[10.9,14.6,dict(typ='tor')]]),
 l5=dict(stil='deko',Z=27,laeden=[[.5,9.6,dict(art=0,farbe=(.03,.06,.16),name='COBALT FARBEN',schrift_=dict(farbe=(.06,.20,1.)),tuer=.75,seed=.38)],[10.1,12.6,dict(typ='tuer',farbe=(.04,.07,.16))]],krone=(.08,.24,1.)),
 e1=dict(stil='ziegelrot',Z=11,laeden=[[.5,9.6,dict(art=1,farbe=D6,name='BÄCKEREI NATRON',schrift_=dict(farbe=NATRIUM),tuer=.5,seed=.12,hell=1.2)],[10.1,13.5,dict(typ='tuer',farbe=(.16,.09,.05))]],balkone=((0,1),(2,3)),tank=True),
 e2=dict(stil='beton',Z=12,laeden=[[.4,11.6,dict(art=5,farbe=(.12,.10,.05),name='KLETTERHALLE MAGNESIUM',schrift_=dict(farbe=WEISS),tuer=.5,seed=.71)]]),
 e3=dict(stil='kacheln',Z=8,laeden=[[.4,13.6,dict(art=0,farbe=(.03,.10,.14),name='TAUCHLADEN SAUERSTOFF',schrift_=dict(farbe=TUERKIS),tuer=.3,seed=.27)]]),
 e4=dict(stil='deko',Z=79,laeden=[[.4,8.8,dict(art=2,farbe=(.05,.045,.04),name='JUWELIER AURUM',schrift_=dict(farbe=GELB),tuer=.5,seed=.55,hell=1.2)],[9.2,11.6,dict(typ='wand',bilder=[(.45,1.95,.6,2.85,'gold',1.)])]],krone=GELB),
 w1=dict(stil='gruen',Z=34,laeden=[[.4,7.0,dict(art=4,farbe=D5,name='FRISEUR SELEN',schrift_=dict(farbe=ROSA),tuer=.75,seed=.48)],[7.5,12.6,dict(art=2,farbe=D3,name='PAPIER',schrift_=dict(farbe=GRUEN),tuer=.5,seed=.41)]]),
 w2=dict(stil='kacheln',Z=20,laeden=[[.4,11.6,dict(art=1,farbe=(.16,.17,.17),name='CALCIUM MILCHBAR',schrift_=dict(farbe=KALT),tuer=.5,seed=.88,hell=1.1)]]),
 nw1=dict(stil='glas',Z=74,laeden=[[.4,13.6,dict(art=0,farbe=(.06,.06,.06),name='WOLFRAM LAMPEN',schrift_=dict(farbe=WARM),tuer=.5,seed=.19,hell=1.4)]],krone=WARM),
 nw2=dict(stil='beton',Z=3,laeden=[[.4,9.0,dict(art=3,farbe=(.13,.04,.05),name='LITHIUM AKKUS',schrift_=dict(farbe=LITHIUM),tuer=.5,seed=.33)],[9.6,13.6,dict(typ='wand',bilder=[(.4,2.1,.55,3.1,'lithium',1.),(2.4,3.6,.8,2.6,'games')])]]),
 ne1=dict(stil='glas',Z=6,laeden=[[.4,11.6,dict(art=5,farbe=(.05,.05,.055),name='CARBON RADSPORT',schrift_=dict(farbe=GRUEN),tuer=.5,seed=.61)]],krone=GRUEN))
FEST_Z={k:v['Z'] for k,v in HOCH.items()};FEST_Z.update(so.ORDNUNG);frei_z=[z for z in range(1,93) if z not in FEST_Z.values()]
rand_an=lambda q:rahmen(q['cx'],BODEN,q['cz'],q['g']).ab(-q['b']/2,0,0)
def haus(n):
    q=plan.HAUS[n];M=teil(n,10+plan.HAEUSER.index(q));v=seitenfrei(q,ALLE)
    with gruppe(M,0,FEST_Z[n]/128):
        if q['typ']=='hochhaus':hochhaus(M,rand_an(q),q['b'],q['t'],q,v,**HOCH[n])
        else:so.BAU[q['typ']](M,rand_an(q),q['b'],q['t'],q,v,teil)
REIHE=sorted(plan.NEBEN,key=lambda q:math.hypot(q['cx'],q['cz']));BLOCK={}       # Nachbarn in Gruppen nach Himmelsrichtung, nahe Reihen getrennt
for nr,q in enumerate(REIHE):BLOCK.setdefault('nb_'+('n' if q['cz']<-50 else 's' if q['cz']>70 else 'o' if q['cx']>0 else 'w')+('w' if q['cx']<-34 else 'o' if q['cx']>34 else 'm')+('2' if q['cz']<-82 or q['cz']>100 else '1'),[]).append(nr);FEST_Z[q['n']]=frei_z[nr]
def block(n):
    M=teil(n,60)
    for nr in BLOCK[n]:
        q=REIHE[nr];M.rng=np.random.default_rng(300+nr)
        with gruppe(M,0,frei_z[nr]/128):nachbar(M,rand_an(q),q['b'],q['t'],q,seitenfrei(q,ALLE),frei_z[nr],nr,nah=abs(q['cx'])<100 and -82<q['cz']<108)
def aufgabe(j):                                   # baut in einem eigenen Prozess ein Haus, eine Gruppe Nachbarn oder ein Stueck Platz
    for x in (T,LAMPEN,SCHEIN,ALLTAG,SCANS,INFO):x.clear()
    INFO.update(rauch=[],flammen=[],scans=dict(g=[],k=[]));haus(j[1]) if j[0]=='h' else block(j[1]) if j[0]=='b' else pz.baue(teil,lambda n:n in j[1],boden);return {k:m.daten() for k,m in T.items() if m.P},LAMPEN,SCHEIN,INFO,ALLTAG,{k:{a:np.concatenate(v) for a,v in q.items()} for k,q in SCANS.items()}
AUF=[('p',(n,)) for n in ('mitte','strassen','feld','bad','salz','bus','truhen') if soll(n)]+([('p',('reklame',))] if soll('l6') or soll('l3') else [])+[('h',q['n']) for q in plan.HAEUSER if soll(q['n'])]+[('b',n) for n in BLOCK if soll('nachbarn')]
with Pool(4) as p:TEILE=p.map(aufgabe,AUF,chunksize=1)
D={};S_={}
for d,la,sc,inf,al,sn in TEILE:
    D.update(d);LAMPEN+=la;SCHEIN+=sc;ALLTAG.update(al)
    for k,v in inf.items():
        if isinstance(v,list):INFO.setdefault(k,[]).extend(v)
        elif k=='scans':[INFO[k][g].extend(w) for g,w in v.items()]
        else:INFO[k]=v
    for k,q in sn.items():S_.setdefault(k,[]).append(q)
if SCHEIN:scheinbogen(teil('schein',99));D['schein']=T['schein'].daten()
# ---------- Alles zusammen ----------
wechsel=lambda k:k.replace('s:','').rstrip('s') if 'vor_' in k or 'nach_' in k else ''
for k,q in S_.items():D['s:'+k]={a:np.concatenate([x[a] for x in q]).astype(np.float32 if a in ('P','N','UV','T') else q[0][a].dtype) for a in ('P','N','UV','T','L','X','I')}
n3={k:len(np.asarray(d['I']).reshape(-1,3)) for k,d in D.items()};print('gebaut',round(time.time()-t0,1),'s; Dreiecke',sum(n3.values()),n3,'Lampen',len(LAMPEN),'davon mit Schein',sum(l['schein']>0 for l in LAMPEN))
if os.environ.get('NETZ'):np.savez(os.environ['NETZ'],**{k+'/'+a:v for k,d in D.items() for a,v in d.items()});sys.exit()        # nur die Netze, ohne Licht (zum Vergleichen)
def bodennetz():
    s=h[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel();I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I
FREI=('schein',);FEST=[(d['P'],d['I']) for k,d in D.items() if k not in FREI and not wechsel(k)]+[bodennetz()]
def rechne(a):
    k,P,N=a;w=wechsel(k[0])
    if w not in rechne.s:rechne.s[w]=pk.szene(FEST+([(d['P'],d['I']) for n,d in D.items() if wechsel(n)==w] if w else []))
    s=rechne.s[w];sicht,gut=pk.himmelsicht(s,P,N,K=10 if SCHNELL else 36);return k,sicht,gut,pk.farblicht(s,P,N,LAMPEN,np.clip(sicht*1.3+.12,0,1))
rechne.s={}
if __name__=='__main__':
    auf=[];w_=2 if SCHNELL else 1;n_=1024//w_
    for k,d in D.items():
        if k in FREI:continue
        P=pk.innen(d['P'],d['I'],N=d['N']);n=len(P);o=np.argsort((P[:,0]//8)*64+(P[:,2]//8),kind='stable') if k[:2]=='nb' else np.arange(n)
        for a in range(0,n,9000):auf.append(((k,a),P[o[a:a+9000]],d['N'][o[a:a+9000]]))
        d['_o']=o
    g=(np.arange(n_)+.5)/(4/w_)-128;X,Z=np.meshgrid(g,g);Hh=cv2.resize(h,(n_,n_),interpolation=cv2.INTER_LINEAR);gx,gz=np.gradient(Hh,.25*w_)[::-1];bn=np.stack([-gx.ravel(),np.ones(n_*n_),-gz.ravel()],1);bn/=np.linalg.norm(bn,axis=1,keepdims=True);bp=np.stack([X.ravel(),Hh.ravel()+.03,Z.ravel()],1)
    b_=16;kach=(np.arange(n_*n_).reshape(n_,n_)).reshape(b_,n_//b_,b_,n_//b_).swapaxes(1,2).reshape(b_*b_,-1)         # Boden in 256 Kacheln: jede braucht nur die Lampen in der Naehe
    for i,z in enumerate(kach):auf.append((('boden',i),bp[z],bn[z]))
    with Pool(4) as p:erg={q[0]:q[1:] for q in p.imap_unordered(rechne,auf,chunksize=1)}
    sA=np.ones(n_*n_,np.float32);sL=np.zeros((n_*n_,6,3),np.float32)
    for (k,a),(x,g_,e) in erg.items():
        if k=='boden':sA[kach[a]]=x;sL[kach[a]]=e
        else:
            d=D[k];m=len(d['P']);o=d['_o'][a:a+9000]
            for q,v,s_,f_ in (('A',x,1,(m,)),('LI',e,0,(m,6,3)),('GUT',g_,1,(m,))):d.setdefault(q,np.full(f_,s_,np.float32))[o]=v
    for k,d in D.items():
        d.pop('_o',None)
        if 'GUT' in d:d['A']=pk.fuellen(d['I'],d['A'],d.pop('GUT'))
        else:d['LI']=np.zeros((len(d['P']),6,3),np.float32)
        if k[:2]=='s:':d['G']=np.zeros(len(d['P']));d['F']=np.zeros(len(d['P']))
    sA=cv2.GaussianBlur(sA.reshape(n_,n_),(3,3),.7);sL=sL.reshape(n_,n_,6,3).transpose(2,0,1,3)
    np.savez_compressed('welt_roh/bodenlicht.npz',sA=sA,sL=sL);pk.bodenbild()
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(lampen=[[*l['p'],round(l['st'],3),*[round(v,3) for v in l['f']],l['g'],l['t'],l['schein']] for l in LAMPEN if l['weich']>0 or l['schein']],ordnung=FEST_Z,**INFO),open('fertig/stadt.json','w'),separators=(',',':'))
    json.dump(dict(leute=orte.LEUTE,foto={},alltag={k:R3(v) for k,v in ALLTAG.items()},truhen=orte.TRUHEN,schilder=orte.SCHILDER,tueren=orte.TUEREN,start=orte.START,gras=[[*plan.GRAS[a],a] for a in 'uk'],selten=orte.SELTEN,blick={}),open('fertig/orte.json','w'))
    print('fertig',round(time.time()-t0,1),'s; Licht max je Gruppe',sL.reshape(6,-1).max(1).round(2),'Mittel',(sL.reshape(6,-1).mean(1)*1000).round(2))
