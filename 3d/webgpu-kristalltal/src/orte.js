// Wer und was steht wo in Kristalltal? x = Osten, z = Sueden (Meter, 0/0 ist die Mitte des Marktplatzes), d = Blickrichtung.
// Die Kuerzel (id) sind dieselben wie im 2D-Spiel: darueber findet ablauf.js das passende Feld, die Namen und die Gespraeche.
export const START=[1.6,77.4,Math.PI];
export const LEUTE=[
 {id:'halina',x:0,z:-17,d:[.15,1]},{id:'kris',x:17.5,z:-17.4,d:[-.2,1]},{id:'ina',x:-20.4,z:-10,d:[1,.1]},{id:'gitta',x:20.4,z:13,d:[-1,-.1]},
 {id:'konrad',x:20.4,z:-9,d:[-1,.1]},{id:'sola',x:-20.4,z:15,d:[1,-.1]},{id:'mina',x:6.6,z:46,d:[-1,-.2]},{id:'bernd',x:66.6,z:23,d:[-.2,-1]},
 {id:'salvatore',x:-9,z:5.5,d:[1,-.2]},{id:'lotta',x:6.4,z:17.2,d:[-.5,-1]},{id:'jonas',x:-20.5,z:92,d:[.2,1]},{id:'bus7',figur:'bodo_hafen',x:13.6,z:83.6,d:[-.7,-.7]},
 {id:'tr_i1',x:11,z:-54,d:[-.3,1]},{id:'tr_i2',x:-53,z:-27,d:[.7,.7]},{id:'tr_i3',x:88,z:9.6,d:[-.8,-.3]},
];
export const HAEUSER={salinenturm:'Salinenturm',salzlabor:'Salzlabor',ionenschmiede:'Ionenschmiede',gitterwerk:'Gitterwerk',waagehaus:'Waagehaus',siedehaus:'Siedehaus',praxis:'Praxis',hof:'Bernds Hof'};
// Schilder in der Reihenfolge des 2D-Spiels (t = eigener Text, weil Kristalltal hier anders liegt als auf der 2D-Karte): Wegweiser an der Hauptstrasse, Haltestelle, Warnschild am unteren Stollen, Salvatores Marktstand
export const SCHILDER=[
 {n:'Wegweiser',x:-4.3,z:32.9,d:[.75,.66],h:2.5,weit:3.6,t:['Geradeaus: Salinenturm und Salzlabor. Dahinter führt der Weg hinauf zum Bergwerk.','Links: Ionenschmiede, Siedehaus und das Gradierwerk im Kurpark. Hinter der Schmiede geht es zur Salzkaverne.','Rechts: Waagehaus, Gitterwerk und Bernds Hof.','Zurück: Praxis, See und Bus.']},
 {n:'Bushaltestelle',x:8.2,z:76.6,d:[-.45,.89],h:2.2,t:['Linie 7 nach Kolbenhausen, Salzhafen, Funkenstadt, Glutheim, Erzberg und Neonstadt. Sprich mit Bodo, wenn du mitfahren möchtest.']},
 {n:'Warnschild an der Salzkaverne',x:-42.6,z:-53.4,d:[0,1],h:1.8,t:['Salzkaverne. Hier glitzern die Wände vor lauter Kristallen.','Vorsicht: wilde Stoffmon!']},
 {n:'Salvatores Marktstand',x:-11,z:5.5,d:[1,0],h:2.2}];
export const TRUHEN=[{x:-64.6,z:-95,d:[.5,.87]},{x:48,z:-57,d:[-.7,.7]},{x:61.5,z:91.6,d:[-.7,-.7]}];
// Stoffmon: wo sie leben und wie sie sich bewegen (huepf = kleine Spruenge, schweb = gleitet in der Luft). Wuerfli, Solix und Streuli in der Salzkaverne, Katio, Anio und Gitti im Bergwerk.
// selten: steht erst in der Stadt, wenn es zum Team gehoert (Leiti beim Gitterwerk, Halitor am Salinenturm)
export const MON=[
 {sp:'wuerfli',x:-39.5,z:-87,r:2.6,art:'huepf',s:.9},{sp:'solix',x:-57.6,z:-86.9,r:1.7,art:'huepf',s:.82},{sp:'streuli',x:-35.5,z:-97.5,r:2.2,art:'huepf',s:.82},
 {sp:'katio',x:1.5,z:-86,r:2.4,art:'schweb',h:.16,s:.92},{sp:'anio',x:17,z:-84.5,r:2.4,art:'schweb',h:.12,s:.86},{sp:'gitti',x:14.5,z:-96,r:2.2,art:'huepf',s:.9},
 {sp:'leiti',x:17.6,z:9.2,r:.6,art:'huepf',s:.8,selten:1},{sp:'halitor',x:-4.4,z:-15.4,r:.6,art:'schweb',h:.24,s:1.05,selten:1},
];
// Gittermodell zum Drehen im Gitterwerk (betrieb.js): Name, kleine Zeile, Text, Text bei getrennten Schichten, Blick (Kamera, Ziel, Oeffnungswinkel)
export const MODELL={n:'Kochsalz-Gitter',u:'Ziehen dreht das Modell',t:'So sind die Ionen im Kochsalz geordnet: Kleine Natrium-Ionen Na⁺ (violett) und große Chlorid-Ionen Cl⁻ (grün) wechseln sich in allen drei Richtungen ab.',
 i:'Such das Na⁺ genau in der Mitte: Vier Cl⁻ liegen in seiner Schicht daneben, eins liegt darüber und eins darunter. Im Kristall hat jedes Ion 6 Nachbarn mit entgegengesetzter Ladung.',
 blick:(p,_,b)=>{const auf=b.modell.auf,hoch=innerWidth<innerHeight,D=(hoch?3:2.5)*(auf?1.34:1),n=auf?.50:.26,w=D*Math.cos(n);return [[p.x-.56*w,p.y+D*Math.sin(n),p.z+.83*w],[p.x,p.y-D*(hoch?.19:auf?.15:.13),p.z],46]}};
export const IMWEG=[];                                          // was der Begegnungskamera im Weg steht, ohne auf der Laufkarte zu sein (x, z, Halbmesser)
export const GROSS={wuerfli:'wuerfelix',solix:'solimar',streuli:'streumax',katio:'kationix',anio:'anionix',gitti:'gittaron',leiti:'leitron',halitor:'halitron'};   // Form ab Stufe 3
// Kristallfelder: hier begegnen einem wilde Stoffmon (Mitte und Radius wie in bau/plan.py). z = Salzkaverne, k = Bergwerk (Kennzeichen der Felder im 2D-Spiel)
export const HOCHGRAS={z:[[-34,-86,7],[-38,-99,6.5],[-60,-87,6],[-47,-84,5]],k:[[20,-86,6],[17,-95,6],[3,-94,6],[1,-84,5]]};
// Die Rutsche vom Bergwerk in die Kaverne: hier steigt man ein, hier kommt man an
export const RUTSCHE={oben:[-5.6,-90.6],unten:[-28.6,-92.6]};
// Drinnen ist es warm: dort sieht man keinen Atem (x von, x bis, z von, z bis): Ionenschmiede, Siedehaus, Gitterwerk, Salzladen
export const DRINNEN=[[-38,-23.6,-17.5,-2.6],[-43,-23.6,6,23.6],[23.6,37,6,19.8],[7,18,20.6,29.6]];
// Geraeusche der Stadt: Aufnahme, Meter bis zur halben Lautstaerke, Lautstaerke, Tempo, Quellen (Ort x, y, z, dazu auf Wunsch eigene Reichweite und Staerke 0 bis 1; i = stadt.info)
export const GERAEUSCHE=[
 ['sole',9,.62,1,i=>i.kap>4&&[[-61.5,12,-13,20,1],[-61.5,12,15,20,1],[-61.5,14,1,16,.8]]],               // Sole rieselt durch das Gradierwerk
 ['pfanne',6,.62,1,i=>[[i.pfanne[0],i.pfanne[1]+.4,i.pfanne[2],17,i.kap>4?1:.5]]],                         // die Sole siedet
 ['dampf',7,.34,1,i=>[[i.haube[0],i.haube[1],i.haube[2],20,i.kap>4?.9:.3]]],
 ['loren',9,.62,1,i=>i.loren&&[[i.loren[0],i.loren[1],i.loren[2],18,i.loren[3]]]],
 ['flamme',4,.55,1,i=>[[i.esse[0],i.esse[1],i.esse[2],12,i.kap>2?1:0],[i.feuer[1][0],i.feuer[1][1],i.feuer[1][2],6,.6]]],
 ['wind',26,.34,1,()=>[[46,24,-56,24,1],[-62,20,-20,16,.4],[10,6,112,24,.6],[-34,6,110,30,.5],[96,14,30,24,.35]]],                            // Wind an der Kanzel, auf dem Gradierwerk und ueber dem See
];
// Baeume, in denen am Tag Meisen und Finken sitzen: Dorfstrasse, Kurpark, Hof, Seeufer
export const SINGEN=[[-20,46],[22.6,52],[-74,14.6],[-78,-14],[49,31],[60.6,52],[-46,86],[24,79]];
// hier klingen Schritte nach Holz: Bootssteg, Aussichtskanzel, Verladerampe, Stege in der Kaverne, Salzladen, Pavillon (x von, x bis, z von, z bis)
export const HOLZ=[[6.5,9.5,89.8,112.4],[42.8,49.2,-59,-52.8],[15.8,22,-51.6,-48.6],[-50.6,-45.4,-95.6,-85],[7,18,20.4,29.8]];
export const EIS=[-60,-8,97.5,119];                             // Rechteck um die feste Eisflaeche: dort rutscht man
// kleine Hinweise auf dem Ladebild
export const TIPPS=['Der goldene Stern zeigt dir, wo es weitergeht. Tippe ihn an, dann läufst du von allein hin.','Goldene Kugeln schweben über Dingen aus dem Alltag, bei denen es um Salze geht.','In den Kristallfeldern von Salzkaverne und Bergwerk leben wilde Stoffmon. Lauf dort ein paar Schritte umher.','Die Stoffmon von Kristalltal fressen nur Stoffe, die du schon untersucht hast.','Mit jedem Kapitel scheint die Sonne ein Stück tiefer ins Tal.','Vom Bergwerk führt eine Rutsche hinunter in die Salzkaverne.','Auf dem zugefrorenen See rutscht man weit. Probier es aus!','Im Menü kannst du die Tageszeit ändern. Nachts leuchten in Kristalltal alle Laternen.'];
// Salze im Alltag: Orte aus stadt.json, a[0] ist die richtige Antwort. k = Hoehe der goldenen Kugel ueber dem Ort in m. Texte wie im bisherigen Kristalltal. blick(Ort, stadt.info, betrieb) = eigene Kamera [Standpunkt, Ziel, Bildwinkel]
const ort=n=>i=>i.fund?.[n]||[0,9,0];
export const TIPP="Denk an Ionen und das Ionengitter.",THEMA="Salze und Ionen";
export const ALLTAG=[
 {id:"etikett",n:"Mineralwasser",ort:"Salzladen",p:ort("etikett"),
  text:"Im Salzladen stehen Flaschen mit Mineralwasser. Auf dem Etikett steht: „Calcium 120 mg/l, Magnesium 30 mg/l, Natrium 10 mg/l“.",
  q:"Wie liegen Calcium und Magnesium im Mineralwasser vor?",a:["Als gelöste Ionen, zum Beispiel Ca²⁺ und Mg²⁺", "Als winzige Metallkrümel", "Als Gasbläschen"],
  why:"Im Wasser liegen keine Metallstückchen, sondern gelöste Ionen. Calcium-Ionen sind zweifach positiv geladen. Auf dem Etikett steht nur kurz „Calcium“, gemeint sind die Ionen."},
 {id:"kristall",n:"Salzkristalle",ort:"Salzladen",p:ort("kristall"),
  text:"Unter einer Lupe liegen Kochsalzkristalle. Sie sind alle kleine Würfel.",
  q:"Warum sind Kochsalzkristalle würfelförmig?",a:["Die Ionen ordnen sich in einem regelmäßigen, würfelförmigen Gitter an", "Sie werden in der Fabrik zu Würfeln geschnitten", "Das ist reiner Zufall"],
  why:"Im Kochsalz wechseln sich Natrium-Ionen und Chlorid-Ionen in allen drei Richtungen ab. Dieses Ionengitter ist würfelförmig aufgebaut. Darum wachsen auch die Kristalle als Würfel."},
 {id:"schmelz",n:"Salz in der Pfanne",ort:"Salzladen, Kochecke",p:ort("schmelz"),
  text:"In der Kochecke liegt Salz in einer heißen Pfanne. Zucker wäre längst geschmolzen. Das Salz bleibt fest.",
  q:"Warum schmilzt Kochsalz erst bei 801 °C?",a:["Die entgegengesetzt geladenen Ionen ziehen sich sehr stark an", "Salz enthält Wasser, das es kühlt", "Salz ist ein Metall"],
  why:"Im Ionengitter halten positive und negative Ionen durch starke elektrische Anziehung zusammen. Um das Gitter aufzubrechen, braucht man sehr viel Energie. Deshalb haben Salze hohe Schmelztemperaturen."},
 {id:"streu",n:"Streufahrzeug",ort:"Hauptstraße",p:ort("streu"),
  text:"Ein orangefarbenes Streufahrzeug verteilt Salz auf der glatten Straße. Kurz danach ist das Eis weg, obwohl es kalt bleibt.",
  q:"Warum taut das Eis, wenn man Salz streut?",a:["Salzwasser gefriert erst unter 0 °C", "Salz wärmt die Straße auf", "Salz macht das Eis nur rau, es schmilzt gar nicht"],
  why:"Salz löst sich im dünnen Wasserfilm auf dem Eis. Salzwasser gefriert erst bei tieferen Temperaturen, etwa −10 °C. Darum taut das Eis bei leichtem Frost."},
 {id:"stollen",n:"Steinsalz-Stollen",ort:"Salzberg",p:ort("stollen"),
  text:"Im Stollen glitzern die Wände. Sie bestehen aus Steinsalz. Man darf sogar daran lecken: Es schmeckt salzig.",
  q:"Woraus besteht Steinsalz?",a:["Aus Natrium-Ionen und Chlorid-Ionen, fest im Ionengitter", "Aus einzelnen Salzmolekülen, die lose liegen", "Aus versteinertem Zucker"],
  why:"Steinsalz ist Kochsalz (Natriumchlorid) aus urzeitlichen Meeren. Als das Wasser verdunstete, blieb das Salz zurück. Es besteht nicht aus Molekülen, sondern aus Ionen im Gitter."},
 {id:"gradier",n:"Gradierwerk",ort:"Kurpark",p:ort("gradier"),
  text:"Am Gradierwerk rieselt Salzwasser langsam über eine hohe Wand aus Reisig. Die Luft riecht nach Meer.",
  q:"Was passiert mit dem Salzwasser am Gradierwerk?",a:["Wasser verdunstet, die Sole wird immer salziger", "Das Salz verdunstet", "Das Reisig nimmt das Salz auf und wächst"],
  why:"Beim Herabrieseln verdunstet ein Teil des Wassers, das Salz bleibt zurück. So wurde die Sole früher salziger gemacht, bevor man sie im Siedehaus eingekocht hat. Salze verdunsten nicht."},
 {id:"infusion",n:"Infusion",ort:"Praxis",p:ort("infusion"),
  text:"Vor der Praxis steht ein Rettungswagen. Auf dem Infusionsbeutel steht: „Isotonische Kochsalzlösung 0,9 %“.",
  q:"Warum enthält die Infusion gerade 0,9 % Salz?",a:["Das entspricht dem Salzgehalt unseres Blutes", "Mehr Salz löst sich nicht in Wasser", "Dann schmeckt sie am besten"],
  why:"Unser Blut enthält gelöste Ionen, vor allem Natrium- und Chlorid-Ionen. Die Infusion hat denselben Gehalt. So schadet sie den Blutzellen nicht, die sonst Wasser aufnehmen oder abgeben würden."},
 {id:"leckstein",n:"Leckstein",ort:"Bernds Hof",p:ort("leckstein"),
  text:"Auf Bernds Weide hängt ein rosa Salzstein. Die Kühe lecken ständig daran.",
  q:"Warum lecken Kühe am Salzstein?",a:["Ihr Körper braucht Mineralstoffe wie Natrium-Ionen", "Der Stein schmeckt süß", "Sie putzen sich so die Zähne"],
  why:"Tiere brauchen Natrium-Ionen und andere Mineralstoffe für Muskeln und Nerven. Gras enthält davon zu wenig. Der Leckstein liefert sie."},
 {id:"leitet",n:"Leitfähigkeits-Versuch",ort:"Siedehaus",p:ort("leitet"),
  text:"Im Siedehaus steht ein Versuch: Eine Lampe ist mit zwei Drähten an ein Glas angeschlossen. In reinem Wasser bleibt sie dunkel, in Salzwasser leuchtet sie.",
  q:"Warum leitet Salzwasser den Strom, reines Wasser kaum?",a:["Im Salzwasser bewegen sich geladene Ionen", "Salz ist ein Metall", "Salzwasser ist wärmer"],
  why:"Beim Lösen zerfällt das Salzgitter in frei bewegliche Ionen. Geladene Teilchen, die sich bewegen können, transportieren elektrischen Strom. Reines Wasser enthält kaum Ionen."},
 {id:"duenger",n:"Dünger",ort:"Bernds Feld",p:ort("duenger"),
  text:"Am Feldrand steht ein Sack Dünger. Darauf steht: „enthält Kaliumnitrat“. Bernd löst ihn im Gießwasser.",
  q:"Warum gibt Bernd den Dünger ins Gießwasser?",a:["Pflanzen nehmen die Ionen gelöst mit dem Wasser auf", "Trockener Dünger würde brennen", "Das Wasser macht ihn schwerer"],
  why:"Dünger sind Salze. Im Wasser zerfallen sie in Ionen, zum Beispiel Kalium-Ionen und Nitrat-Ionen. Die Wurzeln nehmen diese gelösten Ionen mit dem Wasser auf."}
];
