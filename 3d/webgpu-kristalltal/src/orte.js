// Wer und was steht wo in Kristalltal? x = Osten, z = Sueden (Meter, 0/0 ist die Mitte des Marktplatzes), d = Blickrichtung.
// Die Kuerzel (id) sind dieselben wie im 2D-Spiel: darueber findet ablauf.js das passende Feld, die Namen und die Gespraeche.
export const START=[4.5,76,Math.PI];
export const LEUTE=[
 {id:'halina',figur:'mira',x:0,z:-17,d:[.15,1]},{id:'kris',figur:'mira',x:17.5,z:-17.4,d:[-.2,1]},{id:'ina',figur:'mira',x:-20.4,z:-10,d:[1,.1]},{id:'gitta',figur:'mira',x:20.4,z:13,d:[-1,-.1]},
 {id:'konrad',figur:'mira',x:20.4,z:-9,d:[-1,.1]},{id:'sola',figur:'mira',x:-20.4,z:15,d:[1,-.1]},{id:'mina',figur:'mira',x:6.6,z:46,d:[-1,-.2]},{id:'bernd',figur:'mira',x:66.6,z:23,d:[-.2,-1]},
 {id:'salvatore',figur:'mira',x:-9,z:5.5,d:[1,-.2]},{id:'lotta',figur:'mira',x:6.4,z:17.2,d:[-.5,-1]},{id:'jonas',figur:'mira',x:-20.5,z:92,d:[.2,1]},{id:'bus7',figur:'bodo_hafen',x:13.6,z:83.6,d:[-.7,-.7]},
 {id:'tr_i1',figur:'mira',x:11,z:-54,d:[-.3,1]},{id:'tr_i2',figur:'mira',x:-53,z:-27,d:[.7,.7]},{id:'tr_i3',figur:'mira',x:88,z:9.6,d:[-.8,-.3]},
];
export const HAEUSER={salinenturm:'Salinenturm',salzlabor:'Salzlabor',ionenschmiede:'Ionenschmiede',gitterwerk:'Gitterwerk',waagehaus:'Waagehaus',siedehaus:'Siedehaus',praxis:'Praxis',hof:'Bernds Hof'};
// Schilder in der Reihenfolge des 2D-Spiels (t = eigener Text, weil Kristalltal hier anders liegt als auf der 2D-Karte): Wegweiser am Markt, Haltestelle, Warnschild am unteren Stollen, Salvatores Marktstand
export const SCHILDER=[{n:'Wegweiser',x:-4.4,z:37.3,d:[.2,1],h:2.5,weit:3.4,t:['Geradeaus: Salinenturm, Salzlabor und dahinter das Bergwerk.','Links: Ionenschmiede, Siedehaus und das Gradierwerk im Kurpark. Hinter der Schmiede geht es hinauf zur Salzkaverne.','Rechts: Waagehaus, Gitterwerk und Bernds Hof.','Zurück: Praxis, See und Bus.']},{n:'Bushaltestelle',x:8.2,z:76.6,d:[-.5,-.85],h:2.2},{n:'Warnschild an der Salzkaverne',x:-69.1,z:-5.8,d:[.5,.87],h:1.6},{n:'Salvatores Marktstand',x:-11,z:5.5,d:[1,0],h:2.2}];
export const TRUHEN=[{x:-24,z:-66,d:[.2,1]},{x:68,z:-64,d:[-.6,.8]},{x:112,z:88,d:[-.8,-.6]}];
// Stoffmon: wo sie leben und wie sie sich bewegen (huepf = kleine Spruenge, schweb = gleitet in der Luft, roll = rollt)
export const MON=[];
export const IMWEG=[[-59.1,-83.9,2.4]];                        // steht der Begegnungskamera im Weg, ohne auf der Laufkarte zu sein: Laderampe im Kessel (x, z, Halbmesser)
export const GROSS={rosti:'rostor',kupfi:'kupferon',erzi:'erzgon',zinki:'zinkaron',alumi:'alumax',schlacki:'schlackor',thermi:'thermion',aurix:'aurixion'};   // Form ab Stufe 3
// hohes Gras und Geroell (Mitte und Radius): dort begegnen einem wilde Stoffmon. z = Salzkaverne, k = Bergwerk (Kennzeichen der Felder im 2D-Spiel)
export const HOCHGRAS={z:[[-46,-92,20]],k:[[10,-89,18]]};
// Geraeusche der Stadt: Aufnahme, Meter bis zur halben Lautstaerke, Lautstaerke, Tempo, Quellen (Ort x, y, z, dazu auf Wunsch eigene Reichweite und Staerke 0 bis 1; i = stadt.info)
const FLUSS=[[60,8,-79,20,1],...[[78,-120],[67,-101],[58,-68],[50,-54],[45,-38],[45,-20],[45,-2],[45,16],[45,34],[42,52],[36,67],[25,80],[14,92],[3,106],[-3,122]].map(([x,z])=>[x,6,z,z>40?15:11,.6])];   // das erste ist das Muehlwehr
export const GERAEUSCHE=[
 ['ofen',24,.60,1,i=>[[87.5,16,-4,26,i.kap>3?1:.6]]],                                              // dumpfes Rauschen des Hochofens
 ['loren',9,.62,1,i=>i.lok&&[[i.lok[0],i.lok[1],i.lok[2],10,i.lok[3]]]],
 ['seil',16,.42,1,i=>i.hub&&[[i.hub[0],i.hub[1],i.hub[2],22,i.hub[3]],[i.trommel[0],i.trommel[1],i.trommel[2],11,i.hub[3]]]],
 ['kran',10,.36,1,i=>[[i.kran[0],i.kran[1]+2,i.kran[2],13,i.kranAn||0],i.kuebelOrt&&[i.kuebelOrt[0],i.kuebelOrt[1],i.kuebelOrt[2],11,.7*i.kuebelOrt[3]]]],
 ['fluss',9,.50,1,()=>FLUSS],
 ['muehlrad',8,.46,1,i=>[[i.muehlrad[0],i.muehlrad[1],i.muehlrad[2],9,.4+.6*(i.hammerAn||0)]]],
 ['dampf',6,.30,1,i=>[i.lok&&[i.lok[0],i.lok[1],i.lok[2],5,.6],i.gas&&[i.gas[0],i.gas[1],i.gas[2],16,.8]]],
 ['glut',12,.55,1,i=>[[i.abstich[0],i.abstich[1],i.abstich[2],15,i.guss||0]]],                        // Abstich: fluessiges Eisen laeuft durch die Rinne
 ['giessen',4,.20,.82,i=>[[i.brunnen[0],11,i.brunnen[2],4.5,1]]],                                     // Marktbrunnen
 ['flamme',4,.42,1,i=>[[i.hammer.esse[0],i.hammer.esse[1],i.hammer.esse[2],5,i.hammerAn||0],i.modell&&[i.modell[0],i.modell[1]+.6,i.modell[2],3,.55*(i.modellAn||0)]]],
];
// Baeume, in denen am Tag Singvoegel sitzen: dort, wo es sonst still ist (Museum, Dorfstrasse, Haltestelle, Weide, Wege im Norden, Ostufer)
export const SINGEN=[[-29,47.6],[-17.6,45.9],[-44,60.4],[-35.6,82.2],[5.2,64.6],[16.1,77.4],[-68.6,24.4],[-62.4,10],[-35.6,-37.2],[-24.4,-30.4],[-14.4,-58.6],[-26.1,-68.7],[66.4,41.4],[69.6,-58.4]];
// hier klingen Schritte nach Holz: Schmuckladen, Buehne am Foerderturm, Bohlen am Gleis (x von, x bis, z von, z bis)
export const HOLZ=[[-28.6,-21.8,6.9,15.6],[11.3,15.2,-25.6,-22.3],[-21.1,-18.4,-39.1,-36.4],[53.4,55.6,-39.1,-36.4]];
// kleine Hinweise auf dem Ladebild
export const TIPPS=['Der goldene Stern zeigt dir, wo es weitergeht. Tippe ihn an, dann läufst du von allein hin.','Goldene Kugeln schweben über Dingen aus dem Alltag, bei denen es um Metalle geht.','Auf der Erzhalde und im Stollen leben wilde Stoffmon. Geh dort ruhig ein paar Schritte umher.','Die Stoffmon von Erzberg fressen nur Stoffe, die du schon untersucht hast.','Mit jedem Kapitel lichtet sich der Nebel über Erzberg ein Stück mehr.','Im Menü kannst du die Tageszeit ändern. Nachts leuchten in Erzberg über hundert Laternen.'];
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
