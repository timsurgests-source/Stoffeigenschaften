// ================= Gepräge je Welt (wird von build_welt.py in welt.html eingesetzt) =================
// Die Karten der Welten 3 bis 11 haben im 2D-Spiel fast denselben Grundriss. Damit jede Welt
// unverwechselbar aussieht, bekommt sie hier: ein Wahrzeichen auf dem Marktplatz, eine Kulisse
// hinter dem Waldrand, eigenen Kleinkram an den Wegen und (oben in build_welt.py) eigenen Himmel.
// Alles mit `live`/`lgroup` bewegt sich und wird nicht in die Landschaft eingebacken.
const movers=[],LM={};
const lmat=(c,glow,op)=>LM[c+'_'+!!glow+'_'+(op||1)]??=glow?new T.MeshBasicMaterial({color:c,transparent:!!op,opacity:op||1,depthWrite:!op}):new T.MeshStandardMaterial({color:c,roughness:.6});
function live(p,geo,c,x,y,z,w,h=w,d=w,glow,op){const o=place(p,new T.Mesh(geo,lmat(c,glow,op)),x,y,z);o.scale.set(w,h,d);o.userData.moving=true;return o}
function lgroup(p,x,y,z){const g=group(p,x,y,z);g.userData.moving=true;return g}
const coneG=new T.ConeGeometry(1,1,7),glowBall=new T.SphereGeometry(1,12,8);
function cone(p,c,x,y,z,r,h,n=8){return cyl(p,c,x,y+h/2,z,r,h,0,n)} // Fuß bei y, Spitze oben
function glow(o){return type(o,'radiant')} // leuchtet ohne Schatten
function spin(o,speed,axis='z'){movers.push(t=>o.rotation[axis]=t*speed);return o}
// Rauch und Dampf: Kugeln steigen auf, wachsen und vergehen
function puffs(x,y,z,c,n,rise,size,speed=.12,drift=[.4,0]){
 const os=[];for(let i=0;i<n;i++)os.push(live(S,glowBall,c,x,y,z,size,size,size,true,.5));
 movers.push(t=>os.forEach((o,i)=>{const f=(t*speed+i/n)%1,s=size*(.35+1.3*f)*(f>.8?(1-f)/.2:1);
  o.position.set(x+drift[0]*rise*f+.3*sin(i*2.3+t*.7),y+rise*f,z+drift[1]*rise*f+.3*cos(i*1.7+t*.6));o.scale.setScalar(Math.max(.001,s))}))}
function flame(p,x,y,z,s=1){
 const g=lgroup(p,x,y,z),a=live(g,coneG,0xff6a1a,0,.45*s,0,.32*s,.9*s,.32*s,true),b=live(g,coneG,0xffd84a,0,.32*s,0,.18*s,.6*s,.18*s,true),k=rand()*9;
 movers.push(t=>{const f=1+.18*sin(t*13+k)+.1*sin(t*21+k*2);a.scale.y=.9*s*f;b.scale.y=.6*s*(2-f);g.rotation.y=t*2});return g}

// Marktplatz (Kacheln „p“ der 2D-Karte): dort steht das Wahrzeichen
let px0=99,px1=-1,pz0=99,pz1=-1;
for(let j=0;j<MH;j++)for(let i=0;i<MW;i++)if(tile(i,j)==='p'){px0=Math.min(px0,i);px1=Math.max(px1,i);pz0=Math.min(pz0,j);pz1=Math.max(pz1,j)}
const PX=MAP.plaza?WX(MAP.plaza[0]):px1<0?0:(WX(px0)+WX(px1))/2,PZ=MAP.plaza?WZ(MAP.plaza[1]):px1<0?0:(WZ(pz0)+WZ(pz1))/2+.75,PY=H(PX,PZ);
// Hindernisse unter 1,6 Breite zählen für Laufen und Wegsuche (größere gelten als Hauswände)
function plazaBlock(r=1.4){obstacles.push([PX,PZ,r],[PX-1,PZ,1.1],[PX+1,PZ,1.1],[PX,PZ-1,1.1],[PX,PZ+1,1.1])}
// Plätze neben Wegen, nicht bei Leuten (an der Bushaltestelle mit mehr Abstand, damit die Kamera beim Ankommen frei ist), Schildern, Türen und Häusern; mindestens 5 Felder auseinander
const busyAt=(i,j)=>MAP.N.some(n=>Math.abs(n.x-i)<(/^bus/.test(n.id)?7:3)&&Math.abs(n.y-j)<(/^bus/.test(n.id)?5:3))||MAP.SG.some(s=>Math.abs(s.x-i)<2&&Math.abs(s.y-j)<2)||MAP.B.some(b=>i>=b.x-1&&i<=b.x+b.w&&j>=b.y-1&&j<=b.y+b.h+1)||MAP.chests.some(c=>Math.abs(c.x-i)<2&&Math.abs(c.y-j)<2)||(MAP.alltag||[]).some(a=>Math.abs(a.x-i)<3&&Math.abs(a.y-j)<3)||(MAP.noDeco||[]).some(([a,b,c,d])=>i>=a&&i<=c&&j>=b&&j<=d);
const USED=[]; // schon vergebene Wegrand-Plätze (Feldkoordinaten)
function edgeSpots(n,sd){
 const c=[];
 for(let j=2;j<MH-2;j++)for(let i=2;i<MW-2;i++){
  if(tile(i,j)!=='.'||busyAt(i,j))continue;
  if([[1,0],[-1,0],[0,1],[0,-1]].some(([u,v])=>'=p'.includes(tile(i+u,j+v))))c.push([i,j,hash(i*7+sd,j*13+sd)])}
 c.sort((a,b)=>a[2]-b[2]);const out=[];
 for(const s of c){if(out.every(o=>hypot(o[0]-s[0],o[1]-s[1])>=5)&&USED.every(o=>hypot(o[0]-s[0],o[1]-s[1])>=4))out.push(s);if(out.length>=n)break}
 USED.push(...out);
 return out.map(([i,j])=>[WX(i),WZ(j)])}
const far=(x,z,sink=1)=>H(x,z)-sink; // Bodenhöhe hinter dem Waldrand
const SX=MAP.k3?BX/33:1,SZ=MAP.k3?BZ/24:1; // große Karten (karten.js): Kulissen weiter nach außen rücken

function pylon(x,z,h=7,c=0x6b7280){
 if(umgSetz('strommast_voltaburg',x,z,0,{rot:0,s:h/3.16}))return;
 const y=H(x,z);for(const [u,v] of [[-1,-1],[1,-1],[1,1],[-1,1]])beam(S,c,[x+u*.9,y,z+v*.9],[x+u*.2,y+h,z+v*.2],.07,1,4);
 box(S,c,x,y+h*.82,z,3.6,.14,.14);box(S,c,x,y+h*.62,z,2.6,.14,.14);cone(S,c,x,y+h,z,.25,1.2,4)}
function torch(x,z){const y=H(x,z);obstacles.push([x,z,.2]);cyl(S,0x5a3a26,x,y+.8,z,.07,1.6,1,6);cyl(S,0x3a302c,x,y+1.65,z,.17,.2,1.3,8);flame(S,x,y+1.72,z,.55)}
function logs(x,z){if(umgSetz('holzstapel_glutheim',x,z,.6))return;const y=H(x,z);obstacles.push([x,z,.55]);for(let k=0;k<5;k++){const o=cyl(S,k%2?0x8a5a36:0x7a4a2d,x+(k%3-1)*.32,y+.18+(k>2)*.3,z,.16,1.2,1,8);o.rotation.x=Math.PI/2}}
function cart(x,z,ore=0xc8742c){
 if(umgSetz('lore_erzberg',x,z,.6,{s:.9}))return;
 const y=H(x,z);obstacles.push([x,z,.55]);box(S,0x5a5f68,x,y+.6,z,1.1,.6,.75);box(S,0x454a52,x,y+.92,z,1.18,.06,.83);
 for(const u of [-.36,.36])for(const v of [-.42,.42])cyl(S,0x2a2d33,x+u,y+.2,z+v,.18,.08,1,10).rotation.x=Math.PI/2;
 for(let k=0;k<6;k++)stone(S,tint(ore,0xfff2c0,rand()*.25),x+rand()*.7-.35,y+1,z+rand()*.4-.2,.2,.16,.2)}
function ore(x,z,c){const y=H(x,z);obstacles.push([x,z,.5]);stone(S,0x6d6a66,x,y+.25,z,.6,.45,.55);for(let k=0;k<3;k++)glow(stone(S,c,x+rand()*.5-.25,y+.45+rand()*.15,z+rand()*.4-.2,.12,.1,.12))}
function neonPost(x,z,c){const y=H(x,z);obstacles.push([x,z,.18]);cyl(S,0x2a2d3a,x,y+1.3,z,.06,2.6,1,6);glow(cyl(S,c,x,y+2.2,z,.09,1.2,1,8));glow(orb(S,c,x,y+2.9,z,.16))}
function coil(x,z){const y=H(x,z);obstacles.push([x,z,.3]);cyl(S,0x3a3f4c,x,y+.9,z,.12,1.8,1,8);for(let k=0;k<6;k++){const r=ring(S,0xc8742c,x,y+.6+k*.18,z,.24,.05);r.rotation.x=Math.PI/2}glow(orb(S,0x9fe8ff,x,y+1.9,z,.12))}
function vane(x,z){const y=H(x,z);obstacles.push([x,z,.2]);cyl(S,0xd8d8d8,x,y+1.3,z,.05,2.6,1,6);
 const g=lgroup(S,x,y+2.65,z);box(g,0x2f3440,0,0,0,1.1,.06,.06);cone(g,0x2f3440,.55,-.1,0,.12,.25,4).rotation.z=-Math.PI/2;box(g,0x2f3440,-.55,0,0,.05,.3,.3);
 const k=rand()*6;movers.push(t=>g.rotation.y=k+.6*sin(t*.3+k))}
function bottles(x,z){const y=H(x,z),C=[0xd6336c,0x9c3fbf,0x3f6fd6,0x3fb56b,0xe8d23a];obstacles.push([x,z,.4]);box(S,0x9a7a5a,x,y+.3,z,1,.6,.6);
 for(let k=0;k<3;k++){const c=C[(Math.floor(x*3+z)+k*2&255)%5],bx=x-.3+k*.3;type(cyl(S,c,bx,y+.82,z,.11,.42,1,10),'glass');cyl(S,0xeaf6ff,bx,y+1.1,z,.04,.16,1,6)}}

const WORLD_LOOK={
 3(){ // Funkenstadt: Funkenturm mit Kupferspule, Kraftwerk mit Kühltürmen im Norden, Strommasten, Laternen
  plazaBlock();const x=PX,z=PZ,y=PY;
  if(!lebWZ()){cyl(S,0x5a6170,x,y+.25,z,1.5,.5,1.1,10);cyl(S,0x7a8190,x,y+.6,z,1.1,.3,1,10);cyl(S,0x3a3f4c,x,y+2.9,z,.22,4.2,1,8);
  for(let k=0;k<9;k++)ring(S,0xc8742c,x,y+1+k*.4,z,.55-.02*k,.09).rotation.x=Math.PI/2;
  ring(S,0xd7dde6,x,y+5,z,.95,.32).rotation.x=Math.PI/2;
  const ball=live(S,glowBall,0x9fe8ff,x,y+5.2,z,.55,.55,.55,true),bolts=[];
  for(let k=0;k<5;k++)bolts.push(live(S,cube,0xe8fbff,x,y+5,z,.05,1.5,.05,true));
  movers.push(t=>{const n=Math.floor(t*8);ball.scale.setScalar(.5+.07*sin(t*9));
   bolts.forEach((b,k)=>{b.visible=hash(n+k*31,k)>.5;const a=hash(n,k*7)*TAU;b.position.set(x+cos(a)*1.2,y+4.7+hash(k,n)*.7,z+sin(a)*1.2);b.rotation.set(sin(a)*1.1,0,cos(a)*1.1+.6)})});}
  if(!lebKul()){for(const [cx,cz,s] of [[-16*SX,-46*SZ,1],[-4*SX,-50*SZ,1.2]]){const gy=far(cx,cz);cyl(S,0xd9d6cf,cx,gy+5*s,cz,4.2*s,10*s,.72,18);cyl(S,0xbdb8ae,cx,gy+10.2*s,cz,3.1*s,.5*s,1,18);puffs(cx,gy+10.6*s,cz,0xffffff,7,10,2.3*s,.05,[.5,.2])}
  {const px=12*SX,pz=-45*SZ,gy=far(px,pz);box(S,0xb8b2a8,px,gy+3,pz,11,6,6);box(S,0x8a3a2a,px,gy+6.4,pz,11.4,.8,6.4);cyl(S,0x9a948a,px+4,gy+8,pz+1,.7,10,.8,10);glow(box(S,0xffe08a,px,gy+3.5,pz+3.1,8,.6,.1))}}
  for(const mz of [-20,-8,4,16])pylon(39*SX,mz*SZ);
  for(const [a,b] of edgeSpots(9,3))umgSetz('laterne',a,b,.18)||lamp(a,b)},
 4(){ // Glutheim: Feuerschale, Vulkan mit Lavaströmen und Rauch, Fackeln und Holzstapel
  plazaBlock();const x=PX,z=PZ,y=PY;
  if(!lebWZ()){cyl(S,0x6b5a50,x,y+.4,z,1.3,.8,.9,9);cyl(S,0x3a302c,x,y+1.05,z,1.5,.5,1.25,12);
  flame(S,x,y+1.3,z,2.3);flame(S,x+.55,y+1.3,z+.3,1.3);flame(S,x-.5,y+1.3,z-.25,1.5);}
  if(!lebKul()){const vx=16*SX,vz=-60*SZ,vy=far(vx,vz,4);cone(S,0x5a4038,vx,vy,vz,32,28,16);cyl(S,0x3d2c27,vx,vy+27,vz,5.2,2.4,1.25,16);
  glow(cyl(S,0xff5a12,vx,vy+28.1,vz,4.4,.3,1,16));
  for(const a of [-.45,.1,.6])for(let k=0;k<24;k++){const d=4.6+k*1.05+.4*sin(k*.9+a*7),w=a+.05*sin(k*.7),yy=vy+28*(1-d/32)+.25;glow(orb(S,k%3?0xff6a12:0xffa52a,vx+sin(w)*d,yy,vz+cos(w)*d,1.05-.02*k,.4,1.05-.02*k))}
  puffs(vx,vy+29,vz,0x5e5752,8,18,4.5,.045,[.7,.1]);}
  for(const [a,b] of edgeSpots(10,4))(hash(a*5|0,b*5|0)>.45?torch:logs)(a,b)},
 5(){ // Erzberg: Förderturm mit drehendem Seilrad, Berge mit Stollen, Loren und Erzbrocken
  plazaBlock();const x=PX,z=PZ,y=PY,wd=0x8a4a2a;
  if(!lebWZ()){box(S,0x5b5f66,x,y+.2,z,3.2,.4,2.6);
  for(const u of [-1,1])for(const v of [-1,1])beam(S,wd,[x+u*1.3,y+.4,z+v*1],[x+u*.35,y+5.6,z],.12,1,6);
  beam(S,wd,[x,y+.4,z+1.9],[x,y+5,z+.15],.1,1,6);box(S,0x6b3a22,x,y+5.65,z,1.2,.2,.6);
  const w=lgroup(S,x,y+6.1,z);ring(w,0x2f3440,0,0,0,1.15,.1);for(let k=0;k<4;k++)box(w,0x2f3440,0,0,0,2.2,.08,.08).rotation.z=k*Math.PI/4;spin(w,.9);}
  cart(x+2.4,z+.6);
  if(!lebKul()){for(let k=0;k<9;k++){const sx=(-48+k*12)*SX,sz=(-46-hash(k,5)*10)*SZ,gy=far(sx,sz,3);type(stone(S,slate[k%4],sx,gy+6,sz,9+hash(k,2)*5,12+hash(k,3)*10,8,ridge),'stone')}
  if(!MAP.k3){const gx=-6*SX,gz=-31*SZ,gy=H(gx,gz);box(S,0x1a1716,gx,gy+1.3,gz,2.4,2.6,1);for(const u of [-1.35,1.35])box(S,wd,gx+u,gy+1.4,gz+.5,.3,2.8,.3);box(S,wd,gx,gy+2.9,gz+.5,3.1,.3,.3)}}
  for(const [a,b] of edgeSpots(10,5)){const h=hash(a*3|0,b*3|0);if(h<.4)cart(a,b,[0xc8742c,0xd4a000,0x9aa3ad][(h*30|0)%3]);else ore(a,b,[0xc8742c,0xffd24a,0xbfc6cf][(h*30|0)%3])}},
 6(){ // Neonstadt: leuchtendes Periodensystem, Hochhäuser mit Neonstreifen, Neonlaternen
  plazaBlock(1.3);const x=PX,z=PZ,y=PY;
  if(!lebWZ()){box(S,0x22263a,x,y+2,z,5.9,3.6,.3);box(S,0x2a2d3a,x,y+.15,z,6.3,.3,1.2);
  const GC=c=>c===1?0xff5a5a:c===2?0xffa94a:c<13?0x5ab0ff:c<17?0x9ce36b:c===17?0xffe45a:0xd77bff,cells=[];
  for(let r=1;r<=7;r++)for(let c=1;c<=18;c++){
   if(r===1&&c>1&&c<18)continue;if(r<4&&c>2&&c<13)continue;
   const cx=x-2.55+(c-1)*.3,cy=y+3.45-(r-1)*.42;cells.push([cx,cy]);
   for(const s of [1,-1])glow(box(S,GC(c),cx,cy,z+s*.17,.26,.36,.03))}
  const hl=live(S,cube,0xffffff,x,y,z+.2,.32,.42,.02,true),hb=live(S,cube,0xffffff,x,y,z-.2,.32,.42,.02,true);
  movers.push(t=>{const c=cells[Math.floor(hash(Math.floor(t*1.3),7)*cells.length)];hl.position.set(c[0],c[1],z+.2);hb.position.set(c[0],c[1],z-.2);hl.visible=hb.visible=sin(t*8)>-.3});}
  const NC=[0xff4fd8,0x4fe8ff,0xb47bff,0x7dff9a];
  if(!lebKul()){for(let k=0;k<14;k++){const bx=(-52+k*8)*SX,bz=(-40-hash(k,1)*12)*SZ,h=10+hash(k,2)*20,gy=far(bx,bz,2),bw=4+hash(k,3)*2;box(S,0x262a50,bx,gy+h/2,bz,bw,h,4);
   for(let s=0;s<3;s++)glow(box(S,NC[(k+s)%4],bx,gy+h*(.35+s*.22),bz+2.05,bw*.9,.22,.05));glow(box(S,NC[k%4],bx,gy+h+.2,bz,bw*.6,.15,.15))}}
  edgeSpots(10,6).forEach(([a,b],k)=>neonPost(a,b,NC[k%4]))},
 7(){ // Kristalltal: Kochsalz-Gitter (Na+ violett, Cl- grün), Schneeberge, Kristalle am Weg
  plazaBlock(1.3);const x=PX,z=PZ,y=PY;
  if(!lebWZ()){cyl(S,0xe7eef7,x,y+.35,z,1.4,.7,1,8);cyl(S,0xcfd9e6,x,y+.75,z,1.1,.1,1,8);
  const g=lgroup(S,x,y+2.7,z);g.rotation.x=.35;
  for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(let k=-1;k<=1;k++){const na=(i+j+k+3)%2===0;orb(g,na?0x9b7bff:0x4fd16a,i*.78,j*.78,k*.78,na?.22:.34);
   if(i<1)beam(g,0xdfe6f0,[i*.78,j*.78,k*.78],[(i+1)*.78,j*.78,k*.78],.035,1,5);
   if(j<1)beam(g,0xdfe6f0,[i*.78,j*.78,k*.78],[i*.78,(j+1)*.78,k*.78],.035,1,5);
   if(k<1)beam(g,0xdfe6f0,[i*.78,j*.78,k*.78],[i*.78,j*.78,(k+1)*.78],.035,1,5)}
  spin(g,.25,'y');}
  if(!lebKul()){for(let k=0;k<8;k++){const sx=(-50+k*14)*SX,sz=(-44-hash(k,9)*12)*SZ,gy=far(sx,sz,3),r=10+hash(k,4)*6,h=14+hash(k,5)*10;cone(S,0x8a97a8,sx,gy,sz,r,h,9);cone(S,0xf4f8ff,sx,gy+h*.55,sz,r*.46,h*.46,9)}}
  for(const [cx,cz] of [[-38*SX,-28*SZ],[38*SX,-26*SZ],[-40*SX,20*SZ]])crystal(cx,far(cx,cz,0),cz,0xa9d4ff,3.2);
  const CC=[0xbfe0ff,0xd9c4ff,0xffffff,0xa8f0e0];edgeSpots(10,7).forEach(([a,b],k)=>crystal(a,H(a,b),b,CC[k%4],.8+hash(k,1)*.4))},
 8(){ // Voltaburg: Daniell-Element mit leuchtender Lampe, Burg mit Blitzableiter, Windräder, Kupferspulen
  plazaBlock();const x=PX,z=PZ,y=PY;
  if(!lebWZ()){box(S,0x6a5a4a,x,y+.3,z,3.8,.6,1.9);
  type(cyl(S,0x4a8fe0,x+1,y+1.4,z,.62,1.6,1,14),'glass');type(cyl(S,0xcfd8e0,x-1,y+1.4,z,.62,1.6,1,14),'glass');
  box(S,0xc8742c,x+1,y+2.1,z,.25,1.4,.06);box(S,0x9aa3ad,x-1,y+2.1,z,.25,1.4,.06);
  beam(S,0xf3f0e6,[x-.8,y+1.9,z+.25],[x-.3,y+2.7,z+.25],.09,1,6);beam(S,0xf3f0e6,[x-.3,y+2.7,z+.25],[x+.3,y+2.7,z+.25],.09,1,6);beam(S,0xf3f0e6,[x+.3,y+2.7,z+.25],[x+.8,y+1.9,z+.25],.09,1,6);
  beam(S,0x2a2a2a,[x-1,y+2.8,z],[x,y+3.6,z],.03,1,4);beam(S,0x2a2a2a,[x+1,y+2.8,z],[x,y+3.6,z],.03,1,4);
  cyl(S,0x6b6f78,x,y+3.75,z,.18,.3,1,10);const bulb=live(S,glowBall,0xfff2a0,x,y+4.15,z,.36,.42,.36,true);
  movers.push(t=>bulb.scale.setScalar(.36+.04*sin(t*3)));}
  if(!lebKul()){const cx=-22*SX,cz=-50*SZ,gy=far(cx,cz,0)+2;cone(S,0x6f7a5a,cx,gy-6,cz,22,9,10);
  box(S,0x8a8478,cx,gy+3+2,cz,16,4,8);
  for(const [u,v,h] of [[-8,-4,10],[8,-4,10],[-8,4,8],[8,4,8],[0,0,14]]){cyl(S,0x958f82,cx+u,gy+3+h/2,cz+v,2,h,1,10);cone(S,0x3a4a8a,cx+u,gy+3+h,cz+v,2.5,3.2,10)}
  cyl(S,0xc8742c,cx,gy+20.5,cz,.08,3.5,1,4);
  const bolt=live(S,cube,0xf0f4ff,cx+.5,gy+27,cz,.25,8,.25,true);movers.push(t=>{const n=Math.floor(t*6);bolt.visible=hash(n,3)>.93;bolt.rotation.z=.25*sin(n)});
  for(const [tx,tz] of [[22*SX,-46*SZ],[34*SX,-38*SZ],[44*SX,-26*SZ]]){const ty=far(tx,tz,0);cyl(S,0xf4f4f4,tx,ty+5,tz,.35,10,.6,10);box(S,0xe8e8e8,tx,ty+10,tz+.5,.6,.6,1.2);
   const r=lgroup(S,tx,ty+10,tz+1.15);for(let k=0;k<3;k++){const a=group(r,0,0,0);a.rotation.z=k*TAU/3;box(a,0xffffff,0,2.1,0,.35,4.2,.1)}spin(r,1.2+hash(tx,1)*.5)}}
  for(const [a,b] of edgeSpots(9,8))coil(a,b)},
 9(){ // Wolkenfels: Wassermolekül, schwebende Felsinseln, ziehende Wolken, Heißluftballon, Wetterfahnen
  plazaBlock(1.2);const x=PX,z=PZ,y=PY;
  if(!lebWZ()){cyl(S,0xdfe6ee,x,y+.5,z,.9,1,1,10);cyl(S,0xc9d2dc,x,y+1.05,z,1.1,.12,1,10);
  const g=lgroup(S,x,y+3,z),hx=1.15,hy=-.89;orb(g,0xe8403a,0,0,0,.78);
  for(const s of [-1,1]){beam(g,0xdcdcdc,[0,0,0],[s*hx,hy,0],.1,1,8);orb(g,0xf5f5f5,s*hx,hy,0,.46)}
  spin(g,.35,'y');}
  if(!lebKul()){for(let k=0;k<6;k++){const a=-2.4+k*.9,d=(48+hash(k,1)*10)*SX,ix=sin(a)*d,iz=-cos(a)*d,iy=12+hash(k,2)*10,r=4+hash(k,3)*4;
   const isl=lgroup(S,ix,iy,iz);cyl(isl,0x7a6450,0,-r*.5,0,r/6,r,6,9);cyl(isl,0x6fbf4a,0,.08,0,r*1.02,.3,1,9);
   for(let m=0;m<3;m++)cone(isl,0x3f8f4a,(hash(k,m)-.5)*r,.2,(hash(m,k)-.5)*r,.7,2.2,6);
   const ph=hash(k,4)*TAU;movers.push(t=>isl.position.y=iy+.6*sin(t*.4+ph))}
  for(let k=0;k<7;k++){const cl=lgroup(S,0,16+hash(k,6)*8,0),d=(42+hash(k,7)*14)*SX,ph=k*.9;
   for(let m=0;m<5;m++)live(cl,glowBall,0xffffff,(m-2)*2.2,hash(k,m)*1.2,hash(m,k)*1.5,2.2+hash(m,k+1)*1.2,1.5,1.8,true,.85);
   movers.push(t=>{const a=ph+t*.012;cl.position.x=sin(a)*d;cl.position.z=-cos(a)*d;cl.rotation.y=-a})}
  const bal=lgroup(S,0,0,0);live(bal,glowBall,0xff7a3a,0,1.6,0,1.6,1.9,1.6);live(bal,glowBall,0xffd84a,0,1.6,0,1.62,.5,1.62);live(bal,cube,0x8a5a36,0,-.6,0,.6,.45,.6);
  movers.push(t=>{const a=t*.02;bal.position.set(sin(a)*30*SX,18+1.5*sin(t*.3),-cos(a)*30*SX)});}
  for(const [a,b] of edgeSpots(8,9))vane(a,b)},
 10(){ // Sauerbrunn: Brunnen mit Rotkohl-Farbwechsel (sauer rot bis alkalisch gelb), Kurhaus, dampfende Quellen, Flaschen
  plazaBlock(1.5);const x=PX,z=PZ,y=PY;
  if(!lebWZ()){cyl(S,0xd8d2c4,x,y+.3,z,2,.6,1,18);cyl(S,0xcfc8b8,x,y+1.1,z,.28,1.6,1,10);cyl(S,0xd8d2c4,x,y+1.95,z,.85,.25,1.35,14);
  const wm=new T.MeshStandardMaterial({color:0xd6336c,roughness:.2,emissive:0x000000}),wat=place(S,new T.Mesh(cyls['1_18']??=new T.CylinderGeometry(1,1,1,18),wm),x,y+.56,z);wat.scale.set(1.85,.1,1.85);wat.userData.moving=true;
  const top=place(S,new T.Mesh(coneG,wm),x,y+2.4,z);top.scale.set(.25,.8,.25);top.userData.moving=true;
  const drops=[];for(let k=0;k<10;k++){const d=place(S,new T.Mesh(glowBall,wm),x,y,z);d.scale.setScalar(.1);d.userData.moving=true;drops.push(d)}
  const PH=[0xd6336c,0x9c3fbf,0x3f6fd6,0x3fb56b,0xe8d23a].map(c=>new T.Color(c)),tmp=new T.Color();
  movers.push(t=>{const n=PH.length,f=((t*.15)%n+n)%n,i=Math.floor(f)%n;tmp.lerpColors(PH[i],PH[(i+1)%PH.length],smooth(f-i));wm.color.copy(tmp);wm.emissive.copy(tmp).multiplyScalar(.35);
   drops.forEach((d,k)=>{const q=(t*.7+k/10)%1,a=k*TAU/10;d.position.set(x+cos(a)*(.4+1.1*q),y+2.3+1.2*q-2.6*q*q,z+sin(a)*(.4+1.1*q))})});}
  if(!lebKul()){if(!MAP.k3){const kx=4,kz=-42,ky=far(kx,kz,0);box(S,0xf3ead6,kx,ky+3.5,kz,22,7,7);box(S,0xb8604a,kx,ky+7.4,kz,23,.8,8);orb(S,0x6f9fb0,kx,ky+8,kz,3.4,3,3.4);
  for(let k=0;k<9;k++)cyl(S,0xffffff,kx-9+k*2.25,ky+2.5,kz+3.8,.3,5,1,10)}
  else for(let k=0;k<9;k++){const sx=-64+k*16,sz=-BZ-16-hash(k,8)*10,gy=far(sx,sz,2);orb(S,[0x6f9a5a,0x5f8a4c,0x7fa866][k%3],sx,gy,sz,12+hash(k,2)*6,5+hash(k,3)*4,9)}}
  for(const [sx,sz] of (MAP.k3?[[-BX-10,-BZ+6],[-BX-8,BZ-10],[BX+10,-BZ+8]]:[[-30,-34],[-40,-20],[36,-32]])){const sy=far(sx,sz,0);cyl(S,0xbfb6a6,sx,sy+.2,sz,4,.6,1,16);type(cyl(S,0x6fd6d0,sx,sy+.5,sz,3.6,.1,1,16),'glass');puffs(sx,sy+.8,sz,0xffffff,6,6,1.8,.07,[.2,.1])}
  for(const [a,b] of edgeSpots(9,10))bottles(a,b)},
 11(){ // Kettenstadt: Kohlenstoffkette (Hexan-Zickzack), Raffinerie mit Fackel und Rauch, Fässer
  plazaBlock(1.3);const x=PX,z=PZ,y=PY;
  if(!lebWZ()){cyl(S,0x8a8478,x,y+.4,z,1.3,.8,1,8);cyl(S,0x6b6f78,x,y+1.4,z,.16,1.6,1,8);
  const g=lgroup(S,x,y+2.9,z),C=[];
  for(let k=0;k<6;k++){const cx=(k-2.5)*.85,cy=k%2?.32:-.32;C.push([cx,cy]);orb(g,0x2b2b2b,cx,cy,0,.36);
   const s=k%2?1:-1;for(const v of [-1,1]){beam(g,0xbfbfbf,[cx,cy,0],[cx,cy+s*.55,v*.55],.05,1,5);orb(g,0xf5f5f5,cx,cy+s*.55,v*.55,.2)}
   if(k===0||k===5){const e=k?1:-1;beam(g,0xbfbfbf,[cx,cy,0],[cx+e*.7,cy,0],.05,1,5);orb(g,0xf5f5f5,cx+e*.7,cy,0,.2)}}
  for(let k=0;k<5;k++)beam(g,0x9a9a9a,[...C[k],0],[...C[k+1],0],.09,1,6);
  spin(g,.3,'y');}
  if(!lebKul()){const rx=14*SX,rz=-46*SZ,ry=far(rx,rz,0);
  for(const [u,v,r,h] of [[-10,0,4,4],[-3,4,3.5,3.5],[10,2,4.5,4]]){cyl(S,0xe9e9e4,rx+u,ry+h/2,rz+v,r,h,1,18);cyl(S,0xcfcfc8,rx+u,ry+h+.15,rz+v,r*1.02,.3,1,18)}
  for(const [u,v,h] of [[2,-2,18],[5,-3,14]]){cyl(S,0x9aa0a8,rx+u,ry+h/2,rz+v,1,h,1,12);for(let k=1;k<5;k++)ring(S,0x6b6f78,rx+u,ry+k*h/5,rz+v,1.05,.12).rotation.x=Math.PI/2}
  cyl(S,0x7a6a5a,rx-6,ry+11,rz-4,.7,22,.7,10);flame(S,rx-6,ry+22.2,rz-4,3.2);puffs(rx+5,ry+14.5,rz-3,0x4a4640,7,12,2.6,.05,[.6,.2]);
  beam(S,0x8a8f96,[rx-10,ry+3,rz],[rx+2,ry+8,rz-2],.3,1,8);beam(S,0x8a8f96,[rx+10,ry+3,rz+2],[rx+5,ry+6,rz-3],.3,1,8);}
  for(const [a,b] of edgeSpots(10,11)){obstacles.push([a,b,.55]);if(umgBytes.oelfass_kettenstadt){umg('oelfass_kettenstadt',a-.3,b);umg('oelfass_kettenstadt',a+.3,b+.1);if(hash(a*4|0,b*4|0)>.5)umg('oelfass_kettenstadt',a,b+.6);continue}barrel(a-.3,b,0x2f4a6a);barrel(a+.3,b+.1,0x8a2f2a);if(hash(a*4|0,b*4|0)>.5)barrel(a,b+.6,0x3a3f45,1)}}
};
(WORLD_LOOK[W]||(()=>{}))();
umgOrtsbild();umgZaun();umgUfer(); // Astras Umgebungsmodelle (umgebung.js)
if(W>=3)lebStart(); // Tiere, Wolken und Effekte (leben.js)
if(MAP.deco)MAP.deco(); // eigene Karte: Wohnhaus, Alltagsorte usw. (karten.js)
