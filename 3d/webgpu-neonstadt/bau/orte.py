# Alle Stellen, an denen etwas passiert: Leute, Alltagsfunde, Schilder, Truhen, Tueren. stadt.py schreibt sie als orte.json fuer das Spiel heraus
# g: Blickrichtung in Grad (0 = Westen, 90 = Sueden, 180 = Osten, 270 = Norden)
LEUTE=dict(dima=(0.,-20.4,90),kaya=(22.6,-11.6,0),ordo=(23.2,17.4,0),lumi=(-22.8,-11.4,180),ruth=(64.4,-34.6,90),niels=(71.2,-.2,0),greta=(4.4,46.6,0),wirrwarr=(-8.,-6.2,250),nils=(6.4,5.2,200),emma=(-27.8,47.4,180),bus6=(13.4,91.6,0),
 tr_n1=(-37.,-21.4,90),tr_n2=(-66.4,.8,90),tr_n3=(36.4,48.8,180))
FOTO={}                                          # Welt 6 hat keine Foto-Auftraege
# Alltagsfunde (x, Hoehe ueber dem Boden, z)
ALLTAG=dict(neon=(-22.5,1.5,-3.),helium=(-13.,1.2,11.),chlor=(-30.,1.,57.),zahnpasta=(13.,1.1,11.),handy=(-29.,1.,9.),gluehbirne=(-29.,1.2,12.),bleistift=(-33.,1.,15.),laterne=(-5.6,1.4,57.),kochsalz=(-72.4,.8,8.),atom=(0.,1.2,-7.5))
TRUHEN={15:(-70.,-44.,90),16:(-60.,74.,0),17:(100.,-20.,0)}
SCHILDER=dict(wegweiser=(9.,20.6),bus=(9.6,91.2),feld=(38.4,45.),tafel=(-14.8,-18.2))
TUEREN=dict(elementarium=(0.,-23.2),elementlabor=(25.2,-10.),archiv=(25.2,15.5),leuchtwerk=(-25.2,-10.),kernlabor=(62.,-37.2),atomschmiede=(73.2,3.),rohstoffamt=(6.2,45.),saline=(-60.,-1.2))
SELTEN=dict(heli=(70.4,6.6),periodix=(-4.6,-18.6))   # Platz der seltenen Stoffmon, sobald sie im Team sind
SEITE={};ZIEL={};STAND={}
START=(3.,88.,270.)                              # x, z, Blick nach Norden durch die Lichterstrasse auf den Turm
