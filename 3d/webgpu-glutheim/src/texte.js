// Texte der neuen Salzhafen-Welt: Leute, Hinweistafeln, Tipps beim Laden.
// Auftraege, Dank und alles aus dem Labor stehen in regeln.js (wortgleich mit dem alten Salzhafen).
// figur = Datei der Figur; wissen = Zusatzsaetze nach dem Dank, wenn der Auftrag geloest ist
export const LEUTE=[
 {id:'hanne',n:'Hafenmeisterin Hanne',k:'Hanne',x:14.2,z:-40.2,d:[-.7,.7]},
 {id:'finn',n:'Fischer Finn',k:'Finn',x:11.6,z:-10.9,d:[-1,.35],wissen:['Schau dir den alten Kran an! Früher liefen Menschen innen in einem großen Rad und hoben so schwere Fässer.']},
 {id:'kira',n:'Bauarbeiterin Kira',k:'Kira',x:1.4,z:55.2,d:[.4,-.9],wissen:['Beim Sieben trennt man nach der Korngröße: Der Kies bleibt oben, der Sand fällt durch.']},
 {id:'lotte',n:'Köchin Lotte',k:'Lotte',x:11.2,z:13.75,d:[-1,-.12],wissen:['Probier mal: Salz löst sich in Wasser, in Öl aber nicht. Darum rührt man es zuerst in den Essig und nicht ins Öl.']},
 {id:'jorge',n:'Kapitän Jorge',k:'Jorge',x:-13.6,z:9.6,d:[.6,-.6],wissen:['In einem Liter Meerwasser stecken ungefähr 35 Gramm Salz. Davon bekommt man nur noch mehr Durst!']},
 {id:'ole',n:'Hafenarbeiter Ole',k:'Ole',x:-45.6,z:10.4,d:[-1,.25],wissen:['Öl schwimmt oben, weil es eine kleinere Dichte als Wasser hat.']},
 {id:'mia',n:'Mia vom Brunnen',k:'Mia',x:34.3,z:-4.9,d:[.9,.3],wissen:['Trübes Wasser wird klar, wenn der Sand im Filter bleibt. Trinken darf man es trotzdem erst, wenn auch keine Keime mehr drin sind.']},
 {id:'sami',n:'Salzsieder Sami',k:'Sami',x:20.2,z:55.0,d:[-1,-.2],wissen:['Schau mal ins Siedehaus: In der großen Pfanne dampft die Sole ein, bis nur noch Salz übrig ist.']},
 {id:'bus',figur:'bodo_hafen',n:'Busfahrer Bodo',k:'Bodo',x:17.6,z:25.9,d:[-1,-.15]},
];
export const HANNE_START=['Willkommen in Salzhafen! Ich bin Hanne, die Hafenmeisterin.','Der Sturm hat alles durcheinandergewirbelt: Sand im Salz, Öl im Wasser, Eisen im Schwefel … lauter Gemische!','Unsere Küsten-Stoffmon fressen nur Reinstoffe. Ein Gemisch rühren sie nicht an.','Sprich mit den Leuten im Hafen. Ihre Gemische kannst du im Trennlabor trennen – oben im Haus mit dem orangen Dach.','Wenn du 5 Leuten geholfen hast, wartet meine große Prüfung auf dich.'];
export const BODO={mit:'Moin, Trennmeister! Linie 7 fährt zurück nach Kolbenhausen – und für dich jetzt auch weiter nach Funkenstadt. Dort geht es um chemische Reaktionen.',ohne:'Moin! Linie 7 fährt zurück nach Kolbenhausen. Nach Funkenstadt nehme ich nur Trennmeister mit – besteh zuerst Hannes große Prüfung.'};
export const WELTEN={3:'Funkenstadt',4:'Glutheim',5:'Erzberg',6:'Neonstadt',7:'Kristalltal',8:'Voltaburg',9:'Wolkenfels',10:'Sauerbrunn',11:'Kettenstadt'};
// Weg des Salzes: drei Schautafeln mit je einer Frage. a[0] ist immer richtig (wird gemischt). x,z = Tafel, d = Blickrichtung der Tafel
export const STATIONEN={
 saline:{n:'Saline',siegel:'Sonnen-Siegel',x:34.4,z:71.6,d:[0,-1],
  t:['In diesen flachen Becken steht Salzwasser, man sagt dazu Sole. Sonne und Wind arbeiten hier ganz ohne Feuer.','Manche Becken sind rosa. In sehr salzigem Wasser leben winzige Algen, und die färben es so.'],
  f:'Was passiert mit dem Wasser in den Becken?',
  a:[['Es verdunstet. Das Salz bleibt zurück.','Genau! Das Wasser geht als Gas in die Luft. Das Salz bleibt im Becken und bildet Kristalle.'],['Es versickert und nimmt das Salz mit.','Dann wäre das Salz ja auch weg! Schau mal auf den Rand der Becken.'],['Es verwandelt sich in Salz.','Wasser wird nicht zu Salz. Das Salz war schon vorher im Wasser gelöst.']]},
 gradier:{n:'Gradierwerk',siegel:'Wind-Siegel',x:87.0,z:67.4,d:[-.707,-.707],
  t:['Diese lange Wand heißt Gradierwerk. Darin stecken Tausende Zweige vom Schwarzdorn.','Oben läuft die Sole hinein und tropft ganz langsam von Zweig zu Zweig nach unten.'],
  f:'Warum tropft die Sole über so viele Zweige?',
  a:[['So hat sie eine riesige Oberfläche, und mehr Wasser verdunstet.','Richtig! Viele kleine Tropfen haben zusammen eine sehr große Oberfläche. Unten kommt viel salzigere Sole an.'],['Die Zweige geben Salz ab.','Holz enthält kein Kochsalz. Das Salz kommt aus der Sole selbst.'],['Die Dornen sieben das Salz heraus.','Gelöstes Salz kann man nicht heraussieben. Seine Teilchen sind viel zu klein.']]},
 siede:{n:'Siedehaus',siegel:'Feuer-Siegel',x:21.25,z:58.4,d:[-1,0],
  t:['Drinnen steht die große Siedepfanne. Darin kocht die starke Sole, bis Salz übrig bleibt.','Das Trennverfahren heißt Eindampfen.'],
  f:'Warum bleibt das Salz beim Eindampfen in der Pfanne?',
  a:[['Wasser siedet bei etwa 100 °C, Salz erst weit über 1000 °C.','Stimmt! Das Wasser wird zu Dampf, das Salz bleibt. Eindampfen nutzt die verschiedenen Siedetemperaturen.'],['Salz ist magnetisch und klebt an der Pfanne.','Kochsalz ist nicht magnetisch. Mit einem Magneten trennt man zum Beispiel Eisen ab.'],['Salz ist leichter als Wasser und schwimmt oben.','Kochsalz hat eine größere Dichte als Wasser. Ungelöste Kristalle sinken nach unten.']]},
};
export const FOLGE=['saline','gradier','siede'];
export const TIPPS=['Eine Saline gewinnt Salz nur mit Sonne und Wind.','Früher war Salz so wertvoll, dass man es „weißes Gold“ nannte.','Kochsalz bildet würfelförmige Kristalle.','Schwarzdorn-Zweige überziehen sich im Gradierwerk mit der Zeit mit „Dornstein“ aus Kalk und Gips.','Küsten-Stoffmon fressen nur Reinstoffe. Gemische rühren sie nicht an.'];
// Kuesten-Stoffmon: Name, Stoff, Name der entwickelten Form (ab Stufe 3 im Team), Fundort fuers Forscherbuch
export const STOFFMON={salzling:['Salzling','Salz','Salzkristor','bei den Salzbecken der Saline'],destillo:['Destillo','Wasser','Destillaris','am Siedehaus'],sandkrab:['Sandkrab','Sand','Dünkrab','am Strand bei Kiras Sandburg'],ferrox:['Ferrox','Eisen','Ferrodon','beim alten Anker in den Dünen']};
