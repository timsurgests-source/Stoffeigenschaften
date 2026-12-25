# Lageplan "Neonstadt, Nacht nach dem Regen" (Meter; x = Osten, z = Sueden, y = oben). Die Mitte ist der Platz vor der grossen Tafel, vier Achsen enden an einem Blickfang
import math,random
BODEN=3.0                        # Hoehe der Stadt; alles Feste ist genau eben, sonst stimmt die Spiegelung im nassen Boden nicht
PLATZ=(-26.,26.,-24.,24.);BECKEN=(-13.,13.,-16.5,-9.5)       # x0,x1,z0,z1; flaches Spiegelbecken vor der Tafel
def _h(n,typ,cx,cz,g,b,t,h,**k):return dict(n=n,typ=typ,cx=float(cx),cz=float(cz),g=g,b=float(b),t=float(t),h=float(h),**k)
# Haeuser: Mitte der Front (cx,cz), Blickrichtung g (0 = Westen, 90 = Sueden, 180 = Osten, 270 = Norden), Breite b, Tiefe t, Hoehe h
HAEUSER=[
 _h('elementarium','elementarium',0,-24,90,40,22,26),_h('elementlabor','elementlabor',26,-10,0,18,14,16),_h('archiv','archiv',26,15.5,0,17,13,18),_h('leuchtwerk','leuchtwerk',-26,-10,180,18,15,16),
 _h('elektroladen','elektroladen',-26,12,180,10,10,14),_h('atomschmiede','atomschmiede',74,3,0,22,18,14),_h('kernlabor','kernlabor',62,-38,90,20,16,12),_h('rohstoffamt','rohstoffamt',7,45,0,18,15,24),_h('saline','saline',-60,-2,90,18,13,11),
 _h('s1','hochhaus',-17,24,270,18,12,30),_h('s2','hochhaus',17,24,270,18,12,34),_h('w0','hochhaus',-26,21,180,8,10,24),_h('l2','hochhaus',-7,42,180,12,12,28),_h('l4','hochhaus',-7,63,180,14,12,36),_h('l6','hochhaus',-7,78,180,16,12,26),
 _h('l3','hochhaus',7,67,0,15,13,30),_h('l5','hochhaus',7,81,0,13,13,38),_h('e1','hochhaus',49,-1,90,14,12,30),_h('e2','hochhaus',64,-1,90,12,12,22),_h('e3','hochhaus',48,7,270,14,12,26),_h('e4','hochhaus',66,7,270,12,12,32),
 _h('w1','hochhaus',-46,7,270,13,11,24),_h('w2','hochhaus',-61,7,270,12,11,18),_h('nw1','hochhaus',-42,-28,90,14,12,36),_h('ne1','hochhaus',42,-34,90,12,12,40),_h('nw2','hochhaus',-60,-30,90,14,12,26),
]
TAFEL=dict(x=0.,z=-24.,b=32.,y0=7.5,y1=24.5)                 # an der Front des Elementariums ueber dem Eingang
TURM=dict(x0=-8.,x1=8.,z0=-46.,z1=-32.,h=60.)                # der Turm dahinter
FLAMMEN=[(23.4,-17.,'Li'),(23.4,-10.,'Na'),(23.4,-3.,'K')]   # Flammenschalen vor dem Elementlabor
ATOM=dict(x=83.,z=3.,r=9.,y=24.)                             # Atommodell ueber der Atomschmiede
_NEBEN=[                                                     # Nachbarhaeuser ohne Aufgabe: x0,x1,z0,z1,Hoehe
 (-72,-57,-73,-58,38),(-54,-39,-73,-58,54),(-36,-22,-73,-58,36),(-18,-2,-73,-58,37),(0,15,-73,-58,52),(18,32,-73,-58,50),(36,50,-73,-58,35),(-92,-78,-101,-83,67),(-72,-57,-101,-83,44),
 (-52,-38,-101,-83,45),(-32,-16,-101,-83,67),(-12,2,-101,-83,76),(8,22,-101,-83,54),(28,44,-101,-83,80),(48,64,-101,-83,43),(68,84,-101,-83,77),(88,103,-101,-83,43),(-112,-98,-128,-110,52),
 (-92,-76,-128,-110,58),(-72,-57,-128,-110,76),(-52,-38,-128,-110,84),(-32,-18,-128,-110,86),(-12,3,-128,-110,85),(8,24,-128,-110,61),(28,42,-128,-110,87),(48,64,-128,-110,90),
 (68,82,-128,-110,73),(88,102,-128,-110,85),(108,124,-128,-110,54),(-124,-108,104,118,21),(-106,-90,104,118,26),(-88,-73,104,118,41),(-70,-54,104,118,33),(-52,-37,104,118,34),
 (-34,-18,104,118,34),(-16,-1,104,118,29),(2,16,104,118,25),(20,36,104,118,27),(38,52,104,118,38),(56,71,104,118,36),(74,89,104,118,30),(92,108,104,118,34),(110,125,104,118,39),
 (-124,-110,76,89,17),(-106,-90,76,89,22),(-88,-74,76,89,28),(52,67,76,89,22),(70,85,76,89,31),(88,102,76,89,20),(106,122,76,89,28),(104,120,-74,-59,45),(104,120,-52,-37,46),
 (104,120,-8,7,55),(104,120,10,25,53),(104,120,28,43,28),(104,120,46,61,29),(-122,-108,-64,-49,24),(-104,-90,-64,-49,31),(-86,-72,-64,-49,38),(-122,-108,36,51,37),(-104,-90,36,51,18),
 (-86,-72,30,45,17),(-122,-108,55,70,39),(-104,-90,55,70,38),(-86,-72,52,67,25),
]
def _block(i,q):
    x0,x1,z0,z1,h=q;mx,mz=(x0+x1)/2,(z0+z1)/2;g=270 if mz>100 else 90 if mz>70 or (mz<-50 and not (abs(mx)>=100 and mz>-80)) else 0 if mx>0 else 180
    return _h(f'b{i}','block',mx if g in (90,270) else x0 if g==0 else x1,mz if g in (0,180) else z1 if g==90 else z0,g,(x1-x0) if g in (90,270) else (z1-z0),(z1-z0) if g in (90,270) else (x1-x0),h)
NEBEN=[_block(i,q) for i,q in enumerate(_NEBEN)]
def rechteck(q,r=0.):                            # Grundriss als (x0,x1,z0,z1)
    s,c=round(math.sin(math.radians(q['g']))),round(math.cos(math.radians(q['g'])));w=(-c,s);x,z=q['cx'],q['cz'];b,t=q['b']/2,q['t']
    xs=(x-t*w[0],x) if w[0] else (x-b,x+b);zs=(z-t*w[1],z) if w[1] else (z-b,z+b);return min(xs)-r,max(xs)+r,min(zs)-r,max(zs)+r
HAUS={q['n']:q for q in HAEUSER+NEBEN}
SALZBERG=dict(x=-98.,z=-1.,r=24.,h=19.);HOEHLE=dict(x=-96.,z=-1.,rx=15.5,rz=11.5,h=8.5,tor=(-73.,2.))      # weisser Salzberg mit Salzhoehle zum Hineingehen, der Gang liegt in der Achse der Weststrasse
SCHWIMMBAD=(-64.,-26.,43.,70.);POOL=(-57.,-32.,50.,62.)
GRAS=dict(u=(58.,51.,27.,19.),k=(-96.,-1.,14.,10.));HOHES_GRAS=[GRAS['u']]                                 # Gebiete der Stoffmon (Mitte, Halbachsen); in der Hoehle wachsen Salzkristalle statt Gras
HALTE=dict(x=12.,z=90.);BUS=dict(x=5.,z=94.)
LATERNEN=[(-5.6,30.+9*i,0) for i in range(7)]+[(5.6,34.5+9*i,180) for i in range(7)]                        # Natriumlaternen der Lichterstrasse (Richtung des Arms: 0 = nach Osten)
# Strassen: Art, Mittellinie, halbe Breite. Die erste ist die Lichterstrasse
STRASSEN=[
 ('asphalt',[(0,24),(0,92)],4.1),('asphalt',[(26,3),(74,3)],2.6),('asphalt',[(-26,3),(-74,3)],2.6),('asphalt',[(-140,97),(140,97)],5.5),('asphalt',[(-23.4,-26),(-23.4,-50),(23.4,-50),(23.4,-26)],2.2),
 ('asphalt',[(26,-29.4),(52,-29),(68,-25.6),(72,-19),(72,-1)],1.9),('asphalt',[(-24,-24.6),(-46,-23),(-46,0)],2.2),
 ('asphalt',[(-140,-78.5),(140,-78.5)],4.),('asphalt',[(-140,-105.5),(140,-105.5)],4.),
]
# Wege durch die Parks: Art, Mittellinie, halbe Breite
WEGE=[
 ('sechseck',[(-7,52),(-27,52)],2.),('sechseck',[(7,57.2),(22,57),(34,54)],2.),('sechseck',[(57.5,7),(57.5,20),(58,32)],1.8),('kies',[(-29,71),(-29,92)],1.5),('kies',[(84,50),(95,32),(96.5,-8),(100,-19)],1.5),('sechseck',[(62,-28),(62,-38)],1.8),
 ('kies',[(46,72),(36,84),(30,93)],1.5),('kies',[(34,54),(42,57),(50,55),(58,51),(66,52),(76,54),(84,50)],1.1),('kies',[(58,32),(57,42),(58,51),(56,62),(46,72)],1.1),('kies',[(-29,74),(-44,76),(-58,75.5)],1.2),
 ('kies',[(-46,-22),(-51,-38),(-60,-47),(-70,-46.5)],1.2),('kies',[(100,-19),(92,-30),(80,-34),(66,-33)],1.3),
]
PARKS=[(24.,101.5,24.5,74.),(75.,101.5,12.5,24.5),(50.,101.5,-56.,-21.),(-90.,-29.,-56.,-43.5),(-90.,-69.,-43.6,-28.),(-52.,-50.,-43.6,-28.),(-128.,-67.,30.,90.),(-66.,-21.5,71.5,90.),(93.5,102.5,-21.,12.5),(22.,51.,74.,90.),(-128.,-86.,-48.,-30.)]   # Gruenflaechen
BEETE=[(-24.6,-19.6,-22.6,-20.4),(19.6,24.6,-22.6,-20.4)]                                                   # Pflanzbeete an der Tafelwand
def _abstand(x,z,p):
    d=1e9
    for (ax,az),(bx,bz) in zip(p,p[1:]):vx,vz=bx-ax,bz-az;t=max(0,min(1,((x-ax)*vx+(z-az)*vz)/(vx*vx+vz*vz)));d=min(d,math.hypot(x-ax-t*vx,z-az-t*vz))
    return d
def _streu(seed,arten,n,haus,weg_,eng,gr,meide=()):                   # Pflanzen locker in den Parks verteilen: Abstand zu Haeusern, Wegen und zueinander
    r=random.Random(seed);aus=[];mitte=lambda x,z:math.hypot((x-GRAS['u'][0])/(GRAS['u'][2]+2),(z-GRAS['u'][1])/(GRAS['u'][3]+2))<1
    for _ in range(n*90):
        if len(aus)>=n:break
        p=r.choice(PARKS);x,z=r.uniform(p[0]+1.6,p[1]-1.6),r.uniform(p[2]+1.6,p[3]-1.6)
        if abs(x)>123 or mitte(x,z) or any(a-haus<x<b+haus and c-haus<z<d+haus for a,b,c,d in map(rechteck,HAEUSER+NEBEN)) or SCHWIMMBAD[0]-2<x<SCHWIMMBAD[1]+2 and SCHWIMMBAD[2]-2<z<SCHWIMMBAD[3]+2:continue
        if any(_abstand(x,z,q)<w+weg_ for _a,q,w in WEGE+STRASSEN) or any(math.hypot(x-a[1],z-a[2])<eng for a in aus) or any(math.hypot(x-a,z-b)<c for a,b,c in meide):continue
        aus.append((r.choice(arten),round(x,1),round(z,1),round(r.uniform(*gr),2)))
    return aus
_meide=[(-70.,-44.,4.5),(-60.,74.,4.5),(100.,-20.,5.),(SALZBERG['x'],SALZBERG['z'],33.),(36.,49.,4.)]     # Truhen, Salzberg, Pavel
BAEUME=[('linde0',-21.4,-21.4,.62),('linde1',21.4,-21.4,.62),('linde2',33.5,-22.6,.7),('linde0',-31.4,-49.6+3,.8),('linde1',42.5,-24.4,.75)]+_streu(4,['linde0','linde1','linde2','linde0','linde2','kiefer0'],62,3.6,2.4,7.2,(.8,1.12),_meide)
BUESCHE=_streu(9,['busch0','busch1','bluete','busch0'],58,1.3,1.1,3.2,(.85,1.25),_meide+[(a[1],a[2],2.2) for a in BAEUME])
