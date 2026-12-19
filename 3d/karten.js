// ================= Eigene, größere 3D-Karten je Welt (wird von build_welt.py in welt.html eingesetzt) =================
// Ohne Eintrag hier baut sich eine 3D-Welt aus der Karte des 2D-Spiels (44 × 32 Felder, in den Welten 3 bis 11 fast gleich).
// Eine Welt mit Eintrag bekommt eine eigene, größere Karte. Jede Person, jede Tür, jedes Schild und jede Truhe des
// 2D-Spiels hat dort einen festen Platz; t bzw. dt merken sich das Feld im 2D-Spiel.
// Das 2D-Spiel bleibt unverändert und rechnet weiter (Gespräche, Aufgaben, Fangen, Speichern). Die 3D-Seite übersetzt nur:
//   Steht der Forscher im hohen Gras, steht er im 2D-Spiel auf einem Feld derselben Grasart, sonst auf einem ruhigen Platzfeld.
// Neu sind Alltagsorte (alltag): Gegenstände aus dem Alltag mit einer Frage. Wer richtig antwortet, sammelt sie (siehe build_welt.py).
const KARTEN={
 10(M0){ // Sauerbrunn: Kurstadt mit Sauerbrunnen, Tropfsteinhöhle, Kurpark, Schwimmbad und einem begehbaren Wohnhaus
  const MW=64,MH=46,M=[];for(let y=0;y<MH;y++)M.push(new Array(MW).fill('.'));
  const set=(x,y,c)=>{if(x>=0&&y>=0&&x<MW&&y<MH)M[y][x]=c},rect=(x,y,w,h,c)=>{for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)set(i,j,c)};
  const hl=(x1,x2,y,c='=')=>{for(let x=x1;x<=x2;x++)set(x,y,c)},vl=(x,y1,y2,c='=')=>{for(let y=y1;y<=y2;y++)set(x,y,c)};
  // Felsen hinter der Höhle, Höhlengang (hohes Gras „i“), Kurpark (hohes Gras „j“ mit Blumenrand), Gemüsebeete, Badebecken
  rect(2,2,15,3,'^');rect(2,5,4,5,'^');rect(11,5,3,2,'^');
  rect(3,11,10,7,'a');rect(4,12,8,5,'i');
  rect(23,27,15,11,'f');rect(24,28,13,9,'j');
  rect(47,4,4,3,'g');rect(57,10,4,3,'f');
  rect(48,34,9,6,'p');rect(49,35,7,4,'~');
  // Marktplatz mit Brunnen und Bushaltebucht
  rect(24,15,16,9,'p');rect(56,21,6,3,'p');
  // Wege
  hl(3,61,24);vl(31,13,14);vl(44,13,23);hl(40,43,18);vl(54,8,23);
  vl(8,9,10);hl(8,20,10);vl(20,11,23);hl(13,19,15);
  vl(30,25,26);hl(38,58,32);vl(46,25,31);vl(42,31,31);vl(51,31,31);set(52,33,'=');
  vl(19,25,40);hl(4,18,31);vl(15,30,30);vl(16,39,40);hl(17,18,40);vl(8,32,32);
  // Wohnhaus: Mauern „B“, Flur aus Holz „h“, Küche „k“, Bad „u“, Haustür im Norden
  rect(3,33,10,10,'B');rect(4,34,8,8,'h');rect(4,36,4,6,'k');rect(8,36,4,6,'u');set(8,33,'h');
  // Bäume
  [[3,19],[4,18],[7,19],[6,18],[22,5],[23,5],[22,6],[37,4],[38,4],[36,41],[37,42],[25,41],[24,40],[45,41],[44,42],[60,30],[61,31],[15,21],[16,22],[34,4],[58,15],[61,19]].forEach(([x,y])=>set(x,y,'T'));
  for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(x<2||y<2||x>=MW-2||y>=MH-2)set(x,y,'T');
  // Gebäude des 2D-Spiels an ihren neuen Plätzen (Tür: Mitte der unteren Reihe, wie im 2D-Spiel)
  const BP={kurhaus:[28,8,7,5],saeurelabor:[41,8,7,5],gaertnerei:[52,4,5,4],hoehle:[6,5,5,4],schwimmbad:[49,27,5,4],pruefstelle:[40,27,5,4],hausmeisterei:[13,26,5,4],verbraucher:[14,35,5,4]};
  const B=M0.B.map((b,k)=>{const p=BP[b.id]||[4+k*6,40,5,4],o={...b,x:p[0],y:p[1],w:p[2],h:p[3],door:{x:p[0]+(p[2]>>1),y:p[1]+p[3]-1},dt:[b.door.x,b.door.y]};
   if(!BP[b.id])console.warn('Sauerbrunn 3D: kein Platz für Gebäude',b.id);rect(o.x,o.y,o.w,o.h,'B');return o});
  // Leute (auch Trainer und Busfahrer)
  const NP={clara:[33,13,'down'],agnes:[47,13,'left'],iris:[56,8,'left'],juna:[10,9,'down'],nele:[53,31,'left'],tina:[44,31,'left'],helga:[17,30,'left'],vera:[18,39,'left'],
   basilius:[27,19,'right'],lia:[25,22,'down'],jan:[37,16,'down'],bus10:[60,22,'left'],tr_b1:[22,32,'right'],tr_b2:[14,16,'left'],tr_b3:[57,17,'left']};
  let spare=0;
  const N=M0.N.map(n=>{let p=NP[n.id];if(!p){p=[26+2*(spare++%6),16,'down'];console.warn('Sauerbrunn 3D: kein Platz für',n.id)}return {...n,x:p[0],y:p[1],dir:p[2],t:[n.x,n.y]}});
  const SP=[[40,23],[57,22],[28,26],[26,17],[35,18]];
  const SG=M0.SG.map((s,i)=>{const p=SP[i]||[25+i,23];return {...s,x:p[0],y:p[1],t:[s.x,s.y]}});
  const CP=[[17,4],[4,28],[60,42]];
  const chests=M0.chests.map((c,k)=>{const p=CP[k]||[30+k,25];return {...c,x:p[0],y:p[1]}});
  // Übersetzung 3D-Feld → 2D-Feld: Grasarten auf ein Feld derselben Art, alles andere auf ein ruhiges Platzfeld
  const busy2=(x,y)=>M0.N.some(n=>n.x===x&&n.y===y)||M0.SG.some(s=>s.x===x&&s.y===y)||M0.chests.some(c=>c.x===x&&c.y===y);
  const calm=ch=>{let best=null,bn=-1;for(let y=1;y<M0.MH-1;y++)for(let x=1;x<M0.MW-1;x++){if(M0.M[y][x]!==ch||busy2(x,y))continue;
   let n=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(M0.M[y+v][x+u]===ch)n++;if(n>bn){bn=n;best=[x,y]}}return best};
  const neutral=calm('p')||[M0.N[0].x,M0.N[0].y+1],encT={};for(const ch of M0.enc)encT[ch]=calm(ch)||neutral;
  // Wohnhaus: Boden waagerecht über dem Gelände (Höhe wird beim ersten Gebrauch bestimmt)
  const hx0=()=>WX(3)-.75,hx1=()=>WX(12)+.75,hz0=()=>WZ(33)-.75,hz1=()=>WZ(42)+.75;let FY=null;
  const floorY=()=>{if(FY===null){FY=-9;for(let z=hz0();z<=hz1();z+=.5)for(let x=hx0();x<=hx1();x+=.5)FY=Math.max(FY,H(x,z));FY+=.14}return FY};
  const KEY='stoffmon3d-ort-10',WALK2=new Set(M0.walk),ARR=[55,24];
  // ---------- Alltagsorte (Frage: erste Antwort ist richtig; die Reihenfolge wird beim Anzeigen gemischt) ----------
  const alltag=[
   {id:'essig',m:'essig',x:4,y:37.2,h:.92,n:'Essigflasche',ort:'Küche',text:'In der Küche steht eine Flasche Speiseessig. Damit macht man Salatsoße.',
    q:'Du gibst einen Schuss Essig in Rotkohlsaft. Welche Farbe bekommt der Saft?',a:['Rot bis pink','Grün bis gelb','Er bleibt violett'],
    why:'Essig ist sauer (pH-Wert etwa 2 bis 3). Rotkohlsaft ist ein Indikator: In sauren Lösungen wird er rot, in alkalischen grün bis gelb.'},
   {id:'natron',m:'natron',x:4,y:38.9,h:.92,n:'Natron',ort:'Küche',text:'Auf der Arbeitsplatte steht eine Dose Natron. Man nimmt es zum Backen.',
    q:'Du löst Natron in Wasser. Wie ist die Lösung?',a:['Schwach alkalisch','Stark sauer','Genau neutral'],
    why:'Natron (Natriumhydrogencarbonat) ergibt eine schwach alkalische Lösung mit einem pH-Wert um 8. Rotkohlsaft wird damit blau bis grün.'},
   {id:'rotkohl',m:'rotkohl',x:4,y:40.8,h:.92,n:'Rotkohl im Topf',ort:'Küche',text:'Auf dem Herd köchelt Rotkohl. Oma gibt immer einen Löffel Essig dazu.',
    q:'Warum wird der Rotkohl mit Essig so schön rot?',a:['Sein Farbstoff ist ein Indikator und wird in Säure rot','Essig enthält roten Farbstoff','Beim Kochen wird alles rot'],
    why:'Der Farbstoff im Rotkohl ändert seine Farbe mit dem pH-Wert. Mit Säure wird er rot, ohne Säure eher blauviolett. Deshalb heißt er in manchen Gegenden Blaukraut.'},
   {id:'entkalker',m:'entkalker',x:9.4,y:41.1,h:.86,n:'Entkalker',ort:'Bad',text:'Am Waschbecken steht Entkalker. Am Wasserhahn sind weiße Kalkflecken.',
    q:'Warum verschwinden die Kalkflecken mit Entkalker?',a:['Die Säure im Entkalker reagiert mit dem Kalk, dabei sprudelt Kohlenstoffdioxid','Entkalker ist eine Lauge und macht den Kalk unsichtbar','Der Kalk schmilzt im Entkalker'],
    why:'Entkalker enthält eine Säure, zum Beispiel Zitronensäure. Sie reagiert mit Kalk (Calciumcarbonat). Es entstehen Kohlenstoffdioxid, Wasser und ein gelöstes Salz. Wie in der Tropfsteinhöhle, nur viel schneller.'},
   {id:'duschgel',m:'duschgel',x:11.4,y:37.7,h:1.05,n:'Duschgel',ort:'Bad',text:'Auf dem Duschgel steht: „pH-hautneutral 5,5“.',
    q:'Was bedeutet „pH-hautneutral“?',a:['Der pH-Wert ist wie auf der Haut: leicht sauer','Das Duschgel ist genau neutral, also pH 7','Das Duschgel ist alkalisch wie Seife'],
    why:'Gesunde Haut ist leicht sauer, ihr pH-Wert liegt um 5,5. „Hautneutral“ heißt also: so sauer wie die Haut. Chemisch neutral wäre pH 7.'},
   {id:'wcreiniger',m:'wcreiniger',x:11.2,y:39.4,h:0,n:'WC-Reiniger',ort:'Bad',text:'Neben der Toilette steht WC-Reiniger. Auf dem Etikett steht: „Nicht zusammen mit anderen Produkten verwenden. Es können gefährliche Gase entstehen.“',
    q:'Warum darf man WC-Reiniger nie mit Chlorreiniger mischen?',a:['Dabei kann giftiges Chlorgas entstehen','Dann putzt keiner von beiden mehr','Dann wird der Boden rutschig'],
    why:'WC-Reiniger ist meist sauer. Chlorreiniger enthält Hypochlorit. Zusammen entsteht giftiges Chlorgas. Darum Putzmittel nie mischen und die Warnhinweise lesen.'},
   {id:'abfluss',m:'abfluss',x:11,y:34.5,h:.55,n:'Abflussreiniger',ort:'Putzschrank im Flur',text:'Im Putzschrank mit Kindersicherung steht Abflussreiniger. Er enthält Natriumhydroxid und hat einen pH-Wert von etwa 14.',
    q:'Welches Warnzeichen gehört auf diese Flasche?',a:['Ätzwirkung: Tropfen greifen Hand und Material an','Flamme: leicht entzündlich','Gasflasche: Gas unter Druck'],
    why:'Starke Laugen wie Natriumhydroxid sind ätzend. Sie greifen Haut und Augen an. Darum: Schutzbrille und Handschuhe, Kindersicherung zu, und nie mit Säuren mischen.'},
   {id:'hortensie',m:'hortensie',x:57,y:11,h:0,n:'Blaue Hortensien',ort:'Gärtnerei',text:'Die Hortensien in der Gärtnerei blühen blau. Beim Nachbarn blühen dieselben Hortensien rosa.',
    q:'Was ist in der Gärtnerei anders?',a:['Der Boden ist sauer','Der Boden ist stark alkalisch','Sie wird mit Salzwasser gegossen'],
    why:'In saurem Boden können Hortensien Aluminium aufnehmen und blühen blau. In kalkigem, alkalischem Boden blühen sie rosa. Die Blüten zeigen also, wie sauer der Boden ist.'},
   {id:'ameisen',m:'ameisen',x:5,y:21,h:0,n:'Ameisenhaufen',ort:'Waldrand',text:'Am Waldrand liegt ein großer Ameisenhaufen. Wer zu nah kommt, spürt ein Brennen auf der Haut.',
    q:'Welcher Stoff verursacht das Brennen?',a:['Ameisensäure','Natronlauge','Kochsalz'],
    why:'Ameisen spritzen zur Verteidigung Ameisensäure. Auch Brennnesseln enthalten Ameisensäure. Säuren reizen die Haut.'},
   {id:'tropfstein',m:'tropfstein',x:12,y:8,h:0,n:'Tropfsteine',ort:'Höhleneingang',text:'Am Höhleneingang hängen Tropfsteine von der Decke. Überall tropft Wasser.',
    q:'Wie entstehen Höhlen im Kalkstein?',a:['Regenwasser mit gelöstem Kohlenstoffdioxid ist leicht sauer und löst Kalk','Ein Bagger hat sie gegraben','Kalk schmilzt in der Sonne'],
    why:'Regenwasser nimmt Kohlenstoffdioxid aus Luft und Boden auf. Dadurch wird es leicht sauer und löst über Tausende von Jahren Kalk. Wo das Wasser wieder Kohlenstoffdioxid abgibt, setzt sich Kalk ab: So wachsen Tropfsteine.'},
   {id:'becken',m:'becken',x:52,y:34,h:0,n:'pH-Messkoffer',ort:'Schwimmbad',text:'Am Beckenrand steht der Messkoffer der Bademeisterin. Jeden Morgen misst sie den pH-Wert.',
    q:'Welcher pH-Wert ist im Schwimmbad richtig?',a:['Etwa 7,2: fast neutral','Etwa 2: deutlich sauer','Etwa 12: stark alkalisch'],
    why:'Badewasser soll einen pH-Wert von etwa 7,0 bis 7,4 haben. Ist es zu sauer oder zu alkalisch, brennen die Augen und das Desinfektionsmittel wirkt schlechter.'},
   {id:'apotheke',m:'apotheke',x:48.5,y:16.7,h:0,n:'Tabletten gegen Sodbrennen',ort:'Apothekenstand',text:'Am Apothekenstand liegen Kautabletten gegen Sodbrennen. Bei Sodbrennen steigt Magensäure in die Speiseröhre.',
    q:'Wie hilft die Tablette?',a:['Sie enthält eine Base, die zu viel Magensäure neutralisiert','Sie macht die Magensäure stärker','Sie färbt die Säure nur blau'],
    why:'Mittel gegen Sodbrennen enthalten Basen, zum Beispiel Magnesiumhydroxid oder Calciumcarbonat. Sie reagieren mit der Salzsäure im Magen. Dabei entstehen Wasser und ein Salz: eine Neutralisation.'},
   {id:'sprudel',m:'sprudel',x:34.5,y:21.5,h:0,n:'Trinkquelle',ort:'Marktplatz',text:'An der Trinkquelle sprudelt das Wasser des Sauerbrunnens. Es prickelt und schmeckt leicht sauer.',
    q:'Warum schmeckt das Sprudelwasser leicht sauer?',a:['Gelöstes Kohlenstoffdioxid bildet mit Wasser Kohlensäure','Im Wasser ist Essig','Das Wasser ist alkalisch'],
    why:'Kohlenstoffdioxid löst sich im Wasser. Ein kleiner Teil reagiert zu Kohlensäure. Dabei entstehen Oxonium-Ionen, und der pH-Wert sinkt auf etwa 5 bis 6.'}
  ];
  return {k3:true,MW,MH,M,B,N,SG,chests,hots:[],walk:M0.walk,enc:M0.enc,alltag,plaza:[31.5,19],noDeco:[[2,32,13,43]],
   col:{'^':[150,138,122],h:[176,128,84],k:[222,218,206],u:[196,226,238],g:[112,84,58]},
   to2D:(i,j)=>encT[(M[j]||[])[i]]||neutral,
   start(){try{const o=JSON.parse(localStorage.getItem(KEY));if(o&&M[o.y]&&WALK2.has(M[o.y][o.x]))return [o.x,o.y]}catch(e){}return ARR},
   keep(i,j){try{localStorage.setItem(KEY,JSON.stringify({x:i,y:j}))}catch(e){}},
   leave(){try{localStorage.removeItem(KEY)}catch(e){}},
   floorAt:(x,z)=>x>hx0()&&x<hx1()&&z>hz0()&&z<hz1()?floorY():null,
   deco(){
    const fy=floorY(),X=WX,Z=WZ,x0=hx0(),x1=hx1(),z0=hz0(),z1=hz1(),cx=(x0+x1)/2,cz=(z0+z1)/2;
    // ---- Wohnhaus: Sockel, Böden ----
    box(S,0x8f887c,cx,fy-.85,cz,x1-x0+.2,1.7,z1-z0+.2);
    box(S,0xb98a5a,cx,fy+.01,(Z(34)+Z(35))/2,X(11)-X(4)+1.5,.04,3);
    for(let j=0;j<12;j++)for(let i=0;i<8;i++)box(S,(i+j)%2?0xf2efe6:0x9fb3c0,X(4)-.75+.375+i*.75,fy+.012,Z(36)-.75+.375+j*.75,.74,.04,.74);
    box(S,0xd6edf5,(X(8)+X(11))/2,fy+.012,(Z(36)+Z(41))/2,6,.04,9);
    for(let k=1;k<8;k++){box(S,0xa9cfdd,X(8)-.75+k*.75,fy+.035,(Z(36)+Z(41))/2,.03,.01,9);box(S,0xa9cfdd,(X(8)+X(11))/2,fy+.035,Z(36)-.75+k*1.125,6,.01,.03)}
    box(S,0x8a3a3a,X(8),fy+.03,Z(34)+.75,2.2,.02,1.6); // Läufer im Flur
    // ---- Mauern und Zwischenwände: senken sich, sobald der Forscher im Haus ist; das Dach verschwindet dann ----
    const wg=lgroup(S,0,fy,0),rg=lgroup(S,cx,fy+2.6,cz),wall=0xf4ead6,trim=0xc9b79a;
    const seg=(xa,za,xb,zb,t,c=wall,block=false)=>{const L=hypot(xb-xa,zb-za),o=box(wg,c,(xa+xb)/2,1.3,(za+zb)/2,xa===xb?t:L,2.6,xa===xb?L:t);
     box(wg,trim,(xa+xb)/2,2.62,(za+zb)/2,(xa===xb?t:L)+.04,.08,(xa===xb?L:t)+.04);
     if(block)for(let s=0;s<=L;s+=.35)obstacles.push([xa+(xb-xa)*s/L,za+(zb-za)*s/L,.3]);return o};
    const wn=Z(33),ws=Z(42),ww=X(3),we=X(12),T8=.8;
    seg(ww-.4,wn,X(8)-.75,wn,T8);seg(X(8)+.75,wn,we+.4,wn,T8);seg(ww-.4,ws,we+.4,ws,T8);seg(ww,wn,ww,ws,T8);seg(we,wn,we,ws,T8);
    const zp=Z(35)+.75,xp=X(7)+.75;
    seg(X(4)-.75,zp,X(5)-.75,zp,.18,0xfaf5ea,true);seg(X(7)-.75,zp,X(9)-.75,zp,.18,0xfaf5ea,true);seg(X(11)-.75,zp,we-.4,zp,.18,0xfaf5ea,true);
    seg(xp,zp,xp,ws-.4,.18,0xfaf5ea,true);
    for(const [a,b] of [[X(8)-.75,X(8)+.75]])for(const u of [a,b])box(wg,0x7a4a2d,u,1.2,wn,.22,2.4,.9); // Türrahmen
    for(const [u,w] of [[X(5),wn],[X(11),wn],[X(5),ws],[X(10),ws]]){type(box(wg,0x8fd6ff,u,1.6,w,1.1,.9,.86),'glass');box(wg,0x7a4a2d,u,1.6,w,1.2,.08,.9)}
    for(const [u,w] of [[ww,Z(38)],[we,Z(38)]])type(box(wg,0x8fd6ff,u,1.6,w,.86,.9,1.1),'glass');
    {const W=x1-x0+.8,D=z1-z0+.8,rise=2.2;mesh(rg,prism,0xb8604a,0,0,0,W,rise,D);box(rg,0x8a4434,0,rise+.05,0,W+.1,.14,.3);box(rg,0x9a6a5a,W*.3,rise*.6,-D*.15,.6,1.6,.6)}
    let low=1;const inH=(p,m=0)=>p.x>x0-m&&p.x<x1+m&&p.z>z0-m&&p.z<z1+m;movers.push(()=>{const inn=inH(hero.position,.2)||inH(camera.position,.6);low+=((inn?.14:1)-low)*.12;wg.scale.y=low;rg.visible=low>.55});
    // ---- Küche ----
    for(let j=37;j<=41;j++)obstacles.push([X(4),Z(j),.62]);
    box(S,0xe9e2d2,X(4),fy+.45,(Z(37)-.75+Z(41)+.75)/2,.75,.9,7.5);box(S,0x6f6a66,X(4),fy+.92,(Z(37)-.75+Z(41)+.75)/2,.82,.06,7.6);
    for(let j=37;j<=41;j++)box(S,0xd8cdb6,X(4)+.38,fy+.45,Z(j),.02,.7,1.2);
    box(S,0x2a2d33,X(4),fy+.955,Z(40.8),.74,.02,1.1);for(const v of [-.25,.25])for(const u of [-.18,.18])ring(S,0xd03a2a,X(4)+u,fy+.97,Z(40.8)+v,.12,.015).rotation.x=Math.PI/2; // Herd
    box(S,0xf4f4f0,X(7),fy+1,Z(36),.9,2,.8);box(S,0xb8b8b4,X(7)-.46,fy+1.3,Z(36),.02,.06,.5);obstacles.push([X(7),Z(36),.6]); // Kühlschrank
    cyl(S,0x9a6a3a,X(6),fy+.75,Z(39),.7,.06,1,16);cyl(S,0x7a4a2d,X(6),fy+.37,Z(39),.08,.74,1,8);obstacles.push([X(6),Z(39),.85]);
    for(const [u,v] of [[-1,0],[1,0],[0,1]]){box(S,0xb07a4a,X(6)+u*1,fy+.45,Z(39)+v*1,.45,.06,.45);box(S,0xb07a4a,X(6)+u*1.2,fy+.75,Z(39)+v*1.2,u?.06:.45,.6,u?.45:.06)}
    box(wg,0xe9e2d2,X(4)-.05,2,Z(38.5),.4,.6,3);// Hängeschrank
    // ---- Bad ----
    box(S,0xeaf4f8,X(11)-.1,fy+.08,Z(36.5),1.4,.16,1.6);type(box(wg,0xbfe6f5,X(10.5)-.12,1.1,Z(36.5),.04,2,1.6),'glass');cyl(wg,0xb8c0c8,X(11)+.45,2,Z(36.5),.1,.05,1,10);obstacles.push([X(11),Z(36.5),.75]);
    box(S,0xd0d8de,X(11)+.62,fy+1,Z(37.7),.2,.05,.6); // Ablage in der Dusche
    box(S,0xffffff,X(11)+.25,fy+.25,Z(40.5),.6,.5,.45);orb(S,0xffffff,X(11),fy+.42,Z(40.5),.3,.12,.24);box(S,0xffffff,X(11)+.5,fy+.75,Z(40.5),.2,.6,.5);obstacles.push([X(11),Z(40.5),.5]);
    box(S,0xffffff,X(9.4),fy+.8,Z(41.3),.9,.14,.5);cyl(S,0xffffff,X(9.4),fy+.4,Z(41.4),.09,.8,1,8);cyl(S,0xb8c0c8,X(9.4),fy+.98,Z(41.5),.03,.24,1,6);type(box(wg,0xdff3ff,X(9.4),1.6,ws-.42,.7,.8,.03),'glass');obstacles.push([X(9.4),Z(41.3),.45]);
    box(wg,0x6fb0d0,X(8)-.4,1.3,Z(38.5),.06,.5,.9); // Handtuch
    // ---- Flur: Garderobe und Putzschrank mit Kindersicherung ----
    box(S,0x7a4a2d,X(4),fy+1,Z(34)-.35,.9,2,.3);for(const u of [-.25,.05,.3])orb(S,[0x3f6fd6,0xd6336c,0x3fb56b][Math.round((u+.25)*4)%3],X(4)+u,fy+1.6,Z(34)-.1,.16,.4,.1);obstacles.push([X(4),Z(34),.5]);
    box(S,0xe0d6c4,X(11),fy+1,Z(34)-.25,1.3,2,.6);box(S,0x8a7a64,X(11),fy+.48,Z(34)+.02,1.2,.04,.5);box(S,0x8a7a64,X(11),fy+1.1,Z(34)+.02,1.2,.04,.5);
    const dr=box(S,0xe8dfcf,X(11)+.62,fy+1,Z(34)+.4,.04,1.9,.7);dr.rotation.y=-.9;glow(box(S,0xffd23f,X(11)+.1,fy+1.3,Z(34)+.07,.12,.08,.03));obstacles.push([X(11),Z(34),.55]);
    box(S,0x8f887c,X(8),fy-.1,wn-.9,1.6,.3,.9); // Stufe vor der Haustür
    // ---- Draußen: Gemüsebeete mit Rotkohl, Hortensien, Ameisenhaufen, Tropfsteine, Apothekenstand, Trinkquelle, Messkoffer ----
    for(let j=4;j<=6;j++)for(let i=47;i<=50;i++){const x=X(i)+(hash(i,j)-.5)*.4,z=Z(j)+(hash(j,i)-.5)*.4,y=H(x,z);orb(S,0x6a2a6a,x,y+.25,z,.34,.28,.34);for(let k=0;k<4;k++)type(orb(S,0x7a3a8a,x+cos(k*1.6)*.25,y+.3,z+sin(k*1.6)*.25,.2,.08,.16),'leaf')}
    for(const [i,j,c] of [[58,10,0x4a7fe0],[59.5,10.4,0x5a6fe8],[60.6,11.2,0x3f8fe0],[58.4,12,0x6a7af0],[59.8,12.2,0x4a7fe0]]){const x=X(i),z=Z(j),y=H(x,z);obstacles.push([x,z,.55]);
     type(orb(S,0x3f7a3a,x,y+.4,z,.6,.45,.6,bush),'leaf');for(let k=0;k<6;k++)orb(S,c,x+cos(k)*.38,y+.72+hash(k,i)*.15,z+sin(k)*.38,.2,.18,.2)}
    {const x=X(5),z=Z(21),y=H(x,z);obstacles.push([x,z,.75]);cone(S,0x8a6a44,x,y,z,.95,1.1,12);cone(S,0x9a7a50,x+.2,y,z-.1,.6,.8,10);
     const ants=[];for(let k=0;k<14;k++)ants.push(live(S,cube,0x2a1a10,x,y,z,.06,.04,.1));
     movers.push(t=>ants.forEach((a,k)=>{const q=(t*.08+k/14)%1,r=.3+.75*Math.abs(sin(q*TAU)),w=k*2.4+q*3;a.position.set(x+cos(w)*r,y+1.1*Math.max(0,1-r/1)+.03,z+sin(w)*r);a.rotation.y=-w}))}
    {const x=X(12.6),z=Z(7.2),y=H(x,z);obstacles.push([x,z,1.1],[x-1,z-.4,.8]);
     type(stone(S,0x9a8e7e,x,y+2.3,z-.6,1.7,.55,1.2,ridge),'stone');type(stone(S,0x8a7e6e,x-1.1,y+1.2,z-.7,.6,1.4,.7,ridge),'stone');type(stone(S,0x8a7e6e,x+1.1,y+1.1,z-.6,.6,1.3,.7,ridge),'stone');
     for(let k=0;k<7;k++){const u=x-.8+k*.27,v=z-.4+(k%2)*.3,l=.35+hash(k,3)*.5;cyl(S,0xe8dccb,u,y+1.95-l/2,v,.07,l,0,6);if(k%2)cone(S,0xd8ccb8,u,y,v+.25,.1,.25+hash(k,4)*.35,6)}
     const dropW=live(S,glowBall,0x9fd6ff,x,y+1.5,z-.2,.05,.07,.05,true);movers.push(t=>{const q=(t*.6)%1;dropW.position.y=y+1.5-1.4*q*q;dropW.visible=q<.95})}
    {const x=X(48.5),z=Z(15.3),y=H(x,z);obstacles.push([x-.7,z,.9],[x+.7,z,.9]);
     box(S,0xf4f7f4,x,y+.55,z,2.6,1.1,1.1);box(S,0x2fa35a,x,y+1.12,z+.05,2.7,.08,1.2);for(const u of [-1.2,1.2])box(S,0xd8dcd8,x+u,y+1.55,z-.45,.1,1,.1);
     box(S,0x2fa35a,x,y+2.1,z-.2,2.8,.12,1.6);box(S,0xffffff,x,y+2.55,z-.45,.9,.8,.1);glow(box(S,0x2fa35a,x,y+2.55,z-.38,.6,.18,.04));glow(box(S,0x2fa35a,x,y+2.55,z-.38,.18,.6,.04));
     box(S,0xffffff,x+.3,y+1.2,z+.35,.3,.12,.2);box(S,0x2f6fd6,x-.3,y+1.22,z+.3,.25,.16,.16)}
    {const x=X(34.5),z=Z(21.1),y=H(x,z);obstacles.push([x,z,.4]);cyl(S,0xbcb4a2,x,y+.5,z,.28,1,1,10);cyl(S,0xd8d2c4,x,y+1.05,z,.36,.1,1,12);cyl(S,0xb8c0c8,x,y+.9,z+.32,.04,.3,1,6).rotation.x=Math.PI/2;
     cyl(S,0xbcb4a2,x,y+.12,z+.55,.3,.24,1,10);const jet=live(S,glowBall,0xbfeaff,x,y+.6,z+.5,.04,.04,.04,true,.8);movers.push(t=>{const q=(t*1.3)%1;jet.position.set(x,y+.86-.7*q*q,z+.48+.12*q)})}
    {const x=X(52.6),z=Z(34),y=H(x,z);box(S,0xd63a3a,x,y+.25,z,.6,.4,.4);box(S,0xffffff,x,y+.46,z,.62,.04,.42);
     [0xd6336c,0xe88a3a,0xe8d23a,0x3fb56b,0x3f6fd6].forEach((c,k)=>box(S,c,x-.24+k*.12,y+.3,z+.205,.1,.1,.01));for(const u of [-.12,.12])type(cyl(S,0xeaf6ff,x+u,y+.62,z,.04,.3,1,6),'glass')}
    for(let i=48;i<=56;i++)for(const j of [34,39])if(i%2)box(S,0xffffff,X(i),H(X(i),Z(j))+.06,Z(j),1.2,.08,.2); // Beckenrand
    // ---- kleine Haushaltsgegenstände (einfache Formen; schönere Modelle kann Astra später liefern) ----
    const P={
     essig(x,y,z){type(cyl(S,0xf2e6a8,x,y+.17,z,.08,.34,1,10),'glass');cyl(S,0xf2e6a8,x,y+.4,z,.035,.14,1,8);cyl(S,0xc8302a,x,y+.49,z,.04,.05,1,8);box(S,0xffffff,x,y+.18,z+.075,.1,.12,.01)},
     natron(x,y,z){box(S,0xffffff,x,y+.13,z,.18,.26,.14);box(S,0x2f6fd6,x,y+.15,z+.072,.185,.07,.01);cyl(S,0x2f6fd6,x,y+.27,z,.06,.02,1,10)},
     rotkohl(x,y,z){cyl(S,0x8a9098,x,y+.13,z,.22,.26,1,14);cyl(S,0x9c2a6a,x,y+.25,z,.2,.03,1,14);for(const s of [-1,1])box(S,0x5a5f66,x+s*.27,y+.2,z,.08,.04,.05)},
     entkalker(x,y,z){cyl(S,0x3fb56b,x,y+.14,z,.07,.28,1,10);cyl(S,0xffffff,x,y+.31,z,.035,.06,1,8);box(S,0xffffff,x,y+.15,z+.065,.08,.1,.01)},
     duschgel(x,y,z){box(S,0xe86aa0,x,y+.13,z,.07,.26,.12);cyl(S,0xffffff,x,y+.28,z,.03,.04,1,8)},
     wcreiniger(x,y,z){cyl(S,0x2f6fd6,x,y+.18,z,.09,.36,1,10);beam(S,0x2f6fd6,[x,y+.36,z],[x-.12,y+.48,z],.03,1,6);box(S,0xffffff,x,y+.2,z+.08,.1,.12,.02)},
     abfluss(x,y,z){cyl(S,0xf4f4f0,x,y+.15,z,.09,.3,1,10);cyl(S,0xd63a2a,x,y+.33,z,.05,.06,1,8);box(S,0xf08a1a,x,y+.16,z+.085,.1,.1,.01)}
    };
    for(const it of alltag)if(P[it.m]){const x=X(it.x),z=Z(it.y);P[it.m](x,ground(x,z)+it.h,z)}
   }};
 }
};
