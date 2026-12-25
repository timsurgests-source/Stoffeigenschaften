# Merkt sich zu jedem Dreieck der Stadt, welche Zeile des Bauprogramms es gebaut hat -> welt_roh/herkunft.npz (nur zum Suchen, siehe deckung.py)
# Aufruf im Arbeitsordner, nach jeder Aenderung am Bauprogramm neu:  ./bl/bin/python bau/pruefung/herkunft.py   (etwa 15 s; stadt.py baut in mehreren Prozessen, die Nummer einer Zeile ist deshalb ihre Pruefsumme)
import sys,os,time,types,zlib,json,glob,numpy as np
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,B)
import netz
t0=time.time();alt,daten=netz.Netz.add,netz.Netz.daten;ORTE={};ZIEL='welt_roh/herkunft_netz.npz'
def neu(s,P,N,UV,I,*a,**k):
    f=sys._getframe(1);w=[];kit=[]
    while f:
        d=os.path.basename(f.f_code.co_filename)
        if d=='netz.py':kit.append(f.f_code.co_name)
        elif d.endswith('.py') and d!='herkunft.py':w.append('%s:%d:%s'%(d[:-3],f.f_lineno,f.f_code.co_name))
        f=f.f_back
    q=(kit[-1] if kit else 'add')+' '+' < '.join(w[:5]);i=zlib.crc32(q.encode())&0x7fffffff;ORTE[i]=q;s.__dict__.setdefault('H',[]).append(np.full(len(np.asarray(I).reshape(-1,3)),i,np.int32));return alt(s,P,N,UV,I,*a,**k)
def mit(s):
    json.dump(ORTE,open('welt_roh/herkunft_%d.json'%os.getpid(),'w'));return dict(daten(s),H=np.concatenate(s.H) if s.__dict__.get('H') else np.zeros(0,np.int32))
netz.Netz.add=neu;netz.Netz.daten=mit;os.environ['NETZ']=ZIEL
m=types.ModuleType('stadt');m.__file__=B+'/stadt.py';sys.modules['stadt']=m         # damit die Bauprozesse die Funktion aufgabe finden, ohne stadt.py noch einmal zu starten
try:exec(compile(open(m.__file__).read(),m.__file__,'exec'),m.__dict__)
except SystemExit:pass
A={}
for f in glob.glob('welt_roh/herkunft_*.json'):A.update({int(k):v for k,v in json.load(open(f)).items()});os.remove(f)
Z=np.load(ZIEL);nr=np.array(sorted(A));T={k[:-2]:np.searchsorted(nr,Z[k]) for k in Z.files if k.endswith('/H')};os.remove(ZIEL)
np.savez('welt_roh/herkunft.npz',orte=np.array([A[i] for i in nr]),**{'t_'+k:v for k,v in T.items()});print('%d Bauzeilen, %d Teile, %.0f s'%(len(nr),len(T),time.time()-t0))
