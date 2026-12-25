// ===== Leute gehen umher und setzen sich auf Bänke (alle Welten) =====
// Eingesetzt von build_welt.py (Welten 3 bis 11) und einbau_welt12.py (Kolbenhausen, Salzhafen).
// Bewegungen Walk und Sit von Astra (PR 44): a.pose 3 = Gehen, 4 = Sitzen; a.blick = Blickrichtung dabei.
// Wer in der Geschichte einen festen Platz hat, bleibt stehen: Trainer, Busfahrer, Prof. Kolbe, Hanne, Arenawächter.
const LEUTE_FEST=/^(tr_|bus|prof$|hanne$|guard$)/,LEUTE_R=5.5,leuteBaenke=[],leuteGeher=[];
const leuteFrei=(x,z,r=.3)=>valid(x,z)&&[0,1,2,3,4,5,6,7].every(k=>valid(x+Math.cos(k*.785)*r,z+Math.sin(k*.785)*r));
function leuteLinie(x0,z0,x1,z1){const n=Math.ceil(hypot(x1-x0,z1-z0)/.25);for(let k=1;k<=n;k++)if(!leuteFrei(x0+(x1-x0)*k/n,z0+(z1-z0)*k/n))return false;return true}
// Ohne das eigene Hindernis prüfen
function leuteOhne(p,f){const r=p.block[2];p.block[2]=0;const e=f();p.block[2]=r;return e}
for(const a of actors){
 if(a.kind!=='npc'||LEUTE_FEST.test(a.id))continue;
 const shin=a.g.getObjectByName('ShinR'),boot=a.g.getObjectByName('BootR');if(!shin||!boot)continue; // einfache Ersatzfigur
 const block=obstacles.find(o=>o[0]===a.x&&o[1]===a.z&&o[2]===.42),sch=S.children.find(o=>o.userData.shade&&o.position.x===a.x&&o.position.z===a.z);if(!block||!sch)continue;
 a.g.updateMatrixWorld(true);const s=shin.getWorldScale(new T.Vector3()).x;
 // Gehtempo passend zur Beinlänge, damit die Füße nicht rutschen
 leuteGeher.push({a,block,sch,s,v:1.112*s*(hypot(shin.position.y,shin.position.z)+hypot(boot.position.y,boot.position.z)),hx:a.x,hz:a.z,top:a.top,warte:1+Math.random()*7,ziel:null,bank:null,sitz:0})}
// Bänke: höchstens fünf, jeweils in Sichtweite von jemandem, auf ebenem, freiem Boden, sodass ringsum Platz bleibt
const leuteBankModell=typeof lebBau==='function'?(lebBytes.bank=umgBytes.bank,lebBau):(leb12Bytes.bank=umg12Bytes.bank,leb12Bau);
for(const p of leuteGeher){
 if(leuteBaenke.length>=5)break;
 if(leuteBaenke.some(b=>hypot(b.x-p.hx,b.z-p.hz)<LEUTE_R))continue;
 suche:for(const r of [3,3.8,4.6])for(let k=0;k<16;k++){
  const w=k*TAU/16+.2,x=p.hx+Math.sin(w)*r,z=p.hz+Math.cos(w)*r,rot=w+Math.PI,y=ground(x,z);
  if(y<.05||!leuteFrei(x,z,1.5)||!leuteFrei(x,z,.8)||actors.some(a=>hypot(a.x-x,a.z-z)<2.2))continue;
  if([0,1.57,3.14,4.71].some(q=>Math.abs(ground(x+Math.cos(q)*.8,z+Math.sin(q)*.8)-y)>.12))continue;
  if(typeof ENCS!=='undefined'&&ENCS.has(tile(TXI(x),TZI(z))))continue; // nicht ins hohe Gras der Stoffmon
  const vx=x+Math.sin(rot)*.85,vz=z+Math.cos(rot)*.85;
  if(!leuteOhne(p,()=>leuteLinie(p.hx,p.hz,vx,vz)))continue;
  if(!leuteBankModell('bank',x,y-.02,z,p.s,rot))break suche;
  obstacles.push([x,z,.5]);leuteBaenke.push({x,z,rot,vx,vz,wer:null});break suche}}
function leuteZiel(p){
 const a=p.a;
 if(Math.random()<.5)for(const b of leuteBaenke)if(!b.wer&&hypot(b.x-p.hx,b.z-p.hz)<LEUTE_R+1&&leuteLinie(a.x,a.z,b.vx,b.vz)){b.wer=p;p.bank=b;return [b.vx,b.vz]}
 for(let n=0;n<14;n++){
  const w=Math.random()*TAU,r=n>11?0:Math.sqrt(Math.random())*LEUTE_R,x=p.hx+Math.sin(w)*r,z=p.hz+Math.cos(w)*r;
  if(hypot(x-a.x,z-a.z)>1.5&&!actors.some(o=>o!==a&&hypot(o.x-x,o.z-z)<1.3)&&leuteLinie(a.x,a.z,x,z))return [x,z]}
 return null}
function leuteSetze(p,x,z){const a=p.a;a.x=p.block[0]=x;a.z=p.block[1]=z;a.y=ground(x,z);a.g.position.set(x,a.y,z);drop(p.sch,x,z)}
function leuteSchritt(dt){
 if(dt<=0)return;
 for(const p of leuteGeher){
  const a=p.a,d=dist(a);
  // Läuft der Forscher von selbst zu einem Ziel, ist ihm niemand im Weg; danach erst wieder fest, wenn er nicht darin steht
  p.block[2]=target&&target!==a?0:d>.6?.42:p.block[2];
  if(d>=27)continue;
  const halt=target===a||d<(p.halt?4:3.2);p.halt=halt;
  if(a.pose===4){
   const b=p.bank;p.warte-=dt;
   const auf=p.warte<=0&&!halt,alt=p.sitz;p.sitz=clamp(p.sitz+(auf?-dt:dt)/.7,0,1);
   if(p.sitz!==alt){const q=smooth(p.sitz),t=.17*p.s+.04;leuteSetze(p,mix(b.vx,b.x+Math.sin(b.rot)*t,q),mix(b.vz,b.z+Math.cos(b.rot)*t,q));a.top=p.top-.55*q}
   if(auf&&p.sitz===0){a.pose=0;a.blick=null;a.dir=b.rot;b.wer=p.bank=null;p.warte=.6+Math.random()*2}
   continue}
  if(halt){a.pose=0;a.blick=null;continue}
  if(!p.ziel){p.warte-=dt;if(p.warte<=0){p.warte=1.5+Math.random()*3;p.ziel=leuteOhne(p,()=>leuteZiel(p))}if(!p.ziel)continue}
  const dx=p.ziel[0]-a.x,dz=p.ziel[1]-a.z,l=hypot(dx,dz);
  if(l<.06){
   p.ziel=null;
   if(p.bank){a.pose=4;a.blick=p.bank.rot;p.sitz=0;p.warte=14+Math.random()*20}
   else{a.pose=0;a.blick=null;p.warte=3+Math.random()*8}
   continue}
  a.dir=a.blick=Math.atan2(dx,dz);a.pose=3;
  const w=a.blick-a.g.rotation.y;if(Math.cos(w)<.5)continue; // erst umdrehen, dann losgehen
  const k=Math.min(l,p.v*dt)/l,x=a.x+dx*k,z=a.z+dz*k;
  if(leuteOhne(p,()=>valid(x,z)))leuteSetze(p,x,z);
  else{p.ziel=null;a.pose=0;a.blick=null;p.warte=1+Math.random()*2;if(p.bank)p.bank.wer=p.bank=null}}}
if(/dbg/.test(location.search))window.LEUTE={geher:leuteGeher,baenke:leuteBaenke,schritt:leuteSchritt,frei:leuteFrei};
