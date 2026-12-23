// Alle Texte der Probewelt: Leute, Aufgabe, Tipps beim Laden. Fragen: a[0] ist immer richtig (wird gemischt)
export const LEUTE=[
 {id:'hanne',n:'Hanne',rolle:'Hafenmeisterin',x:14.2,z:-40.2,d:[-.7,.7]},
 {id:'lotte',n:'Lotte',rolle:'Salzbäuerin',x:34.4,z:71.6,d:[-.2,-1],station:'saline'},
 {id:'mia',n:'Mia',rolle:'hilft am Gradierwerk',x:88.0,z:66.4,d:[-1,-.2],station:'gradier'},
 {id:'sami',n:'Sami',rolle:'Salzsieder',x:20.2,z:55.0,d:[-1,-.2],station:'siede'},
 {id:'finn',n:'Finn',rolle:'Kranwärter',x:10.7,z:-11.2,d:[-.3,1],t:['Dieser Kran ist aus Holz. Früher liefen Menschen innen in einem großen Rad und hoben so schwere Fässer.','Schau dir das Pflaster an, wenn die Sonne tief steht. Jede Pfütze ist ein Spiegel!']},
 {id:'bodo_hafen',n:'Bodo',rolle:'Markthändler',x:13.3,z:18.6,d:[-1,.1],t:['Salz, Körbe, alles frisch! Probier mal: Salz löst sich in Wasser, in Öl aber nicht.','Darum rührt man das Salz zuerst in den Essig. Das Öl kommt erst danach in die Salatsoße.']},
 {id:'jorge',n:'Jorge',rolle:'Seefahrer',x:-13.6,z:9.6,d:[.6,-.6],t:['Na, gefällt dir mein Schiff? Trinkwasser ist an Bord wertvoller als Gold.','In einem Liter Meerwasser stecken ungefähr 35 Gramm Salz. Davon bekommt man nur noch mehr Durst!']},
 {id:'ole',n:'Ole',rolle:'Fischer',x:-45.6,z:10.4,d:[-1,.25],t:['Pssst, die Fische! Siehst du den Glanz auf dem Wasser? Das ist zum Glück nur die Sonne und kein Öl.','Öl schwimmt oben, weil es eine kleinere Dichte als Wasser hat.']},
 {id:'kira',n:'Kira',rolle:'baut Sandburgen',x:1.4,z:55.2,d:[.4,-.9],t:['Für meine Burg brauche ich feinen Sand. Den siebe ich!','Beim Sieben trennt man nach der Korngröße: Der Kies bleibt oben, der Sand fällt durch.']},
];
export const STATIONEN={
 saline:{n:'Saline',siegel:'Sonnen-Siegel',wer:'lotte',ziel:[34.4,71.6],
  t:['In diesen flachen Becken steht Salzwasser, wir sagen dazu Sole. Sonne und Wind arbeiten für uns, ganz ohne Feuer.','Manche Becken sind rosa. In sehr salzigem Wasser leben winzige Algen, und die färben es so.'],
  f:'Was passiert mit dem Wasser in den Becken?',
  a:[['Es verdunstet. Das Salz bleibt zurück.','Genau! Das Wasser geht als Gas in die Luft. Das Salz bleibt im Becken und bildet Kristalle.'],['Es versickert und nimmt das Salz mit.','Dann wäre das Salz ja auch weg! Schau mal auf den Rand der Becken.'],['Es verwandelt sich in Salz.','Wasser wird nicht zu Salz. Das Salz war schon vorher im Wasser gelöst.']]},
 gradier:{n:'Gradierwerk',siegel:'Wind-Siegel',wer:'mia',ziel:[88.0,66.4],
  t:['Diese lange Wand heißt Gradierwerk. Darin stecken Tausende Zweige vom Schwarzdorn.','Oben läuft die Sole hinein und tropft ganz langsam von Zweig zu Zweig nach unten.'],
  f:'Warum tropft die Sole über so viele Zweige?',
  a:[['So hat sie eine riesige Oberfläche, und mehr Wasser verdunstet.','Richtig! Viele kleine Tropfen haben zusammen eine sehr große Oberfläche. Unten kommt viel salzigere Sole an.'],['Die Zweige geben Salz ab.','Holz enthält kein Kochsalz. Das Salz kommt aus der Sole selbst.'],['Die Dornen sieben das Salz heraus.','Gelöstes Salz kann man nicht heraussieben. Seine Teilchen sind viel zu klein.']]},
 siede:{n:'Siedehaus',siegel:'Feuer-Siegel',wer:'sami',ziel:[20.2,55.0],
  t:['Drinnen steht unsere große Pfanne. Darin kochen wir die starke Sole, bis Salz übrig bleibt.','Das Trennverfahren heißt Eindampfen.'],
  f:'Warum bleibt das Salz beim Eindampfen in der Pfanne?',
  a:[['Wasser siedet bei etwa 100 °C, Salz erst weit über 1000 °C.','Stimmt! Das Wasser wird zu Dampf, das Salz bleibt. Eindampfen nutzt die verschiedenen Siedetemperaturen.'],['Salz ist magnetisch und klebt an der Pfanne.','Kochsalz ist nicht magnetisch. Mit einem Magneten trennt man zum Beispiel Eisen ab.'],['Salz ist leichter als Wasser und schwimmt oben.','Kochsalz hat eine größere Dichte als Wasser. Ungelöste Kristalle sinken nach unten.']]},
};
export const FOLGE=['saline','gradier','siede'];
export const HANNE={
 start:['Willkommen im Salzhafen! Ich bin Hanne, die Hafenmeisterin.','Unsere alte Salztruhe hier ist mit drei Siegeln verschlossen. Du bekommst sie auf dem Weg des Salzes.','Geh zuerst zur Saline, dann zum Gradierwerk und zuletzt zum Siedehaus. Der goldene Stern zeigt dir den Weg.'],
 unterwegs:['Dir fehlen noch Siegel. Folge dem goldenen Stern!'],
 fertig:['Du hast alle drei Siegel! Dann dürfen wir die Truhe endlich öffnen.'],
 danach:['Du kennst jetzt den Weg des Salzes. Schau dir den Hafen auch einmal bei Nacht an!'],
};
export const TIPPS=['Eine Saline gewinnt Salz nur mit Sonne und Wind.','Früher war Salz so wertvoll, dass man es „weißes Gold“ nannte.','Kochsalz bildet würfelförmige Kristalle.','Schwarzdorn-Zweige überziehen sich im Gradierwerk mit der Zeit mit „Dornstein“ aus Kalk und Gips.'];
export const STOFFMON={salzling:'Salzling',destillo:'Destillo',sandkrab:'Sandkrab',tropfi:'Tropfi'};
