// ================= Eigene, größere 3D-Karten je Welt (wird von build_welt.py in welt.html eingesetzt) =================
// Ohne Eintrag hier baut sich eine 3D-Welt aus der Karte des 2D-Spiels (44 × 32 Felder, in den Welten 3 bis 11 fast gleich).
// Eine Welt mit Eintrag bekommt eine eigene, größere Karte. Jede Person, jede Tür, jedes Schild und jede Truhe des
// 2D-Spiels hat dort einen festen Platz; t bzw. dt merken sich das Feld im 2D-Spiel.
// Das 2D-Spiel bleibt unverändert und rechnet weiter (Gespräche, Aufgaben, Fangen, Speichern). Die 3D-Seite übersetzt nur:
//   Steht der Forscher im hohen Gras, steht er im 2D-Spiel auf einem Feld derselben Grasart, sonst auf einem ruhigen Platzfeld.
// Neu sind Alltagsorte (alltag): Gegenstände aus dem Alltag mit einer Frage. Wer richtig antwortet, sammelt sie (siehe build_welt.py).
// ---------- Gemeinsamer Bauplan für die großen Karten der Welten 3 bis 9 und 11 ----------
// o.paint zeichnet Gelände, Wege und Bäume. Danach setzt der Bauplan den Waldrand, die Gebäude des 2D-Spiels (o.BP),
// ein begehbares Haus (o.hall), Leute (o.NP), Schilder (o.SP), Truhen (o.CP) und in Funkenstadt die Foto-Orte (o.HP).
// o.alltag: Alltagsorte; d(x,y,z) zeichnet den Gegenstand. o.deco zeichnet die besonderen Orte der Welt.
function grossKarte(M0,W,o){
 const MW=64,MH=46,M=[],name='Welt '+W+' 3D';for(let y=0;y<MH;y++)M.push(new Array(MW).fill('.'));
 const set=(x,y,c)=>{if(x>=0&&y>=0&&x<MW&&y<MH)M[y][x]=c},rect=(x,y,w,h,c)=>{for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)set(i,j,c)};
 const hl=(x1,x2,y,c='=')=>{for(let x=Math.min(x1,x2);x<=Math.max(x1,x2);x++)set(x,y,c)},vl=(x,y1,y2,c='=')=>{for(let y=Math.min(y1,y2);y<=Math.max(y1,y2);y++)set(x,y,c)};
 const trees=l=>l.forEach(([x,y])=>set(x,y,'T'));
 o.paint({set,rect,hl,vl,trees});
 for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(x<2||y<2||x>=MW-2||y>=MH-2)set(x,y,'T');
 const B=M0.B.map((b,k)=>{const p=o.BP[b.id]||[4+k*6,40,5,4],q={...b,x:p[0],y:p[1],w:p[2],h:p[3],door:{x:p[0]+(p[2]>>1),y:p[1]+p[3]-1},dt:[b.door.x,b.door.y]};
  if(!o.BP[b.id])console.warn(name+': kein Platz für Gebäude',b.id);rect(q.x,q.y,q.w,q.h,'B');return q});
 // Begehbares Haus: Mauern „B“, Boden o.hall.f, Tür in der oberen oder unteren Mauer
 const hall=o.hall;if(hall){rect(hall.x,hall.y,hall.w,hall.h,'B');rect(hall.x+1,hall.y+1,hall.w-2,hall.h-2,hall.f);set(hall.door[0],hall.door[1],hall.f)}
 let spare=0;
 const N=M0.N.map(n=>{let p=o.NP[n.id];if(!p){p=[o.plaza[0]-5+2*(spare++%6),o.plaza[1]-3,'down'];console.warn(name+': kein Platz für',n.id)}return {...n,x:p[0],y:p[1],dir:p[2],t:[n.x,n.y]}});
 const SG=M0.SG.map((s,i)=>{const p=o.SP[i]||[o.plaza[0]+i,o.plaza[1]+4];return {...s,x:p[0],y:p[1],t:[s.x,s.y]}});
 const chests=M0.chests.map((c,k)=>{const p=o.CP[k]||[o.plaza[0]+k,o.plaza[1]+5];return {...c,x:p[0],y:p[1]}});
 const hots=(M0.hots||[]).map((q,k)=>{const p=(o.HP||{})[q.id]||[o.plaza[0]-6+k%12,o.plaza[1]+6+(k/12|0)];if(!(o.HP||{})[q.id])console.warn(name+': kein Platz für Foto-Ort',q.id);return {...q,x:p[0],y:p[1],t:[q.x,q.y]}});
 // Übersetzung 3D-Feld → 2D-Feld (wie in Sauerbrunn)
 const busy2=(x,y)=>M0.N.some(n=>n.x===x&&n.y===y)||M0.SG.some(s=>s.x===x&&s.y===y)||M0.chests.some(c=>c.x===x&&c.y===y)||(M0.hots||[]).some(h=>h.x===x&&h.y===y);
 const calm=ch=>{let best=null,bn=-1;for(let y=1;y<M0.MH-1;y++)for(let x=1;x<M0.MW-1;x++){if(M0.M[y][x]!==ch||busy2(x,y))continue;
  let n=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(M0.M[y+v][x+u]===ch)n++;if(n>bn){bn=n;best=[x,y]}}return best};
 const neutral=calm('p')||calm('.')||[M0.N[0].x,M0.N[0].y+1],encT={};for(const ch of M0.enc)encT[ch]=calm(ch)||neutral;
 const KEY='stoffmon3d-ort-'+W,WALK2=new Set(M0.walk);
 // Boden des begehbaren Hauses: waagerecht über dem Gelände
 const hx0=()=>WX(hall.x)-.75,hx1=()=>WX(hall.x+hall.w-1)+.75,hz0=()=>WZ(hall.y)-.75,hz1=()=>WZ(hall.y+hall.h-1)+.75;let FY=null;
 const floorY=()=>{if(FY===null){FY=-9;for(let z=hz0();z<=hz1();z+=.5)for(let x=hx0();x<=hx1();x+=.5)FY=Math.max(FY,H(x,z));FY+=.14}return FY};
 return {k3:true,MW,MH,M,B,N,SG,chests,hots,walk:M0.walk,enc:M0.enc,alltag:o.alltag,topic:o.topic,tip:o.tip,plaza:o.plaza,
  noDeco:(o.noDeco||[]).concat(hall?[[hall.x-1,hall.y-1,hall.x+hall.w,hall.y+hall.h]]:[]),col:Object.assign({'~':[70,150,215]},o.col||{}),
  to2D:(i,j)=>encT[(M[j]||[])[i]]||neutral,
  start(){try{const s=JSON.parse(localStorage.getItem(KEY));if(s&&M[s.y]&&WALK2.has(M[s.y][s.x]))return [s.x,s.y]}catch(e){}return o.ARR},
  keep(i,j){try{localStorage.setItem(KEY,JSON.stringify({x:i,y:j}))}catch(e){}},
  leave(){try{localStorage.removeItem(KEY)}catch(e){}},
  floorAt:hall?(x,z)=>x>hx0()&&x<hx1()&&z>hz0()&&z<hz1()?floorY():null:null,
  deco(){
   const c={X:WX,Z:WZ,at:(i,j)=>{const x=WX(i),z=WZ(j);return [x,H(x,z),z]}};
   const n0=S.children.length;
   if(hall){c.fy=floorY();c.wg=hallBau(hall,c.fy,hx0(),hx1(),hz0(),hz1())}
   if(o.deco)o.deco(c);
   for(const it of o.alltag)if(it.d){const x=WX(it.x),z=WZ(it.y);altZeichne(it,it.d,x,ground(x,z)+it.h,z)}
   altNachDeco(n0,o.alltag.filter(it=>!it.d),(o.moebel||(()=>[]))(c));
  }};
}
// Begehbares Haus: Sockel, Boden, Mauern mit Fenstern und Tür (senken sich, sobald Forscher oder Kamera drin sind), Dach
function hallBau(h,fy,x0,x1,z0,z1){
 const X=WX,Z=WZ,cx=(x0+x1)/2,cz=(z0+z1)/2;
 box(S,0x8f887c,cx,fy-.85,cz,x1-x0+.2,1.7,z1-z0+.2);
 box(S,h.floor||0xc9a878,cx,fy+.01,cz,x1-x0-.9,.04,z1-z0-.9);
 const wg=lgroup(S,0,fy,0),rg=lgroup(S,cx,fy+2.6,cz),wall=h.wall||0xf4ead6,trim=0xc9b79a;
 const seg=(xa,za,xb,zb,t)=>{const L=hypot(xb-xa,zb-za);box(wg,wall,(xa+xb)/2,1.3,(za+zb)/2,xa===xb?t:L,2.6,xa===xb?L:t);
  box(wg,trim,(xa+xb)/2,2.62,(za+zb)/2,(xa===xb?t:L)+.04,.08,(xa===xb?L:t)+.04)};
 const wn=Z(h.y),ws=Z(h.y+h.h-1),ww=X(h.x),we=X(h.x+h.w-1),dx=X(h.door[0]),dz=h.door[1]===h.y?wn:ws,T8=.8;
 for(const zz of [wn,ws])if(zz===dz){seg(ww-.4,zz,dx-.75,zz,T8);seg(dx+.75,zz,we+.4,zz,T8)}else seg(ww-.4,zz,we+.4,zz,T8);
 seg(ww,wn,ww,ws,T8);seg(we,wn,we,ws,T8);
 for(const u of [dx-.75,dx+.75])box(wg,0x7a4a2d,u,1.2,dz,.22,2.4,.9);
 box(S,0x8f887c,dx,fy-.1,dz+(dz===wn?-.9:.9),1.6,.3,.9); // Stufe vor der Tür
 const win=(u,w,side)=>{type(box(wg,0x8fd6ff,u,1.6,w,side?.86:1.1,.9,side?1.1:.86),'glass');box(wg,0x7a4a2d,u,1.6,w,side?.9:1.2,.08,side?1.2:.9)};
 for(let i=h.x+2;i<h.x+h.w-2;i+=3){if(Math.abs(i-h.door[0])>1)win(X(i),wn,0);if(Math.abs(i-h.door[0])>1||dz===wn)win(X(i),ws,0)}
 for(let j=h.y+2;j<h.y+h.h-2;j+=3){win(ww,Z(j),1);win(we,Z(j),1)}
 {const Wd=x1-x0+.8,D=z1-z0+.8,rise=2.2;mesh(rg,prism,h.roof||0xb8604a,0,0,0,Wd,rise,D);box(rg,tone(h.roof||0xb8604a,.75),0,rise+.05,0,Wd+.1,.14,.3)}
 if(h.sign){const sz=dz+(dz===wn?-.42:.42);box(wg,0xffffff,dx,2.3,sz,2.2,.42,.06);glow(box(wg,h.sign,dx,2.3,sz+(dz===wn?-.04:.04),2,.3,.02))}
 let low=1;const inH=(p,m=0)=>p.x>x0-m&&p.x<x1+m&&p.z>z0-m&&p.z<z1+m;
 movers.push(()=>{const inn=inH(hero.position,.2)||inH(camera.position,.6);low+=((inn?.14:1)-low)*.12;wg.scale.y=low;rg.visible=low>.55});
 return wg}
// Kleine Möbel und Gegenstände für die Alltagsorte (einfache Formen; schönere Modelle kann Astra später liefern)
const MOEBEL_PLAN=[]; // Möbel aus MB: werden in umgebung.js durch Astras Modelle ersetzt
const MB={
 theke(x,z,y,w,d,c=0xe9e2d2,top=0x6f6a66){MOEBEL_PLAN.push(['theke',x,z,w,d,{kachel:true}]);box(S,c,x,y+.45,z,w,.9,d);box(S,top,x,y+.92,z,w+.06,.06,d+.06);
  const L=Math.max(w,d),n=Math.max(1,Math.round(L/.5));for(let k=0;k<n;k++){const u=-L/2+(k+.5)*L/n;obstacles.push(w>=d?[x+u,z,d/2+.25]:[x,z+u,w/2+.25])}},
 regal(x,z,y,w=1.4,c=0x8a6a4a,r=0){MOEBEL_PLAN.push(['regal',x,z,r?.45:w,r?w:.45]);const g=group(S,x,y,z);g.rotation.y=r;box(g,c,0,1,0,w,2,.45);for(const v of [.5,1,1.5])box(g,tone(c,1.2),0,v,.03,w-.08,.04,.42);obstacles.push([x,z,.5]);return g},
 tisch(x,z,y,r=.65,c=0x9a6a3a){MOEBEL_PLAN.push(['tisch',x,z,2*r,2*r]);cyl(S,c,x,y+.75,z,r,.06,1,16);cyl(S,0x7a4a2d,x,y+.37,z,.08,.74,1,8);obstacles.push([x,z,r+.15])},
 flasche(x,y,z,c,l=.34,cap=0xffffff){type(cyl(S,c,x,y+l/2,z,l*.24,l,1,10),'glass');cyl(S,c,x,y+l+.06,z,l*.1,.12,1,8);cyl(S,cap,x,y+l+.13,z,l*.12,.04,1,8)},
 dose(x,y,z,c,r=.07,l=.22){cyl(S,c,x,y+l/2,z,r,l,1,12);cyl(S,0xd8dce0,x,y+l+.005,z,r*.96,.01,1,12)},
 paket(x,y,z,c,w=.2,h=.26,d=.14,band=0xffffff){box(S,c,x,y+h/2,z,w,h,d);box(S,band,x,y+h*.55,z+d/2+.003,w+.005,h*.25,.01)},
 tafel(x,z,c=0x2f6fd6){const y=H(x,z);obstacles.push([x,z,.35]);for(const u of [-.35,.35])cyl(S,0x6b4630,x+u,y+.6,z,.04,1.2,1,6);box(S,0xffffff,x,y+1.1,z,.95,.6,.05);box(S,c,x,y+1.32,z+.03,.95,.14,.02)},
 berg(i0,j0,i1,j1,c){for(let i=i0;i<=i1;i+=2.5)for(let j=j0;j<=j1-2;j+=2){const x=WX(Math.min(i,i1-1)),z=WZ(j),h=3+hash(i*7|0,j*5|0)*4;type(stone(S,tone(c,.85+.3*hash(j|0,i|0)),x,H(x,z)+h*.3,z,2.6,h,2.2,ridge),'stone')}},
 stand(x,z,c=0xd6336c,w=2.2){const y=H(x,z);obstacles.push([x-.6,z,.75],[x+.6,z,.75]);box(S,0xe9dcc0,x,y+.5,z,w,1,1);box(S,tone(c,.8),x,y+1.02,z,w+.1,.06,1.1);
  for(const u of [-w/2+.1,w/2-.1])cyl(S,0xd8d0c0,x+u,y+1.5,z-.4,.05,1.9,1,6);for(let k=0;k<5;k++)box(S,k%2?c:0xffffff,x-w/2+w/10+k*w/5,y+2.45,z-.1,w/5,.1,1.4);return y+1.05}
};
const KARTEN={
 3(M0){ // Funkenstadt: chemische Reaktionen. Lehrküche zum Hineingehen, Grillplatz, Sportplatz, Parkplatz, Feuerwerk-Testfeld
  const al=[
   {id:'brause',x:21.2,y:35,h:.92,n:'Brausetablette',ort:'Lehrküche',text:'Auf der Arbeitsplatte steht ein Glas Wasser. Jemand wirft eine Brausetablette hinein. Es zischt und sprudelt.',
    q:'Woran erkennst du, dass hier eine chemische Reaktion abläuft?',a:['Es entsteht ein neuer Stoff: Gasbläschen aus Kohlenstoffdioxid','Die Tablette löst sich nur auf wie Zucker','Das Wasser wird nur bewegt, mehr nicht'],
    why:'In der Tablette stecken eine Säure und Natron. Im Wasser reagieren sie miteinander. Dabei entsteht ein neuer Stoff: das Gas Kohlenstoffdioxid. Neue Stoffe sind das wichtigste Kennzeichen einer chemischen Reaktion.',
    d(x,y,z){type(cyl(S,0xdff3ff,x,y+.12,z,.07,.24,1,12),'glass');for(let k=0;k<5;k++)orb(S,0xffffff,x+(k%3-1)*.025,y+.08+k*.03,z+(k%2-.5)*.03,.012)}},
   {id:'apfel',x:21.2,y:36.8,h:.92,n:'Angeschnittener Apfel',ort:'Lehrküche',text:'Ein Apfel wurde vor einer Stunde aufgeschnitten. Die Schnittfläche ist braun geworden.',
    q:'Warum wird der Apfel an der Schnittfläche braun?',a:['Stoffe aus dem Apfel reagieren mit dem Sauerstoff der Luft','Er trocknet nur aus','Das Licht färbt ihn wie einen Sonnenbrand'],
    why:'Beim Schneiden kommen Stoffe aus den Zellen mit dem Sauerstoff der Luft in Kontakt. Sie reagieren zu braunen Stoffen. Ein paar Tropfen Zitronensaft bremsen diese Reaktion.',
    d(x,y,z){orb(S,0xc8302a,x,y+.07,z,.08,.075,.08);orb(S,0xc8302a,x+.12,y+.06,z,.07,.06,.07);box(S,0xb8873a,x+.12,y+.07,z+.07,.12,.1,.005)}},
   {id:'toast',x:24.6,y:36.4,h:.8,n:'Toast',ort:'Lehrküche',text:'Aus dem Toaster springt eine Scheibe Brot. Sie ist braun und riecht ganz anders als vorher.',
    q:'Was ist beim Toasten mit dem Brot passiert?',a:['Beim Erhitzen sind neue Stoffe mit neuer Farbe und neuem Geruch entstanden','Das Brot ist nur trockener geworden','Der Toaster hat das Brot braun angemalt'],
    why:'Beim starken Erhitzen reagieren Zucker und Eiweiß im Brot miteinander. Es entstehen neue braune Stoffe, die lecker riechen. Das ist eine chemische Reaktion, man kann sie nicht rückgängig machen.',
    d(x,y,z){box(S,0xb8b8b4,x,y+.1,z,.26,.2,.16);box(S,0xc88a3a,x,y+.24,z,.18,.12,.02)}},
   {id:'schoko',x:26.2,y:36.6,h:.8,n:'Schokolade im Wasserbad',ort:'Lehrküche',text:'In einer Schüssel im warmen Wasserbad schmilzt Schokolade. Nach dem Abkühlen wird sie wieder fest.',
    q:'Ist das Schmelzen der Schokolade eine chemische Reaktion?',a:['Nein, nur der Zustand ändert sich, es bleibt Schokolade','Ja, weil es warm wird','Ja, weil sie flüssig wird'],
    why:'Beim Schmelzen ändert sich nur der Aggregatzustand: fest wird flüssig. Es entsteht kein neuer Stoff. Darum kann die Schokolade wieder fest werden. Das ist ein physikalischer Vorgang, keine chemische Reaktion.',
    d(x,y,z){cyl(S,0xb8c0c8,x,y+.07,z,.17,.14,1,14);cyl(S,0x5a3420,x,y+.145,z,.14,.01,1,14)}},
   {id:'backpulver',x:14,y:6.2,h:1.05,n:'Backpulver',ort:'Stand vor der Bäckerei',text:'Vor der Bäckerei verkauft Berta Rührkuchen. Daneben liegt ein Tütchen Backpulver.',
    q:'Warum wird der Kuchen beim Backen schön locker?',a:['Backpulver bildet beim Erhitzen das Gas Kohlenstoffdioxid','Die heiße Luft im Ofen bläst ihn auf','Mehl dehnt sich beim Erhitzen aus wie ein Ballon'],
    why:'Backpulver enthält Natron und eine Säure. Mit Feuchtigkeit und Wärme reagieren sie. Dabei entsteht Kohlenstoffdioxid. Die Gasbläschen machen den Teig locker.',
    d(x,y,z){MB.paket(x,y,z,0xf4f0e0,.12,.16,.04,0xd63a3a);box(S,0xc88a3a,x+.5,y+.1,z,.5,.2,.3);box(S,0x6a3a1a,x+.5,y+.21,z,.5,.02,.3)}},
   {id:'streichholz',x:37.2,y:39.6,h:.45,n:'Streichhölzer',ort:'Grillplatz',text:'Auf der Bank am Grillplatz liegt eine Schachtel Streichhölzer.',
    q:'Warum brennt ein Streichholz erst, wenn du es an der Schachtel reibst?',a:['Die Reibung liefert die Energie, die die Reaktion zum Starten braucht','Reiben macht das Holz trocken','Beim Reiben entsteht Sauerstoff'],
    why:'Viele Reaktionen brauchen einen Anstoß, die Aktivierungsenergie. Beim Streichholz liefert das Reiben genug Wärme. Danach läuft die Verbrennung von allein weiter und gibt selbst Energie ab.',
    d(x,y,z){box(S,0xe8c84a,x,y+.02,z,.14,.04,.08);box(S,0x8a3a2a,x,y+.02,z+.041,.14,.03,.004)}},
   {id:'kuehlpack',x:46,y:29,h:.52,n:'Sofort-Kühlpack',ort:'Erste-Hilfe-Kasten am Sportplatz',text:'Ein Spieler hat sich das Knie gestoßen. Die Trainerin knickt ein Sofort-Kühlpack. Es wird eiskalt.',
    q:'Was passiert im Kühlpack mit der Energie?',a:['Der Vorgang nimmt Wärme aus der Umgebung auf','Der Vorgang gibt Wärme an die Umgebung ab','Im Beutel war Kälte gespeichert, die jetzt herauskommt'],
    why:'Im Kühlpack löst sich beim Knicken ein Salz in Wasser. Dieser Vorgang nimmt Wärme aus der Umgebung auf, darum wird es kalt. Man sagt: Er ist endotherm. Gibt ein Vorgang Wärme ab, heißt er exotherm.',
    d(x,y,z){box(S,0xffffff,x,y-.26,z,.5,.5,.4);glow(box(S,0x2fa35a,x,y-.1,z+.205,.18,.06,.01));glow(box(S,0x2fa35a,x,y-.1,z+.205,.06,.18,.01));box(S,0x7fc8ff,x,y+.02,z,.3,.04,.2)}},
   {id:'rost',x:27,y:25.4,h:0,n:'Rostiges Fahrrad',ort:'Fahrradständer',text:'Am Fahrradständer lehnt ein altes Fahrrad. Es stand den ganzen Winter draußen und ist voller Rost.',
    q:'Was ist Rost?',a:['Ein neuer Stoff, entstanden aus Eisen, Sauerstoff und Wasser','Schmutz, der sich auf das Eisen gelegt hat','Eisen, das nur seine Farbe gewechselt hat'],
    why:'Eisen reagiert langsam mit Sauerstoff und Wasser. Dabei entsteht Rost, ein neuer Stoff mit anderen Eigenschaften: braun, bröselig und nicht mehr fest wie Eisen.',
    d(x,y,z){obstacles.push([x,z,.5]);for(const u of [-.45,.45])ring(S,0x8a4a2a,x+u,y+.35,z,.3,.03);beam(S,0x9a5a32,[x-.45,y+.35,z],[x,y+.6,z],.03,1,5);beam(S,0x9a5a32,[x,y+.6,z],[x+.45,y+.35,z],.03,1,5);beam(S,0x9a5a32,[x-.05,y+.35,z],[x,y+.75,z],.03,1,5);box(S,0x2a2a2a,x,y+.78,z,.2,.04,.08);beam(S,0x6a6a6a,[x+.3,y+.6,z],[x+.35,y+.85,z],.025,1,5)}},
   {id:'katalysator',x:55,y:6.6,h:.5,n:'Auto mit Katalysator',ort:'Parkplatz',text:'Auf dem Parkplatz steht ein Auto. Unter dem Auto sitzt im Auspuffrohr ein Katalysator.',
    q:'Was macht der Katalysator im Auto?',a:['Er beschleunigt Reaktionen, die giftige Abgase umwandeln, und wird dabei nicht verbraucht','Er filtert die Abgase wie ein Sieb','Er kühlt den Motor'],
    why:'Ein Katalysator beschleunigt chemische Reaktionen, ohne selbst verbraucht zu werden. Im Auto wandelt er giftige Abgase wie Kohlenstoffmonooxid in weniger schädliche Stoffe um, zum Beispiel Kohlenstoffdioxid.'},
   {id:'kompost',x:8,y:28.6,h:0,n:'Komposthaufen',ort:'Gemeinschaftsgarten',text:'Im Garten dampft an kalten Morgen der Komposthaufen. Steckt man die Hand hinein, ist es innen richtig warm.',
    q:'Warum ist es im Komposthaufen warm?',a:['Kleinstlebewesen zersetzen Pflanzenreste, dabei wird Energie frei','Die Sonne hat ihn aufgeheizt','Er ist dunkel und speichert die Wärme vom Sommer'],
    why:'Bakterien und Pilze zersetzen Laub und Essensreste. Diese Reaktionen geben Wärme ab, sie sind exotherm. Innen kann ein Komposthaufen über 60 °C warm werden.'}
  ];
  return grossKarte(M0,3,{moebel:({X,Z,fy})=>[['kuehlschrank',X(28),Z(34),1,.9],['kuechenzeile',X(27.5),Z(38),2.5,.85,{kachel:true}]],ARR:[57,24],plaza:[31.5,16.5],alltag:al,topic:'chemische Reaktionen',tip:'Denk an neue Stoffe und an Energie.',
   col:{h:[214,206,190],q:[96,172,82],d:[122,92,58]},
   paint({set,rect,hl,vl,trees}){
    rect(4,33,14,10,'f');rect(5,34,12,8,',');           // Stadtpark (hohes Gras „,“)
    rect(45,35,16,8,'f');rect(46,36,14,6,'v');          // Funkenwiese am Testfeld (hohes Gras „v“)
    rect(25,13,14,8,'p');rect(56,22,6,3,'p');rect(48,4,10,4,'p'); // Marktplatz, Bushaltestelle, Parkplatz
    rect(34,27,12,6,'q');                               // Sportplatz
    rect(4,26,7,4,'d');                                 // Gemeinschaftsgarten
    hl(3,60,10);hl(3,60,24);vl(31,11,12);vl(31,21,23);vl(25,9,10);vl(37,9,10);vl(10,8,10);vl(52,8,10);
    hl(4,24,18);vl(10,17,17);hl(39,58,18);vl(52,17,17);vl(4,10,31);
    hl(4,30,31);vl(14,30,30);vl(24,25,32);vl(19,25,30);vl(40,25,26);vl(46,24,34);hl(46,58,33);vl(54,32,32);
    vl(31,25,42);hl(31,44,42);vl(44,36,42);hl(32,40,35);vl(40,35,41);
    trees([[18,2],[19,3],[44,3],[45,2],[3,20],[4,21],[20,42],[21,41],[27,42],[59,12],[60,13],[59,28],[28,28],[29,29],[16,21],[46,14],[45,15]]);
   },
   hall:{x:20,y:33,w:10,h:7,f:'h',door:[24,33],floor:0xa88462,roof:0xd9822b,sign:0xf05528},
   BP:{reaktionslabor:[22,4,7,5],rathaus:[34,4,7,5],baeckerei:[8,4,5,4],schmiede:[8,14,5,4],eisdiele:[12,27,5,4],batterie:[50,14,5,4],feuerwerk:[52,29,5,4]},
   NP:{buerg:[39,11,'down'],lena:[23,11,'down'],berta:[12,9,'left'],kommissar:[35,15,'down'],ferda:[12,19,'left'],volta:[55,19,'left'],flora:[57,34,'left'],rita:[35,11,'down'],
    eddi:[17,30,'left'],inert:[27,19,'right'],paula:[26,22,'down'],jo:[43,25,'down'],bus3:[60,23,'left'],tr_f1:[22,27,'right'],tr_f2:[47,20,'left'],tr_f3:[42,41,'left']},
   SP:[[30,21],[56,25]],CP:[[3,3],[3,42],[60,42]],
   HP:{h_kerze:[27,14],h_ofen:[7,9],h_brot:[13,9],h_gelaender:[21,23],h_waermer:[45,19],h_wunder:[50,34],h_eis:[11,31],h_kissen:[36,19],h_batt:[49,19],h_stab:[44,23],
    h_grill:[39,38],h_ei:[36,22],h_milch:[5,30],h_obst:[29,14],h_dach:[41,9],h_kalk:[29,31],h_herd:[19,32],h_tau:[18,37],h_flasche:[33,43],h_sport:[40,26],h_rakete:[45,41]},
   deco(c){
    const {X,Z,fy}=c;
    // Lehrküche: Arbeitsplatte an der Westwand, Herd, Spüle, Esstisch
    MB.theke(X(21),(Z(34)+Z(38))/2,fy,.75,6.6);box(S,0x2a2d33,X(21),fy+.955,Z(38),.7,.02,1);
    MB.theke(X(27.5),Z(38),fy,2.4,.75);box(S,0xc8d0d8,X(27.5),fy+.94,Z(38),.7,.04,.5);
    MB.tisch(X(25.4),Z(36.5),fy,.8);
    box(S,0xf4f4f0,X(28),fy+1,Z(34),.9,2,.8);obstacles.push([X(28),Z(34),.6]);
    MB.regal(X(26),Z(34)-.3,fy,1.6,0xe0d6c4);
    // Bäckerei-Stand
    MB.stand(X(14),Z(6),0xc8453a);
    // Grillplatz mit Feuerschale und Bänken
    {const [x,y,z]=c.at(38.5,38.5);obstacles.push([x,z,.9]);cyl(S,0x3a302c,x,y+.3,z,.8,.6,.7,12);flame(S,x,y+.6,z,1.2);puffs(x,y+1.6,z,0x8a8a8a,5,4,.6,.1);
     for(const [u,v,r] of [[-1.7,1.6,0],[1.7,1.6,0],[0,-1.9,0]]){box(S,0x8a5a36,x+u,y+.42,z+v,1.6,.08,.4);for(const s of [-.6,.6])box(S,0x6b4630,x+u+s,y+.2,z+v,.08,.4,.36);obstacles.push([x+u,z+v,.5])}}
    // Sportplatz: Tore und Linien, Erste-Hilfe-Kasten
    for(const i of [34.4,44.6]){const [x,y,z]=c.at(i,29.5);for(const v of [-1.1,1.1])cyl(S,0xffffff,x,y+.6,z+v,.05,1.2,1,6);beam(S,0xffffff,[x,y+1.2,z-1.1],[x,y+1.2,z+1.1],.05,1,6)}
    {const [x,y,z]=c.at(39.5,29.5);box(S,0xf4f4f4,x,y+.03,z,.08,.02,8.6);ring(S,0xf4f4f4,x,y+.03,z,1.2,.03).rotation.x=Math.PI/2}
    {const [x,y,z]=c.at(46,29);cyl(S,0x6a6a6a,x,y+.45,z,.05,.9,1,6);obstacles.push([x,z,.35])}
    // Parkplatz mit Auto
    {const [x,y,z]=c.at(55,6);obstacles.push([x-.8,z,.9],[x+.8,z,.9]);box(S,0x3f6fd6,x,y+.55,z,3,.6,1.4);box(S,0x3f6fd6,x-.2,y+1.05,z,1.6,.5,1.3);type(box(S,0x8fd6ff,x-.2,y+1.05,z,1.65,.4,1.32),'glass');
     for(const u of [-1,1])for(const v of [-.7,.7])cyl(S,0x23242c,x+u,y+.3,z+v,.3,.2,1,12).rotation.x=Math.PI/2;cyl(S,0x8a8f96,x+1.6,y+.25,z+.4,.06,.4,1,6).rotation.z=Math.PI/2;
     for(let k=0;k<4;k++)box(S,0xffffff,X(49.5+k*2),y+.02,Z(4.6),.08,.02,1.6)}
    // Fahrradständer
    {const [x,y,z]=c.at(28.3,25.4);for(let k=0;k<3;k++)beam(S,0x8a8f96,[x+k*.5,y,z-.3],[x+k*.5,y+.5,z],.03,1,5)}
    // Garten: Beete, Komposthaufen
    for(let i=5;i<=9;i+=2){const [x,y,z]=c.at(i,27);box(S,0x6a4a2a,x,y+.12,z,1.3,.24,1.3);for(let k=0;k<4;k++)type(orb(S,0x4f9a3a,x+(k%2-.5)*.6,y+.35,z+((k>>1)-.5)*.6,.22,.18,.22),'leaf')}
    {const [x,y,z]=c.at(8,28.6);obstacles.push([x,z,.8]);for(const [u,v] of [[-.7,0],[.7,0]])box(S,0x8a5a36,x+u,y+.45,z+v,.08,.9,1.4);box(S,0x8a5a36,x,y+.45,z-.7,1.4,.9,.08);orb(S,0x5a3a20,x,y+.4,z,.65,.45,.6);puffs(x,y+.8,z,0xffffff,4,1.5,.35,.08)}
    // Feuerwerk-Testfeld: Raketen auf Startrampen, Absperrband
    [[50,37],[53,39],[56,37.5],[58,40]].forEach(([i,j],k)=>{const [x,y,z]=c.at(i,j);box(S,0x5a5f66,x,y+.1,z,.5,.2,.5);beam(S,0x8a8f96,[x,y+.2,z],[x,y+1.4,z],.02,1,4);
     cyl(S,[0xd63a3a,0x3f6fd6,0xe8c84a,0x9c3fbf][k],x+.08,y+.9,z,.07,.6,1,8);cone(S,0xf4f4f4,x+.08,y+1.2,z,.08,.18,8)});
    for(let i=46;i<=60;i++)if(i%2===0){const [x,y,z]=c.at(i,35);box(S,i%4?0xd63a3a:0xffffff,x,y+.7,z-.6,1.5,.08,.02)}
   }});
 },
 4(M0){ // Glutheim: Verbrennung. Feuerwehr-Übungshaus zum Hineingehen, Köhlerei, Mühle, Kerzenstand, Grillplatz, Lavafelsen
  const al=[
   {id:'gasherd',x:35.2,y:35,h:.92,n:'Gasherd',ort:'Feuerwehr-Übungshaus, Küche',text:'Auf dem Gasherd brennt eine ruhige blaue Flamme. Der Feuerwehrmann zeigt: Dreht man die Luftzufuhr zu, wird sie gelb und rußt.',
    q:'Was bedeutet die blaue Flamme?',a:['Das Gas bekommt genug Sauerstoff und verbrennt vollständig','Das Gas ist besonders kalt','Es strömt zu wenig Gas aus'],
    why:'Mit genug Sauerstoff verbrennt das Gas vollständig zu Kohlenstoffdioxid und Wasser. Die Flamme ist dann blau und sehr heiß. Fehlt Sauerstoff, entstehen glühende Rußteilchen: Die Flamme leuchtet gelb.',
    d(x,y,z){box(S,0x2a2d33,x,y+.01,z,.6,.02,.6);ring(S,0x6a6a6a,x,y+.03,z,.1,.02).rotation.x=Math.PI/2;for(let k=0;k<8;k++){const a=k*TAU/8;glow(cone(S,0x4a7aff,x+cos(a)*.1,y+.03,z+sin(a)*.1,.02,.08,4))}}},
   {id:'fettbrand',x:35.2,y:37,h:.92,n:'Pfanne mit Fett',ort:'Feuerwehr-Übungshaus, Küche',text:'Eine Pfanne mit heißem Fett steht auf der Herdplatte. Auf einem Schild steht: „Fettbrand? Niemals mit Wasser löschen!“',
    q:'Warum darf man brennendes Fett nie mit Wasser löschen?',a:['Das Wasser verdampft schlagartig und schleudert brennendes Fett heraus','Wasser brennt selbst mit','Wasser macht das Fett noch heißer'],
    why:'Wasser sinkt ins heiße Fett und verdampft sofort. Der Dampf reißt brennende Fetttröpfchen mit: Es gibt eine riesige Stichflamme, die Fettexplosion. Richtig ist: Deckel drauf oder Löschdecke, damit kein Sauerstoff mehr ans Feuer kommt.',
    d(x,y,z){cyl(S,0x2a2a2a,x,y+.04,z,.2,.08,1,16);cyl(S,0xe8c84a,x,y+.08,z,.18,.01,1,16);beam(S,0x2a2a2a,[x,y+.06,z+.2],[x,y+.08,z+.5],.025,1,5)}},
   {id:'decke',x:37,y:34.4,h:0,n:'Löschdecke',ort:'Feuerwehr-Übungshaus, Küche',text:'An der Wand hängt eine rote Tasche mit einer Löschdecke. Man zieht an den Bändern und legt sie über das Feuer.',
    q:'Warum geht ein Feuer unter der Löschdecke aus?',a:['Die Decke hält den Sauerstoff der Luft vom Feuer fern','Die Decke kühlt das Feuer mit Wasser','Die Decke saugt den Brennstoff auf'],
    why:'Ein Feuer braucht drei Dinge: Brennstoff, Sauerstoff und genug Wärme (Zündtemperatur). Fehlt eins davon, erlischt es. Die Löschdecke nimmt dem Feuer den Sauerstoff.',
    d(x,y,z){obstacles.push([x,z-.2,.45]);box(S,0xe8e0cf,x,y+.95,z-.3,.9,1.9,.08);box(S,0xd63a2a,x,y+1.3,z-.2,.45,.5,.12);box(S,0xffffff,x,y+1.35,z-.13,.3,.08,.01);for(const u of [-.1,.1])box(S,0xffffff,x+u,y+1,z-.15,.03,.14,.02)}},
   {id:'rauchmelder',x:41,y:34.4,h:0,n:'Rauchmelder',ort:'Feuerwehr-Übungshaus, Flur',text:'An der Wand hängt ein Rauchmelder zum Ausprobieren. Er piept laut, wenn man Rauch hineinbläst.',
    q:'Wann schlägt ein Rauchmelder Alarm?',a:['Wenn Rauchteilchen in seine Messkammer kommen','Wenn es im Zimmer wärmer wird','Wenn jemand Licht einschaltet'],
    why:'Im Rauchmelder leuchtet ein kleines Licht in eine dunkle Kammer. Kommen Rauchteilchen hinein, streuen sie das Licht auf einen Sensor, und der Melder piept. Rauch ist bei Bränden besonders gefährlich, weil er giftiges Kohlenstoffmonooxid enthalten kann.',
    d(x,y,z){obstacles.push([x,z-.2,.45]);box(S,0xe8e0cf,x,y+.95,z-.3,.9,1.9,.08);cyl(S,0xf4f4f4,x,y+1.6,z-.23,.16,.06,1,16).rotation.x=Math.PI/2;glow(orb(S,0xd63a2a,x+.07,y+1.62,z-.19,.02))}},
   {id:'kamin',x:43.2,y:37,h:0,n:'Kaminofen',ort:'Feuerwehr-Übungshaus, Wohnzimmer',text:'Im Wohnzimmer steht ein Kaminofen. Daneben hängt ein Melder für Kohlenstoffmonooxid.',
    q:'Warum muss das Ofenrohr immer frei sein?',a:['Sonst sammelt sich giftiges Kohlenstoffmonooxid im Raum','Sonst wird es im Zimmer zu kalt','Sonst brennt das Holz zu schnell ab'],
    why:'Bekommt ein Feuer zu wenig Sauerstoff, verbrennt es unvollständig. Dabei entsteht Kohlenstoffmonooxid. Das Gas ist giftig, und man kann es weder sehen noch riechen. Darum braucht jeder Ofen einen freien Abzug.',
    d(x,y,z){obstacles.push([x,z,.6]);box(S,0x2a2d33,x,y+.5,z,.7,1,.7);type(box(S,0xffb060,x-.36,y+.5,z,.02,.4,.4),'glass');flame(S,x-.1,y+.32,z,.35);cyl(S,0x2a2d33,x,y+1.8,z,.12,1.6,1,10);box(S,0xf4f4f4,x-.3,y+1.4,z-.5,.16,.2,.05)}},
   {id:'kerze',x:28,y:15.4,h:1.05,n:'Kerzenstand',ort:'Marktplatz',text:'Am Marktstand werden Kerzen gezogen. Eine brennt. Die Verkäuferin hält ein kaltes Glas über die Flamme. Das Glas beschlägt innen.',
    q:'Was setzt sich innen am Glas ab?',a:['Wasser: Es entsteht beim Verbrennen des Wachses','Geschmolzenes Wachs','Sauerstoff aus der Luft'],
    why:'Kerzenwachs besteht vor allem aus Kohlenstoff und Wasserstoff. Beim Verbrennen reagieren sie mit Sauerstoff. Aus dem Wasserstoff wird Wasser, aus dem Kohlenstoff Kohlenstoffdioxid.',
    d(x,y,z){for(let k=0;k<5;k++)cyl(S,[0xffffff,0xf4d27a,0xd63a3a,0x3f6fd6,0x3fb56b][k],x-.5+k*.25,y+.12,z,.04,.24,1,8);flame(S,x,y+.25,z,.12);type(cyl(S,0xdff3ff,x+.5,y+.1,z,.07,.2,1,10),'glass')}},
   {id:'muehle',x:15.4,y:30,h:0,n:'Warnschild an der Mühle',ort:'Mühle',text:'An der Mühle hängt ein Schild: „Explosionsgefahr durch Mehlstaub! Feuer und Funken verboten.“',
    q:'Warum ist feiner Mehlstaub in der Luft so gefährlich?',a:['Fein verteilt hat er eine riesige Oberfläche und kann blitzartig verbrennen','Mehl ist giftig','Mehlstaub enthält Sprengstoff'],
    why:'Je feiner ein Stoff verteilt ist, desto größer ist seine Oberfläche. Dann kommt überall Sauerstoff heran, und alles verbrennt auf einmal: eine Staubexplosion. Ein Mehlsack dagegen brennt nur schwer.',
    d(x,y,z){obstacles.push([x,z,.3]);cyl(S,0x6b4630,x,y+.7,z,.05,1.4,1,6);box(S,0xf2c14a,x,y+1.3,z+.04,.6,.5,.04);box(S,0x2a2a2a,x,y+1.3,z+.07,.15,.3,.01);for(let k=0;k<3;k++)orb(S,0xf0ead8,x+.7+k*.35,y+.25,z+.3,.22,.28,.2)}},
   {id:'koehler',x:9.4,y:38.4,h:0,n:'Kohlenmeiler',ort:'Köhlerei im Wald',text:'Im Wald qualmt ein Kohlenmeiler: ein Holzstapel, mit Erde und Gras abgedeckt. Nach Tagen ist aus dem Holz Holzkohle geworden.',
    q:'Warum wird das Holz im Meiler nicht zu Asche?',a:['Die Abdeckung lässt kaum Sauerstoff hinein','Das Holz ist zu nass zum Verbrennen','Holzkohle kann gar nicht brennen'],
    why:'Ohne genug Sauerstoff kann das Holz nicht vollständig verbrennen. Wasser und andere Stoffe entweichen als Rauch, übrig bleibt Holzkohle: fast reiner Kohlenstoff. Die brennt später im Grill sehr heiß.'},
   {id:'stahlwolle',x:35.4,y:20.4,h:.95,n:'Waage mit Stahlwolle',ort:'Marktplatz',text:'Auf einer Balkenwaage liegt auf beiden Seiten gleich viel Stahlwolle. Die linke Seite wird angezündet. Sie glüht und wird schwarz.',
    q:'Was zeigt die Waage nach dem Verbrennen?',a:['Die verbrannte Seite ist schwerer: Das Eisen hat Sauerstoff gebunden','Die verbrannte Seite ist leichter: Ein Teil ist verbrannt','Beide Seiten sind gleich schwer'],
    why:'Beim Verbrennen reagiert das Eisen mit Sauerstoff aus der Luft zu Eisenoxid. Der Sauerstoff kommt dazu, deshalb wird es schwerer. Insgesamt geht keine Masse verloren: Masse von Eisen und Sauerstoff zusammen ist gleich der Masse des Eisenoxids.'},
   {id:'grill',x:22.4,y:29,h:0,n:'Grill mit Holzkohle',ort:'Grillplatz',text:'Am Grillplatz glüht die Holzkohle nur schwach. Jemand fächelt mit einem Brettchen Luft hinein. Sofort glüht sie hell.',
    q:'Warum glüht die Kohle heller, wenn man Luft zufächelt?',a:['Es kommt mehr Sauerstoff an die Kohle','Die Luft kühlt die Kohle, damit sie länger hält','Die Asche fliegt weg, sonst nichts'],
    why:'Für die Verbrennung braucht die Kohle Sauerstoff. Mehr Luft heißt mehr Sauerstoff: Die Reaktion läuft schneller und heißer ab. Deshalb haben Grills Lüftungsschlitze.'},
   {id:'loescher',x:27,y:9.4,h:0,n:'Kohlenstoffdioxid-Löscher',ort:'Vor der Feuerwache',text:'Vor der Feuerwache steht ein Feuerlöscher mit schwarzem Etikett. Darauf steht „CO₂“. Er ist für Brände an Elektrogeräten gedacht.',
    q:'Wie löscht ein Kohlenstoffdioxid-Löscher?',a:['Das Kohlenstoffdioxid verdrängt den Sauerstoff am Feuer','Kohlenstoffdioxid brennt und verbraucht so das Feuer','Er macht das Feuer nass'],
    why:'Kohlenstoffdioxid brennt nicht und ist schwerer als Luft. Es legt sich über das Feuer und verdrängt den Sauerstoff. Weil es kein Wasser ist, kann man damit auch Elektrogeräte löschen.',
    d(x,y,z){obstacles.push([x,z,.35]);cyl(S,0xd63a2a,x,y+.35,z,.13,.7,1,12);box(S,0x2a2a2a,x,y+.4,z+.13,.12,.2,.01);cyl(S,0x2a2a2a,x,y+.75,z,.05,.1,1,8);beam(S,0x2a2a2a,[x,y+.78,z],[x+.15,y+.55,z+.1],.025,1,5)}}
  ];
  return grossKarte(M0,4,{moebel:({X,Z,fy})=>[['sofa',X(42),Z(38.4),2.3,1.1]],ARR:[57,25],plaza:[31.5,17.5],alltag:al,topic:'Verbrennungen',tip:'Denk an Brennstoff, Sauerstoff und Wärme.',
   col:{h:[200,170,130],d:[110,80,55]},
   paint({set,rect,hl,vl,trees}){
    rect(15,33,16,10,'a');rect(16,34,14,8,'v');          // Glutwiese (hohes Gras „v“)
    rect(46,34,15,9,'g');rect(47,35,13,7,'k');           // Aschefeld (hohes Gras „k“)
    rect(26,14,12,8,'p');rect(56,23,6,3,'p');            // Marktplatz, Bushaltestelle
    rect(55,11,6,4,'a');rect(56,12,4,2,'^');             // Lavafelsen
    rect(5,36,7,7,'d');                                  // Köhlerei-Lichtung
    hl(3,60,10);hl(3,60,25);vl(31,11,13);vl(31,22,24);vl(23,9,9);vl(39,9,9);vl(10,8,9);vl(54,8,9);
    hl(4,25,18);vl(10,18,18);hl(38,59,18);vl(52,18,18);vl(4,10,40);
    hl(4,30,32);vl(12,32,32);vl(22,26,31);hl(38,59,32);vl(52,32,32);vl(39,26,32);vl(46,26,32);
    vl(31,26,43);hl(31,44,43);vl(44,40,43);hl(5,8,40,'d');
    trees([[3,35],[3,36],[12,35],[13,37],[12,41],[13,42],[6,35],[10,35],[17,3],[17,2],[30,3],[46,3],[46,4],[60,30],[59,29],[19,21],[44,15],[45,14],[24,30]]);
   },
   hall:{x:34,y:33,w:11,h:7,f:'h',door:[39,33],floor:0x9a7a5a,roof:0xd63a2a,sign:0xd63a2a},
   BP:{feuerwache:[20,4,7,5],brennlabor:[36,4,7,5],apotheke:[8,4,5,4],wetter:[52,4,5,4],gasstelle:[50,14,5,4],atomwerk:[50,28,5,4],wasserwerk:[8,14,5,4],muehle:[10,28,5,4]},
   NP:{feo:[25,11,'down'],oskar:[41,11,'down'],lu:[56,9,'left'],elementa:[12,8,'left'],gustav:[55,19,'left'],dalia:[55,33,'left'],wanda:[13,19,'left'],fred:[37,31,'down'],
    phlogo:[33,15,'down'],tim:[28,21,'down'],mia:[44,26,'down'],bus4:[60,24,'left'],tr_g1:[44,31,'left'],tr_g2:[11,40,'left'],tr_g3:[47,22,'left']},
   SP:[[30,23],[57,26],[24,33]],CP:[[3,3],[3,42],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Übungshaus: Küche mit Herdzeile an der Westwand, Esstisch, Sofa am Kamin
    MB.theke(X(35),(Z(34)+Z(38))/2,fy,.75,6.6);MB.tisch(X(38.5),Z(36.5),fy,.75);
    box(S,0x8a5a5a,X(42),fy+.3,Z(38.2),2.2,.6,.8);box(S,0x8a5a5a,X(42),fy+.7,Z(38.6),2.2,.6,.2);obstacles.push([X(41.5),Z(38.2),.6],[X(42.5),Z(38.2),.6]);
    // Marktplatz: Kerzenstand, Waage
    MB.stand(X(28),Z(15),0xf2c14a);
    {const [x,y,z]=c.at(35.4,20.4);obstacles.push([x,z,.5]);box(S,0x6b4630,x,y+.4,z,.9,.8,.6);cyl(S,0x8a8f96,x,y+1.1,z,.04,.5,1,6);box(S,0x8a8f96,x,y+1.35,z,1.2,.04,.04);
     for(const u of [-.55,.55]){beam(S,0x8a8f96,[x+u,y+1.35,z],[x+u,y+1.05,z],.01,1,4);cyl(S,0xb8c0c8,x+u,y+1.03,z,.2,.03,1,12);orb(S,u<0?0x3a3a3a:0x9aa0a8,x+u,y+1.09,z,.14,.07,.14)}}
    // Grillplatz
    {const [x,y,z]=c.at(22.4,29);obstacles.push([x,z,.6]);cyl(S,0x2a2a2a,x,y+.75,z,.45,.25,.7,14);for(let k=0;k<3;k++)beam(S,0x2a2a2a,[x,y+.65,z],[x+cos(k*2.1)*.4,y,z+sin(k*2.1)*.4],.03,1,4);
     for(let k=0;k<7;k++)glow(orb(S,k%2?0xff6a1a:0xffa52a,x+(hash(k,1)-.5)*.5,y+.9,z+(hash(1,k)-.5)*.5,.08));puffs(x,y+1,z,0xbbbbbb,4,2.5,.35,.1);box(S,0x8a5a36,x+1.3,y+.42,z,.4,.08,1.6);obstacles.push([x+1.3,z,.5])}
    // Köhlerei: Kohlenmeiler mit Rauch, Holzstapel
    {const [x,y,z]=c.at(8,38.5);obstacles.push([x,z,1.3],[x+1,z,1],[x-1,z,1]);orb(S,0x4a3a2a,x,y,z,1.8,1.4,1.8);for(let k=0;k<8;k++)type(orb(S,0x5a7a3a,x+cos(k)*1.2,y+.7,z+sin(k)*1.2,.4,.2,.4),'leaf');puffs(x,y+1.4,z,0x8a8a8a,6,5,.7,.07,[.3,0]);logs(X(6),Z(41.5))}
    // Feuerwache: Hydrant und Schlauch
    {const [x,y,z]=c.at(29,9.4);obstacles.push([x,z,.3]);cyl(S,0xd63a2a,x,y+.35,z,.14,.7,1,10);orb(S,0xd63a2a,x,y+.72,z,.15);for(const s of [-1,1])cyl(S,0xd63a2a,x+s*.18,y+.45,z,.06,.14,1,8).rotation.z=Math.PI/2}
   }});
 },
 5(M0){ // Erzberg: Metalle und Redoxreaktionen. Schmuckladen zum Hineingehen, Bergwerk, Fluss mit zwei Brücken, Bahngleis, Schrottplatz
  const al=[
   {id:'gold',x:35.3,y:30,h:.95,n:'Goldring',ort:'Schmuckladen',text:'In der Vitrine liegt ein Goldring aus einem alten Grab. Er ist über 2000 Jahre alt und glänzt wie neu.',
    q:'Warum glänzt der uralte Goldring noch?',a:['Gold ist ein Edelmetall und reagiert kaum mit Sauerstoff oder Wasser','Er wurde jeden Tag poliert','Gold ist mit einer Lackschicht überzogen'],
    why:'Edelmetalle wie Gold und Platin reagieren fast gar nicht mit Sauerstoff, Wasser oder Säuren. Deshalb rosten oder verfärben sie nicht. Unedle Metalle wie Eisen reagieren dagegen leicht.',
    d(x,y,z){ring(S,0xffc93a,x,y+.06,z,.05,.015).rotation.x=Math.PI/2.4;cyl(S,0x3a2a4a,x,y+.01,z,.12,.02,1,12)}},
   {id:'silber',x:35.3,y:32.2,h:.95,n:'Silberlöffel',ort:'Schmuckladen',text:'Ein alter Silberlöffel ist schwarz angelaufen. Er lag lange im Schrank neben einem Eierbecher.',
    q:'Warum wird Silber schwarz?',a:['Silber reagiert mit Schwefelverbindungen, zum Beispiel aus Eiern, zu schwarzem Silbersulfid','Silber verbrennt in der Spülmaschine','Auf dem Silber liegt Ruß vom Herd'],
    why:'Silber ist edel, aber nicht so edel wie Gold. Mit Schwefelverbindungen aus Luft oder Lebensmitteln bildet es schwarzes Silbersulfid. Man kann es wegputzen oder mit Alufolie und Salzwasser zurückverwandeln.',
    d(x,y,z){box(S,0x3a3a3a,x,y+.01,z,.06,.015,.3);orb(S,0x3a3a3a,x,y+.02,z+.17,.06,.02,.08)}},
   {id:'kupfer',x:41.5,y:33.2,h:.92,n:'Kupfertopf',ort:'Schmuckladen, Haushaltsecke',text:'In der Haushaltsecke steht ein glänzender Kupfertopf. Daneben liegt eine Rolle Kupferkabel.',
    q:'Warum nimmt man Kupfer für Töpfe und Stromkabel?',a:['Kupfer leitet Wärme und Strom sehr gut','Kupfer ist das leichteste Metall','Kupfer ist magnetisch'],
    why:'Metalle leiten Wärme und elektrischen Strom, Kupfer besonders gut. Darum verteilt ein Kupfertopf die Hitze gleichmäßig, und fast alle Stromkabel haben einen Kupferdraht.',
    d(x,y,z){cyl(S,0xc8742c,x,y+.1,z,.17,.2,1,16);beam(S,0xc8742c,[x+.17,y+.17,z],[x+.4,y+.18,z],.025,1,5);ring(S,0xd8844a,x-.45,y+.06,z,.09,.04).rotation.x=Math.PI/2}},
   {id:'bruecke',x:42.6,y:26.4,h:0,n:'Rostige Brücke',ort:'Untere Brücke',text:'Die untere Brücke über den Fluss ist voller Rost. Die obere Brücke wurde letztes Jahr rot gestrichen und sieht aus wie neu.',
    q:'Warum streicht man Brücken aus Stahl?',a:['Die Farbe hält Wasser und Sauerstoff vom Eisen fern','Die Farbe macht das Eisen härter','Damit sie im Dunkeln besser zu sehen sind'],
    why:'Eisen rostet nur, wenn Sauerstoff und Wasser zusammenkommen. Eine Farbschicht trennt das Eisen von beiden. Ist die Farbe beschädigt, fängt das Eisen dort an zu rosten.'},
   {id:'zaun',x:21,y:27.2,h:0,n:'Verzinkter Zaun',ort:'Weidezaun',text:'Der Weidezaun ist silbergrau und hat viele Kratzer. Trotzdem rostet er nicht. Der Bauer sagt: „Der ist verzinkt.“',
    q:'Warum rostet der verzinkte Zaun trotz Kratzern kaum?',a:['Zink ist unedler als Eisen und reagiert zuerst, so schützt es das Eisen','Zink ist ein Edelmetall und rostet nie','Zink stößt Wasser ab wie Wachs'],
    why:'Zink ist unedler als Eisen. Es gibt seine Elektronen leichter ab und wird zuerst oxidiert. Solange Zink da ist, bleibt das Eisen geschützt, auch an Kratzern.'},
   {id:'kupferdach',x:42.4,y:13.4,h:0,n:'Grünes Kupferdach',ort:'Museum',text:'Das Museum hat ein grünes Dach. Auf einem Foto von früher glänzte es noch rotbraun.',
    q:'Warum ist das Kupferdach grün geworden?',a:['Kupfer hat mit Stoffen aus der Luft eine grüne Schutzschicht gebildet','Es wurde grün angestrichen','Auf dem Dach wächst Moos'],
    why:'Kupfer reagiert über viele Jahre langsam mit Sauerstoff, Wasser, Kohlenstoffdioxid und Schwefelverbindungen aus der Luft. Es entsteht die grüne Patina. Sie schützt das Kupfer darunter.'},
   {id:'thermit',x:30.4,y:41.2,h:0,n:'Thermit-Schweißen',ort:'Bahngleis',text:'Am Gleis schweißen Arbeiter zwei Schienen zusammen. Aus einem Tiegel läuft glühend flüssiges Eisen in die Lücke.',
    q:'Im Tiegel reagieren Aluminium und Eisenoxid. Was passiert mit dem Eisenoxid?',a:['Aluminium nimmt ihm den Sauerstoff weg, es entsteht flüssiges Eisen','Es verbrennt zu Asche','Es verwandelt sich in Aluminium'],
    why:'Aluminium ist unedler als Eisen und bindet Sauerstoff stärker. Es reißt den Sauerstoff aus dem Eisenoxid: Das Eisenoxid wird reduziert, das Aluminium oxidiert. Dabei wird es über 2000 °C heiß.'},
   {id:'alu',x:13.2,y:32,h:0,n:'Container für Alu-Dosen',ort:'Wertstoffhof',text:'Im Wertstoffhof steht ein Container voller gepresster Getränkedosen und Alufolie.',
    q:'Warum lohnt es sich, Aluminium zu sammeln?',a:['Einschmelzen braucht viel weniger Energie als die Gewinnung aus Erz','Aluminium kann man nur ein einziges Mal benutzen','Alte Dosen sind wertvoller als Gold'],
    why:'Aluminium aus Erz zu gewinnen braucht sehr viel Strom. Altes Aluminium einzuschmelzen spart davon etwa 95 Prozent. Und Aluminium lässt sich immer wieder recyceln.'},
   {id:'hochofen',x:57.4,y:30.6,h:0,n:'Roheisen aus dem Hochofen',ort:'Hütte',text:'Im Hochofen glüht es. Oben kommen Eisenerz und Koks hinein, unten fließt flüssiges Roheisen heraus.',
    q:'Welcher Stoff nimmt dem Eisenerz im Hochofen den Sauerstoff weg?',a:['Kohlenstoff aus dem Koks','Wasser','Sand'],
    why:'Eisenerz ist Eisenoxid. Der Kohlenstoff aus dem Koks (und das daraus entstehende Kohlenstoffmonooxid) bindet den Sauerstoff. Das Eisenoxid wird zu Eisen reduziert, der Kohlenstoff wird oxidiert.'},
   {id:'magnet',x:6.2,y:36.6,h:0,n:'Magnetkran',ort:'Schrottplatz',text:'Auf dem Schrottplatz hebt ein Kran mit einem großen Magneten Metallteile hoch. Manche Teile bleiben liegen.',
    q:'Welches Metall bleibt am Magneten hängen?',a:['Eisen','Aluminium','Kupfer'],
    why:'Eisen, Nickel und Cobalt werden vom Magneten angezogen. Aluminium, Kupfer, Gold und Silber nicht. So trennt der Schrottplatz Eisen und Stahl von anderen Metallen.'}
  ];
  return grossKarte(M0,5,{moebel:({X,Z,fy})=>[['vitrine',X(35),(Z(29.5)+Z(32.8))/2,.9,5.6,{kachel:true}]],ARR:[57,25],plaza:[29.5,17.5],alltag:al,topic:'Metalle und Redoxreaktionen',tip:'Denk an edle und unedle Metalle und an Sauerstoff.',
   col:{h:[188,170,150],d:[128,118,108],'^':[128,120,112]},
   paint({set,rect,hl,vl,trees}){
    rect(2,2,13,6,'^');rect(15,2,2,3,'^');               // Erzberg mit Stollen
    vl(44,2,43,'~');vl(45,2,43,'~');                     // Fluss
    rect(18,28,15,9,'g');rect(19,29,13,7,'o');           // Weide (hohes Gras „o“)
    rect(48,2,13,7,'g');rect(49,3,11,5,'k');             // Schlackenhalde (hohes Gras „k“)
    rect(24,14,12,8,'p');rect(56,22,6,3,'p');            // Marktplatz, Bushaltestelle
    rect(3,35,9,7,'d');                                  // Schrottplatz
    hl(3,60,10);hl(3,60,25);hl(3,60,40,'d');vl(8,8,9);vl(29,11,13);vl(29,22,24);vl(21,9,9);vl(33,9,9);
    hl(4,23,18);vl(10,17,17);hl(36,43,17);vl(39,16,16);vl(16,24,24);
    vl(47,10,25);hl(46,59,17);vl(52,16,16);vl(47,26,33);hl(46,59,33);vl(54,32,32);
    hl(4,16,34);vl(10,34,34);vl(4,10,40);vl(38,26,27);vl(26,37,39);vl(52,34,39);vl(14,35,39);
    trees([[16,6],[17,7],[3,20],[3,21],[22,12],[36,22],[37,23],[60,13],[59,14],[3,27],[34,37],[35,38],[49,20],[50,21],[40,42],[41,43],[56,42]]);
   },
   hall:{x:34,y:28,w:10,h:7,f:'h',door:[38,28],floor:0x5a4a6a,roof:0x6a4a8a,wall:0xf4eef8,sign:0xffc93a},
   BP:{zechenhaus:[18,4,7,5],huettenlabor:[30,4,7,5],probierstube:[8,13,5,4],goldschmiede:[14,20,5,4],modellwerk:[50,13,5,4],hochofen:[52,29,5,4],museum:[37,12,5,4],wertstoffhof:[8,30,5,4]},
   NP:{mira:[10,9,'down'],hugo:[35,9,'down'],sina:[12,17,'left'],jasper:[18,24,'down'],ada:[54,18,'left'],otto:[56,34,'left'],hedda:[41,16,'left'],frida:[23,9,'down'],
    rudi:[12,34,'down'],aurelius:[32,15,'down'],ben:[26,21,'down'],lea:[49,26,'down'],bus5:[60,24,'left'],tr_e1:[6,9,'right'],tr_e2:[36,26,'down'],tr_e3:[50,9,'down']},
   SP:[[28,23],[57,26],[17,26]],CP:[[17,3],[3,42],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Schmuckladen: Vitrinen an der Westwand, Theke, Haushaltsecke mit Herd
    MB.theke(X(35),(Z(29.5)+Z(32.8))/2,fy,.8,5.4,0x3a2a4a,0xdff3ff);for(const j of [30,32.2])type(box(S,0xdff3ff,X(35),fy+1.15,Z(j),.7,.4,1.2),'glass');
    MB.theke(X(39),Z(31),fy,2.2,.7,0x6a4a8a,0x2a2a2a);MB.regal(X(42.5),Z(29)-.3,fy,1.6,0xe0d6c4);
    MB.theke(X(41.5),Z(33.2),fy,1.6,.75);
    MB.berg(2,2,15,7,0x7a7068);
    // Stollen im Erzberg: Holzrahmen, Gleis, Loren
    {const x=X(8),z=Z(7)+.5,y=H(x,z);box(S,0x1a1716,x,y+1.3,z,2.4,2.6,1);for(const u of [-1.35,1.35])box(S,0x8a4a2a,x+u,y+1.4,z+.5,.3,2.8,.3);box(S,0x8a4a2a,x,y+2.9,z+.5,3.1,.3,.3);
     for(let k=0;k<6;k++){const zz=z+1+k*.8;box(S,0x6b4630,x,H(x,zz)+.04,zz,1.4,.06,.2)}for(const u of [-.45,.45])box(S,0x8a8f96,x+u,H(x,Z(8.5))+.1,Z(8.5)-.4,.06,.06,4.8)}
    cart(X(12),Z(8.6));cart(X(14),Z(9),0xd4a000);
    // Brücken: oben rot gestrichen, unten verrostet
    for(const [j,cc] of [[10,0xc0392b],[25,0x8a4a2a]]){const x=(X(44)+X(45))/2,z=Z(j),y=H(X(43),z)+.1;box(S,0x8a7a6a,x,y,z,4.2,.2,1.6);for(const s of [-1,1]){box(S,cc,x,y+.6,z+s*.8,4.2,.08,.08);for(let k=0;k<5;k++)box(S,cc,x-1.8+k*.9,y+.3,z+s*.8,.08,.6,.08)}
     if(j===25)for(let k=0;k<9;k++)orb(S,0xa0522d,x-1.9+k*.45,y+.32,z+(k%2?.8:-.8),.06,.08,.06)}
    // Bahngleis mit Schwellen; Schweißstelle mit Thermit-Tiegel; Eisenbahnbrücke
    {const z=Z(40);for(let i=3;i<=60;i++){const x=X(i),y=H(x,z);box(S,0x6b4630,x,y+.05,z,.25,.1,1.3);for(const v of [-.45,.45])box(S,0x8a8f96,x,y+.13,z+v,1.5,.08,.06)}
     const x=X(30.4),y=H(x,z);obstacles.push([x,Z(41.2),.5]);for(let k=0;k<3;k++)beam(S,0x5a5f66,[x,y+1.6,Z(41.2)],[x+cos(k*2.1)*.6,y,Z(41.2)+sin(k*2.1)*.6],.03,1,4);
     cyl(S,0x5a5f66,x,y+1.25,Z(41.2)-.6,.3,.5,.6,10);const g=live(S,glowBall,0xffa52a,x,y+.4,z,.12,.4,.12,true);puffs(x,y+.6,z,0xffe0a0,5,1.5,.25,.2);glow(orb(S,0xff7a1a,x,y+.18,z,.25,.1,.25));movers.push(t=>g.scale.y=.3+.12*sin(t*9))}
    // Weidezaun um die Weide (verzinkt, mit Lücke am Weg)
    for(let i=18;i<=32;i++)for(const j of [28,36]){if(j===28&&(i===25||i===26))continue;const x=X(i),z=Z(j)+(j===28?-.6:.6),y=H(x,z);cyl(S,0xb8c0c8,x,y+.5,z,.05,1,1,6);box(S,0xb8c0c8,x+.75,y+.75,z,1.5,.04,.04);box(S,0xb8c0c8,x+.75,y+.4,z,1.5,.04,.04)}
    // Wertstoffhof-Container, Schrottplatz mit Magnetkran
    {const [x,y,z]=c.at(13.2,32);obstacles.push([x,z,.9]);box(S,0x3f6fd6,x,y+.6,z,1.8,1.2,1.2);for(let k=0;k<6;k++)cyl(S,0xc8ccd2,x-.6+k*.24,y+1.25,z+(k%2-.5)*.4,.07,.2,1,8).rotation.z=Math.PI/2}
    {const [x,y,z]=c.at(6.2,36.6);obstacles.push([x,z,.6]);box(S,0xe8a33d,x,y+.5,z,1,1,1.4);cyl(S,0xe8a33d,x,y+2.2,z,.12,3.4,1,8);beam(S,0xe8a33d,[x,y+3.8,z],[x+2.2,y+3.4,z+.3],.1,1,6);
     beam(S,0x2a2a2a,[x+2.2,y+3.4,z+.3],[x+2.2,y+1.6,z+.3],.02,1,4);cyl(S,0x3a3f45,x+2.2,y+1.5,z+.3,.45,.2,1,14);for(let k=0;k<3;k++)stone(S,0x6a5a50,x+2.2+(k-1)*.25,y+1.25,z+.3,.18,.12,.15)}
    for(const [i,j] of [[4,38],[8,40.6],[10,36.4],[5,41]]){const [x,y,z]=c.at(i,j);obstacles.push([x,z,.6]);for(let k=0;k<4;k++)stone(S,[0x8a4a2a,0x6a6a6a,0xa0522d,0x5a5f66][k],x+(k%2-.5)*.5,y+.2+k*.1,z+((k>>1)-.5)*.5,.35,.25,.3)}
    // Hochofen-Schornstein mit Glut
    {const [x,y,z]=c.at(58.6,29.6);obstacles.push([x,z,.8]);cyl(S,0x5d4037,x,y+2.5,z,.7,5,.8,12);glow(cyl(S,0xff7a1a,x,y+5.05,z,.55,.1,1,12));puffs(x,y+5.2,z,0x8a8580,6,6,.9,.06,[.4,.1])}
   }});
 },
 6(M0){ // Neonstadt: Periodensystem und Atombau. Elektroladen zum Hineingehen, Leuchtreklame, Ballonstand, Schwimmbad, Saline, Laternen
  const al=[
   {id:'neon',x:57.2,y:13.4,h:0,n:'Leuchtreklame',ort:'Leuchtwerk',text:'Am Leuchtwerk leuchtet eine rote Reklame: „NEON“. In der Glasröhre ist nur ein bisschen Neon-Gas.',
    q:'Warum leuchtet die Röhre rot?',a:['Strom regt die Neon-Atome an, sie geben die Energie als rotes Licht ab','Das Neon verbrennt mit roter Flamme','In der Röhre ist rote Farbe'],
    why:'Neon ist ein Edelgas und reagiert nicht. Fließt Strom durch die Röhre, nehmen die Atome Energie auf und geben sie als Licht wieder ab. Jedes Element leuchtet dabei in seinen eigenen Farben, Neon rot-orange.'},
   {id:'helium',x:27.6,y:16.4,h:1.05,n:'Heliumballons',ort:'Ballonstand auf dem Marktplatz',text:'Am Ballonstand schweben bunte Ballons. Auf der Gasflasche steht „Helium“.',
    q:'Warum füllt man Ballons mit Helium und nicht mit Wasserstoff?',a:['Helium ist ein Edelgas und brennt nicht','Helium ist schwerer und hält länger','Wasserstoff ist bunt'],
    why:'Beide Gase sind leichter als Luft. Wasserstoff brennt aber leicht und kann mit Luft explodieren. Helium ist ein Edelgas: Es reagiert praktisch gar nicht und ist deshalb sicher.',
    d(x,y,z){cyl(S,0x8a8f96,x+.6,y+.35,z,.12,.7,1,10);cyl(S,0x3a3f45,x+.6,y+.75,z,.05,.1,1,8)}},
   {id:'chlor',x:37.4,y:38.4,h:0,n:'Chlor im Schwimmbad',ort:'Schwimmbad',text:'Im Schwimmbad riecht es nach „Chlor“. Der Bademeister gibt eine Chlorverbindung ins Wasser.',
    q:'Wozu gibt man Chlorverbindungen ins Badewasser?',a:['Sie töten Keime ab','Sie färben das Wasser blau','Sie machen das Wasser wärmer'],
    why:'Chlor gehört zu den Halogenen in der 7. Hauptgruppe. Halogene reagieren sehr leicht. Chlorverbindungen zerstören Bakterien und andere Keime. Deshalb bleibt das Badewasser sauber.',
    d(x,y,z){obstacles.push([x,z,.4]);box(S,0xffffff,x,y+.3,z,.45,.6,.35);box(S,0xe8c84a,x,y+.35,z+.18,.3,.2,.01)}},
   {id:'zahnpasta',x:41.4,y:24.4,h:1.05,n:'Zahnpasta mit Fluorid',ort:'Drogerie-Stand',text:'Am Drogerie-Stand liegt Zahnpasta. Auf der Tube steht: „mit Natriumfluorid“.',
    q:'Wozu ist das Fluorid in der Zahnpasta gut?',a:['Es härtet den Zahnschmelz und schützt vor Karies','Es macht den Atem frisch','Es färbt die Zähne weiß'],
    why:'Fluor ist das reaktionsfreudigste Halogen. In Zahnpasta steckt es nicht als Gas, sondern als Fluorid in einer Verbindung. Fluorid baut sich in den Zahnschmelz ein und macht ihn widerstandsfähiger gegen Säuren.',
    d(x,y,z){box(S,0xffffff,x,y+.04,z,.32,.08,.08);box(S,0x2f6fd6,x-.1,y+.04,z,.1,.085,.085);cyl(S,0xffffff,x+.2,y+.04,z,.03,.06,1,8).rotation.z=Math.PI/2}},
   {id:'handy',x:21.2,y:32,h:.92,n:'Handy-Akku',ort:'Elektroladen',text:'Im Elektroladen liegt ein geöffnetes Handy. Auf dem Akku steht „Li-Ion“.',
    q:'In welcher Gruppe des Periodensystems steht Lithium?',a:['Bei den Alkalimetallen in der 1. Hauptgruppe','Bei den Edelgasen','Bei den Halogenen'],
    why:'Lithium ist das leichteste Metall und ein Alkalimetall wie Natrium und Kalium. Alkalimetalle geben ihr einziges Außenelektron leicht ab. Das nutzt man im Akku.',
    d(x,y,z){box(S,0x2a2a2a,x,y+.01,z,.2,.02,.36);box(S,0x8a8f96,x+.3,y+.015,z,.18,.03,.28);glow(box(S,0x4fe8ff,x,y+.025,z,.17,.005,.3))}},
   {id:'gluehbirne',x:21.2,y:34.2,h:.92,n:'Glühbirne',ort:'Elektroladen',text:'Im Regal liegt eine alte Glühbirne. Auf der Packung steht: „gefüllt mit Argon“.',
    q:'Warum ist in der Glühbirne Argon statt Luft?',a:['Argon reagiert nicht mit dem heißen Draht, so brennt er nicht durch','Argon leuchtet besonders hell','Argon kühlt die Birne'],
    why:'Der Glühdraht wird über 2000 °C heiß. In Luft würde er mit dem Sauerstoff reagieren und durchbrennen. Argon ist ein Edelgas und reagiert nicht. So hält der Draht viel länger.',
    d(x,y,z){type(orb(S,0xfff6c0,x,y+.12,z,.08,.1,.08),'glass');cyl(S,0xb8c0c8,x,y+.03,z,.035,.06,1,8)}},
   {id:'bleistift',x:27.6,y:31.2,h:.92,n:'Bleistift',ort:'Elektroladen, Schreibwarenecke',text:'In der Schreibwarenecke liegen Bleistifte. Auf einem Zettel steht: „In diesem Bleistift ist kein Blei!“',
    q:'Was steckt in einem Bleistift?',a:['Graphit, eine Form von Kohlenstoff','Blei, nur sehr wenig davon','Silber'],
    why:'Die Mine besteht aus Graphit und Ton. Graphit ist reiner Kohlenstoff, wie Diamant, nur anders angeordnet. Früher dachte man, es sei Blei. Daher kommt der Name.',
    d(x,y,z){for(let k=0;k<4;k++){const b=beam(S,[0xe8c84a,0x3f6fd6,0xd63a3a,0x3fb56b][k],[x-.15,y+.02,z-.12+k*.08],[x+.15,y+.02,z-.12+k*.08],.012,1,6)}}},
   {id:'laterne',x:16.4,y:27.4,h:0,n:'Orange Straßenlaterne',ort:'Lichterstraße',text:'In der Lichterstraße leuchten alte Laternen orange-gelb. Hält man Kochsalz in eine Flamme, leuchtet sie genauso.',
    q:'Welches Element leuchtet in der Laterne orange-gelb?',a:['Natrium','Neon','Gold'],
    why:'In den alten Laternen steckt Natriumdampf. Angeregte Natrium-Atome geben gelb-oranges Licht ab. Dieselbe Farbe sieht man, wenn Kochsalz (Natriumchlorid) in eine Flamme kommt.'},
   {id:'kochsalz',x:14.2,y:31.4,h:0,n:'Salzberg an der Saline',ort:'Saline',text:'Vor der Saline liegt ein Berg aus Kochsalz. Kochsalz heißt chemisch Natriumchlorid.',
    q:'Natrium und Chlor einzeln: Wie sind diese Elemente?',a:['Natrium ist ein heftig reagierendes Metall, Chlor ein giftiges Gas','Beide sind harmlose weiße Pulver','Beide sind Edelgase'],
    why:'Natrium reagiert sogar mit Wasser heftig, Chlor ist ein giftiges gelbgrünes Gas. Zusammen bilden sie Kochsalz, das wir essen. Eine Verbindung hat ganz andere Eigenschaften als ihre Elemente.',
    d(x,y,z){obstacles.push([x,z,.7]);cone(S,0xf4f4f4,x,y,z,.8,.9,10);cone(S,0xe8eef4,x+.5,y,z+.3,.5,.5,8)}},
   {id:'atom',x:31.5,y:21,h:0,n:'Periodensystem',ort:'Marktplatz',text:'Auf dem Marktplatz steht das große leuchtende Periodensystem. Über jedem Element steht eine kleine Zahl, die Ordnungszahl.',
    q:'Was gibt die Ordnungszahl an?',a:['Die Zahl der Protonen im Atomkern','Wie schwer ein Kilogramm des Elements ist','Wann das Element entdeckt wurde'],
    why:'Die Ordnungszahl ist die Zahl der Protonen im Kern. Im neutralen Atom gibt es genauso viele Elektronen. Danach sind die Elemente im Periodensystem geordnet: Wasserstoff hat 1, Helium 2, Lithium 3 …'}
  ];
  return grossKarte(M0,6,{ARR:[57,26],plaza:[31.5,18.5],alltag:al,topic:'Elemente und das Periodensystem',tip:'Denk an das Periodensystem und die Elementfamilien.',
   col:{h:[70,72,96],p:[176,178,196],'=':[150,150,166]},
   paint({set,rect,hl,vl,trees}){
    rect(4,36,16,8,'g');rect(5,37,14,6,'u');             // Lichtpark (hohes Gras „u“)
    rect(50,36,12,7,'g');rect(51,37,10,5,'k');           // Salzwiese (hohes Gras „k“)
    rect(25,15,14,8,'p');rect(56,23,6,3,'p');            // Marktplatz, Bushaltestelle
    rect(36,35,12,7,'p');rect(38,37,8,3,'~');            // Schwimmbad
    hl(3,60,11);hl(3,60,26);vl(31,12,14);vl(31,23,25);vl(23,10,10);vl(39,10,10);vl(10,9,10);vl(54,9,10);
    hl(4,24,19);vl(10,19,19);hl(40,59,19);vl(52,19,19);hl(4,24,33);vl(10,33,33);hl(46,59,33);vl(52,33,33);
    vl(4,11,35);vl(46,27,34);vl(24,27,29);vl(41,27,34);vl(19,27,35);vl(58,11,22);vl(31,27,43);hl(31,35,43);
    trees([[17,3],[18,2],[32,3],[46,3],[47,4],[3,22],[3,23],[60,14],[60,15],[28,28],[29,29],[34,29],[48,22],[60,31],[33,40],[34,41]]);
   },
   hall:{x:20,y:30,w:10,h:7,f:'h',door:[24,30],floor:0x3a3d52,roof:0x2a2d4a,wall:0xe8ecf8,sign:0x4fe8ff},
   BP:{elementarium:[20,5,7,5],elementlabor:[36,5,7,5],archiv:[8,5,5,4],leuchtwerk:[52,5,5,4],kernlabor:[50,15,5,4],atomschmiede:[50,29,5,4],rohstoffamt:[8,15,5,4],saline:[8,29,5,4]},
   NP:{dima:[25,12,'down'],kaya:[41,12,'down'],ordo:[12,9,'left'],lumi:[56,9,'left'],ruth:[55,20,'left'],niels:[55,34,'left'],greta:[13,20,'left'],wirrwarr:[35,16,'down'],
    nils:[27,22,'down'],emma:[44,27,'down'],bus6:[60,25,'left'],tr_n1:[47,13,'down'],tr_n2:[16,34,'down'],tr_n3:[35,31,'left']},
   SP:[[30,24],[57,27],[22,12],[20,27]],CP:[[3,3],[3,42],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Elektroladen: Theken, Regale, Schreibwarenecke
    MB.theke(X(21),(Z(31)+Z(35))/2,fy,.8,6,0x2a2d4a,0xb8c0c8);MB.regal(X(26),Z(35)+.3,fy,1.8,0xd8dce6);MB.regal(X(28.2),Z(35)+.3,fy,1.4,0xd8dce6);
    MB.theke(X(27.6),Z(31.2),fy,1.6,.7,0xe8c84a);for(let k=0;k<3;k++)glow(box(S,[0x4fe8ff,0xff4fd8,0x7dff9a][k],X(24)+k*.9,fy+2.2,Z(31)-.6,.6,.08,.08));
    // Leuchtreklame NEON am Leuchtwerk
    {const [x,y,z]=c.at(57.2,13);obstacles.push([x-.8,z,.3],[x+.8,z,.3]);for(const u of [-1,1])cyl(S,0x2a2d3a,x+u*1.1,y+1.2,z-.3,.06,2.4,1,6);box(S,0x1a1c2a,x,y+2.2,z-.3,2.6,.8,.1);
     const L=[[0,0,0,.5],[0,.5,.3,0],[.3,0,.3,.5],[.45,0,.45,.5],[.45,.5,.7,.5],[.45,.25,.65,.25],[.45,0,.7,0],[.85,0,.85,.5],[.85,.5,1.1,.5],[1.1,.5,1.1,0],[1.1,0,.85,0],[1.25,0,1.25,.5],[1.25,.5,1.55,0],[1.55,0,1.55,.5]];
     for(const [a,b,e,f] of L)glow(beam(S,0xff3a2a,[x-.78+a,y+1.95+b,z-.22],[x-.78+e,y+1.95+f,z-.22],.035,1,5))}
    // Ballonstand
    {const y=MB.stand(X(27.6),Z(16),0xff4fd8),x=X(27.6),z=Z(16);[0xff4fd8,0x4fe8ff,0xffd23f,0x7dff9a,0xb47bff].forEach((cc,k)=>{const bx=x-.6+k*.3,bz=z+(k%2-.5)*.3,by=y+1.9+hash(k,2)*.5,o=live(S,glowBall,cc,bx,by,bz,.22,.26,.22,false);
     beam(S,0xffffff,[bx,by-.25,bz],[x-.3+k*.1,y,z],.005,1,3);const ph=k*1.3;movers.push(t=>o.position.y=by+.06*sin(t*1.5+ph))})}
    MB.stand(X(41.4),Z(24),0x3fb56b);
    // Schwimmbad: Beckenrand, Startblöcke, Leiter
    for(let i=38;i<=45;i++)for(const j of [36.6,39.4])box(S,0xffffff,X(i),H(X(i),Z(j))+.06,Z(j),1.5,.12,.3);
    for(let i=39;i<=44;i+=2){const [x,y,z]=c.at(i,36.4);box(S,0xffffff,x,y+.35,z,.5,.7,.5);obstacles.push([x,z,.35])}
    // Orange Natriumlaternen an der Lichterstraße
    for(let i=6;i<=22;i+=4){const [x,y,z]=c.at(i+.4,27.4);obstacles.push([x,z,.18]);if(altHier('laterne',x,y,z))continue;cyl(S,0x2c3a4c,x,y+1.4,z,.06,2.8,1,6);glow(orb(S,0xffa040,x,y+2.9,z,.2,.18,.2))}
    // Saline: Salzberg und Salzstreuer
    {const [x,y,z]=c.at(15.4,32);type(cyl(S,0xdff3ff,x,y+.4,z,.18,.6,1,10),'glass');cyl(S,0xb8c0c8,x,y+.78,z,.19,.14,.6,10);obstacles.push([x,z,.3])}
   }});
 },
 7(M0){ // Kristalltal: Salze und Ionen. Salzladen zum Hineingehen, Steinsalz-Stollen, Gradierwerk, Streufahrzeug, Bauernhof, Praxis
  const al=[
   {id:'etikett',x:21.2,y:30,h:.92,n:'Mineralwasser',ort:'Salzladen',text:'Im Salzladen stehen Flaschen mit Mineralwasser. Auf dem Etikett steht: „Calcium 120 mg/l, Magnesium 30 mg/l, Natrium 10 mg/l“.',
    q:'Wie liegen Calcium und Magnesium im Mineralwasser vor?',a:['Als gelöste Ionen, zum Beispiel Ca²⁺ und Mg²⁺','Als winzige Metallkrümel','Als Gasbläschen'],
    why:'Im Wasser liegen keine Metallstückchen, sondern gelöste Ionen. Calcium-Ionen sind zweifach positiv geladen. Auf dem Etikett steht nur kurz „Calcium“, gemeint sind die Ionen.',
    d(x,y,z){for(let k=0;k<3;k++)MB.flasche(x,y,z-.3+k*.3,0x8fd6ff,.3,0x2f6fd6)}},
   {id:'kristall',x:21.2,y:32.2,h:.92,n:'Salzkristalle',ort:'Salzladen',text:'Unter einer Lupe liegen Kochsalzkristalle. Sie sind alle kleine Würfel.',
    q:'Warum sind Kochsalzkristalle würfelförmig?',a:['Die Ionen ordnen sich in einem regelmäßigen, würfelförmigen Gitter an','Sie werden in der Fabrik zu Würfeln geschnitten','Das ist reiner Zufall'],
    why:'Im Kochsalz wechseln sich Natrium-Ionen und Chlorid-Ionen in allen drei Richtungen ab. Dieses Ionengitter ist würfelförmig aufgebaut. Darum wachsen auch die Kristalle als Würfel.',
    d(x,y,z){for(let k=0;k<5;k++)box(S,0xf4f8ff,x+(hash(k,1)-.5)*.2,y+.025,z+(hash(1,k)-.5)*.2,.05,.05,.05);ring(S,0x6b4630,x,y+.2,z,.1,.015);beam(S,0x6b4630,[x+.1,y+.2,z],[x+.25,y+.1,z],.015,1,5)}},
   {id:'schmelz',x:27.4,y:29.3,h:.92,n:'Salz in der Pfanne',ort:'Salzladen, Kochecke',text:'In der Kochecke liegt Salz in einer heißen Pfanne. Zucker wäre längst geschmolzen. Das Salz bleibt fest.',
    q:'Warum schmilzt Kochsalz erst bei 801 °C?',a:['Die entgegengesetzt geladenen Ionen ziehen sich sehr stark an','Salz enthält Wasser, das es kühlt','Salz ist ein Metall'],
    why:'Im Ionengitter halten positive und negative Ionen durch starke elektrische Anziehung zusammen. Um das Gitter aufzubrechen, braucht man sehr viel Energie. Deshalb haben Salze hohe Schmelztemperaturen.',
    d(x,y,z){box(S,0x2a2d33,x,y+.01,z,.6,.02,.6);cyl(S,0x2a2a2a,x,y+.05,z,.2,.06,1,16);for(let k=0;k<6;k++)box(S,0xffffff,x+(hash(k,3)-.5)*.2,y+.085,z+(hash(3,k)-.5)*.2,.03,.03,.03)}},
   {id:'streu',x:44,y:27.5,h:.6,n:'Streufahrzeug',ort:'Hauptstraße',text:'Ein orangefarbenes Streufahrzeug verteilt Salz auf der glatten Straße. Kurz danach ist das Eis weg, obwohl es kalt bleibt.',
    q:'Warum taut das Eis, wenn man Salz streut?',a:['Salzwasser gefriert erst unter 0 °C','Salz wärmt die Straße auf','Salz macht das Eis nur rau, es schmilzt gar nicht'],
    why:'Salz löst sich im dünnen Wasserfilm auf dem Eis. Salzwasser gefriert erst bei tieferen Temperaturen, etwa −10 °C. Darum taut das Eis bei leichtem Frost.'},
   {id:'stollen',x:55.4,y:9.6,h:0,n:'Steinsalz-Stollen',ort:'Salzberg',text:'Im Stollen glitzern die Wände. Sie bestehen aus Steinsalz. Man darf sogar daran lecken: Es schmeckt salzig.',
    q:'Woraus besteht Steinsalz?',a:['Aus Natrium-Ionen und Chlorid-Ionen, fest im Ionengitter','Aus einzelnen Salzmolekülen, die lose liegen','Aus versteinertem Zucker'],
    why:'Steinsalz ist Kochsalz (Natriumchlorid) aus urzeitlichen Meeren. Als das Wasser verdunstete, blieb das Salz zurück. Es besteht nicht aus Molekülen, sondern aus Ionen im Gitter.'},
   {id:'gradier',x:29,y:40.4,h:0,n:'Gradierwerk',ort:'Kurpark',text:'Am Gradierwerk rieselt Salzwasser langsam über eine hohe Wand aus Reisig. Die Luft riecht nach Meer.',
    q:'Was passiert mit dem Salzwasser am Gradierwerk?',a:['Wasser verdunstet, die Sole wird immer salziger','Das Salz verdunstet','Das Reisig nimmt das Salz auf und wächst'],
    why:'Beim Herabrieseln verdunstet ein Teil des Wassers, das Salz bleibt zurück. So wurde die Sole früher salziger gemacht, bevor man sie im Siedehaus eingekocht hat. Salze verdunsten nicht.'},
   {id:'infusion',x:14.4,y:31.4,h:0,n:'Infusion',ort:'Praxis',text:'Vor der Praxis steht ein Rettungswagen. Auf dem Infusionsbeutel steht: „Isotonische Kochsalzlösung 0,9 %“.',
    q:'Warum enthält die Infusion gerade 0,9 % Salz?',a:['Das entspricht dem Salzgehalt unseres Blutes','Mehr Salz löst sich nicht in Wasser','Dann schmeckt sie am besten'],
    why:'Unser Blut enthält gelöste Ionen, vor allem Natrium- und Chlorid-Ionen. Die Infusion hat denselben Gehalt. So schadet sie den Blutzellen nicht, die sonst Wasser aufnehmen oder abgeben würden.'},
   {id:'leckstein',x:45.6,y:38.2,h:0,n:'Leckstein',ort:'Bernds Hof',text:'Auf Bernds Weide hängt ein rosa Salzstein. Die Kühe lecken ständig daran.',
    q:'Warum lecken Kühe am Salzstein?',a:['Ihr Körper braucht Mineralstoffe wie Natrium-Ionen','Der Stein schmeckt süß','Sie putzen sich so die Zähne'],
    why:'Tiere brauchen Natrium-Ionen und andere Mineralstoffe für Muskeln und Nerven. Gras enthält davon zu wenig. Der Leckstein liefert sie.'},
   {id:'leitet',x:56.6,y:31.4,h:.95,n:'Leitfähigkeits-Versuch',ort:'Siedehaus',text:'Im Siedehaus steht ein Versuch: Eine Lampe ist mit zwei Drähten an ein Glas angeschlossen. In reinem Wasser bleibt sie dunkel, in Salzwasser leuchtet sie.',
    q:'Warum leitet Salzwasser den Strom, reines Wasser kaum?',a:['Im Salzwasser bewegen sich geladene Ionen','Salz ist ein Metall','Salzwasser ist wärmer'],
    why:'Beim Lösen zerfällt das Salzgitter in frei bewegliche Ionen. Geladene Teilchen, die sich bewegen können, transportieren elektrischen Strom. Reines Wasser enthält kaum Ionen.',
    d(x,y,z){obstacles.push([x,z,.5]);box(S,0x8a6a4a,x,y-.48,z,.9,.95,.6);type(cyl(S,0xdff3ff,x,y+.12,z,.1,.24,1,12),'glass');box(S,0x2a2a2a,x+.3,y+.06,z,.14,.12,.1);glow(orb(S,0xfff2a0,x+.3,y+.2,z,.05));beam(S,0xd63a2a,[x+.05,y+.25,z],[x+.3,y+.12,z],.01,1,4)}},
   {id:'duenger',x:41.4,y:32.6,h:0,n:'Dünger',ort:'Bernds Feld',text:'Am Feldrand steht ein Sack Dünger. Darauf steht: „enthält Kaliumnitrat“. Bernd löst ihn im Gießwasser.',
    q:'Warum gibt Bernd den Dünger ins Gießwasser?',a:['Pflanzen nehmen die Ionen gelöst mit dem Wasser auf','Trockener Dünger würde brennen','Das Wasser macht ihn schwerer'],
    why:'Dünger sind Salze. Im Wasser zerfallen sie in Ionen, zum Beispiel Kalium-Ionen und Nitrat-Ionen. Die Wurzeln nehmen diese gelösten Ionen mit dem Wasser auf.',
    d(x,y,z){obstacles.push([x,z,.35]);orb(S,0xf4f0e0,x,y+.25,z,.25,.3,.18);box(S,0x3fb56b,x,y+.3,z+.17,.2,.12,.01);cyl(S,0x3f8fd6,x+.5,y+.18,z,.14,.36,1,10)}}
  ];
  return grossKarte(M0,7,{ARR:[57,26],plaza:[31.5,18.5],alltag:al,topic:'Salze und Ionen',tip:'Denk an Ionen und das Ionengitter.',
   col:{h:[196,190,210],d:[176,168,156],y:[124,104,76],'^':[200,196,206]},
   paint({set,rect,hl,vl,trees}){
    rect(46,2,15,7,'^');set(53,8,'d');                   // Salzberg mit Stollen
    rect(4,36,15,8,'g');rect(5,37,13,6,'z');             // Kristallfeld (hohes Gras „z“)
    rect(47,34,14,8,'g');rect(48,35,12,6,'k');           // Ionenwiese (hohes Gras „k“)
    rect(25,15,14,8,'p');rect(56,23,6,3,'p');            // Marktplatz, Bushaltestelle
    rect(21,36,17,6,'d');rect(38,30,7,3,'y');            // Kurpark am Gradierwerk, Feld
    hl(3,60,11);hl(3,60,26);vl(31,12,14);vl(31,23,25);vl(21,10,10);vl(35,10,10);vl(10,9,10);vl(53,9,10);
    hl(4,24,19);vl(10,19,19);hl(39,59,18);hl(4,19,33);vl(4,11,35);hl(46,59,33);vl(52,33,33);vl(46,27,33);
    vl(19,27,35);vl(24,27,27);vl(31,27,35);hl(20,46,42);vl(42,41,41);vl(37,27,29);hl(37,45,29);
    trees([[17,3],[18,3],[30,3],[43,3],[44,4],[3,22],[3,23],[60,13],[60,14],[34,30],[35,31],[49,22],[50,23],[60,29],[20,43],[38,43]]);
   },
   hall:{x:20,y:28,w:10,h:7,f:'h',door:[24,28],floor:0x7a8aa0,roof:0x5a7aa0,wall:0xf8fbff,sign:0x9b7bff},
   BP:{salinenturm:[18,5,7,5],salzlabor:[32,5,7,5],ionenschmiede:[8,5,5,4],gitterwerk:[8,15,5,4],waagehaus:[50,14,5,4],siedehaus:[50,29,5,4],praxis:[8,29,5,4],hof:[40,37,5,4]},
   NP:{halina:[23,12,'down'],kris:[37,12,'down'],ina:[12,9,'left'],gitta:[13,20,'left'],konrad:[55,19,'left'],sola:[55,34,'left'],mina:[13,34,'down'],bernd:[45,41,'left'],
    salvatore:[34,16,'down'],lotta:[27,22,'down'],jonas:[44,24,'down'],bus7:[60,25,'left'],tr_i1:[50,10,'down'],tr_i2:[36,31,'left'],tr_i3:[47,27,'left']},
   SP:[[30,24],[57,27],[22,12],[20,27]],CP:[[3,3],[3,42],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Salzladen: Regal mit Wasser, Theke, Kochecke mit Herd, Salzsäcke
    MB.theke(X(21),(Z(29)+Z(33))/2,fy,.8,6);MB.theke(X(27.4),Z(29.3),fy,1.8,.75);MB.tisch(X(25),Z(32),fy,.7);
    for(let k=0;k<4;k++){const x=X(27.5)+(k%2)*.6,z=Z(32.6)+(k>>1)*.6;orb(S,0xf4f0e0,x,fy+.35,z,.28,.35,.22);obstacles.push([x,z,.35])}
    MB.berg(46,2,60,8,0xd8d4dc);
    // Stollen im Salzberg
    {const x=X(53),z=Z(8)-.2,y=H(x,z);box(S,0x2a2a33,x,y+1.3,z,2.4,2.6,1);for(const u of [-1.35,1.35])box(S,0x8a6a4a,x+u,y+1.4,z+.5,.3,2.8,.3);box(S,0x8a6a4a,x,y+2.9,z+.5,3.1,.3,.3);
     for(let k=0;k<6;k++)glow(box(S,0xf4f8ff,x-1+hash(k,7)*2,y+.4+hash(7,k)*2,z+.52,.12,.12,.02))}
    // Gradierwerk: lange Reisigwand mit rieselndem Wasser
    {const z=Z(38.5),xa=X(22),xb=X(36);for(let x=xa;x<=xb;x+=.7)obstacles.push([x,z,.6]);
     for(let x=xa;x<=xb;x+=1.4){const y=H(x,z);for(const v of [-.5,.5])box(S,0x6b4630,x,y+2,z+v,.16,4,.16)}
     {const y=H((xa+xb)/2,z);box(S,0x5a4a3a,(xa+xb)/2,y+2,z,xb-xa+.4,3.6,.7);box(S,0x7a5a3a,(xa+xb)/2,y+4.05,z,xb-xa+.8,.12,1.2);
      const dr=[];for(let k=0;k<16;k++)dr.push(live(S,glowBall,0xbfeaff,xa+k*(xb-xa)/15,y+3.8,z+.4,.04,.08,.04,true));movers.push(t=>dr.forEach((d,k)=>{const q=(t*.5+k*.37)%1;d.position.y=y+3.8-3.6*q}))}}
    // Streufahrzeug
    {const [x,y,z]=c.at(44,27.4);obstacles.push([x-.9,z,.9],[x+.9,z,.9]);box(S,0xf08a1a,x+1,y+.9,z,1.4,1.2,1.5);type(box(S,0x8fd6ff,x+1.71,y+1.1,z,.04,.6,1.2),'glass');box(S,0xf08a1a,x-.5,y+.8,z,2,1,1.5);
     cone(S,0xf4f4f4,x-.5,y+1.3,z,.6,.4,8);for(const u of [-1,1.2])for(const v of [-.75,.75])cyl(S,0x23242c,x+u,y+.32,z+v,.32,.22,1,12).rotation.x=Math.PI/2;
     const salt=[];for(let k=0;k<10;k++)salt.push(live(S,cube,0xffffff,x-1.6,y+.3,z,.04,.04,.04));movers.push(t=>salt.forEach((o,k)=>{const q=(t*.8+k/10)%1,a=k*2.4;o.position.set(x-1.6-cos(a)*q*1.2,y+.4-.35*q,z+sin(a)*q*1.2)}))}
    // Rettungswagen vor der Praxis mit Infusionsständer
    {const [x,y,z]=c.at(15.6,31);obstacles.push([x-.8,z,.9],[x+.8,z,.9]);box(S,0xffffff,x,y+.95,z,3,1.5,1.5);box(S,0xd63a2a,x,y+.7,z+.76,3,.2,.02);glow(box(S,0x3f6fd6,x-.6,y+1.8,z,.4,.12,.3));
     for(const u of [-1,1])for(const v of [-.75,.75])cyl(S,0x23242c,x+u,y+.3,z+v,.3,.2,1,12).rotation.x=Math.PI/2;
     const [a,b,e]=c.at(14,31.6);cyl(S,0xb8c0c8,a,b+.9,e,.03,1.8,1,6);type(box(S,0xeaf6ff,a+.12,b+1.65,e,.16,.26,.05),'glass')}
    // Bernds Hof: Kühe am Leckstein, Weidezaun
    {const [x,y,z]=c.at(45.6,38.2);cyl(S,0x6b4630,x,y+.5,z,.05,1,1,6);box(S,0xf0b8c8,x,y+.9,z,.25,.2,.2);obstacles.push([x,z,.25]);
     for(const [u,v,r] of [[.4,1.1,.4],[-.3,-1.2,2.6]]){const cx=x+u,cz=z+v,g=group(S,cx,H(cx,cz),cz);g.rotation.y=r;obstacles.push([cx,cz,.6]);
      box(g,0xffffff,0,.75,0,.6,.5,1.1);box(g,0x2a2a2a,.15,.85,.2,.32,.3,.4);box(g,0xffffff,0,.95,.65,.35,.35,.3);box(g,0xf0b8c8,0,.88,.82,.25,.15,.06);for(const a of [-.2,.2])for(const b of [-.4,.4])box(g,0xf4f4f4,a,.25,b,.12,.5,.12)}}
    for(let j=34;j<=41;j++){const x=X(46.5),z=Z(j),y=H(x,z);cyl(S,0x8a6a4a,x,y+.5,z,.05,1,1,6);box(S,0x8a6a4a,x,y+.75,z+.75,.04,.04,1.5)}
    // Feld mit Reihen
    for(let i=38;i<=44;i++){const [x,y,z]=c.at(i,31);for(let k=0;k<3;k++)type(orb(S,0x5a9a3a,x,y+.2,z-.8+k*.8,.25,.2,.25),'leaf')}
   }});
 },
 8(M0){ // Voltaburg: Elektrochemie. Tüftelwerkstatt zum Hineingehen, See mit Boot, Wasserstoff-Tankstelle, Ladesäule, Windrad mit Elektrolyse
  const al=[
   {id:'zitrone',x:21.2,y:30,h:.92,n:'Zitronenbatterie',ort:'Tüftelwerkstatt',text:'Auf der Werkbank stecken ein Kupferblech und ein Zinkblech in einer Zitrone. Daran hängt eine kleine Digitaluhr. Sie läuft!',
    q:'Woher kommt der Strom für die Uhr?',a:['Zink gibt Elektronen ab, sie fließen durch den Draht zum Kupfer','Aus dem Zucker in der Zitrone','Die Zitrone war vorher aufgeladen'],
    why:'Zink ist unedler als Kupfer und gibt leichter Elektronen ab. Die Elektronen fließen über den Draht durch die Uhr zum Kupfer. Der Zitronensaft enthält Ionen und schließt den Stromkreis. So entsteht eine einfache Batterie.',
    d(x,y,z){orb(S,0xf2d22a,x,y+.08,z,.12,.09,.09);box(S,0xc8742c,x-.05,y+.15,z,.02,.12,.06);box(S,0xa8b0b8,x+.05,y+.15,z,.02,.12,.06);box(S,0x2a2a2a,x,y+.03,z+.25,.14,.06,.1);glow(box(S,0x7dff9a,x,y+.065,z+.25,.1,.005,.06))}},
   {id:'silber',x:21.2,y:32.4,h:.92,n:'Silber putzen mit Alufolie',ort:'Tüftelwerkstatt',text:'In einer Schale mit heißem Salzwasser liegt Alufolie. Darauf liegt ein schwarz angelaufener Silberlöffel. Nach ein paar Minuten glänzt er wieder.',
    q:'Warum wird das Silber wieder blank?',a:['Aluminium ist unedler und gibt Elektronen ab, aus den Silber-Ionen wird wieder Silber','Das Salz scheuert den Belag ab','Die Alufolie färbt das Silber silbern'],
    why:'Der schwarze Belag ist Silbersulfid, darin steckt Silber als Ionen. Aluminium gibt Elektronen ab (Oxidation), die Silber-Ionen nehmen sie auf (Reduktion). Es entsteht wieder metallisches Silber. Das ist eine Redoxreaktion.',
    d(x,y,z){cyl(S,0xe8e8e8,x,y+.04,z,.18,.08,.8,14);cyl(S,0xc8ccd2,x,y+.08,z,.16,.005,1,14);box(S,0xd8dce0,x,y+.09,z,.05,.01,.24)}},
   {id:'lampe',x:25.6,y:31.4,h:.8,n:'Taschenlampe',ort:'Tüftelwerkstatt',text:'Auf dem Tisch liegt eine aufgeschraubte Taschenlampe. Man sieht zwei Batterien mit „+“ und „−“.',
    q:'In welche Richtung fließen die Elektronen außen durch die Lampe?',a:['Vom Minuspol zum Pluspol','Vom Pluspol zum Minuspol','Sie fließen gar nicht, nur Wärme fließt'],
    why:'Am Minuspol werden bei einer Reaktion Elektronen abgegeben (Oxidation). Sie fließen durch Draht und Lampe zum Pluspol und werden dort aufgenommen (Reduktion). Die Batterie verwandelt chemische Energie in elektrische Energie.',
    d(x,y,z){cyl(S,0x3a3f45,x,y+.04,z,.04,.28,1,10).rotation.z=Math.PI/2;for(const u of [-.12,.12])cyl(S,0xe8a33d,x+u,y+.03,z+.15,.025,.1,1,8).rotation.z=Math.PI/2}},
   {id:'zahn',x:28.4,y:29.6,h:.92,n:'Alufolie und Zahnfüllung',ort:'Tüftelwerkstatt',text:'Auf einem Zettel an der Pinnwand steht: „Wer eine Metallfüllung im Zahn hat und auf Alufolie beißt, spürt ein Kribbeln.“',
    q:'Warum kribbelt es?',a:['Zwei verschiedene Metalle und Speichel bilden eine winzige Batterie','Die Alufolie ist sehr kalt','Alufolie ist magnetisch'],
    why:'Aluminium und das Metall der Füllung sind verschieden edel. Der Speichel enthält Ionen. Zusammen bilden sie ein galvanisches Element: Ein kleiner Strom fließt und reizt den Zahnnerv.',
    d(x,y,z){box(S,0xc8ccd2,x,y+.005,z,.2,.01,.2);box(S,0xffffff,x,y+.6,z-.3,.3,.3,.01)}},
   {id:'boot',x:49.2,y:37.6,h:0,n:'Boot mit Zinkklotz',ort:'Bootssteg am See',text:'Am Steg liegt ein Boot aus Stahl. Am Rumpf unter Wasser ist ein grauer Klotz aus Zink festgeschraubt. Er ist schon halb weggefressen.',
    q:'Wozu ist der Zinkklotz am Boot?',a:['Zink ist unedler und wird statt des Stahls oxidiert','Er macht das Boot schneller','Er ist ein Gewicht gegen das Umkippen'],
    why:'Der Zinkklotz heißt Opferanode. Zink gibt leichter Elektronen ab als Eisen. Darum löst sich das Zink langsam auf, und der Stahl des Boots rostet nicht. Ist der Klotz verbraucht, wird er ersetzt.'},
   {id:'ladesaeule',x:38.6,y:15.4,h:0,n:'Ladesäule mit E-Bike',ort:'Marktplatz',text:'An der Ladesäule hängt ein E-Bike. Sein Akku wird geladen, damit man morgen wieder losfahren kann.',
    q:'Was passiert beim Laden des Akkus?',a:['Strom erzwingt Reaktionen, die beim Entladen von selbst ablaufen, in umgekehrter Richtung','Der Akku wird mit Strom gefüllt wie ein Tank mit Benzin','Der Akku kühlt ab und speichert Kälte'],
    why:'Beim Entladen laufen im Akku Redoxreaktionen freiwillig ab und liefern Strom. Beim Laden drückt die Ladesäule die Elektronen in die Gegenrichtung: Die Reaktionen laufen rückwärts. So wird elektrische Energie als chemische Energie gespeichert.'},
   {id:'galvanik',x:56.4,y:19.2,h:1.05,n:'Vergoldeter Ring',ort:'Stand der Galvanik',text:'Am Stand der Galvanik liegt ein Ring aus Messing. Er hat eine hauchdünne Goldschicht.',
    q:'Wie kommt die dünne Goldschicht auf den Ring?',a:['Beim Galvanisieren scheiden sich Gold-Ionen mit Strom als Metall auf dem Ring ab','Der Ring wird mit Goldfarbe angemalt','Gold wächst von selbst auf Messing'],
    why:'Der Ring hängt in einer Lösung mit Gold-Ionen und ist an den Minuspol angeschlossen. Die Gold-Ionen nehmen dort Elektronen auf und werden zu Gold-Atomen. So entsteht eine dünne, gleichmäßige Goldschicht.',
    d(x,y,z){ring(S,0xffc93a,x,y+.05,z,.05,.015).rotation.x=Math.PI/2.4;type(box(S,0xdff3ff,x+.5,y+.12,z,.3,.24,.2),'glass');box(S,0xe8c84a,x+.5,y+.06,z,.28,.1,.18)}},
   {id:'wasserstoff',x:41.6,y:29.4,h:0,n:'Wasserstoffbus',ort:'Wasserstoff-Tankstelle',text:'An der Tankstelle tankt ein Bus Wasserstoff. Auf seiner Seite steht: „Ich fahre mit einer Brennstoffzelle.“',
    q:'Was kommt aus dem Auspuff des Wasserstoffbusses?',a:['Wasser','Kohlenstoffdioxid','Ruß'],
    why:'In der Brennstoffzelle reagieren Wasserstoff und Sauerstoff kontrolliert miteinander. Dabei entstehen elektrischer Strom und Wasser. Kohlenstoff ist nicht beteiligt, also entsteht auch kein Kohlenstoffdioxid.'},
   {id:'sammelbox',x:56.6,y:31.6,h:.5,n:'Batterie-Sammelbox',ort:'Recyclinghof',text:'Am Recyclinghof steht eine grüne Sammelbox. Darauf steht: „Altbatterien hier abgeben – nicht in den Hausmüll!“',
    q:'Warum gehören alte Batterien nicht in den Hausmüll?',a:['Sie enthalten Metalle, die der Umwelt schaden und wiederverwertet werden können','Sie laden sich im Müll von selbst wieder auf','Sie sind zu schwer für die Mülltonne'],
    why:'Batterien enthalten Metalle wie Zink, Mangan, Nickel oder Lithium. Manche sind giftig, alle sind wertvoll. Beim Recycling werden sie zurückgewonnen. Außerdem können beschädigte Akkus im Müll Brände auslösen.',
    d(x,y,z){obstacles.push([x,z,.45]);box(S,0x2fa35a,x,y-.1,z,.6,1.2,.5);box(S,0x1a1a1a,x,y+.3,z+.26,.3,.04,.02);glow(box(S,0xffffff,x,y,z+.26,.4,.2,.01))}},
   {id:'elektrolyse',x:40,y:39.7,h:0,n:'Windrad mit Elektrolyse',ort:'Am See',text:'Neben dem kleinen Windrad steht ein Container. Wenn viel Wind weht, spaltet er mit dem überschüssigen Strom Wasser.',
    q:'Welche Gase entstehen, wenn man Wasser mit Strom spaltet?',a:['Wasserstoff und Sauerstoff','Kohlenstoffdioxid und Stickstoff','Helium und Neon'],
    why:'Bei der Elektrolyse zerlegt elektrischer Strom Wasser in Wasserstoff und Sauerstoff. Den Wasserstoff kann man speichern und später in einer Brennstoffzelle wieder in Strom verwandeln.'}
  ];
  return grossKarte(M0,8,{moebel:({X,Z,fy})=>[['werkbank',X(28.4),Z(29.6)-.6,1.5,2,{kachel:true}]],ARR:[57,24],plaza:[31.5,17.5],alltag:al,topic:'Strom aus Chemie: Redox, Batterien und Elektrolyse',tip:'Denk an Elektronen: Wer gibt ab, wer nimmt auf?',
   col:{h:[150,130,110],d:[120,112,104]},
   paint({set,rect,hl,vl,trees}){
    rect(44,35,16,8,'~');vl(48,34,38);                  // See mit Bootssteg
    rect(4,36,13,7,'g');rect(5,37,11,5,'x');             // Kupferwiese (hohes Gras „x“)
    rect(21,37,14,6,'g');rect(22,38,12,4,'k');           // Zinkfeld (hohes Gras „k“)
    rect(25,14,14,8,'p');rect(56,21,6,3,'p');rect(38,26,6,5,'d'); // Marktplatz, Bushaltestelle, Wasserstoff-Tankstelle
    hl(3,60,10);hl(3,60,24);vl(21,9,9);vl(37,9,9);vl(10,8,9);vl(54,8,9);vl(31,11,13);vl(31,22,23);
    hl(4,24,18);vl(10,18,18);hl(39,59,18);vl(52,18,18);hl(4,19,32);vl(10,32,32);vl(4,10,35);
    hl(46,59,31);vl(52,31,31);vl(46,25,31);vl(24,25,27);vl(19,25,35);vl(37,25,36);hl(37,48,34);vl(40,25,25);
    trees([[16,3],[17,2],[30,3],[44,3],[45,2],[3,20],[3,21],[60,13],[59,14],[34,29],[35,30],[41,21],[48,22],[3,30],[18,43],[36,43],[42,40],[43,41]]);
   },
   hall:{x:20,y:28,w:10,h:7,f:'h',door:[24,28],floor:0x8a7a6a,roof:0x3a4a8a,wall:0xe8dccc,sign:0xffd23f},
   BP:{umspannwerk:[18,4,7,5],redoxlabor:[34,4,7,5],schreibstube:[8,4,5,4],pruefstand:[8,14,5,4],zellenwerk:[52,4,5,4],galvanik:[50,14,5,4],akkuwerk:[8,28,5,4],recyclinghof:[50,27,5,4]},
   NP:{elektra:[23,11,'down'],egon:[39,11,'down'],tessa:[12,8,'left'],reiner:[13,19,'left'],gala:[56,8,'left'],lysander:[56,16,'left'],aki:[13,33,'down'],wendel:[55,32,'left'],
    kurzschluss:[34,15,'down'],nora:[27,21,'down'],fiete:[44,25,'down'],bus8:[60,22,'left'],tr_v1:[58,28,'left'],tr_v2:[17,26,'right'],tr_v3:[36,36,'down']},
   SP:[[30,22],[57,25],[22,11],[20,25]],CP:[[3,3],[3,42],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Tüftelwerkstatt: Werkbank an der Westwand, Tisch, Werkzeugwand, Regal
    MB.theke(X(21),(Z(29)+Z(33))/2,fy,.8,6,0x8a6a4a,0x5a4a3a);MB.tisch(X(25.6),Z(31.6),fy,.75);MB.theke(X(28.4),Z(29.6),fy,1.4,.75,0x8a6a4a,0x5a4a3a);MB.regal(X(28.4),Z(33)+.3,fy,1.4);
    box(S,0x6b4630,X(28.4),fy+1.5,Z(29)-.55,1.4,.8,.04);
    // Bootssteg und Boot (Opferanode als grauer Klotz am Rumpf)
    {const x=X(48),y=H(X(47),Z(34))+.15;box(S,0x8a6238,x,y,(Z(34)+Z(38))/2+.4,1.4,.12,6.8);for(let j=35;j<=38;j++)for(const u of [-.6,.6])cyl(S,0x6b4630,x+u,y-.6,Z(j),.08,1.4,1,6);
     const bx=X(49.2),bz=Z(37.6),g=lgroup(S,bx,-.35,bz);g.rotation.y=Math.PI/2;boat(g,0x8a8f96,3,1.2);box(g,0x6a6f78,.4,.15,.62,.4,.2,.06);movers.push(t=>g.position.y=-.35+.04*sin(t*1.3))}
    // Ladesäule mit E-Bike
    {const [x,y,z]=c.at(38.6,15.2);obstacles.push([x,z,.4]);box(S,0x2fa35a,x,y+.8,z,.4,1.6,.3);glow(box(S,0x7dff9a,x,y+1.3,z+.16,.25,.15,.01));
     const bx=x+.9;for(const u of [-.45,.45])ring(S,0x2a2a2a,bx+u,y+.35,z+.3,.3,.03);beam(S,0x2f6fd6,[bx-.45,y+.35,z+.3],[bx,y+.65,z+.3],.035,1,5);beam(S,0x2f6fd6,[bx,y+.65,z+.3],[bx+.45,y+.35,z+.3],.035,1,5);box(S,0x2a2a2a,bx,y+.55,z+.3,.3,.12,.1);beam(S,0x2a2a2a,[x,y+1,z+.15],[bx,y+.55,z+.3],.015,1,4)}
    MB.stand(X(56.4),Z(19),0xffc93a);
    // Wasserstoff-Tankstelle mit Bus
    {const [x,y,z]=c.at(41,28);for(const u of [-2,2])for(const v of [-1.5,1.5]){cyl(S,0xd8dce0,x+u,y+1.6,z+v,.1,3.2,1,8);obstacles.push([x+u,z+v,.2])}box(S,0xffffff,x,y+3.25,z,5,.3,3.6);glow(box(S,0x3f8fd6,x,y+3.25,z+1.81,4.6,.18,.02));
     box(S,0xd8dce0,x-1,y+.7,z,.5,1.4,.5);glow(box(S,0x3f8fd6,x-1,y+1.1,z+.26,.3,.2,.01));obstacles.push([x-1,z,.4]);
     const g=group(S,x+1.2,y,z+.2);g.rotation.y=Math.PI/2;box(g,0x3f8fd6,0,1.1,0,4,1.6,1.6);type(box(g,0x8fd6ff,0,1.4,.81,3.4,.6,.02),'glass');type(box(g,0x8fd6ff,0,1.4,-.81,3.4,.6,.02),'glass');
     for(const u of [-1.2,1.2])for(const v of [-.8,.8])cyl(g,0x23242c,u,.35,v,.35,.2,1,12).rotation.x=Math.PI/2;obstacles.push([x+1.2,z-.8,.9],[x+1.2,z+1.2,.9])}
    // Windrad mit Elektrolyse-Container
    {const [x,y,z]=c.at(38.4,38.4);obstacles.push([x,z,.5],[x+1.4,z,.7]);cyl(S,0xf4f4f4,x,y+3,z,.18,6,.6,10);box(S,0xe8e8e8,x,y+6,z+.3,.4,.4,.8);
     const r=lgroup(S,x,y+6,z+.75);for(let k=0;k<3;k++){const a=group(r,0,0,0);a.rotation.z=k*TAU/3;box(a,0xffffff,0,1.3,0,.22,2.6,.06)}spin(r,1.6);
     box(S,0xe8e8e8,x+1.4,y+.6,z,1.2,1.2,.9);glow(box(S,0x3f8fd6,x+1.4,y+.9,z+.46,.8,.2,.01));cyl(S,0xb8c0c8,x+2.3,y+.6,z,.2,1.2,1,10);cyl(S,0xb8c0c8,x+2.3,y+.6,z+.5,.14,1,1,10)}
   }});
 },
 9(M0){ // Wolkenfels: Moleküle und Wasser. Berghütte zum Hineingehen, Wasserfall, Bergsee mit Eisschollen, Teich, Fabrik am Ufer
  const al=[
   {id:'flasche',x:28.4,y:34.4,h:0,n:'Geplatzte Flasche',ort:'Berghütte, Gefrierschrank',text:'Im Gefrierschrank liegt eine Glasflasche. Sie war randvoll mit Wasser. Jetzt ist sie geplatzt, und ein Eisblock schaut heraus.',
    q:'Warum ist die Flasche geplatzt?',a:['Wasser dehnt sich beim Gefrieren aus','Das Glas schrumpft in der Kälte','Im Eis entsteht ein Gas'],
    why:'Beim Gefrieren ordnen sich die Wassermoleküle über Wasserstoffbrücken zu einem lockeren Gitter. Eis braucht dadurch etwa 9 Prozent mehr Platz als flüssiges Wasser. Die Flasche hält das nicht aus.',
    d(x,y,z){obstacles.push([x,z,.55]);box(S,0xf4f8ff,x,y+.5,z+.1,.9,1,.7);type(box(S,0xdff3ff,x,y+.75,z-.26,.8,.3,.02),'glass');type(cyl(S,0x6fbf8a,x,y+1.06,z+.1,.06,.12,1,8),'glass');box(S,0xeaf6ff,x,y+1.08,z+.1,.08,.16,.08)}},
   {id:'spuelmittel',x:21.2,y:31.6,h:.92,n:'Spülmittel',ort:'Berghütte, Spüle',text:'In der Spüle liegt ein fettiger Teller. Mit klarem Wasser perlt das Fett nur ab. Mit einem Tropfen Spülmittel wird er sauber.',
    q:'Warum löst Spülmittel das Fett?',a:['Seine Teilchen haben ein wasserfreundliches und ein fettfreundliches Ende','Es verbrennt das Fett','Es macht das Wasser heißer'],
    why:'Wasser ist polar, Fett ist unpolar. Die Teilchen im Spülmittel haben einen polaren Kopf und einen langen unpolaren Schwanz. Der Schwanz steckt im Fett, der Kopf im Wasser. So wird das Fett in kleinen Kügelchen weggespült.',
    d(x,y,z){MB.flasche(x,y,z,0x7dff9a,.26,0xffffff);cyl(S,0xffffff,x,y+.01,z+.3,.14,.02,1,14)}},
   {id:'regenjacke',x:26.4,y:31.2,h:0,n:'Regenjacke',ort:'Berghütte, Garderobe',text:'An der Garderobe hängt eine nasse Regenjacke. Das Wasser perlt in runden Tropfen ab.',
    q:'Warum perlt das Wasser an der Regenjacke ab?',a:['Die Beschichtung ist unpolar, die Wassermoleküle ziehen sich gegenseitig stärker an','Die Jacke ist warm und verdampft das Wasser','Die Jacke saugt das Wasser auf'],
    why:'Wassermoleküle ziehen sich über Wasserstoffbrücken stark an. Eine unpolare Beschichtung zieht Wasser kaum an. Darum bleibt das Wasser lieber unter sich und bildet runde Tropfen, die abperlen.',
    d(x,y,z){obstacles.push([x,z,.35]);cyl(S,0x6b4630,x,y+.9,z,.05,1.8,1,6);for(let k=0;k<3;k++)beam(S,0x6b4630,[x,y+1.7,z],[x+cos(k*2.1)*.3,y+1.6,z+sin(k*2.1)*.3],.02,1,4);box(S,0xe8c84a,x+.2,y+1.2,z,.3,.8,.45);for(let k=0;k<4;k++)orb(S,0xbfeaff,x+.36,y+1+k*.15,z-.1+k*.06,.03)}},
   {id:'eis',x:16.4,y:36,h:0,n:'Eisschollen',ort:'Bergsee',text:'Auf dem Bergsee schwimmen Eisschollen. Der See ist darunter nicht zugefroren. Die Fische schwimmen weiter herum.',
    q:'Warum schwimmt Eis auf dem Wasser?',a:['Im Eis sind die Moleküle in einem lockeren Gitter angeordnet: Eis hat eine geringere Dichte','Eis ist kalt, und Kälte ist leicht','Wind schiebt das Eis nach oben'],
    why:'Im Eis halten Wasserstoffbrücken die Moleküle in einem Gitter mit viel Platz. Deshalb ist Eis weniger dicht als flüssiges Wasser und schwimmt. Seen frieren von oben zu, und unten können Fische überleben.'},
   {id:'wasserlaeufer',x:33.3,y:37.6,h:0,n:'Wasserläufer',ort:'Teich',text:'Auf dem Teich flitzen Wasserläufer über das Wasser. Ihre Beine machen kleine Dellen in die Wasseroberfläche, aber sie gehen nicht unter.',
    q:'Was trägt die Wasserläufer?',a:['Die Oberflächenspannung: Die Wassermoleküle halten über Wasserstoffbrücken fest zusammen','Sie sind leichter als Luft','Sie laufen auf einem dünnen Ölfilm'],
    why:'An der Oberfläche ziehen sich die Wassermoleküle besonders stark nach innen und zur Seite. Wie eine dünne, elastische Haut trägt die Oberfläche kleine leichte Tiere. Das nennt man Oberflächenspannung.'},
   {id:'oel',x:12.4,y:34.8,h:0,n:'Öl am Ufer',ort:'Ufer bei der Fabrik',text:'Am Ufer bei der Fabrik schillert ein bunter Ölfilm auf dem Wasser. Er vermischt sich nicht mit dem See.',
    q:'Warum mischt sich Öl nicht mit Wasser?',a:['Wasser ist polar, Öl ist unpolar: Sie ziehen sich kaum an','Öl ist schwerer als Wasser','Öl ist zu kalt'],
    why:'Wassermoleküle sind Dipole und halten über Wasserstoffbrücken zusammen. Ölmoleküle sind unpolar und können dabei nicht mitmachen. Öl ist leichter als Wasser und schwimmt deshalb oben. Schon wenig Öl schadet Tieren und Pflanzen.'},
   {id:'tropfen',x:53,y:9.6,h:0,n:'Sprühnebel am Wasserfall',ort:'Wasserfall',text:'Am Wasserfall sprüht feiner Nebel. Im Sonnenlicht sieht man winzige, kugelrunde Tröpfchen.',
    q:'Warum sind kleine Wassertropfen rund?',a:['Die Wassermoleküle ziehen sich an und machen die Oberfläche so klein wie möglich','Der Wind rollt sie rund','Sie frieren in der Luft zu Kugeln'],
    why:'Wassermoleküle ziehen sich gegenseitig an. Die Kugel ist die Form mit der kleinsten Oberfläche. Darum werden kleine Tropfen rund, wenn nichts anderes an ihnen zieht.'},
   {id:'wolke',x:26.2,y:8.6,h:0,n:'Wolkenmessung',ort:'Wetterwarte',text:'An der Wetterwarte erklärt ein Schild: „Wolken bestehen aus winzigen Tröpfchen oder Eiskristallen.“ Darunter: „Wasserdampf ist unsichtbar!“',
    q:'Woraus besteht eine Wolke?',a:['Aus winzigen Wassertröpfchen oder Eiskristallen','Aus sichtbarem Wasserdampf','Aus Rauch'],
    why:'Wasserdampf ist ein unsichtbares Gas. Erst wenn er abkühlt, kondensiert er zu winzigen Tröpfchen oder gefriert zu Eiskristallen. Die sehen wir als Wolke, Nebel oder als „Dampf“ über dem Kochtopf.'},
   {id:'ballon',x:56.4,y:16.6,h:.95,n:'Wasserstrahl und Luftballon',ort:'Brunnenhaus',text:'Im Brunnenhaus läuft ein dünner Wasserstrahl. Hält man einen an den Haaren geriebenen Luftballon daneben, biegt sich der Strahl zum Ballon.',
    q:'Warum biegt sich der Wasserstrahl zum Ballon?',a:['Wassermoleküle sind Dipole und werden von der Ladung angezogen','Wasser ist magnetisch','Der Ballon saugt Luft an'],
    why:'Im Wassermolekül zieht das Sauerstoff-Atom die Elektronen stärker an als die Wasserstoff-Atome. Ein Ende ist leicht negativ, das andere leicht positiv: ein Dipol. Darum wird Wasser von einem geladenen Ballon angezogen.',
    d(x,y,z){obstacles.push([x,z,.5]);box(S,0x8a6a4a,x,y-.48,z,.9,.95,.6);cyl(S,0xb8c0c8,x,y+.6,z-.1,.03,.2,1,6);const w=live(S,cube,0xbfeaff,x,y+.3,z-.1,.02,.6,.02,true,.8);w.rotation.z=.25;orb(S,0xd63a2a,x+.3,y+.35,z-.1,.14,.17,.14);cyl(S,0xb8c0c8,x,y+.02,z-.1,.12,.04,1,10)}},
   {id:'sauerstoff',x:56.4,y:30.6,h:0,n:'Sauerstoffflasche',ort:'Sanitätsstation',text:'In der Sanitätsstation steht eine Flasche mit Sauerstoff für Notfälle in den Bergen. Auf dem Plakat ist das Molekül O₂ gezeichnet: O=O.',
    q:'Wie halten die beiden Atome im Sauerstoff-Molekül zusammen?',a:['Über zwei gemeinsame Elektronenpaare: eine Doppelbindung','Über einen Kleber aus Wasser','Gar nicht, sie liegen nur nebeneinander'],
    why:'Jedes Sauerstoff-Atom hat sechs Außenelektronen. Zusammen teilen sie sich zwei Elektronenpaare. So erreichen beide die stabile Achterschale (Edelgaskonfiguration). Diese Bindung heißt Elektronenpaarbindung.',
    d(x,y,z){obstacles.push([x,z,.35]);cyl(S,0x3fb56b,x,y+.5,z,.14,1,1,12);orb(S,0x3fb56b,x,y+1,z,.14);cyl(S,0xb8c0c8,x,y+1.15,z,.04,.12,1,8);box(S,0xffffff,x+.5,y+1.1,z,.6,.45,.04);for(const u of [-.13,.13])orb(S,0xd63a2a,x+.5+u,y+1.1,z+.03,.08,.08,.02)}}
  ];
  return grossKarte(M0,9,{moebel:({X,Z,fy})=>[['spuele',X(21),Z(31.6),.6,.7,{s:1,y:fy}],['theke',X(21),(Z(32.1)+Z(35)+.4)/2,.9,Z(35)+.4-Z(32.1),{kachel:true}]],ARR:[57,24],plaza:[31.5,17.5],alltag:al,topic:'Moleküle und Wasser',tip:'Denk an Dipole, Wasserstoffbrücken und polar oder unpolar.',
   col:{h:[176,140,104],'^':[150,150,160]},
   paint({set,rect,hl,vl,trees}){
    rect(46,2,15,5,'^');rect(50,7,7,2,'~');             // Felswand mit Wasserfall und Becken
    rect(3,36,13,7,'~');rect(34,37,5,3,'~');            // Bergsee, Teich
    rect(17,38,15,6,'g');rect(18,39,13,4,'m');           // Nebelwiese (hohes Gras „m“)
    rect(44,35,15,8,'g');rect(45,36,13,6,'k');           // Bergwiese (hohes Gras „k“)
    rect(25,14,14,8,'p');rect(56,21,6,3,'p');            // Marktplatz, Bushaltestelle
    hl(3,60,10);hl(3,60,24);vl(21,9,9);vl(35,9,9);vl(10,8,9);vl(31,11,13);vl(31,22,23);
    hl(4,24,18);vl(10,18,18);hl(39,59,17);vl(52,17,17);vl(4,10,34);hl(4,19,32);vl(10,32,32);
    vl(19,25,37);vl(24,25,29);hl(36,48,32);vl(42,32,32);vl(37,25,36);hl(46,59,31);vl(52,31,31);vl(46,25,34);
    trees([[16,3],[17,2],[29,3],[43,3],[44,4],[3,20],[3,21],[60,13],[60,14],[33,28],[34,29],[41,21],[48,21],[3,29],[16,43],[33,42],[40,40],[41,41]]);
   },
   hall:{x:20,y:30,w:10,h:7,f:'h',door:[24,30],floor:0xa87a54,roof:0x6a4a3a,wall:0xc89a6a,sign:0x4fb8ff},
   BP:{wetterwarte:[18,4,7,5],molekuellabor:[32,4,7,5],bindungshaus:[8,4,5,4],modellwerkstatt:[8,14,5,4],brunnenhaus:[50,13,5,4],sanitaetsstation:[50,27,5,4],fabrik:[8,28,5,4],beratung:[40,28,5,4]},
   NP:{hella:[23,11,'down'],mona:[37,11,'down'],lewin:[12,8,'left'],raimund:[13,18,'left'],undine:[55,18,'left'],svea:[55,32,'left'],friedo:[13,33,'down'],wiebke:[45,30,'left'],
    nimbus:[34,15,'down'],leo:[27,21,'down'],ida:[44,25,'down'],bus9:[60,22,'left'],tr_w1:[45,8,'down'],tr_w2:[17,26,'right'],tr_w3:[36,35,'down']},
   SP:[[30,22],[57,25],[22,11],[20,25]],CP:[[3,3],[17,35],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Berghütte: Spüle an der Westwand, Tisch, Ofenbank, Garderobe
    MB.theke(X(21),(Z(31)+Z(35))/2,fy,.8,6,0x8a5a36,0x6a6a6a);box(S,0xc8d0d8,X(21),fy+.94,Z(31.6),.5,.04,.6);MB.tisch(X(25.5),Z(34),fy,.8,0x7a4a2d);
    for(const u of [-1.2,1.2])box(S,0x7a4a2d,X(25.5)+u,fy+.45,Z(34),.4,.06,1.2);
    MB.berg(46,2,60,6,0x8a8a96);
    // Wasserfall: fallende Tropfen und Nebel
    {const x=X(53),z=Z(6.4),y=H(x,Z(8));type(box(S,0x8fd6ff,x,y+2.2,z,1.4,4.4,.2),'glass');const dr=[];for(let k=0;k<14;k++)dr.push(live(S,glowBall,0xeaf6ff,x-.6+hash(k,1)*1.2,y+4,z+.15,.06,.1,.06,true));
     movers.push(t=>dr.forEach((d,k)=>{const q=(t*.7+k/14)%1;d.position.y=y+4.4-4.2*q*q}));puffs(x,y+.3,z+.8,0xffffff,6,1.4,.7,.1,[0,.3])}
    // Eisschollen auf dem Bergsee, Ölfilm am Fabrikufer
    for(const [i,j,s] of [[8,38,1.3],[12,40,1],[6,41,.8],[13,37.2,.7]]){const [x,,z]=c.at(i,j);const o=altLive('eis',x,-.15,z,s*.8,i)||live(S,cube,0xf4f8ff,x,-.15,z,s*1.4,.25,s,false);const ph=i;movers.push(t=>{o.position.y=-.15+.03*sin(t+ph);o.rotation.y=.2*sin(t*.2+ph)})}
    {const [x,,z]=c.at(12,36.6);if(!altLive('oel',x+.4,-.165,z+.2))[0xff4fd8,0x4fe8ff,0xffd23f].forEach((cc,k)=>{const o=live(S,glowBall,cc,x+k*.4,-.2,z+k*.2,.8-k*.2,.01,.5,true,.35)});cyl(S,0x6a6f78,X(11),H(X(11),Z(34.4))+.3,Z(34.8),.15,1.2,1,8).rotation.x=Math.PI/2.5}
    // Wasserläufer auf dem Teich
    {const [x,,z]=c.at(36,38);const ws=[];if(!altLive('wasserlaeufer',x,-.165,z)){for(let k=0;k<5;k++){const g=lgroup(S,x,-.17,z);box(g,0x3a2a1a,0,0,0,.12,.03,.04);for(const s of [-1,1])for(const u of [-.06,.06])beam(g,0x3a2a1a,[u,0,0],[u*3,-.02,s*.12],.004,1,3);ws.push(g)}
     movers.push(t=>ws.forEach((g,k)=>{const a=t*.3+k*1.3;g.position.x=x+cos(a)*(1+k*.3);g.position.z=z+sin(a*1.3)*.8;g.rotation.y=-a}))}}
    // Wetterwarte: Messgeräte
    {const [x,y,z]=c.at(26.2,8.2);obstacles.push([x,z,.5]);box(S,0xffffff,x,y+1,z,.8,.8,.6);for(let k=0;k<4;k++)cyl(S,0xffffff,x+(k%2-.5)*.6,y+.3,z+((k>>1)-.5)*.4,.03,.6,1,4);vane(x+1.2,z);
     const g=lgroup(S,x,y+2.2,z);for(let k=0;k<3;k++){const a=group(g,0,0,0);a.rotation.y=k*TAU/3;beam(a,0x8a8f96,[0,0,0],[.4,0,0],.015,1,4);orb(a,0x8a8f96,.4,0,0,.08)}spin(g,3,'y');cyl(S,0x8a8f96,x,y+1.8,z,.02,.8,1,4)}
    // Fabrik mit Rohr zum See
    {const [x,y,z]=c.at(13,30);obstacles.push([x,z,.5]);cyl(S,0x8a8f96,x,y+2,z,.35,4,.8,10);puffs(x,y+4.2,z,0xd8d8d8,5,4,.6,.06)}
   }});
 },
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
    const fy=floorY(),X=WX,Z=WZ,x0=hx0(),x1=hx1(),z0=hz0(),z1=hz1(),cx=(x0+x1)/2,cz=(z0+z1)/2,n0=S.children.length;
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
    for(const it of alltag)if(P[it.m]){const x=X(it.x),z=Z(it.y);altZeichne(it,P[it.m],x,ground(x,z)+it.h,z)}
    altNachDeco(n0,alltag.filter(it=>!P[it.m]),[
     ['herd',X(4),Z(40.8),.8,1.2,{s:1,y:fy}],['kuechenzeile',X(4),(Z(37)-.75+Z(40.8)-.6)/2,.85,Z(40.8)-.6-Z(37)+.75,{kachel:true}],
     ['kuehlschrank',X(7),Z(36),1,.9],['tisch',X(6),Z(39),1.5,1.5,{s:1}],['stuhl',X(6)-1.1,Z(39),.6,.6],['stuhl',X(6)+1.1,Z(39),.6,.6],['stuhl',X(6),Z(39)+1.1,.6,.6],
     ['dusche',X(11),Z(36.5),1.6,1.8],['toilette',X(11)+.25,Z(40.5),.9,.7],['waschbecken',X(9.4),Z(41.35),1,.6],['putzschrank',X(11),Z(34)-.1,1.6,1.1]]);
   }};
 },
 11(M0){ // Kettenstadt: organische Chemie und Klima. Supermarkt zum Hineingehen, Tankstelle, Strand, Moor, Kuhweide mit Biogas, Raffinerie
  const al=[
   {id:'desinfektion',x:21.2,y:30,h:.92,n:'Desinfektionsmittel',ort:'Supermarkt, Drogerie-Regal',text:'Im Drogerie-Regal steht Desinfektionsmittel für die Hände. Auf der Flasche steht: „enthält 70 % Ethanol“.',
    q:'Zu welcher Stoffgruppe gehört Ethanol?',a:['Zu den Alkoholen','Zu den Kohlenwasserstoffen ohne Sauerstoff','Zu den Salzen'],
    why:'Ethanol hat zwei Kohlenstoff-Atome und eine Hydroxygruppe (–OH). Diese Gruppe macht es zu einem Alkohol. Ethanol tötet Keime ab, weil es ihre Hülle zerstört.',
    d(x,y,z){MB.flasche(x,y,z,0xdff3ff,.3,0x3f6fd6);MB.flasche(x,y,z+.3,0xdff3ff,.3,0x3f6fd6)}},
   {id:'pfand',x:21.2,y:32.8,h:0,n:'Pfandautomat',ort:'Supermarkt, Eingang',text:'Am Pfandautomaten gibt jemand leere Plastikflaschen ab. Auf den Flaschen steht „PET“.',
    q:'Kunststoffe bestehen aus Riesenmolekülen. Wie heißen sie?',a:['Polymere: lange Ketten aus vielen gleichen Bausteinen','Ionen','Edelgase'],
    why:'Kunststoffe bestehen aus Makromolekülen, den Polymeren. Sie entstehen, wenn sich viele kleine Moleküle, die Monomere, zu langen Ketten verbinden. PET kann man gut einschmelzen und zu neuen Flaschen machen.',
    d(x,y,z){obstacles.push([x,z,.5]);box(S,0xe8e8e8,x,y+.9,z,.7,1.8,.6);box(S,0x2a2a2a,x+.36,y+1.1,z,.02,.25,.25);glow(box(S,0x2fa35a,x+.36,y+1.5,z,.02,.15,.4))}},
   {id:'gasgrill',x:28.6,y:33.4,h:.92,n:'Gaskartusche',ort:'Supermarkt, Grillabteilung',text:'In der Grillabteilung liegen Gaskartuschen für den Campingkocher. Darauf steht: „Butan“.',
    q:'Wie viele Kohlenstoff-Atome hat ein Butan-Molekül?',a:['Vier','Zwei','Zehn'],
    why:'Die ersten Alkane heißen Methan (1 Kohlenstoff-Atom), Ethan (2), Propan (3) und Butan (4). Butan wird schon unter leichtem Druck flüssig. Deshalb passt viel davon in eine kleine Kartusche.',
    d(x,y,z){for(let k=0;k<3;k++){cyl(S,0x3f6fd6,x-.3+k*.3,y+.1,z,.08,.2,1,12);cyl(S,0xb8c0c8,x-.3+k*.3,y+.22,z,.03,.04,1,8)}}},
   {id:'tanke',x:52.4,y:30.4,h:0,n:'Zapfsäule',ort:'Tankstelle',text:'An der Tankstelle tankt jemand Benzin. Benzin ist ein Gemisch aus Kohlenwasserstoffen.',
    q:'Was entsteht, wenn Benzin vollständig verbrennt?',a:['Kohlenstoffdioxid und Wasser','Sauerstoff und Wasserstoff','Nur Wärme, aber keine Stoffe'],
    why:'Kohlenwasserstoffe bestehen aus Kohlenstoff und Wasserstoff. Beim Verbrennen reagieren sie mit Sauerstoff: Aus dem Kohlenstoff wird Kohlenstoffdioxid, aus dem Wasserstoff Wasser. Das Kohlenstoffdioxid verstärkt den Treibhauseffekt.'},
   {id:'plastik',x:46.6,y:35,h:0,n:'Plastikmüll am Strand',ort:'Strand',text:'Am Strand liegen Plastikflaschen, Tüten und viele kleine bunte Kunststoffkrümel.',
    q:'Warum ist Plastik im Meer so ein großes Problem?',a:['Es wird kaum abgebaut und zerfällt in winzige Teilchen, das Mikroplastik','Es löst sich sofort auf und färbt das Wasser','Es sinkt auf den Grund und ist dann harmlos'],
    why:'Die langen Ketten der Kunststoffe werden in der Natur kaum zersetzt. Sonne und Wellen zerreiben sie nur zu Mikroplastik. Tiere verwechseln es mit Futter. Darum: Plastik sammeln und recyceln.',
    d(x,y,z){for(let k=0;k<9;k++){const u=(hash(k,2)-.5)*1.6,v=(hash(2,k)-.5)*1;if(k<3){const o=cyl(S,[0x8fd6ff,0x3fb56b,0xd63a3a][k],x+u,y+.06,z+v,.06,.26,1,8);o.rotation.z=Math.PI/2;o.rotation.y=k}else box(S,[0xff4fd8,0xffd23f,0x4fe8ff,0xffffff][k%4],x+u,y+.01,z+v,.04,.02,.04)}}},
   {id:'gelbersack',x:13.6,y:29.6,h:0,n:'Gelber Sack',ort:'Vor dem Recyclinghof',text:'Vor dem Recyclinghof stehen Gelbe Säcke zur Abholung bereit.',
    q:'Was gehört in den Gelben Sack?',a:['Verpackungen aus Kunststoff, Metall und Verbundstoffen','Glasflaschen','Essensreste'],
    why:'In den Gelben Sack (oder die Gelbe Tonne) kommen Verpackungen aus Kunststoff, Metall und Verbundstoffen wie Getränkekartons. Glas kommt in den Glascontainer, Essensreste in den Biomüll. Getrennt lassen sich die Stoffe besser recyceln.',
    d(x,y,z){obstacles.push([x,z,.5]);for(let k=0;k<3;k++)orb(S,0xf2d22a,x+(k-1)*.45,y+.35,z+(k%2)*.2,.24,.38,.24)}},
   {id:'moor',x:17.4,y:38.4,h:0,n:'Moor',ort:'Moor',text:'Im Moor wachsen Torfmoose. Ein Schild erklärt: „Moore bedecken nur 3 Prozent der Landfläche, speichern aber doppelt so viel Kohlenstoff wie alle Wälder der Erde.“',
    q:'Warum schützt man Moore für das Klima?',a:['Sie speichern viel Kohlenstoff, der sonst als Kohlenstoffdioxid frei würde','Sie produzieren Sauerstoff wie eine Fabrik','Sie kühlen die Luft wie ein Kühlschrank'],
    why:'Im nassen Moor zersetzen sich abgestorbene Pflanzen kaum. Ihr Kohlenstoff bleibt als Torf gespeichert. Wird ein Moor trockengelegt, reagiert der Torf mit Sauerstoff zu Kohlenstoffdioxid.',
    d(x,y,z){MB.tafel(x,z-.4,0x3fb56b)}},
   {id:'kuehe',x:56.6,y:13.4,h:0,n:'Kuhweide',ort:'Weide am Biogashof',text:'Auf der Weide kauen Kühe. Eine Kuh rülpst am Tag etwa 300 Liter Methan in die Luft.',
    q:'Warum ist Methan für das Klima wichtig?',a:['Methan ist ein starkes Treibhausgas','Methan zerstört Plastik in der Luft','Methan macht den Regen sauer'],
    why:'Methan (CH₄) ist der einfachste Kohlenwasserstoff. Als Treibhausgas wirkt es über 100 Jahre gerechnet etwa 25-mal stärker als Kohlenstoffdioxid. Viele Kühe bedeuten viel Methan.'},
   {id:'biogas',x:57.4,y:18.6,h:0,n:'Biogasanlage',ort:'Biogashof',text:'Auf dem Biogashof steht eine grüne Kuppel. Darin zersetzen Bakterien Gülle und Pflanzenreste ohne Luft.',
    q:'Welches brennbare Gas entsteht in der Biogasanlage vor allem?',a:['Methan','Sauerstoff','Chlor'],
    why:'Ohne Sauerstoff zersetzen Bakterien die Reste zu Biogas. Es besteht vor allem aus Methan und Kohlenstoffdioxid. Das Methan wird verbrannt und liefert Strom und Wärme, statt einfach in die Luft zu gelangen.'},
   {id:'destillation',x:14.4,y:6.4,h:0,n:'Destillationsturm',ort:'Raffinerie',text:'Neben der Raffinerie steht ein hoher Turm mit vielen Ebenen. Unten kommt heißes Erdöl hinein, oben entweichen Gase, in der Mitte läuft Benzin heraus.',
    q:'Wie wird das Erdöl in der Raffinerie getrennt?',a:['Durch Destillation nach den Siedetemperaturen','Durch Sieben nach der Größe','Mit einem großen Magneten'],
    why:'Erdöl ist ein Gemisch aus Kohlenwasserstoffen mit kurzen und langen Ketten. Kurze Ketten sieden schon bei niedrigen Temperaturen und steigen weit nach oben. Lange Ketten bleiben unten. So entstehen Gas, Benzin, Diesel und Heizöl.'}
  ];
  return grossKarte(M0,11,{ARR:[57,24],plaza:[31.5,17.5],alltag:al,topic:'Kohlenstoffketten, Kunststoffe und Klima',tip:'Denk an Kohlenwasserstoffe, Alkohole und das Kohlenstoffdioxid.',
   col:{h:[208,208,200],d:[120,116,112],e:[230,210,160]},
   paint({set,rect,hl,vl,trees}){
    rect(44,34,18,9,'e');rect(46,36,14,7,'~');          // Strand und Meer
    rect(4,35,13,8,'g');rect(5,36,11,6,'l');             // Moor (hohes Gras „l“)
    rect(23,37,14,6,'g');rect(24,38,12,4,'b');           // Ölfeldwiese (hohes Gras „b“)
    rect(25,14,14,8,'p');rect(56,21,6,3,'p');rect(49,26,9,5,'d'); // Marktplatz, Bushaltestelle, Tankstelle
    hl(3,60,10);hl(3,60,24);vl(21,9,9);vl(37,9,9);vl(10,8,9);vl(52,8,9);vl(31,11,13);vl(31,22,23);
    hl(4,24,18);vl(10,18,18);hl(39,59,18);vl(52,18,18);vl(4,10,34);hl(4,19,32);vl(10,32,32);
    vl(19,25,35);vl(25,25,27);hl(37,47,32);vl(42,32,32);vl(37,25,36);vl(47,25,33);
    trees([[16,3],[17,2],[30,3],[43,3],[44,4],[3,20],[3,21],[34,29],[35,30],[41,21],[48,21],[3,29],[18,43],[22,43],[38,41],[39,42]]);
   },
   hall:{x:20,y:28,w:11,h:7,f:'h',door:[25,28],floor:0x9aa0a8,roof:0x3d3d45,wall:0xf4f4f0,sign:0x3fb56b},
   BP:{rathaus:[18,4,7,5],kettenlabor:[34,4,7,5],raffinerie:[8,4,5,4],brennerei:[8,14,5,4],klimastation:[50,4,5,4],biogashof:[50,14,5,4],recyclinghof:[8,28,5,4],buergerforum:[40,28,5,4]},
   NP:{edda:[23,11,'down'],karla:[39,11,'down'],paulo:[12,8,'left'],ilka:[13,18,'left'],ylva:[54,9,'left'],rieke:[55,19,'left'],svenja:[13,33,'down'],jonte:[45,30,'left'],
    konsul:[34,15,'down'],thea:[27,21,'down'],kosta:[44,25,'down'],bus11:[60,22,'left'],tr_c1:[55,29,'left'],tr_c2:[58,15,'up'],tr_c3:[17,26,'right']},
   SP:[[30,22],[57,25],[22,11],[20,25]],CP:[[3,3],[3,42],[60,42]],
   deco(c){
    const {X,Z,fy}=c;
    // Supermarkt: Drogerie-Regal an der Westwand, Regalreihen, Kasse, Grillabteilung
    MB.theke(X(21),Z(30),fy,.8,2.2,0xf4f4f0,0x3fb56b);for(const i of [24,27])for(const j of [30.6,32.6])MB.regal(X(i),Z(j),fy,1.6,0xe8e0d0);
    MB.theke(X(28.6),Z(33.4),fy,1.8,.75,0x8a5a36);MB.theke(X(29.3),Z(29.6),fy,.75,1.6,0x3d3d45,0x2a2a2a);
    // Raffinerie: Destillationsturm mit Ebenen und Fackel
    {const [x,y,z]=c.at(15,5.6);obstacles.push([x,z,.9]);cyl(S,0xd8dce0,x,y+3.5,z,.7,7,1,14);for(let k=1;k<7;k++){ring(S,0x8a8f96,x,y+k,z,.75,.06).rotation.x=Math.PI/2;beam(S,0x8a8f96,[x+.7,y+k,z],[x+1.3,y+k-.3,z+.3],.06,1,6)}
     cyl(S,0x8a8f96,x-1.4,y+2.5,z,.12,5,1,8);flame(S,x-1.4,y+5.1,z,.6)}
    // Tankstelle: Dach, Zapfsäulen, Auto
    {const [x,y,z]=c.at(53,28.2);for(const u of [-2.4,2.4])for(const v of [-1.4,1.4]){cyl(S,0xd8dce0,x+u,y+1.6,z+v,.1,3.2,1,8);obstacles.push([x+u,z+v,.2])}box(S,0xffffff,x,y+3.25,z,6,.3,3.4);glow(box(S,0xd63a2a,x,y+3.25,z+1.71,5.6,.18,.02));
     for(const u of [-1,1]){box(S,0xd63a2a,x+u,y+.7,z+.6,.5,1.4,.4);glow(box(S,0xffffff,x+u,y+1.1,z+.81,.3,.2,.01));obstacles.push([x+u,z+.6,.4])}
     box(S,0xe8c84a,x,y+.55,z-.7,2.8,.6,1.3);box(S,0xe8c84a,x-.2,y+1,z-.7,1.5,.45,1.2);for(const u of [-.9,.9])for(const v of [-.6,.6])cyl(S,0x23242c,x+u,y+.3,z-.7+v,.28,.2,1,12).rotation.x=Math.PI/2;obstacles.push([x-.7,z-.7,.8],[x+.7,z-.7,.8])}
    // Kuhweide mit Zaun, Biogas-Kuppel
    for(let i=56;i<=60;i++)for(const j of [9,14]){const x=X(i),z=Z(j)+(j===9?-.6:.6),y=H(x,z);cyl(S,0x8a6a4a,x,y+.5,z,.05,1,1,6);box(S,0x8a6a4a,x+.75,y+.75,z,1.5,.04,.04)}
    for(const [i,j,r] of [[57.5,11,.4],[59,12.2,2.2],[58,10.4,4]]){const [cx,cy,cz]=c.at(i,j),g=group(S,cx,cy,cz);g.rotation.y=r;obstacles.push([cx,cz,.6]);
     box(g,0xffffff,0,.75,0,.6,.5,1.1);box(g,0x6a4a2a,.15,.85,.2,.32,.3,.4);box(g,0xffffff,0,.95,.65,.35,.35,.3);box(g,0xf0b8c8,0,.88,.82,.25,.15,.06);for(const a of [-.2,.2])for(const b of [-.4,.4])box(g,0xf4f4f4,a,.25,b,.12,.5,.12)}
    {const [x,y,z]=c.at(58.6,18.4);obstacles.push([x,z,1.3]);cyl(S,0x8a8478,x,y+.6,z,1.4,1.2,1,16);orb(S,0x3f8f4a,x,y+1.2,z,1.4,1,1.4);cyl(S,0x8a8f96,x-1.6,y+.8,z,.1,1.6,1,8)}
    // Moor: Wasserlöcher und Wollgras
    for(const [i,j] of [[7,37],[11,39],[14,37],[8,41]]){const [x,y,z]=c.at(i,j);type(cyl(S,0x3a4a3a,x,y+.02,z,.6,.04,1,12),'glass');for(let k=0;k<5;k++)orb(S,0xffffff,x+cos(k*1.3)*.8,y+.5,z+sin(k*1.3)*.8,.07)}
   }});
 }
};
