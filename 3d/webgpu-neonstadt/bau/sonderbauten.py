# Besondere Haeuser (Platzhalter)
from hochhaus import *
ORDNUNG=dict(elementarium=1,archiv=2,leuchtwerk=10,saline=17,elementlabor=19,atomschmiede=26,elektroladen=29,rohstoffamt=60,kernlabor=88,turm=92)
def klotz(M,B,b,t,q,v,teil):hochhaus(M,B,b,t,q,v,stil='beton',Z=ORDNUNG[q['n']])
BAU={k:klotz for k in ('elementarium','elementlabor','archiv','leuchtwerk','elektroladen','atomschmiede','kernlabor','rohstoffamt','saline')}
