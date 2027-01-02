# Merkt sich zu jedem Dreieck der Stadt, welche Zeile des Bauprogramms es gebaut hat -> welt_roh/herkunft.npz (nur zum Suchen, siehe deckung.py)
# Aufruf im Arbeitsordner, nach jeder Aenderung am Bauprogramm neu:  SCHNELL=1 ./bl/bin/python bau/pruefung/herkunft.py   (etwa 35 s)
import sys,os,time,numpy as np
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,B)
import netz
t0=time.time();alt=netz.Netz.add;ORTE={}
def neu(s,P,N,UV,I,*a,**k):
    f=sys._getframe(1);w=[];kit=[]
    while f:
        d=os.path.basename(f.f_code.co_filename)
        if d=='netz.py':kit.append(f.f_code.co_name)
        elif d.endswith('.py') and d!='herkunft.py':w.append('%s:%d:%s'%(d[:-3],f.f_lineno,f.f_code.co_name))
        f=f.f_back
    i=ORTE.setdefault((kit[-1] if kit else 'add')+' '+' < '.join(w[:5]),len(ORTE));alt(s,P,N,UV,I,*a,**k);auf(s,i)
def auf(s,i=None):                                                                        # ein Eintrag je Stueck; was kleines.py stelle() fertig einsetzt, geht nicht durch add
    H=s.__dict__.setdefault('H',[])
    while len(H)<len(s.I):H.append(np.full(len(np.asarray(s.I[len(H)]).reshape(-1,3)),i if i is not None and len(H)==len(s.I)-1 else ORTE.setdefault('stelle in kleines.py',len(ORTE)),np.int32))
netz.Netz.add=neu
q=open(B+'/stadt.py').read();g={'__name__':'stadt','__file__':B+'/stadt.py'};exec(compile(q[:q.index('\nD={k:m.daten()')],B+'/stadt.py','exec'),g)
T=g['T'];[auf(m) for m in T.values()];np.savez('welt_roh/herkunft.npz',orte=np.array(sorted(ORTE,key=ORTE.get)),**{'t_'+k:np.concatenate(m.H) for k,m in T.items()});print('%d Bauzeilen, %d Teile, %.0f s'%(len(ORTE),len(T),time.time()-t0))
