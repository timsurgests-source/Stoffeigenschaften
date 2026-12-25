# Alle Stellen, an denen etwas passiert: Leute, Foto-Orte, Alltagsfunde, Schilder, Truhen, Tueren. stadt.py schreibt sie als orte.json fuer das Spiel heraus
# g: Blickrichtung in Grad (0 = Westen, 90 = Sueden, 180 = Osten, 270 = Norden)
LEUTE=dict(buerg=(12.5,1.5,180),lena=(-13.4,-17.2,90),berta=(-44.7,-25.6,180),kommissar=(8.6,12.9,315),ferda=(-44.8,12.4,180),volta=(50.6,-3.9,90),flora=(43.4,36.4,0),rita=(20.4,-17.4,60),eddi=(-44.6,40.6,180),
 inert=(-9.6,-9.6,225),paula=(-27.6,4.6,200),jo=(-20.9,9.2,250),bus3=(63.0,7.4,270),tr_f1=(47.,83.6,315),tr_f2=(68.6,-5.0,90),tr_f3=(-70.,31.,180))
# Foto-Orte: (x, Zielhoehe ueber dem Boden, z, Reichweite)
FOTO=dict(h_kerze=(-14.2,1.3,8.6,4.6),h_ofen=(-48.6,1.3,-18.,4.6),h_brot=(-46.2,1.1,-30.2,3.6),h_gelaender=(-40.4,.7,-11.5,3.6),h_waermer=(24.4,1.2,-12.2,4.),h_wunder=(16.8,1.3,8.7,4.6),h_eis=(-45.,1.1,33.6,3.4),h_kissen=(-9.,1.1,16.,4.2),
 h_batt=(68.5,1.3,8.2,4.8),h_stab=(16.8,1.3,-7.2,4.6),h_grill=(39.6,1.0,52.4,4.6),h_ei=(-24.4,1.4,13.6,5.2),h_milch=(-45.9,.5,30.8,3.2),h_obst=(10.5,.6,46.4,3.4),h_dach=(3.,9.,-13.6,3.6),h_kalk=(56.7,1.,10.6,3.4),h_herd=(-54.6,1.1,-40.5,4.2),
 h_tau=(-64.6,.35,46.9,3.6),h_flasche=(61.,.85,47.4,3.6),h_sport=(1.7,.6,77.7,4.2),h_rakete=(70.6,1.1,51.6,5.4))
# Alltagsfunde (x, Hoehe ueber dem Boden, z)
ALLTAG=dict(brause=(-51.4,.95,-41.3),apfel=(-51.4,.95,-39.8),toast=(-55.0,1.1,-44.6),schoko=(-55.0,1.1,-36.4),backpulver=(-45.2,1.15,-34.),streichholz=(37.4,.6,56.8),kuehlpack=(-7.,1.4,77.3),rost=(72.6,.7,12.2),katalysator=(80.,.5,15.4),kompost=(-79.8,.8,-11.2))
TRUHEN={6:(-60.5,-51.2,90),7:(-101.,52.,200),8:(101.,63.4,300)}
SCHILDER=dict(wegweiser=(3.5,12.6),bus=(61.5,8.9))
TUEREN=dict(reaktionslabor=(-16.,-19.2),rathaus=(11.,-18.6),baeckerei=(-46.2,-26.5),schmiede=(-46.4,17.1),eisdiele=(-46.2,38.),batterie=(53.,-5.2),feuerwerk=(45.2,39.))
# Kamera bei Fotos: bevorzugte Seite (g wie oben) und abweichender Blickpunkt (sonst sucht blick.py frei)
SEITE=dict(h_waermer=0,h_kissen=270,h_sport=90,h_milch=180,h_batt=270,h_brot=180,h_dach=90)
ZIEL=dict(h_dach=(11.,12.6,-13.2))
STAND=dict(h_rakete=((66.9,1.75,50.9),(92.,8.4,51.5)))                    # fester Standpunkt und Blickziel (x, Hoehe ueber dem Boden am Standpunkt, z): ueber das Pult in den Himmel, dort steigen Raketen
START=(56.5,3.2,0.)                              # x, z, Blick nach Westen auf den Funkenturm
