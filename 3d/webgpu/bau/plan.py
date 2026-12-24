# Lageplan der Probewelt "Salzhafen im Abendlicht" (Meter; x = Osten, z = Sueden, y = oben, Meer liegt im Westen)
import math
KAI=1.8                          # Hoehe Kaikante ueber dem Wasser
KAI_Z=(-48.,44.);KAI_X1=17.      # Kai von x=0 bis zur Hausfront
PIER=dict(x0=0.,x1=-46.,z=10.,b=3.6,h=1.75)
SCHIFF=dict(x=-23.,z=2.9)
# Haeuser: typ, z0, z1 (Front an x), Tiefe, Hoehe Traufe, Farbe ...
HAEUSER=[
 dict(n='hafenamt',typ='speicher',x=17,z0=-44.0,z1=-35.6,t=13,tr=7.6,gi=6.4,st='ziegel',giebel='treppe',uhr=1),
 dict(n='speicher1',typ='speicher',x=17,z0=-35.6,z1=-28.4,t=15,tr=8.6,gi=6.0,st='ziegel2',giebel='treppe'),
 dict(n='speicher2',typ='speicher',x=17,z0=-28.4,z1=-20.4,t=15,tr=9.8,gi=6.8,st='ziegel',giebel='volute'),
 dict(n='speicher3',typ='speicher',x=17,z0=-20.4,z1=-13.2,t=14,tr=8.2,gi=6.0,st='ziegel2',giebel='treppe'),
 dict(n='fach1',typ='fachwerk',x=17,z0=-8.6,z1=-0.4,t=12,tr=6.6,gi=5.4,st='putz',farbe=(.86,.76,.56)),
 dict(n='putz1',typ='speicher',x=17,z0=-0.4,z1=6.8,t=13,tr=7.8,gi=5.6,st='putz',giebel='volute',farbe=(.80,.60,.50),schild=1,dachton=(1.75,.86,.42)),   # das Trennlabor: Haus mit dem orangen Dach
 dict(n='speicher4',typ='speicher',x=17,z0=6.8,z1=15.0,t=15,tr=9.2,gi=6.6,st='ziegel',giebel='treppe'),
 dict(n='fach2',typ='fachwerk',x=17,z0=15.0,z1=22.4,t=12,tr=6.2,gi=5.0,st='putz',farbe=(.88,.85,.76)),
 dict(n='kate1',typ='kate',x=20,z0=29.6,z1=41.0,t=8.5,tr=2.7,gi=4.9,st='putz',farbe=(.92,.90,.84)),
]
HINTEN=[ # zweite Reihe: Mitte, Drehung (Front zeigt nach -x bei 0)
 dict(n='h1',typ='fachwerk',cx=46,cz=-34,dreh=8,b=8,t=11,tr=6.2,gi=5.0,farbe=(.80,.66,.44)),
 dict(n='h2',typ='speicher',cx=47,cz=-20,dreh=-4,b=8,t=12,tr=7.2,gi=5.4,st='ziegel2',giebel='treppe'),
 dict(n='h3',typ='kate',cx=45,cz=-2,dreh=5,b=11,t=8.5,tr=2.8,gi=4.8,farbe=(.86,.84,.80)),
 dict(n='h4',typ='fachwerk',cx=47,cz=13,dreh=-9,b=8.5,t=11,tr=6.0,gi=5.0,farbe=(.84,.80,.70)),
 dict(n='h5',typ='kate',cx=44,cz=29,dreh=12,b=11,t=8.5,tr=2.7,gi=4.8,farbe=(.72,.80,.84)),
]
SIEDEREI=dict(x0=22.,x1=38.,z0=50.,z1=60.)
KRAN=dict(x=7.2,z=-14.)
KIRCHE=dict(x=72.,z=-26.,front=57.5)            # Portal zeigt nach Westen
LEUCHTTURM=dict(x=-30.,z=-97.)
GRADIER=dict(x=94.,z0=56.,z1=100.)
SALINE=dict(x0=36.,z0=66.,nx=4,nz=4,bx=12.0,bz=9.4,damm=1.5,h=1.55)
# Ausbau zum vollstaendigen Spiel
HERD=(11.4,12.2);BRUNNEN=(32.4,-6.2);BUS=dict(x=26.1,z=27.35);ANKER=(15.4,85.6)
TAFELN=[(34.4,71.6,-90,'SALINE','sonne'),(87.0,67.4,-45,'GRADIERWERK','wind'),(21.25,58.4,0,'SIEDEHAUS','feuer')]
KAP=[(4,-48),(-6,-56),(-20,-64),(-38,-72),(-52,-84),(-58,-98),(-54,-114),(-44,-131)]  # Kante der Landzunge
def entlang(X,Z):                                # je Punkt: Meter entlang der Kante (KAP) und Abstand davon, zum Meer hin positiv
    import numpy as np
    d=np.full(X.shape,1e9);m=np.zeros(X.shape);s=0.
    for (ax,az),(bx,bz) in zip(KAP,KAP[1:]):
        l=np.hypot(bx-ax,bz-az);u,w=(bx-ax)/l,(bz-az)/l;t=np.clip((X-ax)*u+(Z-az)*w,0,l);e=np.hypot(X-ax-t*u,Z-az-t*w);n=e<abs(d);d=np.where(n,e*np.where((X-ax)*w-(Z-az)*u>0,1,-1),d);m=np.where(n,s+t,m);s+=l
    return m,d
WEGE=[ # Mittellinie, halbe Breite
 ([(17,-10.9),(26,-10.9),(36,-11),(38,-4),(37.5,12),(37,26),(30,46),(30,62),(33.5,66)],1.9),
 ([(17,26),(26,27),(37,26)],2.2),
 ([(33.5,62),(33.5,104)],1.3),([(33.5,64.6),(90,64.6)],1.4),([(88.5,56),(88.5,103)],1.9),
 ([(10,-46),(11,-54),(4,-62),(-4,-70),(-12,-80),(-22,-90),(-30,-97)],1.7),
 ([(36,-11),(47,-12.5),(52,-25),(57,-26)],1.6),([(8,44),(6,52),(2,64),(-4,80)],1.6),
]
