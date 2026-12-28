// Stadt: ein Material fuer alle Bauteile (24 Oberflaechen aus dem Texturstapel), Fensterglas mit Zimmern dahinter, Feuer, Sole, Laternen
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,cross,sign,smoothstep,clamp,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,positionWorld,normalWorldGeometry,struct,abs,floor,fract,sin,pow,reflect,exp,step,select,hash,positionLocal,cameraProjectionMatrix,modelWorldMatrix,length} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {S,nPack,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen} from './netze.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {schattenDazu} from './scan.js';
import {LAMPE} from './gelaende.js';
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Stadt'),L=n=>NAMEN.indexOf(n);
export const stadt={wechsel:{}};   // wechsel[auftrag]={vor:[…],nach:[…]}: Dinge, die sich nach einem geloesten Auftrag aendern
export function wechselDazu(n,...l){const t=/^(vor|nach)_(m\d|fin)s?$/.exec(n);if(t)((stadt.wechsel[t[2]]??={vor:[],nach:[]})[t[1]]).push(...l.filter(Boolean))}
export function wechselSetzen(id,fertig){const w=stadt.wechsel[id];if(w){for(const m of w.vor)m.visible=!fertig;for(const m of w.nach)m.visible=fertig}}
// Zimmer hinter der Scheibe: Strahl gegen eine Kiste, einfache Waende, warmes Licht von oben
const zimmer=Fn(([q,vt,z,an])=>{ // q = Ort auf der Fassade (m), vt = Blick im Fensterraum (x rechts, y hoch, z hinein)
 const g=vec3(2.3,2.45,2.6),p=vec3(fract(q.x.div(g.x)).mul(g.x),fract(q.y.div(g.y)).mul(g.y),0).toVar(),d=vt.toVar();
 const tx=select(d.x.greaterThan(0),g.x.sub(p.x),p.x.negate()).div(d.x),ty=select(d.y.greaterThan(0),g.y.sub(p.y),p.y.negate()).div(d.y),tz=g.z.div(d.z.max(.05)),t=min(abs(tx),min(abs(ty),tz)).toVar(),h=p.add(d.mul(t)).toVar();
 const wand=select(tz.lessThanEqual(t.add(.001)),vec3(.62,.46,.30),select(abs(ty).lessThanEqual(t.add(.001)),select(d.y.greaterThan(0),vec3(.42,.32,.22),vec3(.22,.13,.07)),vec3(.50,.38,.26))).toVar();
 // Regal / Bilder an der Rueckwand
 const r=step(.62,hash(floor(h.xy.mul(vec2(2.6,1.9))).dot(vec2(17,91)).add(z.mul(977)))).mul(step(tz,t.add(.001)));wand.mulAssign(mix(1,.45,r));
 const l=vec3(g.x.mul(.5),g.y.mul(.72),g.z.mul(.55)).sub(h),E=float(1).div(dot(l,l).add(.35));
 return wand.mul(E.mul(an).add(.012));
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
  const dachS=step(L('pfannen')-.5,i.toFloat()).mul(step(i.toFloat(),L('reet')+.5)),moos=dachS.mul(smoothstep(.52,.74,g.g.mul(.6).add(f.r.mul(.4)))).mul(smoothstep(.2,.6,N.y));c.assign(mix(c,c.mul(vec3(.62,.80,.36)).add(vec3(.006,.012,.002)),moos.mul(.7)));
  const hoehe=P.y.add(f.r.sub(.5).mul(.5)).toVar(),alge=smoothstep(.85,.25,hoehe);c.assign(mix(c,c.mul(vec3(.34,.46,.26)),alge.mul(.85)));const nassW=smoothstep(.55,.15,hoehe);
  const nassO=U.nass.mul(smoothstep(.55,.95,N.y)).mul(smoothstep(.35,.75,g.b.mul(.5).add(f.a.mul(.5)))).mul(float(1).sub(dachS.mul(.6)));const na=max(nassW,nassO).toVar();c.mulAssign(mix(1,.58,na));r.assign(mix(r,r.mul(.30),na));
  em.addAssign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen));
  // Feuerschein im Siedehaus (Feuerloecher bei x=28.2, z=53.3 bis 56.7)
  If(P.x.greaterThan(21.5).and(P.x.lessThan(38.2)).and(P.z.greaterThan(49.8)).and(P.z.lessThan(60.2)).and(P.y.lessThan(9.5)),()=>{const l=vec3(27.7,2.35,clamp(P.z,53.3,56.7)).sub(P).toVar(),d2=dot(l,l),t=U.zeit,fl=sin(t.mul(7.3)).mul(.07).add(sin(t.mul(12.7).add(1)).mul(.05)).add(sin(t.mul(3.1)).mul(.06)).add(1);
   em.addAssign(c.mul(vec3(17,5.6,1.15)).mul(max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.8).add(.2).div(d2.add(.55)).mul(smoothstep(28.5,27.9,P.x)).add(.06)).mul(ao).mul(fl).mul(U.fensterHell))});
  If(art.greaterThan(0),()=>{
   If(art.equal(1).or(art.equal(9)),()=>{ // Glas: leicht wellig, Spiegelung des Himmels, Zimmer dahinter
    const w=S.r.sample(q.mul(.9)).level(3).rg.sub(.5).mul(smoothstep(.03,.006,max(length(dx),length(dy))).mul(.05)).add(S.r.sample(q.mul(.21).add(vT.gb)).level(4).ba.sub(.5).mul(.035));n.assign(normalize(N.add(T_.mul(w.x)).add(B.mul(w.y))));
    const z=vT.r.toVar(),an=select(art.equal(1),smoothstep(.0,.03,U.fenster.mul(.62).sub(z)),float(0)).toVar(),vt=vec3(dot(V,T_),dot(V,B).negate(),dot(V,N).negate()),R=reflect(V,n).toVar(),F=float(.045).add(pow(float(1).sub(clamp(dot(V,n).negate(),0,1)),5).mul(.955));
    const gard=smoothstep(.0,.25,abs(fract(q.x.mul(5.3).add(sin(q.y.mul(1.7)).mul(.12))).sub(.5))).mul(.35).add(.65),vor=step(.45,vT.g);
    const innen=mix(zimmer(vec2(q.x,q.y.negate()),vt,z,an.mul(6.5).mul(U.fensterHell)),vec3(.78,.60,.40).mul(gard).mul(an.mul(1.6).mul(U.fensterHell).add(.05)),vor.mul(.55)).mul(vec3(1.35,.86,.44));
    const him=mix(vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))),smoothstep(-.03,.05,R.y)).mul(mix(.35,1,smoothstep(.12,.55,ao)));
    em.assign(innen.mul(float(1).sub(F)).add(him.mul(F)));c.assign(vec3(.01));r.assign(.09);ao.assign(0)});
   If(art.equal(2),()=>{em.assign(vec3(1.0,.60,.26).mul(U.lampen.mul(U.lampen).mul(11).mul(U.fensterHell.mul(.8).add(.2)).add(.06)));c.assign(vec3(.3,.28,.24));r.assign(.3)});
   If(art.equal(3),()=>{ // Feuer: ziehende Flammen, unten hell, oben dunkler Rauch, Glut am Boden
    const t=U.zeit,h=clamp(q.y.negate().sub(.1),0,1).toVar(),z=S.r.sample(vec2(q.x.mul(.21),q.y.mul(.17).add(t.mul(.21)))).rg.sub(.5).mul(.55),k=S.r.sample(vec2(q.x.mul(.62),q.y.mul(.34).add(t.mul(.62))).add(z)).r.mul(.62).add(S.r.sample(vec2(q.x.mul(1.35).add(.3),q.y.mul(.72).add(t.mul(1.02))).add(z)).g.mul(.38)).toVar();
    const fl=smoothstep(.44,.86,k.add(float(.36).sub(h.mul(.60)))).toVar(),kern=smoothstep(.72,1,fl).mul(smoothstep(.62,.05,h)),glut=smoothstep(.16,.02,h).mul(S.r.sample(q.mul(1.7)).b.mul(.9).add(.35));
    em.assign(vec3(.07,.012,.003).add(vec3(2.1,.52,.055).mul(fl)).add(vec3(1.5,.85,.20).mul(kern)).add(vec3(1.7,.36,.04).mul(glut)).mul(U.fensterHell.mul(1.15)));c.assign(vec3(0))});
   If(art.equal(4),()=>{ // Sole: flaches Wasser ueber Salz, je Becken gefaerbt
    const t=U.zeit,w=S.n.sample(P.xz.mul(.33).add(vec2(t.mul(.018),t.mul(.011)))).depth(int(L('putz_alt'))),k1=S.r.sample(P.xz.mul(.42).add(vec2(t.mul(.022),t.mul(.013)))).rg.sub(.5),k2=S.r.sample(P.xz.mul(1.31).sub(vec2(t.mul(.041),t.mul(-.017)))).ba.sub(.5),wn=k1.mul(.055).add(k2.mul(.028)).toVar();
    n.assign(normalize(vec3(wn.x,1,wn.y)));const R=reflect(V,n).toVar();R.y.assign(max(R.y,.01));const co=clamp(dot(V,n).negate(),.02,1),F=float(.05).add(pow(float(1).sub(co),3.2).mul(.95)).toVar();   // staerker spiegelnd als echtes Wasser: Himmel in flachen Becken
    const gr=P.xz.add(V.xz.div(max(V.y.negate(),.18)).mul(.16)).add(wn.mul(.5)),bo=S.a.sample(gr.mul(1/2.6)).depth(int(L('salz'))).rgb,weg=float(.22).div(float(1).sub(float(1).sub(co.mul(co)).mul(.565)).sqrt()),li=U.sonneFarbe.mul(U.sonne.y.max(0)).mul(.32).add(himmelGrob(vec3(0,1,0)).mul(U.umgebung)).mul(ao);
    const sig=float(1).sub(clamp(vT.rgb.mul(2),0,1)).mul(9),dl=exp(sig.mul(weg).negate()).toVar(),kaust=pow(smoothstep(.35,.8,k1.x.add(k2.x).add(.5)),2).mul(.35).add(.9);
    em.assign(bo.mul(dl).mul(kaust).add(vT.rgb.mul(.35).mul(float(1).sub(dl))).mul(li).mul(float(1).sub(F)).add(himmelFarbe(normalize(R)).mul(F)));c.assign(vec3(0));r.assign(.08);ao.assign(0)});
   If(art.equal(5),()=>{c.assign(vT.rgb.mul(1.3));em.assign(vT.rgb.mul(2).mul(U.fensterHell.mul(U.lampen).mul(1.5).add(.10)));r.assign(.45)}); // Leuchtfarbe: Schilder, Lampions
   If(art.equal(6).or(art.equal(7)),()=>{ // Autolack und Glasur (6), blankes Metall (7): spiegeln den Himmel
    const me=art.equal(7).select(float(1),float(0)).toVar(),w=S.r.sample(P.xz.add(P.y).mul(.31)).level(3).rg.sub(.5).mul(mix(.05,.10,me));n.assign(normalize(N.add(vec3(w.x,0,w.y))));const R=reflect(V,n).toVar(),co=clamp(dot(V,n).negate(),0,1),F=mix(float(.04).add(pow(float(1).sub(co),5).mul(.80)),float(1),me).toVar(),g0=vT.rgb.mul(2).toVar();
    const bo=vec3(.10,.085,.07).mul(U.sonneFarbe.g.mul(.22).add(.02)),him=mix(bo,himmelFarbe(normalize(vec3(R.x,max(R.y,.004),R.z))).min(6),smoothstep(-.12,.10,R.y)).mul(mix(.22,1,smoothstep(.15,.65,ao))).toVar(),so=pow(max(dot(R,U.sonne),0),mix(260,60,me)).mul(U.sonneFarbe).mul(mix(.35,.16,me)).mul(smoothstep(.3,.8,ao)),fl=mix(.90,1.06,g.r.mul(.5).add(f.g.mul(.5)));
    const staub=smoothstep(.1,.9,N.y).mul(f.b).mul(.22).add(smoothstep(.8,.0,ao).mul(.25)).mul(float(1).sub(me.mul(.6)));c.assign(mix(g0.mul(fl),vec3(.30,.26,.21),staub).mul(mix(1,.10,me)));em.assign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen).add(him.add(so).mul(F).mul(mix(vec3(1),g0,me)).mul(float(1).sub(staub.mul(.7)))));em.addAssign(g0.mul(me).mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen).mul(.35));r.assign(mix(.32,.42,me))});
   If(art.equal(8).or(art.equal(10)),()=>{ // Gemische: spitze Eisenspaene im Schwefel (8) oder runde Sandkoerner im Salz (10). Die Zufallszahl kommt aus der ganzen Zellennummer (toIVec2), sonst liegen die Koerner im Raster
    const e8=art.equal(8),fw=max(length(dx),length(dy)).toVar(),nah=smoothstep(.016,.004,fw),k1=float(0).toVar(),ton=float(1).toVar();
    for(const [j,[we,ws,a]] of [[54,96,.3],[63,121,1.4],[75,153,2.5]].entries()){const k=e8.select(float(we),float(ws)),z=vec2(q.x.mul(Math.cos(a)).sub(q.y.mul(Math.sin(a))),q.x.mul(Math.sin(a)).add(q.y.mul(Math.cos(a)))).mul(k).toVar(),zc=floor(z).toIVec2().toVar(),h=n=>hash(zc.x.add(zc.y.mul(571)).add(n*77777+j*1013)),h0=h(0).toVar(),p=fract(z).sub(.5).sub(vec2(h(1),h(2)).sub(.5).mul(.34)).toVar(),w=h(3).mul(3.1416).toVar(),f=fw.mul(k).mul(.6).max(.02);
     const x=abs(p.x.mul(w.cos()).add(p.y.mul(w.sin()))),y=abs(p.y.mul(w.cos()).sub(p.x.mul(w.sin()))),nadel=y.sub(mix(.06,.13,h0).mul(float(1).sub(x.mul(x).mul(8.6)))),kugel=length(p).sub(mix(.15,.33,h0)),s=smoothstep(f,f.negate(),e8.select(nadel,kugel)).toVar();
     ton.assign(mix(ton,mix(.62,1.45,fract(h0.mul(37))),s));k1.assign(max(k1,s))}
    const an=mix(e8.select(float(.46),float(.40)),mix(e8.select(float(.24),float(.05)),float(1),k1),nah).mul(mix(.75,1.15,smoothstep(.35,.75,S.r.sample(q.mul(.8)).r))).toVar();
    c.assign(mix(c,e8.select(vec3(.055,.058,.066),vec3(.40,.27,.14)).mul(mix(float(1),ton,nah)),clamp(an,0,1)));r.assign(mix(r,e8.select(float(.40),float(.9)),an));em.assign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen))});
  });
  return Erg(max(c,0),clamp(r,.05,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
export async function stadtBau(szene){
 const [N,inf]=await Promise.all([netzLaden('stadt.netz',3),lade('stadt.json','json')]);stadt.info=inf;const m=material();stadt.mat=m;
 const mesh=n=>{const x=netzSetzen(new T.Mesh(N[n],m));x.name='Stadt '+n;x.castShadow=x.receiveShadow=true;return x},frei=['rotor','boot','boot2'];
 for(const n in N)if(!frei.includes(n)){const x=mesh(n);x.matrixAutoUpdate=false;szene.add(x);const s=schattenDazu(x,n);wechselDazu(n,x,s===x?null:s)}
 for(const p of inf.pumpen){const g=new T.Group(),x=mesh('rotor');g.add(x);schattenDazu(x,'rotor');g.position.set(...p);szene.add(g);const v=.75+Math.random()*.25;W.takt.push(dt=>{g.rotation.x+=dt*v})}
 // Boote am Pier: schaukeln
 for(const [n,x,z,a,ph] of [['boot',-9.5,13.6,8,0],['boot2',-33.5,13.7,176,2.1],['boot',-16.4,13.55,-4,4.2]]){const g=new T.Group(),bo=mesh(n);g.add(bo);schattenDazu(bo,n);g.position.set(x,0,z);szene.add(g);W.takt.push(()=>{const t=W.t+ph;g.position.y=Math.sin(t*.9)*.035+Math.sin(t*1.53)*.02;g.rotation.set(Math.sin(t*1.1)*.045,-a*Math.PI/180+Math.sin(t*.31)*.03,Math.sin(t*.8+1)*.022)})}
 // Lichtschein um die Laternen
 const L_=inf.lampen,p=[],e=[],ix=[];L_.forEach((l,i)=>{for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){p.push(l[0],l[1],l[2]);e.push(a,b,l[3],i)}const o=i*4;ix.push(o,o+1,o+2,o,o+2,o+3)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('ecke',new T.Float32BufferAttribute(e,4));g.setIndex(ix);
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),ec=attribute('ecke','vec4'),vE=varying(ec,'vEcke');
 lm.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionLocal,1)).toVar(),d=c.z.negate();c.xy.addAssign(ec.xy.mul(ec.z).mul(float(1.15).add(d.mul(.012))));c.z.addAssign(.35);return cameraProjectionMatrix.mul(c)})();
 lm.colorNode=Fn(()=>{const d=length(vE.xy),a=pow(max(float(1).sub(d),0),2.6).mul(.42).add(pow(max(float(1).sub(d.mul(2.6)),0),3).mul(1.1));return vec4(vec3(1,.56,.22).mul(a).mul(U.lampen).mul(1.5),1)})();
 const lx=new T.Mesh(g,lm);lx.frustumCulled=false;lx.renderOrder=30;lx.name='Laternenschein';szene.add(lx);
}
