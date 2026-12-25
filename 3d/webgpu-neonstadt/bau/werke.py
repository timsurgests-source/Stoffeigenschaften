# Wandlampe und Fabrikschlot
from bauten import *
DUNKELBLAU=(.075,.115,.24)
# ---------- Lampen ----------
def wandlampe(M,p,w,extra=STROMGLAS,s=1.):         # Schwanenhals mit Emailleschirm; p an der Wand, w = nach aussen
    p=np.asarray(p,float);w=np.asarray(w,float);e=(.32,.36,.40);M.dreh(p,[(.10*s,0),(.10*s,.03),(.05*s,.05)],10,'eisen',e,achse=w);M.rohr([p,p+w*.22*s+v3(0,.20*s,0),p+w*.52*s+v3(0,.26*s,0),p+w*.70*s+v3(0,.12*s,0),p+w*.72*s+v3(0,.0,0)],.018*s,'eisen',e,n=5);o=p+w*.72*s-v3(0,.20*s,0);M.dreh(o,[(.23*s,0),(.235*s,.025*s),(.15*s,.10*s),(.06*s,.16*s),(.05*s,.22*s),(0,.23*s)],14,'lack',(.10,.30,.32));M.dreh(o,[(.225*s,.004),(.14*s,.09*s),(.03,.13*s)][::-1],14,'putz',(1.6,1.5,1.3));M.dreh(o+v3(0,.0,0),[(0,-.045*s),(.05*s,-.02*s),(.06*s,.04*s)],8,'putz',(1.7,1.5,1.1),extra=extra);return [round(float(v),3) for v in o-v3(0,.06*s,0)]
# ---------- Fabrikkulisse und Kraftwerk ----------
def fabrikschlot(M,x,y,z,h,r=1.5,rot=False):
    o=v3(x,y,z);p=[(r*1.35,-.5),(r*1.35,2.2),(r*1.18,2.5),(r*.72,h-1.6),(r*.86,h-1.2),(r*.86,h-.6),(r*.74,h-.4),(r*.74,h)];M.dreh(o,p,18,'ziegel',(.80,.74,.74),umf=9.);hs_=[round(x,2),round(y+h+.4,2),round(z,2),round(r*1.2,2)]
    for i in range(3):q=h*(.45+.16*i);rr=r*1.18+(r*.72-r*1.18)*(q-2.5)/(h-4.1);M.dreh(o+v3(0,q,0),[(rr+.0,-.08),(rr+.07,-.08),(rr+.07,.08),(rr,.08)],18,'eisen',(.7,.7,.75))
    M.dreh(o+v3(0,h-.05,0),[(r*.74,0),(r*.5,-.4)],18,'eisen',(.25,.25,.25));return hs_
