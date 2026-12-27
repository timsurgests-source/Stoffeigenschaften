// Wer und was steht wo in Erzberg? x = Osten, z = Sueden (Meter, 0/0 ist die Mitte des Marktplatzes), d = Blickrichtung.
// Die Kuerzel (id) sind dieselben wie im 2D-Spiel: darueber findet ablauf.js das passende Feld, die Namen und die Gespraeche.
export const START=[.3,67,Math.PI];
export const LEUTE=[
 {id:'mira',x:-2.6,z:-16.6,d:[.15,1]},{id:'hugo',x:20.6,z:-8,d:[-1,.25]},{id:'sina',x:-18.4,z:-9.2,d:[1,.2]},{id:'jasper',x:-18.4,z:2.8,d:[1,.1]},
 {id:'ada',x:8.4,z:18.6,d:[.1,-1]},{id:'otto',x:57.6,z:-.4,d:[-1,.2]},{id:'hedda',x:-29.2,z:43.6,d:[1,.1]},{id:'frida',x:56.4,z:25,d:[-1,-.2]},
 {id:'rudi',x:76.6,z:53.4,d:[-.2,-1]},{id:'aurelius',x:11.6,z:9.4,d:[-1,-.3]},{id:'ben',x:5.4,z:12.6,d:[-.5,1]},{id:'lea',x:-64,z:23.6,d:[.3,-1]},{id:'bus5',figur:'bodo_hafen',x:9.6,z:74.8,d:[-.7,-.7]},
 {id:'tr_e1',x:-46.6,z:-54.4,d:[.7,.7]},{id:'tr_e2',x:26.2,z:38.2,d:[-1,.1]},{id:'tr_e3',x:35.4,z:-34,d:[-.8,.6]},
];
export const HAEUSER={zechenhaus:'Zechenhaus',huettenlabor:'Hüttenlabor',probierstube:'Probierstube',goldschmiede:'Goldschmiede',modellwerk:'Modell-Werkstatt',hochofen:'Hochofen',museum:'Bergbaumuseum',wertstoffhof:'Wertstoffhof'};
// Schilder in der Reihenfolge des 2D-Spiels (t = eigener Text, weil Erzberg hier anders liegt als auf der 2D-Karte): Wegweiser am Markt, Haltestelle, Warnschild an der Erzhalde
export const SCHILDER=[{n:'Wegweiser',x:-4.4,z:37.3,d:[.2,1],h:2.5,weit:3.4,t:['Geradeaus: Markt, Zechenhaus und Förderturm.','Rechts: Hüttenlabor, Modell-Werkstatt, Hammerwerk und über die Brücke zu Hochofen, Werkfeuerwehr und Wertstoffhof.','Links: Probierstube, Goldschmiede und Schmuckladen. Hinter den Häusern liegen Bergbaumuseum, Erzhalde und Stollen.']},{n:'Bushaltestelle',x:8.2,z:76.6,d:[-.5,-.85],h:2.2},{n:'Warnschild an der Erzhalde',x:-69.1,z:-5.8,d:[.5,.87],h:1.6}];
export const TRUHEN=[{x:-24,z:-66,d:[.2,1]},{x:68,z:-64,d:[-.6,.8]},{x:112,z:88,d:[-.8,-.6]}];
// Stoffmon: wo sie leben und wie sie sich bewegen (huepf = kleine Spruenge, schweb = gleitet in der Luft, roll = rollt)
export const MON=[
 {sp:'rosti',x:-79,z:-15,r:2.3,art:'huepf',s:.85},{sp:'kupfi',x:-93,z:-24,r:2.5,art:'huepf',s:.85},{sp:'erzi',x:-74,z:-32,r:2.3,art:'huepf',s:.9},
 {sp:'zinki',x:-52,z:-68,r:1.6,art:'huepf',s:.85},{sp:'alumi',x:-51.5,z:-92,r:1.9,art:'schweb',h:.14,s:.85},{sp:'schlacki',x:-63.5,z:-92,r:2,art:'huepf',s:.85},
 {sp:'thermi',x:17.6,z:-14.6,r:.6,art:'huepf',s:.8,selten:1},{sp:'aurix',x:1.8,z:-15.4,r:.6,art:'schweb',h:.20,s:.95,selten:1},
];
export const IMWEG=[[-59.1,-83.9,2.4]];                        // steht der Begegnungskamera im Weg, ohne auf der Laufkarte zu sein: Laderampe im Kessel (x, z, Halbmesser)
export const GROSS={rosti:'rostor',kupfi:'kupferon',erzi:'erzgon',zinki:'zinkaron',alumi:'alumax',schlacki:'schlackor',thermi:'thermion',aurix:'aurixion'};   // Form ab Stufe 3
// hohes Gras und Geroell (Mitte und Radius): dort begegnen einem wilde Stoffmon. o = Erzhalde, k = Stollen (Kennzeichen der Felder im 2D-Spiel)
export const HOCHGRAS={o:[[-79,-15,8],[-93,-24,9],[-74,-32,8.5],[-88,-36,7]],k:[[-52,-68,5],[-60,-83,6.5],[-62,-91,7],[-50,-87,6]]};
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
// Metalle im Alltag: Orte aus stadt.json, a[0] ist die richtige Antwort. k = Hoehe der goldenen Kugel ueber dem Ort in m. Texte wie im bisherigen Erzberg. blick(Ort, stadt.info, betrieb) = eigene Kamera [Standpunkt, Ziel, Bildwinkel]
const ort=n=>i=>i.fund?.[n]||[0,9,0];
export const TIPP="Denk an edle und unedle Metalle und an Sauerstoff.",THEMA="Metalle und Redoxreaktionen";
export const ALLTAG=[
 {id:"gold",n:"Goldring",ort:"Schmuckladen",p:ort("gold"),blick:([x,y,z])=>[[x+.24,y+.46,z+.08],[x,y-.05,z],40],
  text:"In der Vitrine liegt ein Goldring aus einem alten Grab. Er ist über 2000 Jahre alt und glänzt wie neu.",
  q:"Warum glänzt der uralte Goldring noch?",a:["Gold ist ein Edelmetall und reagiert kaum mit Sauerstoff oder Wasser", "Er wurde jeden Tag poliert", "Gold ist mit einer Lackschicht überzogen"],
  why:"Edelmetalle wie Gold und Platin reagieren fast gar nicht mit Sauerstoff, Wasser oder Säuren. Deshalb rosten oder verfärben sie nicht. Unedle Metalle wie Eisen reagieren dagegen leicht."},
 {id:"silber",n:"Silberlöffel",ort:"Schmuckladen",p:ort("silber"),blick:([x,y,z])=>[[x+.30,y+.60,z-.16],[x+.02,y-.02,z+.03],44],
  text:"Ein alter Silberlöffel ist schwarz angelaufen. Er lag lange im Schrank neben einem Eierbecher.",
  q:"Warum wird Silber schwarz?",a:["Silber reagiert mit Schwefelverbindungen, zum Beispiel aus Eiern, zu schwarzem Silbersulfid", "Silber verbrennt in der Spülmaschine", "Auf dem Silber liegt Ruß vom Herd"],
  why:"Silber ist edel, aber nicht so edel wie Gold. Mit Schwefelverbindungen aus Luft oder Lebensmitteln bildet es schwarzes Silbersulfid. Man kann es wegputzen oder mit Alufolie und Salzwasser zurückverwandeln."},
 {id:"kupfer",n:"Kupfertopf",ort:"Schmuckladen, Haushaltsecke",p:ort("kupfer"),
  text:"In der Haushaltsecke steht ein glänzender Kupfertopf. Daneben liegt eine Rolle Kupferkabel.",
  q:"Warum nimmt man Kupfer für Töpfe und Stromkabel?",a:["Kupfer leitet Wärme und Strom sehr gut", "Kupfer ist das leichteste Metall", "Kupfer ist magnetisch"],
  why:"Metalle leiten Wärme und elektrischen Strom, Kupfer besonders gut. Darum verteilt ein Kupfertopf die Hitze gleichmäßig, und fast alle Stromkabel haben einen Kupferdraht."},
 {id:"bruecke",n:"Rostige Brücke",ort:"Untere Brücke",p:ort("bruecke"),r:3.4,k:1.15,blick:([x,y,z])=>[[x+5.4,y-.5,z+9.1],[x+.5,y-1.7,z+2.4],52],
  text:"Die untere Brücke über den Fluss ist voller Rost. Die obere Brücke wurde letztes Jahr rot gestrichen und sieht aus wie neu.",
  q:"Warum streicht man Brücken aus Stahl?",a:["Die Farbe hält Wasser und Sauerstoff vom Eisen fern", "Die Farbe macht das Eisen härter", "Damit sie im Dunkeln besser zu sehen sind"],
  why:"Eisen rostet nur, wenn Sauerstoff und Wasser zusammenkommen. Eine Farbschicht trennt das Eisen von beiden. Ist die Farbe beschädigt, fängt das Eisen dort an zu rosten."},
 {id:"zaun",n:"Verzinkter Zaun",ort:"Weidezaun",p:ort("zaun"),r:2.6,k:.95,blick:([x,y,z])=>[[x+1.5,y+.55,z+1.7],[x-.9,y-.35,z+.1],50],
  text:"Der Weidezaun ist silbergrau und hat viele Kratzer. Trotzdem rostet er nicht. Der Bauer sagt: „Der ist verzinkt.“",
  q:"Warum rostet der verzinkte Zaun trotz Kratzern kaum?",a:["Zink ist unedler als Eisen und reagiert zuerst, so schützt es das Eisen", "Zink ist ein Edelmetall und rostet nie", "Zink stößt Wasser ab wie Wachs"],
  why:"Zink ist unedler als Eisen. Es gibt seine Elektronen leichter ab und wird zuerst oxidiert. Solange Zink da ist, bleibt das Eisen geschützt, auch an Kratzern."},
 {id:"kupferdach",n:"Grünes Kupferdach",ort:"Museum",p:ort("kupferdach"),r:3.4,k:1.9,blick:()=>[[-17.5,20.4,40.6],[-42,18.2,40],50],
  text:"Das Museum hat ein grünes Dach. Auf einem Foto von früher glänzte es noch rotbraun.",
  q:"Warum ist das Kupferdach grün geworden?",a:["Kupfer hat mit Stoffen aus der Luft eine grüne Schutzschicht gebildet", "Es wurde grün angestrichen", "Auf dem Dach wächst Moos"],
  why:"Kupfer reagiert über viele Jahre langsam mit Sauerstoff, Wasser, Kohlenstoffdioxid und Schwefelverbindungen aus der Luft. Es entsteht die grüne Patina. Sie schützt das Kupfer darunter."},
 {id:"thermit",n:"Thermit-Schweißen",ort:"Bahngleis",p:ort("thermit"),r:4.6,k:1.7,
  text:"Am Gleis schweißen Arbeiter zwei Schienen zusammen. Aus einem Tiegel läuft glühend flüssiges Eisen in die Lücke.",
  q:"Im Tiegel reagieren Aluminium und Eisenoxid. Was passiert mit dem Eisenoxid?",a:["Aluminium nimmt ihm den Sauerstoff weg, es entsteht flüssiges Eisen", "Es verbrennt zu Asche", "Es verwandelt sich in Aluminium"],
  why:"Aluminium ist unedler als Eisen und bindet Sauerstoff stärker. Es reißt den Sauerstoff aus dem Eisenoxid: Das Eisenoxid wird reduziert, das Aluminium oxidiert. Dabei wird es über 2000 °C heiß."},
 {id:"alu",n:"Container für Alu-Dosen",ort:"Wertstoffhof",p:ort("alu"),r:2.8,k:1.35,blick:([x,y,z])=>[[x-2.3,y+1.75,z-1.9],[x+.2,y-.3,z+.3],50],
  text:"Im Wertstoffhof steht ein Container voller gepresster Getränkedosen und Alufolie.",
  q:"Warum lohnt es sich, Aluminium zu sammeln?",a:["Einschmelzen braucht viel weniger Energie als die Gewinnung aus Erz", "Aluminium kann man nur ein einziges Mal benutzen", "Alte Dosen sind wertvoller als Gold"],
  why:"Aluminium aus Erz zu gewinnen braucht sehr viel Strom. Altes Aluminium einzuschmelzen spart davon etwa 95 Prozent. Und Aluminium lässt sich immer wieder recyceln."},
 {id:"hochofen",n:"Roheisen aus dem Hochofen",ort:"Hütte",p:ort("hochofen"),r:3.2,k:1.3,blick:([x,y,z],i)=>[[x+2.4,y+1.35,z-2.2],[i.abstich[0]-4,i.abstich[1]-1.5,i.abstich[2]+.6],52],
  text:"Im Hochofen glüht es. Oben kommen Eisenerz und Koks hinein, unten fließt flüssiges Roheisen heraus.",
  q:"Welcher Stoff nimmt dem Eisenerz im Hochofen den Sauerstoff weg?",a:["Kohlenstoff aus dem Koks", "Wasser", "Sand"],
  why:"Eisenerz ist Eisenoxid. Der Kohlenstoff aus dem Koks (und das daraus entstehende Kohlenstoffmonooxid) bindet den Sauerstoff. Das Eisenoxid wird zu Eisen reduziert, der Kohlenstoff wird oxidiert."},
 {id:"magnet",n:"Magnetkran",ort:"Schrottplatz",p:ort("magnet"),r:6.5,k:2.1,blick:([x,y,z],i,b)=>{const m=b.kran.ort;return[[x-3.4,y+1.6,z+1.2],[m.x,m.y-2.1,m.z],40]},
  text:"Auf dem Schrottplatz hebt ein Kran mit einem großen Magneten Metallteile hoch. Manche Teile bleiben liegen.",
  q:"Welches Metall bleibt am Magneten hängen?",a:["Eisen", "Aluminium", "Kupfer"],
  why:"Eisen, Nickel und Cobalt werden vom Magneten angezogen. Aluminium, Kupfer, Gold und Silber nicht. So trennt der Schrottplatz Eisen und Stahl von anderen Metallen."}
];
