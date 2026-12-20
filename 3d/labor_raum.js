// ---------- Laborraum: Ist ein Laborfenster offen, steht man drinnen im Labor statt vor dem Haus ----------
// Eigener kleiner 3D-Raum (eigene Szene und Kamera), wird nur gezeigt, solange Labor, Alltagsprobe oder Laborheft offen sind.
// Ist Astras Modell models/laborraum.glb da, wird es genommen (Akzentleisten in der Weltfarbe, Laborname auf der Tafel);
// sonst baut der Code den Raum aus Grundformen.
const LAB_SCR=/^(lab([3-9]|1[01])|aprobe3d|heft3d)$/;
const labRaum=(()=>{
 let LS=null,LC=null,flame=null,bubbles=[],on=false,roomBytes=null;
 fetch('./models/laborraum.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{roomBytes=b}).catch(()=>{});
 const WCOL={3:0xc2410c,4:0xb91c1c,5:0x8a5a2b,6:0x7e22ce,7:0x0e7490,8:0xa16207,9:0x0369a1,10:0x15803d,11:0x475569}[W]||0x1d4ed8;
 const hex='#'+WCOL.toString(16).padStart(6,'0');
 function tex(w,h,draw,rx=1,ry=1){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);if('colorSpace' in t)t.colorSpace=T.SRGBColorSpace;return t}
 const mat=(c,o={})=>new T.MeshLambertMaterial(Object.assign({color:c},o));
 function box(g,w,h,d,m,x,y,z){const o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(x,y,z);g.add(o);return o}
 function cyl(g,r1,r2,h,m,x,y,z,s=20){const o=new T.Mesh(new T.CylinderGeometry(r1,r2,h,s),m);o.position.set(x,y,z);g.add(o);return o}
 // Tafel mit dem Namen des Labors
 function boardText(g,z){
  const name=(B.labLabel()||'Labor').replace(/^[^A-Za-zÄÖÜäöü]+/,''),wn=(typeof WORLD_NAMES!=='undefined'&&WORLD_NAMES[W])||'';
  box(g,3.4,1.3,.02,mat(0xffffff,{map:tex(680,260,(x,w,h)=>{x.fillStyle='#24453a';x.fillRect(0,0,w,h);x.fillStyle='#fff';x.textAlign='center';x.font='bold 64px sans-serif';x.fillText(name,w/2,100);x.font='30px sans-serif';x.fillStyle='#ffe27a';x.fillText(wn,w/2,150);x.fillStyle='#dfe9e4';x.font='26px sans-serif';x.fillText('Sicherheit · Vermutung · Versuch · Beobachtung · Deutung',w/2,215)})}),0,2.05,z);}
 function astraRoom(g){
  makeResearcher(roomBytes,g,1);
  // Akzentleisten in der Weltfarbe einfärben (Farbe steckt in den Eckpunkten)
  const c=[16,8,0].map(k=>(WCOL>>k&255)/255);
  g.traverse(o=>{if(o.name==='Accent'&&o.geometry){const a=o.geometry.attributes.pigment;for(let i=0;i<a.count;i++)a.setXYZ(i,...c);a.needsUpdate=true}});
  boardText(g,-4.855);
 }
 function build(){
  LS=new T.Scene();LS.background=new T.Color(0xf3ede2);
  LC=new T.PerspectiveCamera(58,1,.05,60);LC.position.set(0,1.75,4.2);LC.lookAt(0,1.15,-2);
  LS.add(new T.HemisphereLight(0xffffff,0xb9a68e,2.2));
  const sun=new T.DirectionalLight(0xfff4e0,1.6);sun.position.set(-4,6,3);LS.add(sun);
  const g=new T.Group();LS.add(g);
  if(roomBytes){try{astraRoom(g);return}catch(e){console.warn('laborraum.glb',e);g.clear()}}
  // Boden, Decke, Wände (unten Fliesen, Streifen in der Weltfarbe, oben Putz)
  const floor=new T.Mesh(new T.PlaneGeometry(14,12),mat(0xffffff,{map:tex(128,128,(x,w)=>{x.fillStyle='#d9d4cc';x.fillRect(0,0,w,w);x.fillStyle='#c9c2b8';x.fillRect(0,0,64,64);x.fillRect(64,64,64,64)},7,6)}));
  floor.rotation.x=-Math.PI/2;g.add(floor);
  const ceil=new T.Mesh(new T.PlaneGeometry(14,12),new T.MeshBasicMaterial({color:0xe9e5dd}));ceil.rotation.x=Math.PI/2;ceil.position.y=3.4;g.add(ceil);
  for(const x of[-2.5,2.5])for(const z of[-3,0.5])box(g,1.6,.04,.5,new T.MeshBasicMaterial({color:0xfffbea}),x,3.38,z);
  const wallTex=r=>tex(256,256,(x,w,h)=>{x.fillStyle='#efe6d6';x.fillRect(0,0,w,h);const t=h*.62;x.fillStyle='#fbf8f2';x.fillRect(0,t,w,h-t);x.strokeStyle='#ddd3c3';x.lineWidth=2;for(let i=0;i<=w;i+=32){x.beginPath();x.moveTo(i,t);x.lineTo(i,h);x.stroke()}for(let j=t;j<=h;j+=32){x.beginPath();x.moveTo(0,j);x.lineTo(w,j);x.stroke()}x.fillStyle=hex;x.fillRect(0,t-10,w,10)},r,1);
  const wall=(w,x,z,ry)=>{const m=new T.Mesh(new T.PlaneGeometry(w,3.4),mat(0xffffff,{map:wallTex(w/3.4)}));m.position.set(x,1.7,z);m.rotation.y=ry;g.add(m)};
  wall(12,0,-5,0);wall(10,-6,0,Math.PI/2);wall(10,6,0,-Math.PI/2);
  // Tafel mit dem Namen des Labors
  box(g,3.6,1.5,.08,mat(0x7a5a3a),0,2.05,-4.96);
  boardText(g,-4.88);
  // Abzug hinten rechts: Schrank mit Glasscheibe und Licht
  const hood=new T.Group();hood.position.set(4.2,0,-4.4);g.add(hood);
  box(hood,2.2,.95,1,mat(0xe9edf2),0,.475,0);box(hood,2.2,.06,1,mat(0x3c4552),0,.98,0);
  box(hood,2.2,1.6,.08,mat(0xd5dbe3),0,1.8,-.46);box(hood,.08,1.6,1,mat(0xd5dbe3),-1.06,1.8,0);box(hood,.08,1.6,1,mat(0xd5dbe3),1.06,1.8,0);box(hood,2.2,.5,1,mat(0xc4ccd6),0,2.85,0);
  box(hood,2.04,.9,.03,new T.MeshLambertMaterial({color:0xcfe9ff,transparent:true,opacity:.35}),0,1.75,.46);
  box(hood,1.6,.04,.4,new T.MeshBasicMaterial({color:0xfffbe0}),0,2.58,0);
  cyl(hood,.12,.12,.35,mat(0xffffff,{transparent:true,opacity:.6}),-.4,1.18,0);cyl(hood,.1,.1,.2,mat(0x9be3b0),-.4,1.11,0);
  // Regal mit Flaschen an der linken Wand
  const shelf=new T.Group();shelf.position.set(-5.75,0,-1.5);g.add(shelf);
  for(const y of[.9,1.5,2.1])box(shelf,.45,.05,3,mat(0x9b6b3f),0,y,0);
  box(shelf,.45,1.9,.06,mat(0x8a5c34),0,1.3,-1.5);box(shelf,.45,1.9,.06,mat(0x8a5c34),0,1.3,1.5);
  const COLS=[0x8fd3ff,0xffd23f,0x9be3b0,0xff8a8a,0xc9a0ff,0xffb25a,0xffffff];
  [.9,1.5,2.1].forEach((y,r)=>{for(let i=0;i<7;i++){const c=COLS[(i+r*3)%7],h=.22+((i*7+r)%3)*.06;cyl(shelf,.07,.08,h,mat(c),.05,y+.025+h/2,-1.2+i*.4,12);cyl(shelf,.035,.035,.06,mat(0x3c4552),.05,y+.025+h+.03,-1.2+i*.4,8)}});
  // Fenster links vorne
  box(g,.06,1.3,1.8,mat(0xffffff),-5.97,2,2);box(g,.04,1.14,1.64,new T.MeshBasicMaterial({color:0xbfe3ff}),-5.95,2,2);box(g,.06,1.14,.05,mat(0xffffff),-5.93,2,2);
  // Sicherheitsecke an der rechten Wand: Feuerlöscher, Augendusche, Erste Hilfe, Periodensystem
  cyl(g,.13,.13,.6,mat(0xd92b2b),5.75,.45,1.2);cyl(g,.05,.05,.12,mat(0x222222),5.75,.81,1.2);
  box(g,.04,.5,.5,mat(0xffffff,{map:tex(64,64,(x,w)=>{x.fillStyle='#1f9d55';x.fillRect(0,0,w,w);x.fillStyle='#fff';x.fillRect(26,10,12,44);x.fillRect(10,26,44,12)})}),5.97,1.9,1.2);
  box(g,.04,1.1,1.8,mat(0xffffff,{map:tex(360,220,(x,w,h)=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);const P=['#ffb25a','#ffd23f','#9be3b0','#8fd3ff','#c9a0ff','#ff8a8a'];for(let r=0;r<7;r++)for(let c=0;c<18;c++){if(r===0&&c>0&&c<17)continue;if((r===1||r===2)&&c>1&&c<12)continue;x.fillStyle=P[(c+r)%6];x.fillRect(4+c*19.6,8+r*29,17,26)}})}),5.97,2,-1.6);
  // Laborbank in der Mitte mit Brenner, Becherglas, Kolben, Reagenzgläsern und Waage
  const bench=new T.Group();bench.position.set(0,0,-.6);g.add(bench);
  box(bench,4.4,.85,1.4,mat(0xf2f2ee),0,.425,0);box(bench,4.6,.08,1.6,mat(0x6d7a88),0,.89,0);
  for(const x of[-1.6,-.55,.55,1.6])box(bench,.9,.6,.02,mat(0xe2e4e6),x,.45,.71);
  cyl(bench,.12,.16,.06,mat(0x3c4552),-1.4,.96,.1);cyl(bench,.03,.03,.32,mat(0x8a99ad),-1.4,1.15,.1);
  flame=new T.Mesh(new T.ConeGeometry(.05,.22,12),new T.MeshBasicMaterial({color:0x5aa0ff,transparent:true,opacity:.85}));flame.position.set(-1.4,1.42,.1);bench.add(flame);
  const glass=new T.MeshLambertMaterial({color:0xffffff,transparent:true,opacity:.35});
  cyl(bench,.16,.16,.32,glass,-.6,1.09,.2);cyl(bench,.15,.15,.2,mat(WCOL,{transparent:true,opacity:.75}),-.6,1.04,.2);
  for(let i=0;i<6;i++){const b=new T.Mesh(new T.SphereGeometry(.018,8,6),new T.MeshBasicMaterial({color:0xffffff}));b.position.set(-.6+(i%3-1)*.06,1,.2+(i>2?.05:-.05));b.userData.p=i/6;bench.add(b);bubbles.push(b)}
  const fl=new T.Mesh(new T.SphereGeometry(.17,20,14),glass);fl.position.set(.3,1.12,.1);bench.add(fl);cyl(bench,.05,.05,.25,glass,.3,1.38,.1);
  const flq=new T.Mesh(new T.SphereGeometry(.15,20,14,0,Math.PI*2,Math.PI/2,Math.PI/2),mat(0xffd23f,{transparent:true,opacity:.8}));flq.position.set(.3,1.1,.1);bench.add(flq);
  box(bench,.6,.05,.18,mat(0x9b6b3f),1.2,1.06,.3);for(let i=0;i<5;i++){cyl(bench,.03,.03,.3,glass,.96+i*.12,1.16,.3,10);cyl(bench,.026,.026,.1,mat(COLS[i]),.96+i*.12,1.06,.3,10)}
  box(bench,.45,.12,.35,mat(0xe9edf2),1.6,.99,-.25);box(bench,.3,.02,.3,mat(0xc4ccd6),1.6,1.06,-.25);box(bench,.22,.06,.02,mat(0x123344),1.6,.99,-.07);
  // Hocker
  for(const x of[-1.5,0,1.5]){cyl(g,.22,.22,.06,mat(0x3c4552),x,.7,.75);cyl(g,.04,.04,.7,mat(0x8a99ad),x,.35,.75)}
  // Bank vorne (unterer Bildrand)
  box(g,6,.9,1,mat(0xf2f2ee),0,.45,3);box(g,6.2,.08,1.2,mat(0x9b6b3f),0,.92,3);
 }
 function fit(){LC.aspect=camera.aspect;LC.updateProjectionMatrix()}
 return function(bz,dt){
  let want=false;
  if(bz)try{want=LAB_SCR.test(B.screen()||'')}catch(e){}
  if(!want){if(on){on=false;shown=0;$('tags').style.visibility=''}return false}
  try{
   if(!LS)build();
   if(!on){on=true;$('tags').style.visibility='hidden'}
   fit();
   const t=performance.now()/1000;
   if(flame)flame.scale.set(1,.9+.15*Math.sin(t*23)+.05*Math.sin(t*41),1);
   for(const b of bubbles){b.userData.p=(b.userData.p+dt*.5)%1;b.position.y=.96+b.userData.p*.17}
   R.render(LS,LC);
  }catch(e){console.warn('Laborraum',e);return false}
  return true}
})();
