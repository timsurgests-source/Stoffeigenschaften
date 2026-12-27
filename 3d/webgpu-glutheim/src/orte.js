// Wer und was steht wo in Glutheim? x = Osten, z = Sueden (Meter, 0/0 ist die Mitte des Marktplatzes), d = Blickrichtung.
// Die Kuerzel (id) sind dieselben wie im 2D-Spiel: darueber findet ablauf.js das passende Feld, die Namen und die Gespraeche.
export const START=[0,33,Math.PI];
export const LEUTE=[
 {id:'feo',x:1.8,z:-20.6,d:[0,1]},{id:'oskar',x:17.6,z:-2.4,d:[-1,.2]},{id:'lu',x:67.2,z:-70.4,d:[-.3,1]},{id:'elementa',x:-17.4,z:-3.6,d:[1,.15]},
 {id:'gustav',x:61,z:-16.4,d:[.1,1]},{id:'dalia',x:17.4,z:15.4,d:[-1,0]},{id:'wanda',x:-39.2,z:-47.4,d:[0,1]},{id:'fred',x:46.2,z:29.2,d:[-1,0]},
 {id:'phlogo',x:2.8,z:19,d:[-.5,1],hoch:.34},{id:'tim',x:2.6,z:29,d:[-.4,1]},{id:'mia',figur:'mia_glutheim',x:-5.6,z:18,d:[.5,1]},{id:'bus4',figur:'bodo_hafen',x:9.4,z:54.6,d:[-.6,-.8]},
 {id:'tr_g1',x:47.6,z:41.2,d:[-1,0]},{id:'tr_g2',x:-92.2,z:-8,d:[1,.2]},{id:'tr_g3',x:71.4,z:-12.2,d:[-1,.3]},
];
export const HAEUSER={feuerwache:'Feuerwache',brennlabor:'Brennlabor',apotheke:'Apotheke',wetter:'Wetterstation',gasstelle:'Gasprüfstelle',atomwerk:'Atom-Werkstatt',wasserwerk:'Wasserwerk',muehle:'Alte Mühle'};
// Schilder in der Reihenfolge des 2D-Spiels (t = eigener Text, weil Glutheim hier anders liegt als auf der 2D-Karte): Wegweiser am Markt, Haltestelle, Warnschild am Aschefeld
export const SCHILDER=[{n:'Wegweiser',x:-3.6,z:26,d:[0,1],h:2.5,t:['Geradeaus: Feuerwache, dahinter das Aschefeld.','Rechts: Brennlabor, Atom-Werkstatt, Gasprüfstelle, Wetterstation und Steinbruch.','Links: Apotheke, Wasserwerk und Mühle.']},{n:'Bushaltestelle',x:10.6,z:53.3,d:[-.7,.7],h:2.2},{n:'Warnschild am Aschefeld',x:3,z:-76,d:[0,1],h:1.6}];
export const TRUHEN=[{x:30,z:-112,d:[-.8,1]},{x:-47.6,z:-66,d:[.6,1]},{x:96.4,z:-10.6,d:[-1,.2]}];
// Stoffmon: wo sie leben und wie sie sich bewegen (huepf = kleine Spruenge, schweb = gleitet in der Luft, h = Abstand der Fuesse vom Boden, roll = rollt)
export const MON=[
 {sp:'glimmi',x:-25,z:-86.4,r:2.6,art:'huepf',s:.85},{sp:'knalli',x:16,z:-102,r:3,art:'schweb',h:.12,s:.85},{sp:'lufti',x:-14,z:-108,r:3.6,art:'schweb',h:.42,s:.9},
 {sp:'oxi',x:102,z:8,r:2,art:'huepf',s:.9},{sp:'kalki',x:111,z:-19,r:2.2,art:'huepf',s:.85},{sp:'brandi',x:98,z:-22,r:2,art:'huepf',s:.85},
 {sp:'kugeli',x:15.4,z:16.9,r:.5,art:'huepf',s:.75,selten:1},{sp:'oxygenia',x:3.9,z:-23.5,r:.6,art:'schweb',h:.14,s:.95,selten:1},
];
export const GROSS={glimmi:'glimmaron',oxi:'oxidon',knalli:'knallaron',kalki:'kalkaron',lufti:'luftikon',brandi:'brandor',kugeli:'kugelion',oxygenia:'oxygenix'};   // Form ab Stufe 3
// hohes Gras (Mitte und Radius): dort begegnen einem wilde Stoffmon. v = Aschefeld, k = Steinbruch (Kennzeichen der Felder im 2D-Spiel)
export const HOCHGRAS={v:[[-26,-84,8],[-14,-108,9],[16,-102,9.5],[22,-88,6.5]],k:[[102,8,7],[111,-19,7.5],[98,-22,5.5]]};
// Geraeusche der Stadt: Aufnahme, Reichweite (m), Lautstaerke, Tempo, Quellen (Ort, dazu auf Wunsch eine eigene Reichweite)
const BACH=[[-58,14,-68,16],[-57,14,-61],[-55,13.6,-53],[-53,12.8,-44],[-51,11.2,-28],[-50,9.6,-10],[-48.6,8.4,5],[-49,7.8,14],[-49.4,7.3,24],[-52,6.8,35],[-60,6,50],[-75,5,67],[-97,4,88]];
const RITZEN=[[6.8,20.7,-89.5],[-13,22,-99.8],[-12.5,26,-112.8],[18.2,22.7,-96],[-9.8,19.3,-81.2],[-22.8,19.5,-86.2]];
export const GERAEUSCHE=[['feuer',5.5,1.4,1,i=>[...i.feuer,i.ofen,i.grill,i.lager,i.kap>5&&[...i.schale,16]]],['dampf',7,.95,.8,i=>[...RITZEN,i.meiler,i.meiler2]],['bach',9,1.5,1,i=>[...BACH,i.kap>5&&[...i.brunnen.slice(0,3),8]]],['muehlrad',10,1.5,1,i=>[i.muehlrad]],['fall',16,1.7,.95,()=>[[-58,16,-68]]]];
// kleine Hinweise auf dem Ladebild
export const TIPPS=['Der goldene Stern zeigt dir, wo es weitergeht. Tippe ihn an, dann läufst du von allein hin.','Goldene Kugeln schweben über Dingen aus dem Alltag, bei denen es ums Brennen geht.','Im Aschefeld und im Steinbruch leben wilde Stoffmon. Lauf dort durch das hohe Gras.','Die Stoffmon von Glutheim fressen nur Stoffe, die du schon untersucht hast.','Der Glutberg ist schon lange erloschen. Nur aus ein paar Ritzen steigt noch warmer Dampf.','Im Menü kannst du die Tageszeit ändern. Nachts leuchten in Glutheim über hundert Laternen.'];
// Verbrennungen im Alltag: p liefert den Ort aus stadt.json, a[0] ist die richtige Antwort. Texte wie im bisherigen Glutheim
export const TIPP="Denk an Brennstoff, Sauerstoff und Wärme.",THEMA="Verbrennungen";
export const ALLTAG=[
 {id:"gasherd",n:"Gasherd",ort:"Feuerwehr-Übungshaus, Küche",p:i=>i.uebung.herd,
  text:"Auf dem Gasherd brennt eine ruhige blaue Flamme. Der Feuerwehrmann zeigt: Dreht man die Luftzufuhr zu, wird sie gelb und rußt.",
  q:"Was bedeutet die blaue Flamme?",a:["Das Gas bekommt genug Sauerstoff und verbrennt vollständig", "Das Gas ist besonders kalt", "Es strömt zu wenig Gas aus"],
  why:"Mit genug Sauerstoff verbrennt das Gas vollständig zu Kohlenstoffdioxid und Wasser. Die Flamme ist dann blau und sehr heiß. Fehlt Sauerstoff, entstehen glühende Rußteilchen: Die Flamme leuchtet gelb."},
 {id:"fettbrand",n:"Pfanne mit Fett",ort:"Feuerwehr-Übungshaus, Küche",p:i=>i.uebung.pfanne,
  text:"Eine Pfanne mit heißem Fett steht auf der Herdplatte. Auf einem Schild steht: „Fettbrand? Niemals mit Wasser löschen!“",
  q:"Warum darf man brennendes Fett nie mit Wasser löschen?",a:["Das Wasser verdampft schlagartig und schleudert brennendes Fett heraus", "Wasser brennt selbst mit", "Wasser macht das Fett noch heißer"],
  why:"Wasser sinkt ins heiße Fett und verdampft sofort. Der Dampf reißt brennende Fetttröpfchen mit: Es gibt eine riesige Stichflamme, die Fettexplosion. Richtig ist: Deckel drauf oder Löschdecke, damit kein Sauerstoff mehr ans Feuer kommt."},
 {id:"decke",n:"Löschdecke",ort:"Feuerwehr-Übungshaus, Küche",p:i=>i.uebung.decke,
  text:"An der Wand hängt eine rote Tasche mit einer Löschdecke. Man zieht an den Bändern und legt sie über das Feuer.",
  q:"Warum geht ein Feuer unter der Löschdecke aus?",a:["Die Decke hält den Sauerstoff der Luft vom Feuer fern", "Die Decke kühlt das Feuer mit Wasser", "Die Decke saugt den Brennstoff auf"],
  why:"Ein Feuer braucht drei Dinge: Brennstoff, Sauerstoff und genug Wärme (Zündtemperatur). Fehlt eins davon, erlischt es. Die Löschdecke nimmt dem Feuer den Sauerstoff."},
 {id:"rauchmelder",n:"Rauchmelder",ort:"Feuerwehr-Übungshaus, Flur",p:i=>i.uebung.melder,
  text:"An der Wand hängt ein Rauchmelder zum Ausprobieren. Er piept laut, wenn man Rauch hineinbläst.",
  q:"Wann schlägt ein Rauchmelder Alarm?",a:["Wenn Rauchteilchen in seine Messkammer kommen", "Wenn es im Zimmer wärmer wird", "Wenn jemand Licht einschaltet"],
  why:"Im Rauchmelder leuchtet ein kleines Licht in eine dunkle Kammer. Kommen Rauchteilchen hinein, streuen sie das Licht auf einen Sensor, und der Melder piept. Rauch ist bei Bränden besonders gefährlich, weil er giftiges Kohlenstoffmonooxid enthalten kann."},
 {id:"kamin",n:"Kaminofen",ort:"Feuerwehr-Übungshaus, Wohnzimmer",p:i=>i.uebung.kamin,
  text:"Im Wohnzimmer steht ein Kaminofen. Daneben hängt ein Melder für Kohlenstoffmonooxid.",
  q:"Warum muss das Ofenrohr immer frei sein?",a:["Sonst sammelt sich giftiges Kohlenstoffmonooxid im Raum", "Sonst wird es im Zimmer zu kalt", "Sonst brennt das Holz zu schnell ab"],
  why:"Bekommt ein Feuer zu wenig Sauerstoff, verbrennt es unvollständig. Dabei entsteht Kohlenstoffmonooxid. Das Gas ist giftig, und man kann es weder sehen noch riechen. Darum braucht jeder Ofen einen freien Abzug."},
 {id:"kerze",n:"Kerzenstand",ort:"Marktplatz",p:i=>i.kerzenstand,
  text:"Am Marktstand werden Kerzen gezogen. Eine brennt. Die Verkäuferin hält ein kaltes Glas über die Flamme. Das Glas beschlägt innen.",
  q:"Was setzt sich innen am Glas ab?",a:["Wasser: Es entsteht beim Verbrennen des Wachses", "Geschmolzenes Wachs", "Sauerstoff aus der Luft"],
  why:"Kerzenwachs besteht vor allem aus Kohlenstoff und Wasserstoff. Beim Verbrennen reagieren sie mit Sauerstoff. Aus dem Wasserstoff wird Wasser, aus dem Kohlenstoff Kohlenstoffdioxid."},
 {id:"muehle",n:"Warnschild an der Mühle",ort:"Mühle",p:()=>[-36.4,10.2,22.95],
  text:"An der Mühle hängt ein Schild: „Explosionsgefahr durch Mehlstaub! Feuer und Funken verboten.“",
  q:"Warum ist feiner Mehlstaub in der Luft so gefährlich?",a:["Fein verteilt hat er eine riesige Oberfläche und kann blitzartig verbrennen", "Mehl ist giftig", "Mehlstaub enthält Sprengstoff"],
  why:"Je feiner ein Stoff verteilt ist, desto größer ist seine Oberfläche. Dann kommt überall Sauerstoff heran, und alles verbrennt auf einmal: eine Staubexplosion. Ein Mehlsack dagegen brennt nur schwer."},
 {id:"koehler",n:"Kohlenmeiler",ort:"Köhlerei im Wald",p:i=>i.meiler,r:5.2,
  text:"Im Wald qualmt ein Kohlenmeiler: ein Holzstapel, mit Erde und Gras abgedeckt. Nach Tagen ist aus dem Holz Holzkohle geworden.",
  q:"Warum wird das Holz im Meiler nicht zu Asche?",a:["Die Abdeckung lässt kaum Sauerstoff hinein", "Das Holz ist zu nass zum Verbrennen", "Holzkohle kann gar nicht brennen"],
  why:"Ohne genug Sauerstoff kann das Holz nicht vollständig verbrennen. Wasser und andere Stoffe entweichen als Rauch, übrig bleibt Holzkohle: fast reiner Kohlenstoff. Die brennt später im Grill sehr heiß."},
 {id:"stahlwolle",n:"Waage mit Stahlwolle",ort:"Marktplatz",p:i=>i.stahlwolle,
  text:"Auf einer Balkenwaage liegt auf beiden Seiten gleich viel Stahlwolle. Die linke Seite wird angezündet. Sie glüht und wird schwarz.",
  q:"Was zeigt die Waage nach dem Verbrennen?",a:["Die verbrannte Seite ist schwerer: Das Eisen hat Sauerstoff gebunden", "Die verbrannte Seite ist leichter: Ein Teil ist verbrannt", "Beide Seiten sind gleich schwer"],
  why:"Beim Verbrennen reagiert das Eisen mit Sauerstoff aus der Luft zu Eisenoxid. Der Sauerstoff kommt dazu, deshalb wird es schwerer. Insgesamt geht keine Masse verloren: Masse von Eisen und Sauerstoff zusammen ist gleich der Masse des Eisenoxids."},
 {id:"grill",n:"Grill mit Holzkohle",ort:"Grillplatz",p:i=>i.grill,
  text:"Am Grillplatz glüht die Holzkohle nur schwach. Jemand fächelt mit einem Brettchen Luft hinein. Sofort glüht sie hell.",
  q:"Warum glüht die Kohle heller, wenn man Luft zufächelt?",a:["Es kommt mehr Sauerstoff an die Kohle", "Die Luft kühlt die Kohle, damit sie länger hält", "Die Asche fliegt weg, sonst nichts"],
  why:"Für die Verbrennung braucht die Kohle Sauerstoff. Mehr Luft heißt mehr Sauerstoff: Die Reaktion läuft schneller und heißer ab. Deshalb haben Grills Lüftungsschlitze."},
 {id:"loescher",n:"Kohlenstoffdioxid-Löscher",ort:"Vor der Feuerwache",p:i=>i.loescher,
  text:"Vor der Feuerwache steht ein Feuerlöscher mit schwarzem Etikett. Darauf steht „CO₂“. Er ist für Brände an Elektrogeräten gedacht.",
  q:"Wie löscht ein Kohlenstoffdioxid-Löscher?",a:["Das Kohlenstoffdioxid verdrängt den Sauerstoff am Feuer", "Kohlenstoffdioxid brennt und verbraucht so das Feuer", "Er macht das Feuer nass"],
  why:"Kohlenstoffdioxid brennt nicht und ist schwerer als Luft. Es legt sich über das Feuer und verdrängt den Sauerstoff. Weil es kein Wasser ist, kann man damit auch Elektrogeräte löschen."}
];
