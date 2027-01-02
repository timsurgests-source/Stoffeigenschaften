// Wer und was steht wo in Kolbenhausen? x = Osten, z = Sueden (Meter, 0/0 ist die Mitte des Dorfplatzes mit dem Grossen Kolben), d = Blickrichtung.
// Die Kuerzel (id) sind dieselben wie im bisherigen Kolbenhausen: Beide Fassungen teilen sich den Spielstand.
export const START=[0,15,Math.PI];
export const LEUTE=[
 {id:'prof',figur:'kolbe',x:15.4,z:-14.6,d:[-.45,.9]},{id:'bus',figur:'bodo',x:18,z:75.2,d:[-.9,-.45]},{id:'guard',figur:'waechter',x:-8,z:-34.4,d:[0,1]},{id:'oma',figur:'hilde',x:-22,z:45,d:[.45,.9]},
 {id:'koch',figur:'karl',x:-13.4,z:8,d:[1,.15]},{id:'lina',figur:'lina',x:-58,z:8,d:[.9,-.3]},{id:'bea',figur:'bea',x:15.6,z:-81.5,d:[.35,.94]},{id:'vito',figur:'vito',x:61,z:-58,d:[-.95,.3]},
];
// Stoffproben zum Aufheben: ein Glas auf einem kleinen Holzkaestchen
export const PROBEN=[{id:'kupfer',x:30,z:-101,d:[-.4,.9]},{id:'schwefel',x:88,z:-68,d:[-.8,.6]},{id:'alu',x:12,z:97,d:[-.3,-.95]},{id:'ethanol',x:-61,z:-94,d:[.4,.9]},{id:'essig',x:75.4,z:-5,d:[-.3,.95]},{id:'kalkwasser',x:-115.4,z:20,d:[.9,.4]}];
// Stoffmon: wo sie leben und wie sie sich bewegen (huepf = kleine Spruenge, schweb = gleitet in der Luft h Meter ueber dem Boden), r = Umkreis, s = Groesse
export const MON=[
 {sp:'flammi',x:80,z:-76,r:2.0,art:'huepf',s:.9},{sp:'tropfi',x:-61.6,z:24,r:1.5,art:'huepf',s:.9},{sp:'laugo',x:-116,z:4,r:1.6,art:'huepf',s:.9},
 {sp:'magnetix',x:10,z:-94,r:1.8,art:'schweb',h:.16,s:.9},{sp:'brocki',x:28,z:-90,r:1.8,art:'huepf',s:.95},{sp:'voltaro',x:-38,z:102,r:2.1,art:'schweb',h:.30,s:.9},
 {sp:'flaumi',x:48,z:97,r:2.1,art:'schweb',h:.55,s:.9},{sp:'frosti',x:-52,z:-92,r:1.9,art:'huepf',s:.9},{sp:'zitrolli',x:86,z:8,r:1.6,art:'huepf',s:.9},
];
export const IMWEG=[];                                         // steht der Begegnungskamera im Weg, ohne auf der Laufkarte zu sein (x, z, Halbmesser)
export const GROSS={flammi:'flammdor',tropfi:'tropfaron',magnetix:'magnetron',brocki:'brockaton',voltaro:'voltarion',flaumi:'flaumara',frosti:'frostaria',zitrolli:'zitronix',laugo:'laugolia'};   // Form ab Stufe 3
// Legenden: schweben an ihrem Platz und schenken ein Ausruestungsteil. Die Belohnungen der Raetselproben und Omnion stehen beim Labor
export const LEGENDEN=[{sp:'atomaxis',x:10,z:-41,d:[-.3,.95]},{sp:'energeonis',x:46,z:-46,d:[-.8,.6]},{sp:'omniversum',x:-25,z:60,d:[.3,.95]},{sp:'verdigris',x:1,z:-86,d:[.7,.7]},{sp:'prismara',x:68,z:99,d:[-.2,-1]},{sp:'kryolith',x:-42,z:-84,d:[-.5,.85]}];
export const BELOHNUNG=[{sp:'kristallo',x:7.4,z:-15.2,d:[.1,1]},{sp:'atomion',x:19.2,z:-15.2,d:[-.4,.9]}],OMNION={x:12.6,z:-12.4,d:[-.4,.9]};
// Schilder in der Reihenfolge s0 bis s4, der Text steht in regeln.js
export const SCHILDER=[{id:'s0',n:'Wegweiser',x:3.6,z:18,d:[0,1],h:3.1},{id:'s1',n:'Warnschild an der Mine',x:20.2,z:-70,d:[0,1],h:2.1},{id:'s2',n:'Schild am Zitronenhain',x:55,z:4.6,d:[-1,0],h:2.1},{id:'s3',n:'Schild am Schneefeld',x:-37,z:-30.6,d:[.94,.34],h:2.1},{id:'s4',n:'Schild am Vulkanweg',x:28,z:-41,d:[-.57,.82],h:2.1}];
export const TRUHEN=[
 {n:'Dorfplatz',x:-20.4,z:18.5,d:[.7,-.72]},{n:'Seeufer',x:-60,z:38,d:[-.95,.3]},{n:'Westufer',x:-118.9,z:26,d:[.98,-.2]},{n:'Alte Mine',x:38,z:-97,d:[-.8,.6]},{n:'Schneefeld',x:-84,z:-95,d:[.8,.6]},{n:'Vulkan',x:101,z:-68,d:[-.6,.8]},
 {n:'Zitronenhain',x:101,z:19,d:[-.9,.3]},{n:'Labor',x:24.9,z:-31,d:[.9,.44]},{n:'Blitzwiese',x:-62,z:103,d:[.9,-.4]},{n:'Arena',x:-30,z:-46,d:[-.3,.95]},{n:'Südostweg',x:93,z:87,d:[-.9,-.3]},
];
// Geraeusche der Stadt: Aufnahme, Meter bis zur halben Lautstaerke, Lautstaerke, Tempo, Quellen (Ort x, y, z, dazu auf Wunsch eigene Reichweite und Staerke 0 bis 1; i = stadt.info)
const BACH=[[-77,18,-80],[-74.4,15,-70],[-77,12,-58],[-77.6,9,-46],[-77,8.6,-34],[-79,7.6,-24]];
export const GERAEUSCHE=[
 ['fluss',8,.50,1,()=>BACH.map((p,i)=>[...p,i===1?16:9,i===1?1:.6])],
 ['giessen',4,.24,.9,i=>[[i.brunnen[0][0],11,i.brunnen[0][2],5,1]]],                                  // Dorfbrunnen
 ['kran',10,.36,1,i=>[[i.kran[0],i.kran[1],i.kran[2],15,i.kranAn||0]]],
 ['flamme',5,.40,1,i=>[...i.schalen.map(p=>[...p,6,i.feuer1||0]),...i.flammen.map(p=>[...p,7,i.feuer2||0])]],
 ['ofen',22,.60,.8,()=>[[98,15,-85,20,.8],[108,24,-118,26,.9]]],                                      // Brodeln der Lava
];
// Baeume, in denen am Tag Singvoegel sitzen
export const SINGEN=[[-10.9,-20.4],[24.6,-19.6],[33,9.6],[-33,-2.4],[17.6,32.4],[-20.6,32.6],[7.4,62.4],[-54.6,22.6],[56.4,-4.6],[89.2,-11.2],[86.6,13],[-5,79.2],[71,81],[-33.4,65]];
// hier klingen Schritte nach Holz: Bootssteg, Bachbruecke, Veranda der Huette (x von, x bis, z von, z bis)
export const HOLZ=[[-71,-58.6,3.6,6.4],[-81,-73.4,-33,-29.8],[-73.5,-62.5,-97.6,-94.6]];
// kleine Hinweise auf dem Ladebild
export const TIPPS=['Der goldene Stern zeigt dir, wo es weitergeht. Tippe ihn an, dann läufst du von allein hin.','Der Große Kolben auf dem Dorfplatz füllt sich mit allem, was du entdeckst. Zweiundvierzig Dinge machen ihn voll.','Elf Truhen sind gut versteckt. Du siehst sie erst, wenn du nahe dran bist.','Jedes Stoffmon frisst nur Stoffe mit einer bestimmten Eigenschaft. Im Labor findest du heraus, welche das sind.','Fängst du ein Stoffmon, dann verändert sich auch seine Gegend. Schau dich danach gut um!','Im Menü kannst du die Tageszeit ändern. Nachts leuchtet die Lava am Vulkan besonders schön.'];
// VORLAEUFIG, bis ablauf.js und spiel.js umgebaut sind
export const HAEUSER={},ALLTAG=[],TIPP='',THEMA='',HOCHGRAS={};
