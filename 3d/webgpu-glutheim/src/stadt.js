// Stadt: ein Material fuer alle Bauteile (24 Oberflaechen aus dem Texturstapel), Fensterglas mit Zimmern dahinter, Feuer, Brunnenwasser, Laternen, Fahnen
import * as T from 'three/webgpu';
import {Fn,If,texture,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,cross,sign,smoothstep,clamp,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,positionWorld,normalWorldGeometry,struct,abs,floor,fract,sin,pow,reflect,exp,step,select,hash,positionLocal,cameraProjectionMatrix,modelWorldMatrix,length} from 'three/tsl';
import {W,U,lade,schein} from './welt.js';
import {S,nPack,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen,zerlegen} from './netze.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {schattenDazu} from './scan.js';
import {LAMPE,schalenLicht} from './gelaende.js';
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Stadt'),L=n=>NAMEN.indexOf(n);
export const stadt={wechsel:{}};   // wechsel[kapitel]={vor:[…],nach:[…]}: Dinge, die sich nach einem Kapitel (k1 bis k5) aendern
export function wechselDazu(n,...l){const t=/^(vor|nach)_(k\d)s?$/.exec(n);if(t)((stadt.wechsel[t[2]]??={vor:[],nach:[]})[t[1]]).push(...l)}
export function wechselSetzen(id,fertig){const w=stadt.wechsel[id];if(w){for(const m of w.vor)m.visible=!fertig;for(const m of w.nach)m.visible=fertig}}
// Zimmer hinter der Scheibe: Strahl gegen eine Kiste, einfache Waende, warmes Licht von oben
const zimmer=Fn(([q,vt,z,an])=>{ // q = Ort auf der Fassade (m), vt = Blick im Fensterraum (x rechts, y hoch, z hinein)
 const g=vec3(2.3,2.45,2.6),p=vec3(fract(q.x.div(g.x)).mul(g.x),fract(q.y.div(g.y)).mul(g.y),0).toVar(),d=vt.toVar();
 const tx=select(d.x.greaterThan(0),g.x.sub(p.x),p.x.negate()).div(d.x),ty=select(d.y.greaterThan(0),g.y.sub(p.y),p.y.negate()).div(d.y),tz=g.z.div(d.z.max(.05)),t=min(abs(tx),min(abs(ty),tz)).toVar(),h=p.add(d.mul(t)).toVar();
 const wand=select(tz.lessThanEqual(t.add(.001)),vec3(.62,.46,.30),select(abs(ty).lessThanEqual(t.add(.001)),select(d.y.greaterThan(0),vec3(.42,.32,.22),vec3(.22,.13,.07)),vec3(.50,.38,.26))).toVar();
 // Regal / Bilder an der Rueckwand
 const r=step(.62,hash(floor(h.xy.mul(vec2(2.6,1.9))).dot(vec2(17,91)).add(z.mul(977)))).mul(step(tz,t.add(.001)));wand.mulAssign(mix(1,.45,r));
 const l=vec3(g.x.mul(.5),g.y.mul(.72),g.z.mul(.55)).sub(h),E=float(1).div(dot(l,l).add(.35));
 return wand.mul(U.himmel.mul(vec3(.17,.27,.52)).mul(exp(h.z.mul(-.55))).add(E.mul(an).add(.012)));   // am Tag faellt Himmelslicht durch das Fenster hinein
});
function material(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),P=positionWorld,ton=attribute('ton','vec4'),inf=attribute('info','vec4');
 const vT=varying(ton,'vTon'),vI=varying(inf,'vInfo');
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),s=float(1).div(S.meter.element(i)).toVar(),dx=dFdx(q).toVar(),dy=dFdy(q).toVar(),px=dFdx(P).toVar(),py=dFdy(P).toVar();
  const u=q.mul(s),gx=dx.mul(s),gy=dy.mul(s),A=S.a.sample(u).depth(i).grad(gx,gy).toVar(),nn=nPack(S.n.sample(u).depth(i).grad(gx,gy),1.25).toVar();
  const N=normalize(normalWorldGeometry).toVar(),det=dx.x.mul(dy.y).sub(dx.y.mul(dy.x)).toVar(),sg=sign(det).toVar();
  const t0=px.mul(dy.y).sub(py.mul(dx.y)).mul(sg).add(vec3(1e-7,0,0)).toVar(),T_=normalize(t0.sub(N.mul(dot(N,t0)))).toVar(),b0=py.mul(dx.x).sub(px.mul(dy.x)).mul(sg).add(vec3(0,1e-7,0)).toVar(),B=normalize(b0.sub(N.mul(dot(N,b0)))).toVar(); // B zeigt im Bild nach unten
  const n=normalize(T_.mul(nn.x).sub(B.mul(nn.y)).add(N.mul(nn.z))).toVar(),c=A.rgb.mul(vT.rgb).mul(2).toVar(),r=A.a.toVar(),em=vec3(0).toVar(),ao=vT.a.toVar(),V=normalize(P.sub(cameraPosition)).toVar();
  // Alterung: grosse Flecken, Schmutz in Ecken, Moos auf Daechern, Algen und Naesse am Wasser
  const qf=vec2(P.x.add(P.z).mul(.71),P.y.add(P.x.sub(P.z).mul(.35))),g=S.r.sample(qf.mul(1/37)).toVar(),f=S.r.sample(qf.mul(1/9)).toVar(),holz=i.greaterThanEqual(L('balken')).and(i.lessThanEqual(L('planken_grau')));
  c.mulAssign(mix(.80,1.20,g.r.mul(.6).add(f.g.mul(.4))));const ecke=smoothstep(.62,.18,ao.add(f.b.sub(.5).mul(.25)));c.mulAssign(mix(vec3(1),vec3(.60,.52,.42),ecke.mul(.75)));
  const dachS=step(L('pfannen')-.5,i.toFloat()).mul(step(i.toFloat(),L('schindel')+.5)),moos=dachS.mul(smoothstep(.52,.74,g.g.mul(.6).add(f.r.mul(.4)))).mul(smoothstep(.2,.6,N.y));c.assign(mix(c,c.mul(vec3(.62,.80,.36)).add(vec3(.006,.012,.002)),moos.mul(.7)));
  const nassO=U.nass.mul(smoothstep(.55,.95,N.y)).mul(smoothstep(.35,.75,g.b.mul(.5).add(f.a.mul(.5)))).mul(float(1).sub(dachS.mul(.6)));const na=nassO.toVar();c.mulAssign(mix(1,.58,na));r.assign(mix(r,r.mul(.30),na));
  em.addAssign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen));
  schalenLicht(em,c,n,P,ao);   // Feuerschein der grossen Schale auf dem Markt
  If(art.greaterThan(0),()=>{
   If(art.equal(1).or(art.equal(9)),()=>{ // Glas: leicht wellig, Spiegelung des Himmels, Zimmer dahinter
    const w=S.r.sample(q.mul(.9)).level(3).rg.sub(.5).mul(smoothstep(.03,.006,max(length(dx),length(dy))).mul(.05)).add(S.r.sample(q.mul(.21).add(vT.gb)).level(4).ba.sub(.5).mul(.035));n.assign(normalize(N.add(T_.mul(w.x)).add(B.mul(w.y))));
    const z=vT.r.toVar(),an=select(art.equal(1),select(z.greaterThan(.975),U.k2.mul(U.fenster.mul(.8).add(.2)),smoothstep(.0,.03,U.fenster.mul(.62).sub(z))),float(0)).toVar(),vt=vec3(dot(V,T_),dot(V,B).negate(),dot(V,N).negate()),R=reflect(V,n).toVar(),F=float(.045).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.955));
    const gard=smoothstep(.0,.25,abs(fract(q.x.mul(5.3).add(sin(q.y.mul(1.7)).mul(.12))).sub(.5))).mul(.35).add(.65),vor=step(.45,vT.g);
    const innen=mix(zimmer(vec2(q.x,q.y.negate()),vt,z,an.mul(6.5).mul(U.fensterHell)),vec3(.78,.60,.40).mul(gard).mul(U.himmel.mul(vec3(.10,.16,.31)).add(an.mul(1.6).mul(U.fensterHell).add(.05))),vor.mul(.55)).mul(vec3(1.35,.86,.44));
    const him=mix(vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))),smoothstep(-.03,.05,R.y)).mul(mix(.35,1,smoothstep(.12,.55,ao)));
    em.assign(innen.mul(float(1).sub(F)).add(him.mul(F)));em.addAssign(vec3(.92,1,1.22).mul(step(.975,z)).mul(step(10,P.x)).mul(U.laborblitz).mul(gard).mul(7));c.assign(vec3(.01));r.assign(.09);ao.assign(0)});
   If(art.equal(2),()=>{em.assign(vec3(1.0,.60,.26).mul(U.lampen.mul(U.lampen).mul(11).mul(U.fensterHell.mul(.8).add(.2)).add(.06)));c.assign(vec3(.3,.28,.24));r.assign(.3)});
   If(art.equal(3),()=>{ // Feuer: ziehende Flammen, unten hell, oben dunkler Rauch, Glut am Boden
    const t=U.zeit,h=clamp(q.y.negate().sub(.1),0,1).toVar(),z=S.r.sample(vec2(q.x.mul(.21),q.y.mul(.17).add(t.mul(.21)))).rg.sub(.5).mul(.55),k=S.r.sample(vec2(q.x.mul(.62),q.y.mul(.34).add(t.mul(.62))).add(z)).r.mul(.62).add(S.r.sample(vec2(q.x.mul(1.35).add(.3),q.y.mul(.72).add(t.mul(1.02))).add(z)).g.mul(.38)).toVar();
    const fl=smoothstep(.44,.86,k.add(float(.36).sub(h.mul(.60)))).toVar(),kern=smoothstep(.72,1,fl).mul(smoothstep(.62,.05,h)),glut=smoothstep(.16,.02,h).mul(S.r.sample(q.mul(1.7)).b.mul(.9).add(.35));
    em.assign(vec3(.07,.012,.003).add(vec3(2.1,.52,.055).mul(fl)).add(vec3(1.5,.85,.20).mul(kern)).add(vec3(1.7,.36,.04).mul(glut)).mul(U.fensterHell.mul(1.15)));c.assign(vec3(0))});
   If(art.equal(4),()=>{ // Brunnenwasser: flach und klar ueber Stein
    const t=U.zeit,w=S.n.sample(P.xz.mul(.33).add(vec2(t.mul(.018),t.mul(.011)))).depth(int(L('putz_alt'))),k1=S.r.sample(P.xz.mul(.42).add(vec2(t.mul(.022),t.mul(.013)))).rg.sub(.5),k2=S.r.sample(P.xz.mul(1.31).sub(vec2(t.mul(.041),t.mul(-.017)))).ba.sub(.5),wn=k1.mul(.055).add(k2.mul(.028)).toVar();
    n.assign(normalize(vec3(wn.x,1,wn.y)));const R=reflect(V,n).toVar();R.y.assign(max(R.y,.01));const co=clamp(dot(V,n).negate(),.02,1),F=float(.05).add(pow(float(1).sub(co),3.2).mul(.95)).toVar();   // staerker spiegelnd als echtes Wasser: Himmel in flachen Becken
    const gr=P.xz.add(V.xz.div(max(V.y.negate(),.18)).mul(.16)).add(wn.mul(.5)),bo=S.a.sample(gr.mul(1/2.6)).depth(int(L('quader'))).rgb,weg=float(.22).div(float(1).sub(float(1).sub(co.mul(co)).mul(.565)).sqrt()),li=U.sonneFarbe.mul(U.sonne.y.max(0)).mul(.32).add(himmelGrob(vec3(0,1,0)).mul(U.umgebung)).mul(ao);
    const sig=float(1).sub(clamp(vT.rgb.mul(2),0,1)).mul(9),dl=exp(sig.mul(weg).negate()).toVar(),kaust=pow(smoothstep(.35,.8,k1.x.add(k2.x).add(.5)),2).mul(.35).add(.9);
    em.assign(bo.mul(dl).mul(kaust).add(vT.rgb.mul(.35).mul(float(1).sub(dl))).mul(li).mul(float(1).sub(F)).add(himmelFarbe(normalize(R)).mul(F)));c.assign(vec3(0));r.assign(.08);ao.assign(0)});
   If(art.equal(5),()=>{c.assign(vT.rgb.mul(1.3));em.assign(vT.rgb.mul(2).mul(U.fensterHell.mul(U.lampen).mul(1.5).add(.10)).mul(mix(.45,1.1,abs(dot(V,N)))));r.assign(.45)}); // Leuchtfarbe: Schilder, Lampions (zum Rand hin dunkler, dann wirken sie rund)
   If(art.equal(6).or(art.equal(7)),()=>{ // Autolack und Glasur (6), blankes Metall (7): spiegeln den Himmel
    const me=art.equal(7).select(float(1),float(0)).toVar(),w=S.r.sample(P.xz.add(P.y).mul(.31)).level(3).rg.sub(.5).mul(mix(.05,.10,me));n.assign(normalize(N.add(vec3(w.x,0,w.y))));const R=reflect(V,n).toVar(),co=clamp(dot(V,n).negate(),0,1),F=mix(float(.04).add(pow(float(1).sub(co),5).mul(.80)),float(1),me).toVar(),g0=vT.rgb.mul(2).toVar();
    const bo=vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),him=mix(bo,himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))).min(6),smoothstep(-.12,.10,R.y)).mul(mix(.22,1,smoothstep(.15,.65,ao))).toVar(),so=pow(max(dot(R,U.sonne),0),mix(260,60,me)).mul(U.sonneFarbe).mul(mix(.35,.16,me)).mul(smoothstep(.3,.8,ao)),fl=mix(.90,1.06,g.r.mul(.5).add(f.g.mul(.5)));
    const staub=smoothstep(.1,.9,N.y).mul(f.b).mul(.22).add(smoothstep(.8,.0,ao).mul(.25)).mul(float(1).sub(me.mul(.6)));c.assign(mix(g0.mul(fl),vec3(.30,.26,.21),staub).mul(mix(1,.10,me)));em.assign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen).add(him.add(so).mul(F).mul(mix(vec3(1),g0,me)).mul(float(1).sub(staub.mul(.7)))));em.addAssign(g0.mul(me).mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen).mul(.35));r.assign(mix(.32,.42,me))});
   If(art.equal(8).or(art.equal(10)),()=>{ // Gemische: dunkle Eisenspaene (8) oder Sandkoerner im Salz (10)
    const e8=art.equal(8),fw=max(length(dx),length(dy)),k1=hash(floor(q.mul(vec2(46,132))).dot(vec2(1,517))),k2=hash(floor(q.yx.mul(vec2(52,121)).add(.37)).dot(vec2(1,611))),k3=hash(floor(q.mul(105)).dot(vec2(1,433))),nah=smoothstep(.030,.006,fw),sp=e8.select(max(step(.70,k1),step(.76,k2)),step(.60,k3)),flk=smoothstep(.35,.75,S.r.sample(q.mul(.8)).r),mi=e8.select(float(.46),float(.40)),an=mix(mi,sp,nah).mul(mix(.75,1.15,flk)).toVar();
    c.assign(mix(c,e8.select(vec3(.055,.058,.066),vec3(.40,.27,.14)),clamp(an,0,1)));r.assign(mix(r,e8.select(float(.40),float(.9)),an));em.assign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen))});
  });
  return Erg(max(c,0),clamp(r,.05,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
// Dr. Phlogos Plakate: verbrennen mit gluehendem Rand, sobald U.plakat von 0 nach 1 laeuft (Kapitel 4)
function plakate(){const m=material(),n=Fn(()=>{const q=vec2(positionWorld.x.add(positionWorld.z),positionWorld.y);return S.r.sample(q.mul(.55)).r.mul(.65).add(S.r.sample(q.mul(1.9)).g.mul(.35)).sub(U.plakat.mul(1.1)).add(.02)})();m.maskNode=n.greaterThan(0);m.emissiveNode=m.emissiveNode.add(vec3(6,1.5,.15).mul(smoothstep(.055,.0,n)).mul(step(.001,U.plakat)));return m}
export async function stadtBau(szene){
 const [N,inf]=await Promise.all([netzLaden('stadt.netz',3),lade('stadt.json','json')]);stadt.info=inf;zerlegen(N,'klein','laternen');const m=material();stadt.mat=m;
 const mesh=n=>{const x=netzSetzen(new T.Mesh(N[n],m));x.name='Stadt '+n;x.castShadow=x.receiveShadow=true;return x},LOSE=['windrad','becher','wetterfahne','muehlrad','ballons','truhe_unten','truhe_deckel','waagbalken','waagschale','wolle','gluehwolle','brunnenwasser'];stadt.mesh=mesh;
 for(const n in N)if(!LOSE.includes(n)){const x=mesh(n);if(n==='vor_k4')x.material=plakate();x.matrixAutoUpdate=false;szene.add(x);wechselDazu(n,x,...schattenDazu(x,n))}
 const lose=(n,p)=>{const g=new T.Group(),x=mesh(n);g.add(x);schattenDazu(x,n);g.position.set(...p);szene.add(g);return g},w=inf.wetter;
 // Muehlrad laeuft immer, Windrad, Windmesser und Wetterfahne erst, wenn die Wetterstation arbeitet (Kapitel 1)
 const mr=lose('muehlrad',inf.muehlrad),wr=lose('windrad',w.windrad),be=lose('becher',w.becher),wf=lose('wetterfahne',w.fahne),bs=inf.ballons.map(p=>lose('ballons',p));
 stadt.ballons=bs;W.takt.push(dt=>{const k=U.k1.value,t=W.t;mr.rotation.x-=dt*.42;wr.rotation.x+=dt*2.1*k*(.8+.2*Math.sin(t*.37));be.rotation.y+=dt*5.5*k*(.75+.25*Math.sin(t*.61+1));wf.rotation.y=.36+k*(Math.sin(t*.43)*.22+Math.sin(t*1.7)*.05);
  bs.forEach((b,i)=>b.rotation.set(Math.sin(t*.7+i*2)*.05,Math.sin(t*.23+i)*.3,Math.cos(t*.9+i)*.05))});
 // Schauwaage: Balken kippt wie eine echte Waage mit leichtem Nachschwingen, die Schalen haengen immer senkrecht. waage.soll = Neigung (Bogenmass), waage.verbrannt = rechte Seite ist verbrannte Eisenwolle
 const wa=stadt.waage={soll:0,ist:0,v:0,verbrannt:false},wo=inf.schauwaage,wb=lose('waagbalken',wo),se=[-1,1].map(()=>lose('waagschale',wo)),ro=[lose('wolle',wo),lose('wolle',wo),lose('gluehwolle',wo)];
 W.takt.push(dt=>{const h=Math.min(dt,.05);wa.v+=((wa.soll-wa.ist)*7-wa.v*1.5)*h;wa.ist+=wa.v*h;const a=wa.ist+(wa.soll?0:Math.sin(W.t*.6)*.006),y=-Math.sin(a)*1.72,z=Math.cos(a)*1.72;wb.rotation.x=a;[[se[0],-1],[se[1],1],[ro[0],-1],[ro[1],1],[ro[2],1]].forEach(([g,s])=>g.position.set(wo[0],wo[1]+s*y,wo[2]+s*z));ro[1].visible=!wa.verbrannt;ro[2].visible=wa.verbrannt});
 // Brunnen auf dem Markt: Wasserspiegel steigt mit U.brunnen (Kapitel 5)
 const bw=lose('brunnenwasser',inf.brunnen),by=inf.brunnen[1];W.takt.push(()=>{const k=U.brunnen.value;bw.visible=k>.01;bw.position.y=by+.44+.44*k});
 fahnen(szene,w.fahnen);
 // Lichtschein um die Laternen
 const L_=inf.lampen,p=[],e=[],ix=[];L_.forEach((l,i)=>{for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(l[0],l[1],l[2]);e.push(a,b,l[3],i)}const o=i*4;ix.push(o,o+1,o+2,o,o+2,o+3)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('ecke',new T.Float32BufferAttribute(e,4));g.setIndex(ix);
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),ec=attribute('ecke','vec4'),vE=varying(ec,'vEcke');
 lm.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionLocal,1)).toVar(),d=c.z.negate();c.xy.addAssign(ec.xy.mul(ec.z).mul(float(1.15).add(d.mul(.012))));c.z.addAssign(.35);return cameraProjectionMatrix.mul(c)})();
 lm.colorNode=Fn(()=>{const d=length(vE.xy),a=pow(max(float(1).sub(d),0),2.6).mul(.42).add(pow(max(float(1).sub(d.mul(2.6)),0),3).mul(1.1));return schein(vec3(1,.56,.22).mul(a).mul(U.lampen).mul(1.5))})();lm.ohneBewegung=true;
 const lx=new T.Mesh(g,lm);lx.frustumCulled=false;lx.renderOrder=30;lx.name='Laternenschein';szene.add(lx);
}

// Drei Fahnen an der Wetterstation: haengen schlaff, wehen nach Kapitel 1
function fahnen(szene,orte){
 const c=document.createElement('canvas');c.width=512;c.height=3*160;const g=c.getContext('2d');
 const flamme=(x,y,r,f)=>{g.fillStyle=f;g.beginPath();g.moveTo(x,y-r);g.bezierCurveTo(x+r*.15,y-r*.45,x+r*.75,y-r*.1,x+r*.6,y+r*.45);g.bezierCurveTo(x+r*.45,y+r,x-r*.45,y+r,x-r*.6,y+r*.45);g.bezierCurveTo(x-r*.72,y,x-r*.35,y-r*.1,x-r*.3,y-r*.45);g.bezierCurveTo(x-r*.05,y-r*.3,x-r*.05,y-r*.7,x,y-r);g.fill()};
 g.fillStyle='#8e1310';g.fillRect(0,0,512,160);g.fillStyle='#e9b13a';g.fillRect(0,0,512,14);g.fillRect(0,146,512,14);flamme(200,82,56,'#f0b93c');flamme(202,98,32,'#8e1310');
 g.fillStyle='#1d5b8c';g.fillRect(0,160,512,160);g.fillStyle='#f3efe4';for(const [x,y,r] of [[170,250,30],[205,232,40],[245,250,30]]){g.beginPath();g.arc(x,y,r,0,7);g.fill()}g.fillRect(150,248,118,32);
 g.fillStyle='#e7e2d3';g.fillRect(0,320,512,54);g.fillStyle='#d9772a';g.fillRect(0,374,512,53);g.fillStyle='#2e2a2a';g.fillRect(0,427,512,53);
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;const nx=16,ny=6,B=1.75,H=1.05,p=[],u=[],e=[],ix=[];
 orte.forEach((o,k)=>{const s=p.length/3;for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){p.push(...o);u.push(i/nx,1-(k+j/ny)/3);e.push(i/nx,j/ny,k)}for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=s+j*(nx+1)+i;ix.push(a,a+nx+1,a+1,a+1,a+nx+1,a+nx+2)}});
 const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(p,3));ge.setAttribute('uv',new T.Float32BufferAttribute(u,2));ge.setAttribute('ecke',new T.Float32BufferAttribute(e,3));ge.setIndex(ix);
 const m=new T.MeshStandardNodeMaterial({side:T.DoubleSide,roughness:.85,metalness:0}),ec=attribute('ecke','vec3');
 m.positionNode=Fn(()=>{const s=ec.x.toVar(),t=U.zeit.add(ec.z.mul(1.7)),w=normalize(vec3(U.wind.x,0,U.wind.z)),q=vec3(w.z.negate(),0,w.x),a=sin(s.mul(8.5).sub(t.mul(7.2)).add(ec.y.mul(.9))).mul(s.mul(.13).add(.012)).add(sin(s.mul(17).sub(t.mul(11))).mul(s).mul(.03));
  const weht=w.mul(s.mul(B*.965)).add(q.mul(a)).add(vec3(0,ec.y.negate().mul(H).sub(s.mul(s).mul(.16)).add(sin(t.mul(2.3).add(s.mul(3))).mul(s).mul(.05)),0)),schlaff=w.mul(s.mul(B*.20)).add(q.mul(sin(s.mul(15).add(ec.y.mul(2))).mul(.055).mul(s.add(.2)))).add(vec3(0,ec.y.negate().mul(H*.94).sub(s.mul(B*.62)),0));return positionLocal.add(mix(schlaff,weht,U.k1))})();
 m.colorNode=texture(tx).rgb;const P=positionWorld;m.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(cross(dFdx(P),dFdy(P))),0)).xyz);
 const x=new T.Mesh(ge,m);x.name='Fahnen';x.castShadow=x.receiveShadow=true;x.frustumCulled=false;szene.add(x);
}
