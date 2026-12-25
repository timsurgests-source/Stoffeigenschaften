// Stadt: ein Material fuer alle Bauteile (24 Oberflaechen aus dem Texturstapel), Fensterglas mit Zimmern dahinter, Glut, Neon, Lampen, Laborkolben
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,cross,sign,smoothstep,clamp,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,positionWorld,normalWorldGeometry,struct,uniform,abs,floor,fract,sin,pow,reflect,exp,step,select,hash,positionLocal,cameraProjectionMatrix,modelWorldMatrix,length} from 'three/tsl';
import {W,U,lade,schein} from './welt.js';
import {S,nPack,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen} from './netze.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {schattenDazu} from './scan.js';
import {lampenlicht,glutLicht} from './gelaende.js';
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Stadt'),L=n=>NAMEN.indexOf(n);
export const stadt={wechsel:{},neon:uniform(0),kolben:uniform(1)};   // wechsel[kapitel]={vor:[…],nach:[…]}: Dinge, die sich nach einem geschafften Kapitel aendern; neon = 0..1 Strom fuer Schilder und Birnen
export function wechselDazu(n,...l){const t=/^(vor|nach)_([kt]\d)s?$/.exec(n);if(t)((stadt.wechsel[t[2]]??={vor:[],nach:[]})[t[1]]).push(...l.filter(Boolean))}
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
  const dachS=step(L('pfannen')-.5,i.toFloat()).mul(step(i.toFloat(),L('schiefer')+.5)),moos=dachS.mul(smoothstep(.52,.74,g.g.mul(.6).add(f.r.mul(.4)))).mul(smoothstep(.2,.6,N.y));c.assign(mix(c,c.mul(vec3(.62,.80,.36)).add(vec3(.006,.012,.002)),moos.mul(.7)));
  const hoehe=P.y.add(f.r.sub(.5).mul(.5)).toVar(),alge=smoothstep(2.5,1.75,hoehe);c.assign(mix(c,c.mul(vec3(.34,.46,.26)),alge.mul(.85)));const nassW=smoothstep(2.1,1.65,hoehe);
  const nassO=U.nass.mul(smoothstep(.55,.95,N.y)).mul(smoothstep(.35,.75,g.b.mul(.5).add(f.a.mul(.5)))).mul(float(1).sub(dachS.mul(.6)));const na=max(nassW,nassO).toVar();c.mulAssign(mix(1,.58,na));r.assign(mix(r,r.mul(.30),na));
  const licht=lampenlicht(vI.z,vI.w).add(glutLicht(P,n).mul(ao)).toVar();em.addAssign(c.mul(licht));
  If(art.greaterThan(0),()=>{
   If(art.equal(1).or(art.equal(9)),()=>{ // Glas: leicht wellig, Spiegelung des Himmels, Zimmer dahinter
    const w=S.r.sample(q.mul(.9)).rg.sub(.5).mul(.05).add(S.r.sample(q.mul(.21).add(vT.gb)).ba.sub(.5).mul(.035));n.assign(normalize(N.add(T_.mul(w.x)).add(B.mul(w.y))));
    const z=vT.r.toVar(),an=select(art.equal(1),smoothstep(.0,.03,U.fenster.mul(.62).sub(z)),float(0)).toVar(),vt=vec3(dot(V,T_),dot(V,B).negate(),dot(V,N).negate()),R=reflect(V,n).toVar(),F=float(.09).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.91));
    const gard=smoothstep(.0,.25,abs(fract(q.x.mul(5.3).add(sin(q.y.mul(1.7)).mul(.12))).sub(.5))).mul(.35).add(.65),vor=step(.45,vT.g);
    const innen=mix(zimmer(vec2(q.x,q.y.negate()),vt,z,an.mul(6.5).mul(U.fensterHell)),vec3(.78,.60,.40).mul(gard).mul(U.himmel.mul(vec3(.10,.16,.31)).add(an.mul(1.6).mul(U.fensterHell).add(.05))),vor.mul(.55)).mul(vec3(1.35,.86,.44));
    const him=mix(vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))),smoothstep(-.03,.05,R.y)).mul(mix(.35,1,smoothstep(.12,.55,ao)));
    em.assign(innen.mul(float(1).sub(F)).add(him.mul(F)));c.assign(vec3(.01));r.assign(.09);ao.assign(0)});
   If(art.equal(2),()=>{em.assign(vec3(1.0,.60,.26).mul(U.lampen.mul(U.lampen).mul(11).mul(U.fensterHell.mul(.8).add(.2)).add(.06)));c.assign(vec3(.3,.28,.24));r.assign(.3)});
   If(art.equal(3),()=>{ // Glut: dunkle Kruste, darunter wandert das Leuchten
    const t=U.zeit,k=S.r.sample(q.mul(1.9).add(vec2(t.mul(.013),t.mul(-.021)))).r.mul(.6).add(S.r.sample(q.mul(5.1).add(P.xz)).b.mul(.4)),g_=smoothstep(.34,.74,k.add(sin(t.mul(1.7).add(P.x.mul(9)).add(P.z.mul(7))).mul(.07)));em.assign(mix(vec3(.05,.010,.004),mix(vec3(1.6,.30,.03),vec3(2.4,1.0,.22),smoothstep(.5,1,g_)),g_).mul(U.fensterHell.mul(1.25)));c.assign(vec3(.02));r.assign(.9)});
   If(art.equal(5),()=>{c.assign(vT.rgb.mul(1.3));em.assign(vT.rgb.mul(2).mul(U.fensterHell.mul(U.lampen).mul(1.5).add(.10)));r.assign(.45)}); // Leuchtfarbe: Schilder, Lampions
   If(art.equal(11),()=>{const an=stadt.neon,g0=vT.rgb.mul(2);c.assign(mix(g0.mul(.34).add(.05),g0.mul(.5),an));em.addAssign(g0.mul(an).mul(U.fensterHell.mul(1.9).mul(U.lampen.mul(1.2).add(.25))));r.assign(.35)});   // Neon und Birnen: ohne Strom mattes Glas
   If(art.equal(12),()=>{const an=stadt.neon;c.assign(vec3(.40,.39,.36));em.addAssign(vec3(1.0,.84,.60).mul(an.mul(U.strom.mul(9).add(.04)).mul(U.fensterHell.mul(.8).add(.2))));r.assign(.25)});              // Milchglas der Bogenlampen
   If(art.equal(13),()=>{ // Riesenkolben auf dem Labor: unten leuchtende Fluessigkeit mit Blasen, oben klares Glas
    const t=U.zeit,R=reflect(V,n).toVar(),co=clamp(dot(V,n).negate(),0,1),F=float(.05).add(pow(float(1).sub(co),4).mul(.9)),st=smoothstep(.05,.0,q.y.sub(.12).sub(sin(P.x.mul(3).add(t.mul(1.3))).mul(.012))),w=sin(t.mul(.11)).mul(.5).add(.5),fl=mix(vec3(.02,.42,.52),vec3(.46,.10,.62),smoothstep(.25,.75,w.add(q.y.mul(.25)))).toVar();
    const bl=vec2(P.x.add(P.z).mul(3.1),P.y.mul(3.1).sub(t.mul(.62))),zl=floor(bl),h1=hash(zl.dot(vec2(17,91)).add(900)),lo=fract(bl).sub(.5).sub(vec2(h1.sub(.5).mul(.5),hash(zl.dot(vec2(31,57)).add(700)).sub(.5).mul(.4))),bla=smoothstep(.16,.10,length(lo)).mul(step(.55,h1)),kante=smoothstep(.045,.0,abs(q.y.sub(.12))).mul(.8),dick=mix(.55,1.25,co);
    const in_=mix(himmelGrob(normalize(V.add(N.mul(.3)))).mul(.35),fl.mul(dick.add(bla.mul(.9)).add(kante)).mul(stadt.kolben).mul(U.fensterHell.mul(1.3).add(.1)),st);em.assign(in_.mul(float(1).sub(F)).add(himmelFarbe(normalize(vec3(R.x,max(R.y,.01),R.z))).mul(F)).add(vec3(.4).mul(lampenlicht(vI.z,vI.w)).mul(.05)));c.assign(vec3(.01));r.assign(.08);ao.assign(0)});
   If(art.equal(6).or(art.equal(7)),()=>{ // Autolack und Glasur (6), blankes Metall (7): spiegeln den Himmel
    const me=art.equal(7).select(float(1),float(0)).toVar(),w=S.r.sample(P.xz.add(P.y).mul(.31)).rg.sub(.5).mul(mix(.05,.10,me));n.assign(normalize(N.add(vec3(w.x,0,w.y))));const R=reflect(V,n).toVar(),co=clamp(dot(V,n).negate(),0,1),F=mix(float(.04).add(pow(float(1).sub(co),5).mul(.80)),float(1),me).toVar(),g0=vT.rgb.mul(2).toVar();
    const bo=vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),him=mix(bo,himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))).min(6),smoothstep(-.12,.10,R.y)).mul(mix(.22,1,smoothstep(.15,.65,ao))).toVar(),so=pow(max(dot(R,U.sonne),0),mix(260,60,me)).mul(U.sonneFarbe).mul(mix(.35,.16,me)).mul(smoothstep(.3,.8,ao)),fl=mix(.90,1.06,g.r.mul(.5).add(f.g.mul(.5)));
    const staub=smoothstep(.1,.9,N.y).mul(f.b).mul(.22).add(smoothstep(.8,.0,ao).mul(.25)).mul(float(1).sub(me.mul(.6)));c.assign(mix(g0.mul(fl),vec3(.30,.26,.21),staub).mul(mix(1,.10,me)));em.assign(c.mul(licht).add(him.add(so).mul(F).mul(mix(vec3(1),g0,me)).mul(float(1).sub(staub.mul(.7)))));em.addAssign(g0.mul(me).mul(licht).mul(.35));r.assign(mix(.32,.42,me))});
   If(art.equal(8).or(art.equal(10)),()=>{ // Gemische: dunkle Eisenspaene (8) oder Sandkoerner im Salz (10)
    const e8=art.equal(8),fw=max(length(dx),length(dy)),k1=hash(floor(q.mul(vec2(46,132))).dot(vec2(1,517))),k2=hash(floor(q.yx.mul(vec2(52,121)).add(.37)).dot(vec2(1,611))),k3=hash(floor(q.mul(105)).dot(vec2(1,433))),nah=smoothstep(.030,.006,fw),sp=e8.select(max(step(.70,k1),step(.76,k2)),step(.60,k3)),flk=smoothstep(.35,.75,S.r.sample(q.mul(.8)).r),mi=e8.select(float(.46),float(.40)),an=mix(mi,sp,nah).mul(mix(.75,1.15,flk)).toVar();
    c.assign(mix(c,e8.select(vec3(.055,.058,.066),vec3(.40,.27,.14)),clamp(an,0,1)));r.assign(mix(r,e8.select(float(.40),float(.9)),an));em.assign(c.mul(licht))});
  });
  return Erg(max(c,0),clamp(r,.05,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
export async function stadtBau(szene){
 const [N,inf]=await Promise.all([netzLaden('stadt.netz',4),lade('stadt.json','json',.1)]);stadt.info=inf;const m=material();stadt.mat=m;stadt.teile={};
 for(const n in N){const x=stadt.teile[n]=netzSetzen(new T.Mesh(N[n],m));x.name='Stadt '+n;x.castShadow=x.receiveShadow=true;if(n==='zug')continue;x.matrixAutoUpdate=false;szene.add(x);const s=schattenDazu(x,n);wechselDazu(n,x,s===x?null:s)}
 // Zug auf dem Viadukt: faehrt ab und zu durch
 {const g=stadt.zug=new T.Group(),x=stadt.teile.zug;g.add(x);schattenDazu(x,'zug');g.visible=false;szene.add(g);const [y,z]=inf.gleis;g.userData={t:-20,v:0};W.takt.push(dt=>{const u=g.userData;u.t+=dt;if(u.t>0&&!g.visible){g.visible=true;u.r=u.r===1?-1:1;u.x=-175*u.r;g.rotation.y=u.r>0?0:Math.PI}if(g.visible){u.x+=dt*13.5*u.r;g.position.set(u.x,y,z);if(Math.abs(u.x)>185){g.visible=false;u.t=-(45+Math.random()*50)}}})}
 // Lichtschein um die Lampen: Gas (warm, immer), Strom (heller, ab Kapitel 3), Baustellenlicht (verschwindet mit seinem Kapitel)
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),ec=attribute('ecke','vec4'),vE=varying(ec,'vEcke');
 lm.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionLocal,1)).toVar(),d=c.z.negate();c.xy.addAssign(ec.xy.mul(ec.z.sqrt()).mul(float(.92).add(d.mul(.0105))));c.z.addAssign(.35);return cameraProjectionMatrix.mul(c)})();
 lm.colorNode=Fn(()=>{const d=length(vE.xy),a=pow(max(float(1).sub(d),0),2.6).mul(.42).add(pow(max(float(1).sub(d.mul(2.6)),0),3).mul(1.1));return schein(mix(vec3(1,.56,.22).mul(U.lampen),vec3(1,.80,.55).mul(U.strom),vE.w).mul(a).mul(1.4))})();lm.ohneBewegung=true;
 const gruppen={};for(const l of inf.lampen)(gruppen[l[5]||'']??=[]).push(l);
 for(const k in gruppen){const p=[],e=[],ix=[];gruppen[k].forEach((l,i)=>{for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(l[0],l[1],l[2]);e.push(a,b,Math.min(l[3],1.6),l[4]?1:0)}const o=i*4;ix.push(o,o+1,o+2,o,o+2,o+3)});
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('ecke',new T.Float32BufferAttribute(e,4));g.setIndex(ix);const lx=new T.Mesh(g,lm);lx.frustumCulled=false;lx.renderOrder=30;lx.name='Laternenschein '+k;szene.add(lx);if(k)(stadt.wechsel[k]??={vor:[],nach:[]}).vor.push(lx)}
}
