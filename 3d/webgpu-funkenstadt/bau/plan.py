# Lageplan "Funkenstadt zur blauen Stunde" (Meter; x = Osten, z = Sueden, y = oben). Die Mitte ist der Funkenturm auf dem Marktplatz
import math
BODEN=3.0                        # Hoehe der Stadt
WASSER=1.55                      # Wasserspiegel in Kanal und Teich
TURM=(0.,1.)
KANAL=dict(x0=-40.,x1=-32.,z0=-131.,z1=24.,zw=46.)      # senkrechte Ufermauern; die Westmauer reicht am Teich weiter bis zw
TEICH=[(-40,20),(-32,20),(-31.5,24),(-27,28),(-20.5,34),(-17,43),(-18.5,53),(-26,60),(-34,60.5),(-39.5,56),(-40,47)]
BRUECKE=dict(z0=-3.,z1=5.);STEG=dict(z0=24.6,z1=27.2)    # Hauptbruecke in der Achse der Voltastrasse, Eisensteg am Teich
MARKT=(-32.,25.,-20.,22.)
VIADUKT=dict(z0=-62.,z1=-57.,h=8.6,teil=10.4)            # Bahnviadukt am Nordrand
# Haeuser: Mitte der Front (cx,cz), Blickrichtung g (0 = Westen, 90 = Sueden, 180 = Osten, 270 = Norden), Breite b, Tiefe t
HAEUSER=[
 dict(n='labor',typ='labor',cx=-16.,cz=-20.,g=90,b=18.,t=13.),
 dict(n='rathaus',typ='rathaus',cx=11.,cz=-20.,g=90,b=24.,t=15.),
 dict(n='baeckerei',typ='baeckerei',cx=-47.,cz=-26.5,g=180,b=13.,t=12.),
 dict(n='kueche',typ='kueche',cx=-47.,cz=-40.5,g=180,b=11.,t=9.),
 dict(n='schmiede',typ='schmiede',cx=-47.,cz=14.,g=180,b=14.,t=12.),
 dict(n='eisdiele',typ='eisdiele',cx=-47.,cz=38.,g=180,b=12.,t=9.),
 dict(n='batterie',typ='batterie',cx=53.,cz=-6.,g=90,b=22.,t=14.),
 dict(n='feuerwerk',typ='feuerwerk',cx=46.,cz=39.,g=0,b=18.,t=13.),
 dict(n='kino',typ='kino',cx=25.,cz=13.,g=0,b=12.,t=14.),
 dict(n='ne1',typ='stadthaus',cx=25.,cz=-16.,g=0,b=8.,t=12.),
 dict(n='ne2',typ='stadthaus',cx=25.,cz=-8.5,g=0,b=7.,t=12.),
 dict(n='s1',typ='stadthaus',cx=-20.,cz=22.,g=270,b=8.,t=11.),
 dict(n='s2',typ='stadthaus',cx=-12.,cz=22.,g=270,b=8.,t=11.),
 dict(n='s3',typ='stadthaus',cx=13.5,cz=22.,g=270,b=11.,t=11.),
 dict(n='w1',typ='stadthaus',cx=-47.,cz=-10.5,g=180,b=11.,t=11.),
 dict(n='w2',typ='stadthaus',cx=-47.,cz=25.5,g=180,b=8.,t=11.),
 dict(n='e1',typ='stadthaus',cx=50.,cz=7.5,g=270,b=13.,t=11.),
]
NEBEN=[                                          # Nachbarhaeuser ohne Aufgabe: machen aus der Mitte eine Stadt
 dict(n='o1',typ='stadthaus',cx=91.,cz=-6.2,g=90,b=12.,t=11.),dict(n='o2',typ='stadthaus',cx=103.5,cz=-6.2,g=90,b=13.,t=11.),dict(n='o3',typ='stadthaus',cx=116.,cz=-6.2,g=90,b=12.,t=11.),
 dict(n='o4',typ='stadthaus',cx=107.,cz=8.2,g=270,b=13.,t=11.),dict(n='o5',typ='stadthaus',cx=119.5,cz=8.2,g=270,b=12.,t=11.),
 dict(n='nw1',typ='stadthaus',cx=-66.,cz=-40.5,g=180,b=13.,t=11.),dict(n='n1',typ='stadthaus',cx=31.,cz=-34.5,g=270,b=11.,t=11.),
]
def rechteck(q,r=0.):                            # Grundriss als (x0,x1,z0,z1)
    s,c=round(math.sin(math.radians(q['g']))),round(math.cos(math.radians(q['g'])));w=(-c,s);x,z=q['cx'],q['cz'];b,t=q['b']/2,q['t']
    xs=(x-t*w[0],x) if w[0] else (x-b,x+b);zs=(z-t*w[1],z) if w[1] else (z-b,z+b);return min(xs)-r,max(xs)+r,min(zs)-r,max(zs)+r
HAUS={q['n']:q for q in HAEUSER+NEBEN}
PARK=dict(x0=-15.,x1=30.,z0=35.,z1=72.);PAVILLON=(0.,54.)
GRILL=(37.,53.);SPORT=dict(x0=-14.,x1=28.,z0=78.,z1=106.);TESTFELD=dict(x0=66.,x1=106.,z0=34.,z1=68.)
GARTEN=dict(x0=-96.,x1=-68.,z0=-32.,z1=-8.);UMSPANN=dict(x0=67.,x1=81.,z0=-21.,z1=-7.);PARKPLATZ=dict(x0=74.,x1=98.,z0=10.5,z1=27.)
HALTE=dict(x=61.5,z=8.6);BUS=dict(x=58.5,z=4.6)
HOHES_GRAS=[(64.,93.,30.,21.),(-88.,40.,24.,25.)]        # zwei Gebiete fuer die Stoffmon: Funkenfeld und Morgenwiese (Mitte, Halbachsen)
KRAFTWERK=(470.,-6.);GUETERHOF=dict(x0=46.,x1=80.,z0=-53.,z1=-25.)
# Wege: Art, Mittellinie, halbe Breite
WEGE=[
 ('kies',[(0,33),(0,47)],2.1),('kies',[(7.6*math.cos(a*math.pi/12),54+7.6*math.sin(a*math.pi/12)) for a in range(25)],1.5),('kies',[(0,61.5),(-.5,70),(0,78)],1.8),
 ('kies',[(7.6,54),(17,52.5),(27,52.5),(37,53)],1.4),('kies',[(37,53),(42,50.5),(44,47)],1.4),
 ('kies',[(-5.6,49),(-11,46),(-13.6,50),(-13.4,58),(-20,64.6),(-30,65.6),(-40,62),(-44.5,54),(-44.5,45)],1.3),
 ('kies',[(1,38),(14,37),(24,34)],1.3),
 ('weg',[(0,74),(18,74.5),(32,76),(40,82),(52,88)],1.2),('weg',[(52,88),(66,90),(82,96)],.8),
 ('weg',[(-59,1),(-66,4),(-72,14),(-78,26)],1.5),('weg',[(-78,26),(-86,40),(-96,52)],.8),('kies',[(-66,3),(-70,-4),(-74,-10),(-82,-19.5)],1.3),
 ('weg',[(-44.5,47),(-54,50),(-66,49),(-76,44)],1.1),
 ('weg',[(59,50),(66,51.5),(74,52)],1.3),
]
STRASSEN=[                                       # Reihenpflaster (4) und Asphalt (3)
 ('strasse',[(-43.6,-56),(-43.6,46)],3.7),('strasse',[(-64,1),(-40,1)],4.2),('strasse',[(23.4,20),(24.5,27),(31,34),(44,39)],3.1),('strasse',[(-4,-20),(-4,-48)],3.0),
 ('strasse',[(-31,-47.5),(40,-47.5)],5.5),('strasse',[(39.6,-50),(39.6,40)],2.6),
 ('asphalt',[(25,1),(131,1)],4.0),
]
