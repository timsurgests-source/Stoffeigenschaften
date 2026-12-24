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

# Baeume und Buesche von Hand: (Art, x, z, Groesse)
BAEUME=[('linde1',-19.6,-12.6,.95),('linde0',-27.6,-11.8,.80),('linde2',-13.0,13.2,.88),('linde0',12.6,14.4,.86),('linde1',19.4,-13.0,.80),('linde2',-6.2,23.8,.84),('linde0',6.2,23.8,.86),('linde1',-6.2,31.4,.90),('linde2',6.2,31.4,.88),
 ('linde0',-41.4,-43.8,.72),('linde2',-41.4,-28.6,.74),('linde1',-41.4,-17.6,.70),('linde0',-41.4,14.8,.72),('linde2',-41.4,28.0,.74),('linde1',-29.2,-27.0,.74),('linde0',-29.2,-39.8,.80),
 ('linde1',-20.5,-36.8,.95),('linde2',-10.8,-36.9,.90),('linde0',4.6,-38.2,.90),('linde1',18.5,-38.2,.95),('linde0',-29.4,-52.8,.85),('linde2',44.6,-37.6,.9),('linde1',44.8,-19.6,.75),
 ('linde0',59.4,16.4,.95),('linde2',65.4,17.4,1.05),('linde1',70.6,17.6,.9),('linde0',51.4,22.6,1.0),('linde2',46.0,24.8,.85),('linde1',74.6,31.4,.95),('linde0',84.4,30.8,1.0),('linde2',94.2,30.6,.9),('linde1',62.4,28.6,1.1),('linde0',101.6,24.2,1.0),('linde2',109.6,24.6,1.05),('linde1',86.2,-15.4,.9),('linde0',100.8,-22.4,1.05),('linde2',112.4,-22.0,1.0),
 ('linde0',-13.4,45.4,1.0),('linde1',13.8,41.4,1.05),('linde2',14.2,60.8,1.0),('linde0',-12.8,63.8,1.05),('linde1',22.4,43.6,.95),('linde2',28.6,57.6,1.0),('linde0',24.6,64.4,1.1),('linde1',-5.8,69.8,.95),('linde2',7.4,69.4,1.0),('linde1',-13.8,36.4,.95),('linde0',31.8,41.0,.9),('linde2',44.8,59.4,1.05),('linde1',35.4,66.4,1.1),('linde0',51.6,53.6,.95),('linde2',40.6,45.6,.8),
 ('linde2',-46.2,61.4,1.0),('linde0',-39.4,68.6,1.1),('linde1',-23.6,72.0,1.0),('linde2',-14.8,54.2,.85),('linde0',-50.2,52.4,.95),('linde1',-60.4,24.6,1.05),('linde2',-64.4,16.4,.95),('linde0',-59.6,-11.4,.9),('linde1',-63.6,-22.4,.85),('linde2',-100.4,-20.6,1.1),('linde0',-99.2,-6.4,1.0),('linde1',-83.6,-38.4,1.05),('linde2',-74.4,-38.6,.95),('linde1',-68.4,5.4,.9),
 ('linde0',-22.6,81.0,1.05),('linde1',-23.4,95.6,1.1),('linde2',36.4,92.4,1.05),('linde0',37.4,79.8,1.0),('linde1',62.6,37.0,.95),('linde2',60.4,61.6,1.0),
 ('kiefer0',-44.6,-69.6,1.0),('kiefer1',-24.6,-70.4,1.05),('kiefer0',12.6,-70.6,.95),('kiefer1',14.4,-88.4,1.1),('kiefer0',52.4,-74.6,1.0),('kiefer1',-79.4,-70.2,1.05),('linde0',-92.6,-68.6,1.0),('linde1',100.4,-66.4,1.05),('linde2',103.4,-44.6,1.1),('linde0',92.6,-34.6,1.0)]
BUESCHE=[('busch0',-28.4,29.6,1.1),('bluete',-22.4,32.4,1.0),('busch0',-17.6,28.8,1.2),('bluete',-7.2,37.8,1.1),('busch0',7.6,37.4,1.1),('bluete',20.6,37.0,1.2),('busch0',30.6,35.4,1.1),('bluete',36.4,30.4,1.0),('busch0',30.4,23.2,1.2),('bluete',33.6,21.4,1.1),('busch0',34.6,25.6,1.0),('busch1',27.4,-37.0,.8) ,('busch0',61.4,12.8,.9),('bluete',63.4,12.6,.9),('busch0',55.0,20.8,1.1),
 ('busch0',-60.6,8.4,1.0),('busch0',-62.4,20.6,1.2),('bluete',-60.8,31.4,1.1),('busch0',-59.4,35.0,1.0),('busch0',-61.6,44.4,1.1),('bluete',-49.8,47.6,1.0),('busch0',-65.4,-10.4,1.0),('bluete',-65.0,-17.0,1.1),('busch0',-64.8,-27.4,1.1),('busch0',-98.0,-13.6,1.1),('bluete',-97.6,-25.4,1.0),('busch0',-88.4,-34.6,1.2),
 ('bluete',18.4,48.2,1.1),('busch0',-18.8,60.0,1.0),('busch0',15.6,66.0,1.1),('bluete',-9.6,72.4,1.0),('busch0',12.4,73.0,1.0),('busch0',44.0,51.2,1.0),('bluete',33.4,57.8,1.0),('busch0',49.2,35.4 +13.4,1.1),('busch0',64.4,-23.2,.9),('busch0',84.6,-9.0,.9),('busch0',83.6,-19.6,1.1),('busch0',73.4,9.4 +11.4,1.0),('bluete',72.0,24.4,1.1)]
