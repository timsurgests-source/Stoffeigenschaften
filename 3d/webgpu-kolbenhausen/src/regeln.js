// Regeln und Texte ausserhalb des Labors: wer was sagt, was in den Truhen liegt, welche Legende was schenkt, wofuer es Ausruestung gibt.
// Der Teil zwischen WORTGLEICH und ENDE WORTGLEICH stammt Zeile fuer Zeile aus ../../kolbenhausen.html, jeder Text zwischen TEXTE und ENDE TEXTE steht dort genauso.
// "node bau/vergleich.mjs" prueft, dass beide gleich bleiben. Labor, Begegnung, Team und Arena laufen unveraendert in kern1.js.
// WORTGLEICH
const MONS={
 atomaxis:['Atomaxis','Element','nördlich des Labors','elektrischen Strom leitet','Jedes chemische Element hat seine eigene Protonenzahl. Kupferatome haben zum Beispiel 29 Protonen.'],
 energeonis:['Energeonis','Energie','am Weg zum Vulkan','Wärme gut leitet','Metalle wie Kupfer leiten Wärme gut. Deshalb werden manche Topfgriffe aus anderen Materialien hergestellt.'],
 omniversum:['Omniversum','Alle Welten','am südlichen Dorfrand','sich in Wasser löst','Salz und Zucker lösen sich beide in Wasser. Ihre Lösungen unterscheiden sich aber in der elektrischen Leitfähigkeit.'],
 verdigris:['Verdigris','Kupfer','am Rand der Mine','elektrischen Strom leitet','An feuchter Luft kann sich auf Kupfer eine grüne Patina bilden.'],
 prismara:['Prismara','Licht','auf der südöstlichen Wiese','Licht durchlässt','Ein Glasprisma bricht unterschiedliche Farben verschieden stark. So wird das Spektrum von weißem Licht sichtbar.'],
 kryolith:['Kryolith','Eis','am Schneefeld','bei 0 °C gefriert','Bei Normaldruck gefriert reines Wasser bei 0 °C. Die Wassermoleküle bilden dabei ein Kristallgitter.'],
 flammi:['Flammi','Feuer','am Vulkan','brennbar ist'],tropfi:['Tropfi','Wasser','am See','sich in Wasser löst'],magnetix:['Magnetix','Magnet','in der Mine','magnetisch ist'],brocki:['Brocki','Gestein','in der Mine','eine Dichte zwischen 1,5 und 3 g/cm³ hat'],voltaro:['Voltaro','Strom','auf der Wiese','elektrischen Strom leitet'],frosti:['Frosti','Eis','im Schneefeld','schon unter 0 °C schmilzt'],zitrolli:['Zitrolli','Säure','im Zitronenhain','sauer ist'],laugo:['Laugo','Lauge','am See','alkalisch ist'],flaumi:['Flaumi','Schwebe','auf der Wiese','eine kleinere Dichte als Wasser hat']};
const REWARD={kristallo:['Kristallo','Kristall','beim Labor',5.6,5.2],atomion:['Atomion','Element','beim Labor',14.4,7.2]},rewards=[];
const legendGifts={verdigris:'h_kristall',prismara:'b_spektro',kryolith:'s_spikes',atomaxis:'r_pse',energeonis:'r_volta',omniversum:'k_krone'};
const LEGENDS=Object.keys(legendGifts),WILD=Object.keys(MONS).filter(id=>!legendGifts[id]);
const routes=[
 ['Dorfplatz',3,11,'k_kappe b_schutz c_blau r_tasche s_flitzer'],
 ['Seeufer',-13,12,'k_bade b_tauch c_aqua s_watt w_pipette'],
 ['Westufer',-24,8,'k_hafen b_kompass c_meer s_gummi r_gross'],
 ['Alte Mine',-7,-19,'k_bau c_leder s_sicher r_lampe w_hammer'],
 ['Schneefeld',-28,-12,'k_bommel b_lupe c_salz h_gummi w_leucht'],
 ['Vulkan',14,-17,'k_feuerhelm b_schweiss h_hitze c_funken w_loescher'],
 ['Zitronenhain',26,2,'b_sonne c_tarn h_glueck s_gras w_ballon'],
 ['Labor',13,8,'k_helm b_mono h_nitril c_indi w_baukasten'],
 ['Blitzwiese',10,21,'h_isolier r_akku w_magnet s_rakete b_3d'],
 ['Arena',-5,-3,'k_zyl c_gold w_pokal h_funken r_umhang'],
 ['Südostweg',28,20,'k_wolke b_klima w_neon c_recy w_kolben']
];
const CHEST_QUIZ={
 'Dorfplatz':['Woran erkennst du eine chemische Reaktion?','Es entsteht ein neuer Stoff mit neuen Eigenschaften.','Ein Stoff wird nur kleiner geschnitten.','Ein Stoff wird nur warm.'],
 'Seeufer':['Du rührst Kochsalz in Wasser, bis du es nicht mehr siehst. Wo ist das Salz?','Es ist gelöst und noch im Wasser.','Es ist für immer verschwunden.','Es ist als Gas entwichen.'],
 'Westufer':['Wie bekommst du das Salz aus Salzwasser zurück?','Das Wasser verdampfen lassen.','Das Salzwasser durch einen Filter gießen.','Einen Magneten hineinhalten.'],
 'Alte Mine':['Welcher Stoff wird von einem Magneten angezogen?','Eisen','Kupfer','Aluminium'],
 'Schneefeld':['Bei welcher Temperatur schmilzt reines Eis bei normalem Luftdruck?','Bei 0 °C','Bei 100 °C','Bei −20 °C'],
 'Vulkan':['Was braucht ein Feuer zum Brennen?','Brennstoff, Sauerstoff und genug Wärme','Nur Brennstoff','Nur genug Wärme'],
 'Zitronenhain':['Zitronensaft enthält Zitronensäure. Wie ist der Saft?','sauer','alkalisch','neutral'],
 'Labor':['Was trägst du im Labor bei jedem Versuch?','Eine Schutzbrille','Eine Sonnenbrille','Nichts, wenn ich vorsichtig bin'],
 'Blitzwiese':['Welcher Stoff leitet elektrischen Strom?','Kupfer','Holz','Glas'],
 'Arena':['Wie trennst du Eisenspäne von Sand am schnellsten?','Mit einem Magneten','Mit Wasser und Rühren','Durch Erhitzen'],
 'Südostweg':['Was gibt die Dichte eines Stoffes an?','Wie viel Gramm ein Kubikzentimeter des Stoffes wiegt','Wie heiß der Stoff ist','Wie gut der Stoff brennt']};
const GEAR_POOL=[2,3,4].flatMap(i=>routes.map(r=>r[3].split(' ')[i]));
const FOES=[['inert','Prof. Inert'],['phlogo','Dr. Phlogo'],['aurelius','Alchemist Aurelius'],['wirrwarr','Baron Wirrwarr'],['salvatore','Marktschreier Salvatore'],['kurzschluss','Graf Kurzschluss'],['nimbus','Nebelfürst Nimbus'],['basilius','Wunderheiler Basilius'],['konsul','Konsul Konsum']];
const signTexts=['Kolbenhausen · ↑ Arena und Mine · ← See · → Zitronenhain · ↖ Schneefeld · ↗ Vulkan','Alte Mine. Vorsicht: Im Geröll wohnen Stoffmon!','Zitronenhain. Hier wachsen saure Früchte.','Schneefeld. Hier ist es so kalt, dass Wasser gefriert.','Zum Vulkan. Heiß, heißer, am heißesten!'];
const VO={"Willkommen in der Arena! Ich bin Marie, die Arenaleiterin.":"marie_1","Hier kämpft man mit Wissen über Stoffe: Beantwortest du eine Frage richtig, greift dein Stoffmon an. Liegst du falsch, greift meins an. Los geht’s!":"marie_2","Schön, dich wiederzusehen! Lust auf eine Revanche?":"marie_3","Du hast den Arena-Orden! Soll ich dich nach Salzhafen an die Küste fahren?":"bus_3","Hallo! Ich bin Prof. Kolbe, der Chemiker von Kolbenhausen.":"prof_1","In unserer Gegend leben Stoffmon. Sie fressen Stoffe – aber jedes Stoffmon mag nur Stoffe mit ganz bestimmten Eigenschaften.":"prof_2","Ein Flammi zum Beispiel frisst nur Stoffe, die brennbar sind. Aber welche Stoffe brennen? Das findest du im Labor heraus!":"prof_3","Im Labor bestimmst du Schmelz- und Siedetemperatur, Löslichkeit, Dichte, Leitfähigkeit, Magnetismus, Brennbarkeit – und ob ein Stoff sauer, neutral oder alkalisch ist.":"prof_4","In der Umgebung liegen Stoffproben herum – schau am See, in der Mine, am Vulkan, im Schneefeld und im Zitronenhain.":"prof_5","Geh durch die Labortür neben mir und mach deinen ersten Versuch!":"prof_6","In der Umgebung liegen noch Stoffproben herum – schau am See, in der Mine, am Vulkan, im Schneefeld und im Zitronenhain.":"prof_7","Du hast alle Stoffproben der Umgebung gefunden!":"prof_8","Stark, dein erster Versuch! Hier, nimm dieses Taschenlabor mit.":"prof_9","Damit kannst du überall forschen: Tippe einfach oben auf „Labor“.":"prof_10","Untersuche alle Stoffe, die du findest. Was du über sie herausfindest, steht in deinem Forscherbuch.":"prof_11","Ich fahre nach Salzhafen an der Küste.":"bus_1","Mitfahren dürfen aber nur Forscher mit dem Arena-Orden. Komm wieder, wenn du Marie besiegt hast!":"bus_2","Ach, du forschst? Wie schön! Nimm dieses Päckchen Zucker mit.":"oma_1","Ob Zucker wohl brennt? Und schmilzt er in der Pfanne? Probier es aus!":"oma_2","Weißt du schon, bei welcher Temperatur Zucker schmilzt? Beim Karamell kochen ist das wichtig!":"oma_3","Hallo! Für deine Forschung schenke ich dir eine Flasche Speiseöl.":"koch_1","Schwimmt Öl eigentlich auf Wasser? Das wollte ich schon immer wissen!":"koch_2","In der Küche sind viele Stoffe: Salz, Zucker, Öl, Essig … Jeder hat andere Eigenschaften.":"koch_3","Am See leben Tropfi. Die mögen Stoffe, die sich in Wasser lösen. Manchmal taucht hier auch ein Laugo auf – das mag nur alkalische Stoffe!":"lina_1","In der Mine leben Magnetix und Brocki. Und irgendwo hier liegt ein Stück Kupfer herum!":"bea_1","Flammi lieben Stoffe, die brennen. Hier am Vulkan gibt es gelben Schwefel. Vorsicht: Beim Verbrennen riecht er stechend!":"vito_1"};
for(let c=0;c<10;c++)VO[c<4?'Halt! In die Arena darf nur, wer mindestens 4 verschiedene Stoffmon gefangen hat. Du hast '+c+'.':'Du hast '+c+' verschiedene Stoffmon gefangen – stark! Die Arena ist offen. Viel Glück bei Arenaleiterin Marie!']=c<4?['guard_1','guard_'+(c+2)]:['guard_'+(c+2),'guard_12'];
// ENDE WORTGLEICH
export {MONS,REWARD,legendGifts,LEGENDS,WILD,routes,CHEST_QUIZ,GEAR_POOL,FOES,signTexts,VO};
// TEXTE
const HALLO=['Hallo! Ich bin Prof. Kolbe, der Chemiker von Kolbenhausen.','In unserer Gegend leben Stoffmon. Sie fressen Stoffe – aber jedes Stoffmon mag nur Stoffe mit ganz bestimmten Eigenschaften.','Ein Flammi zum Beispiel frisst nur Stoffe, die brennbar sind. Aber welche Stoffe brennen? Das findest du im Labor heraus!','Im Labor bestimmst du Schmelz- und Siedetemperatur, Löslichkeit, Dichte, Leitfähigkeit, Magnetismus, Brennbarkeit – und ob ein Stoff sauer, neutral oder alkalisch ist.','In der Umgebung liegen Stoffproben herum – schau am See, in der Mine, am Vulkan, im Schneefeld und im Zitronenhain.'];
// z = Stand: {neu, first, proben, caught, won, finale, finaleWon}
export const KOLBE={
 finale:['Gut, dass du da bist! Alle neun Gegenspieler aus den Chemie-Welten sind nach Kolbenhausen gekommen.','Sie verbreiten ihre Behauptungen jetzt gemeinsam. Widerlege sie mit Fakten und zeig ihnen, dass alle Welten der Chemie zusammenhängen!'],
 danach:['Weltenmeister:in! Du hast alle neun Gegenspieler widerlegt.','Omnion wartet neben dem Labor auf dich. Du kannst das Gipfeltreffen jederzeit noch einmal ansehen.'],
 normal:z=>z.neu?HALLO:[!z.first?'Geh durch die Labortür neben mir und mach deinen ersten Versuch!':z.proben<8?'In der Umgebung liegen noch Stoffproben herum – schau am See, in der Mine, am Vulkan, im Schneefeld und im Zitronenhain.':'Du hast alle Stoffproben der Umgebung gefunden!'],
};
export const BODO={mit:'Du hast den Arena-Orden! Soll ich dich nach Salzhafen an die Küste fahren?',ohne:['Ich fahre nach Salzhafen an der Küste.','Mitfahren dürfen aber nur Forscher mit dem Arena-Orden. Komm wieder, wenn du Marie besiegt hast!'],nach:'Nach Salzhafen fahren',hier:'Hierbleiben'};
export const WAECHTER=c=>[c<4?'Halt! In die Arena darf nur, wer mindestens 4 verschiedene Stoffmon gefangen hat. Du hast '+c+'.':'Du hast '+c+' verschiedene Stoffmon gefangen – stark! Die Arena ist offen. Viel Glück bei Arenaleiterin Marie!'];
// Geschenke: [Stoff, beim ersten Mal, spaeter]
export const GESCHENK={
 oma:['zucker',['Ach, du forschst? Wie schön! Nimm dieses Päckchen Zucker mit.','Ob Zucker wohl brennt? Und schmilzt er in der Pfanne? Probier es aus!'],'Weißt du schon, bei welcher Temperatur Zucker schmilzt? Beim Karamell kochen ist das wichtig!'],
 koch:['oel',['Hallo! Für deine Forschung schenke ich dir eine Flasche Speiseöl.','Schwimmt Öl eigentlich auf Wasser? Das wollte ich schon immer wissen!'],'In der Küche sind viele Stoffe: Salz, Zucker, Öl, Essig … Jeder hat andere Eigenschaften.'],
};
export const NEU_IM_BUCH=n=>'Neu im Forscherbuch: '+n+'.';
export const SAGT={
 lina:['Am See leben Tropfi. Die mögen Stoffe, die sich in Wasser lösen. Manchmal taucht hier auch ein Laugo auf – das mag nur alkalische Stoffe!'],
 bea:['In der Mine leben Magnetix und Brocki. Und irgendwo hier liegt ein Stück Kupfer herum!'],
 vito:['Flammi lieben Stoffe, die brennen. Hier am Vulkan gibt es gelben Schwefel. Vorsicht: Beim Verbrennen riecht er stechend!'],
};
export const MARIE=won=>[won?'Schön, dich wiederzusehen! Lust auf eine Revanche?':'Willkommen in der Arena! Ich bin Marie, die Arenaleiterin.','Hier kämpft man mit Wissen über Stoffe: Beantwortest du eine Frage richtig, greift dein Stoffmon an. Liegst du falsch, greift meins an. Los geht’s!'];
// Tueren: [wer spricht, Text]
export const TUER={
 d_lab:['Tür','Die Labortür ist noch zu. Sprich zuerst mit Prof. Kolbe – er steht direkt rechts daneben.'],
 d_arena:['Tür','Die Arena ist verschlossen. Der Wächter steht davor.'],
 d_home:['Zuhause','Hier wohnst du.'],
 d_oma:['Tür','Niemand da. Oma Hilde ist draußen im Garten.'],
 d_huette:['Zettel an der Tür','Bin forschen! Tipp: Frosti mögen Stoffe, die schon unter 0 °C schmelzen oder unter 100 °C sieden.'],
};
export const FUND=(n,look)=>['Du hast eine Probe gefunden: '+n+' ('+look+').','Sie steht jetzt in deinem Stoffschrank. Untersuche sie im Labor!'];
export const TRUHE={schloss:'Die Truhe hat ein Rätselschloss.',auf:'Richtig! Die Truhe springt auf.',zu:'Das Schloss bleibt zu. Lies die Frage noch einmal genau.',hast:'Du besitzt diesen Fund bereits.'};
export const LEGENDE={neu:'Neu im Forscherbuch',alt:'Bereits im Forscherbuch',text:([n,,ort,mag])=>n+' lebt '+ort+'. Es mag zum Beispiel einen Stoff, der '+mag+'.'};
export const GEFANGEN=(n,ort)=>n+' ist schon in deinem Team. Es lebt '+ort+'.';
export const GEGNER=['Wir sind alle hier! Glaubst du etwa, du kannst uns mit Fakten widerlegen?','Sprich mit Prof. Kolbe, dann beginnt das Gipfeltreffen.'];
export const OMNION=['Omnion ist legendär und gehört jetzt zu deinem Team.','Aus allen elf Welten zusammen ist es entstanden: Stoffe, Teilchen, Reaktionen und Energie hängen zusammen.'];
// Zeilen fuer den QR-Code der Abgabe
export const ABGABE=(name,mon,proben,leute)=>['Stoffmon 3D – Kolbenhausen','Name: '+(name||'–'),'Datum: '+new Date().toLocaleDateString('de-DE'),'Stoffmon gefangen: '+mon+'/9','Stoffproben: '+proben+'/8','Leute: '+leute+'/8'];
// ENDE TEXTE
export const WELTEN={3:'Funkenstadt',4:'Glutheim',5:'Erzberg',6:'Neonstadt',7:'Kristalltal',8:'Voltaburg',9:'Wolkenfels',10:'Sauerbrunn',11:'Kettenstadt'};
// Welcher Fund steckt in welcher Truhe (die ersten beiden Teile der Liste)? Die Kennung ist "chest-" und das erste Teil
export const truheVon=n=>{const r=routes.find(r=>r[0]===n),t=r[3].split(' ').slice(0,2);return{id:'chest-'+t[0],teile:t}};
// Wie viele der 33 Belohnungsteile hat man sich verdient?
export const verdient=(wild,proben,leute,won,n)=>Math.min(GEAR_POOL.length,wild+proben+leute+(won?3:0)+(n===42?5:0));
